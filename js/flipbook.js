(function () {
  var cfg = window.CARD_CONFIG || {};

  // Hydrate title & PDF link
  if (cfg.pageTitle) {
    document.title = cfg.pageTitle;
  }
  var uiTitle = document.getElementById("ui-title");
  var uiSubtitle = document.getElementById("ui-subtitle");
  if (uiTitle && cfg.yearText) {
    uiTitle.textContent = "Thiệp Chúc Tết " + cfg.yearText + " 2027";
  }
  if (uiSubtitle && cfg.orgLine2) {
    uiSubtitle.textContent = cfg.orgLine2;
  }

  var pdfBtn = document.getElementById("btn-download-pdf");
  if (pdfBtn) {
    if (cfg.pdfPath) pdfBtn.setAttribute("href", cfg.pdfPath);
    if (cfg.pdfFilename) pdfBtn.setAttribute("download", cfg.pdfFilename);
  }

  // Render all 4 pages into flipbook slots
  var renderedPages = window.CardRenderer.renderAllPages(cfg);
  var innerSlots = document.querySelectorAll(".flip-page-inner");
  innerSlots.forEach(function (slot, idx) {
    if (renderedPages[idx]) {
      slot.innerHTML = renderedPages[idx];
    }
  });

  // Web Audio API paper-flip sound synthesizer
  var audioCtx = null;
  var soundEnabled = true;
  var lastSoundAt = 0;

  function playPaperFlipSound() {
    if (!soundEnabled) return;
    var nowMs = Date.now();
    if (nowMs - lastSoundAt < 250) return;
    lastSoundAt = nowMs;

    try {
      var AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      if (!audioCtx) audioCtx = new AudioCtx();
      if (audioCtx.state === "suspended") audioCtx.resume();

      var duration = 0.24;
      var sampleRate = audioCtx.sampleRate;
      var length = Math.floor(sampleRate * duration);
      var buffer = audioCtx.createBuffer(1, length, sampleRate);
      var data = buffer.getChannelData(0);
      for (var i = 0; i < length; i++) {
        var t = i / length;
        var env = Math.sin(Math.PI * t) * Math.pow(1 - t, 0.7);
        data[i] = (Math.random() * 2 - 1) * env * 0.35;
      }

      var noise = audioCtx.createBufferSource();
      noise.buffer = buffer;

      var filter = audioCtx.createBiquadFilter();
      filter.type = "bandpass";
      filter.frequency.setValueAtTime(1100, audioCtx.currentTime);
      filter.Q.setValueAtTime(0.9, audioCtx.currentTime);

      var gain = audioCtx.createGain();
      gain.gain.setValueAtTime(0.28, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);

      noise.connect(filter);
      filter.connect(gain);
      gain.connect(audioCtx.destination);
      noise.start();
    } catch (e) {
      // Ignore audio errors if blocked by browser autoplay policy
    }
  }

  // Scale each 750x1050 .card-canvas to fit its .flip-page-inner
  function syncCardScales() {
    innerSlots.forEach(function (slot) {
      var w = slot.clientWidth;
      var canvas = slot.querySelector(".card-canvas");
      if (w > 0 && canvas) {
        var scale = w / 750;
        canvas.style.transform = "scale(" + scale.toFixed(5) + ")";
      }
    });
  }

  var ro = new ResizeObserver(function () {
    syncCardScales();
  });
  innerSlots.forEach(function (slot) {
    ro.observe(slot);
  });

  // Compute initial page size
  var vw = window.innerWidth;
  var vh = window.innerHeight;
  var availH = Math.max(360, vh - 150);
  var maxSingleW = vw <= 768 ? vw - 36 : Math.floor((vw - 140) / 2);
  var pageH = Math.min(availH, Math.floor(maxSingleW * (7 / 5)), 700);
  var pageW = Math.floor(pageH * (5 / 7));

  var bookEl = document.getElementById("flipbook");
  var isMobile = vw <= 768;
  var pageFlip = new St.PageFlip(bookEl, {
    width: Math.max(260, pageW),
    height: Math.max(364, pageH),
    size: "fixed",
    minWidth: 240,
    maxWidth: 560,
    minHeight: 336,
    maxHeight: 784,
    showCover: true,
    usePortrait: isMobile,
    drawShadow: true,
    maxShadowOpacity: 0.48,
    flippingTime: 850,
    showPageCorners: true,
    mobileScrollSupport: false,
  });

  pageFlip.loadFromHTML(document.querySelectorAll(".flip-page"));

  var bookShift = document.getElementById("book-shift");
  var spreadBadge = document.getElementById("spread-badge");
  var pageIndicator = document.getElementById("page-indicator");
  var btnPrev = document.getElementById("btn-prev");
  var btnNext = document.getElementById("btn-next");
  var btnSidePrev = document.getElementById("btn-side-prev");
  var btnSideNext = document.getElementById("btn-side-next");
  var hintToast = document.getElementById("hint-toast");

  function updateUI(pageIdx) {
    var idx = typeof pageIdx === "number" ? pageIdx : pageFlip.getCurrentPageIndex();
    var orientation = pageFlip.getOrientation ? pageFlip.getOrientation() : (window.innerWidth <= 768 ? "portrait" : "landscape");

    // Cover centering shift in landscape mode
    if (orientation === "landscape") {
      if (idx === 0) {
        bookShift.style.transform = "translateX(-25%)";
      } else if (idx === 3) {
        bookShift.style.transform = "translateX(25%)";
      } else {
        bookShift.style.transform = "translateX(0%)";
      }
    } else {
      bookShift.style.transform = "translateX(0%)";
    }

    // Indicators
    if (idx === 0) {
      spreadBadge.textContent = "Bìa trước";
      pageIndicator.textContent = "1 / 4";
    } else if (idx === 3) {
      spreadBadge.textContent = "Bìa sau";
      pageIndicator.textContent = "4 / 4";
    } else {
      spreadBadge.textContent = orientation === "landscape" ? "Trang trong 2–3" : "Trang " + (idx + 1);
      pageIndicator.textContent = orientation === "landscape" ? "2–3 / 4" : (idx + 1) + " / 4";
    }

    var atStart = idx <= 0;
    var atEnd = idx >= 3;
    btnPrev.disabled = atStart;
    btnSidePrev.disabled = atStart;
    btnNext.disabled = atEnd;
    btnSideNext.disabled = atEnd;

    syncCardScales();
  }

  pageFlip.on("flip", function (e) {
    playPaperFlipSound();
    updateUI(e.data);
    if (hintToast) hintToast.classList.add("fade-out");
  });

  pageFlip.on("changeOrientation", function () {
    setTimeout(function () {
      updateUI();
    }, 60);
  });

  // Initial sync
  setTimeout(function () {
    updateUI(0);
    syncCardScales();
  }, 80);

  // Navigation buttons
  function goPrev() {
    pageFlip.flipPrev();
  }
  function goNext() {
    pageFlip.flipNext();
  }

  btnPrev.addEventListener("click", goPrev);
  btnSidePrev.addEventListener("click", goPrev);
  btnNext.addEventListener("click", goNext);
  btnSideNext.addEventListener("click", goNext);

  // Zoom controls
  var zoomLevel = 1.0;
  var zoomWrapper = document.getElementById("zoom-wrapper");
  var btnZoomOut = document.getElementById("btn-zoom-out");
  var btnZoomIn = document.getElementById("btn-zoom-in");
  var btnZoomReset = document.getElementById("btn-zoom-reset");

  function setZoom(val) {
    zoomLevel = Math.max(0.75, Math.min(1.85, Math.round(val * 100) / 100));
    zoomWrapper.style.transform = "scale(" + zoomLevel + ")";
    btnZoomReset.textContent = Math.round(zoomLevel * 100) + "%";
  }

  btnZoomIn.addEventListener("click", function () { setZoom(zoomLevel + 0.15); });
  btnZoomOut.addEventListener("click", function () { setZoom(zoomLevel - 0.15); });
  btnZoomReset.addEventListener("click", function () { setZoom(1.0); });

  // Sound toggle
  var btnSound = document.getElementById("btn-sound");
  var iconSoundOn = document.getElementById("icon-sound-on");
  var iconSoundOff = document.getElementById("icon-sound-off");

  function toggleSound() {
    soundEnabled = !soundEnabled;
    iconSoundOn.classList.toggle("hidden", !soundEnabled);
    iconSoundOff.classList.toggle("hidden", soundEnabled);
  }
  btnSound.addEventListener("click", toggleSound);

  // Fullscreen toggle
  var btnFullscreen = document.getElementById("btn-fullscreen");
  var iconFsEnter = document.getElementById("icon-fs-enter");
  var iconFsExit = document.getElementById("icon-fs-exit");

  function syncFullscreenIcon() {
    var isFs = !!document.fullscreenElement;
    iconFsEnter.classList.toggle("hidden", isFs);
    iconFsExit.classList.toggle("hidden", !isFs);
  }

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(function () {});
    } else {
      document.exitFullscreen().catch(function () {});
    }
  }

  btnFullscreen.addEventListener("click", toggleFullscreen);
  document.addEventListener("fullscreenchange", function () {
    syncFullscreenIcon();
    setTimeout(syncCardScales, 120);
  });

  // Keyboard shortcuts
  document.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") goPrev();
    else if (e.key === "ArrowRight") goNext();
    else if (e.key === "Home") pageFlip.flip(0);
    else if (e.key === "End") pageFlip.flip(3);
    else if (e.key === "+" || e.key === "=") setZoom(zoomLevel + 0.15);
    else if (e.key === "-") setZoom(zoomLevel - 0.15);
    else if (e.key === "0") setZoom(1.0);
    else if (e.key === "f" || e.key === "F") toggleFullscreen();
    else if (e.key === "m" || e.key === "M") toggleSound();
  });
})();
