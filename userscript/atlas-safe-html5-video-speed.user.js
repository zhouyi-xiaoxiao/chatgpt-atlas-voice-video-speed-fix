// ==UserScript==
// @name         Atlas-Safe HTML5 Video Speed
// @namespace    https://github.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix
// @version      0.1.0
// @description  Lightweight HTML5 video speed control that stays off ChatGPT/OpenAI pages.
// @author       zhouyi-xiaoxiao
// @match        *://*/*
// @exclude      https://chatgpt.com/*
// @exclude      https://*.chatgpt.com/*
// @exclude      https://chat.openai.com/*
// @exclude      https://chat.com/*
// @exclude      https://auth.openai.com/*
// @exclude      https://*.openai.com/*
// @grant        GM_getValue
// @grant        GM_setValue
// @run-at       document-start
// @downloadURL  https://raw.githubusercontent.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix/main/userscript/atlas-safe-html5-video-speed.user.js
// @updateURL    https://raw.githubusercontent.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix/main/userscript/atlas-safe-html5-video-speed.user.js
// ==/UserScript==

(function () {
  "use strict";

  const STORAGE_KEY = "atlasSafeHtml5VideoSpeed.rate";
  const STEP = 0.1;
  const MIN_RATE = 0.25;
  const MAX_RATE = 16;
  const TOAST_ID = "atlas-safe-video-speed-toast";
  const knownVideos = new WeakSet();
  const observedRoots = new WeakSet();
  let activeVideo = null;
  let currentRate = clamp(loadRate(), 1, MAX_RATE);

  function loadRate() {
    if (typeof GM_getValue === "function") {
      const value = Number(GM_getValue(STORAGE_KEY, 1));
      return Number.isFinite(value) ? value : 1;
    }
    const value = Number(window.localStorage.getItem(STORAGE_KEY) || 1);
    return Number.isFinite(value) ? value : 1;
  }

  function saveRate(value) {
    if (typeof GM_setValue === "function") {
      GM_setValue(STORAGE_KEY, value);
      return;
    }
    window.localStorage.setItem(STORAGE_KEY, String(value));
  }

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function roundRate(value) {
    return Math.round(value * 100) / 100;
  }

  function isEditable(target) {
    if (!(target instanceof Element)) {
      return false;
    }

    if (target.closest("input, textarea, select")) {
      return true;
    }

    const editable = target.closest("[contenteditable=''], [contenteditable='true'], [contenteditable='plaintext-only']");
    return Boolean(editable);
  }

  function getToast() {
    let toast = document.getElementById(TOAST_ID);
    if (toast) {
      return toast;
    }

    toast = document.createElement("div");
    toast.id = TOAST_ID;
    toast.style.position = "fixed";
    toast.style.right = "16px";
    toast.style.bottom = "16px";
    toast.style.zIndex = "2147483647";
    toast.style.padding = "10px 12px";
    toast.style.borderRadius = "10px";
    toast.style.background = "rgba(17, 24, 39, 0.88)";
    toast.style.color = "#f9fafb";
    toast.style.font = "600 13px/1.2 ui-sans-serif, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
    toast.style.boxShadow = "0 10px 30px rgba(0, 0, 0, 0.18)";
    toast.style.pointerEvents = "none";
    toast.style.opacity = "0";
    toast.style.transition = "opacity 0.15s ease";
    document.documentElement.appendChild(toast);
    return toast;
  }

  let toastTimer = null;
  function showToast(message) {
    const toast = getToast();
    toast.textContent = message;
    toast.style.opacity = "1";
    if (toastTimer) {
      window.clearTimeout(toastTimer);
    }
    toastTimer = window.setTimeout(() => {
      toast.style.opacity = "0";
    }, 1100);
  }

  function applyRate(video) {
    if (!(video instanceof HTMLVideoElement)) {
      return;
    }
    if (video.playbackRate !== currentRate) {
      video.playbackRate = currentRate;
    }
    video.defaultPlaybackRate = currentRate;
  }

  function markActive(video) {
    if (video instanceof HTMLVideoElement) {
      activeVideo = video;
    }
  }

  function trackVideo(video) {
    if (!(video instanceof HTMLVideoElement) || knownVideos.has(video)) {
      return;
    }

    knownVideos.add(video);
    applyRate(video);
    video.addEventListener("play", () => {
      markActive(video);
      applyRate(video);
    }, { passive: true });
    video.addEventListener("ratechange", () => {
      if (document.contains(video) && video.playbackRate !== currentRate) {
        currentRate = roundRate(clamp(video.playbackRate, MIN_RATE, MAX_RATE));
        saveRate(currentRate);
      }
    }, { passive: true });
    video.addEventListener("loadedmetadata", () => applyRate(video), { passive: true });
    video.addEventListener("mouseenter", () => markActive(video), { passive: true });
    video.addEventListener("pointerdown", () => markActive(video), { passive: true });
    markActive(video);
  }

  function scanRoot(root) {
    if (!(root instanceof Document || root instanceof ShadowRoot || root instanceof Element)) {
      return;
    }

    const videos = [];

    if (root instanceof HTMLVideoElement) {
      videos.push(root);
    } else if ("querySelectorAll" in root) {
      videos.push(...root.querySelectorAll("video"));
    }

    for (const video of videos) {
      trackVideo(video);
    }

    if (!("querySelectorAll" in root)) {
      return;
    }

    for (const element of root.querySelectorAll("*")) {
      if (element.shadowRoot) {
        observeRoot(element.shadowRoot);
        scanRoot(element.shadowRoot);
      }
    }
  }

  function observeRoot(root) {
    if (!(root instanceof Document || root instanceof ShadowRoot) || observedRoots.has(root)) {
      return;
    }

    observedRoots.add(root);
    const observer = new MutationObserver((mutations) => {
      for (const mutation of mutations) {
        for (const node of mutation.addedNodes) {
          if (node instanceof Element || node instanceof ShadowRoot || node instanceof HTMLVideoElement) {
            scanRoot(node);
          }
        }
      }
    });

    observer.observe(root, { childList: true, subtree: true });
  }

  function getTargetVideo() {
    if (activeVideo && document.contains(activeVideo)) {
      return activeVideo;
    }

    const candidates = [];
    scanRoot(document);
    for (const video of document.querySelectorAll("video")) {
      candidates.push(video);
    }

    const playing = candidates.find((video) => !video.paused && !video.ended);
    return playing || candidates[0] || null;
  }

  function hasVideo() {
    return Boolean(getTargetVideo());
  }

  function setRate(nextRate) {
    currentRate = roundRate(clamp(nextRate, MIN_RATE, MAX_RATE));
    saveRate(currentRate);
    scanRoot(document);
    const target = getTargetVideo();
    if (target) {
      applyRate(target);
      markActive(target);
    }
    showToast("Speed: " + currentRate.toFixed(2) + "x");
  }

  function onKeydown(event) {
    if (event.defaultPrevented || isEditable(event.target) || !hasVideo()) {
      return;
    }

    if (event.altKey || event.ctrlKey || event.metaKey) {
      return;
    }

    if (event.key === "]") {
      event.preventDefault();
      setRate(currentRate + STEP);
      return;
    }

    if (event.key === "[") {
      event.preventDefault();
      setRate(currentRate - STEP);
      return;
    }

    if (event.key === "\\") {
      event.preventDefault();
      setRate(1);
    }
  }

  function boot() {
    observeRoot(document);
    scanRoot(document);
    window.addEventListener("keydown", onKeydown, { capture: true });
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) {
        scanRoot(document);
      }
    }, { passive: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
