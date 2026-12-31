(function () {
  function esc(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function buildYearEmblemSVG(config) {
    var yearText = esc(config.yearText || "Xuân Đinh Mùi");
    var prefix = esc(config.yearPrefix || "2");
    var suffix = esc(config.yearSuffix || "27");
    var subtext = esc(config.yearSubtext || "HAPPY NEW YEAR");

    return (
      '<svg class="year-emblem-svg" viewBox="0 0 320 170" width="100%" xmlns="http://www.w3.org/2000/svg">' +
      '  <text x="160" y="34" text-anchor="middle" fill="#1B365D" ' +
      '        font-family="\'Playfair Display\', serif" font-size="25" font-weight="700" font-style="italic">' +
      yearText +
      "  </text>" +
      // First digit '2'
      '  <text x="64" y="114" text-anchor="middle" fill="#C81E25" ' +
      '        font-family="\'Playfair Display\', serif" font-size="76" font-weight="700">' +
      prefix +
      "  </text>" +
      // Stylized '0' with Đinh Mùi Goat medallion
      '  <image href="./assets/goat-seal-2027.png" x="88" y="45" width="74" height="74" preserveAspectRatio="xMidYMid meet" />' +
      // Last two digits '27'
      '  <text x="218" y="114" text-anchor="middle" fill="#C81E25" ' +
      '        font-family="\'Playfair Display\', serif" font-size="76" font-weight="700" letter-spacing="1">' +
      suffix +
      "  </text>" +
      // Tapered horizontal crimson calligraphic brush stroke across '27'
      '  <path d="M 164 89 C 194 82, 240 80, 286 85 C 292 86, 294 89, 288 91 C 254 90, 204 92, 166 95 C 160 95, 159 91, 164 89 Z" fill="#C81E25" opacity="0.92" />' +
      // Bottom subtext 'HAPPY NEW YEAR'
      '  <text x="160" y="148" text-anchor="middle" fill="#1B365D" ' +
      '        font-family="\'Be Vietnam Pro\', \'Montserrat\', sans-serif" font-size="13.5" font-weight="600" letter-spacing="4.2">' +
      subtext +
      "  </text>" +
      "</svg>"
    );
  }

  function renderPage1(config) {
    return (
      '<div class="card-canvas card-page-1">' +
      '  <div class="card-paper-tex"></div>' +
      '  <div class="card-layer">' +
      '    <div class="p1-header">' +
      '      <div class="p1-org-1">' + esc(config.orgLine1) + "</div>" +
      '      <div class="p1-org-2">' + esc(config.orgLine2) + "</div>" +
      "    </div>" +
      '    <img class="p1-skyline" src="./assets/skyline-sketch.png" alt="Kiến trúc" />' +
      '    <div class="p1-hero">' +
      '      <div class="p1-greeting-vi">' + esc(config.coverGreetingVi) + "</div>" +
      '      <div class="p1-greeting-en-wrap">' +
      '        <div class="p1-greeting-en">' + esc(config.coverGreetingEn) + "</div>" +
      '        <svg class="p1-flourish" viewBox="0 0 240 18" xmlns="http://www.w3.org/2000/svg">' +
      '          <path d="M 16 10 C 62 3, 100 15, 120 9 C 140 3, 178 15, 224 8" fill="none" stroke="#C81E25" stroke-width="1.6" stroke-linecap="round" />' +
      '          <circle cx="120" cy="9" r="2.2" fill="#C81E25" />' +
      "        </svg>" +
      "      </div>" +
      "    </div>" +
      '    <div class="p1-emblem-wrap">' + buildYearEmblemSVG(config) + "</div>" +
      '    <img class="p1-dao" src="./assets/dao-blossom-cover.png" alt="Hoa đào" />' +
      '    <img class="p1-mai" src="./assets/mai-blossom-cover.png" alt="Hoa mai" />' +
      "  </div>" +
      "</div>"
    );
  }

  function renderPage2(config) {
    return (
      '<div class="card-canvas card-page-2">' +
      '  <div class="card-paper-tex"></div>' +
      '  <div class="card-layer">' +
      '    <div class="p2-center">' +
      '      <div class="p2-emblem-wrap">' + buildYearEmblemSVG(config) + "</div>" +
      '      <img class="p2-floral-spray" src="./assets/floral-spray-p2.png" alt="Hoa đào và hoa mai" />' +
      "    </div>" +
      "  </div>" +
      "</div>"
    );
  }

  function renderPage3(config) {
    var subLines = Array.isArray(config.wishSubLines) ? config.wishSubLines : [];
    var subHtml = "";
    if (subLines.length > 0) {
      subHtml =
        '<div class="p3-subwishes">' +
        subLines.map(function (line) { return "<div>" + esc(line) + "</div>"; }).join("") +
        "</div>";
    }

    return (
      '<div class="card-canvas card-page-3">' +
      '  <div class="card-paper-tex"></div>' +
      '  <div class="card-layer">' +
      '    <img class="p3-watermark" src="./assets/emblem-doan.svg" alt="Huy hiệu Đoàn TNCS Hồ Chí Minh" />' +
      '    <div class="p3-wishes">' +
      '      <div class="p3-wish-1">' + esc(config.wishLine1) + "</div>" +
      '      <div class="p3-wish-2">' + esc(config.wishLine2) + "</div>" +
      '      <div class="p3-wish-3">' + esc(config.wishLine3) + "</div>" +
      subHtml +
      "    </div>" +
      '    <div class="p3-signature-block">' +
      '      <svg class="p3-sign-svg" viewBox="0 0 220 80" xmlns="http://www.w3.org/2000/svg">' +
      '        <path d="M 24 54 C 34 22, 52 14, 48 44 C 45 64, 30 62, 42 46 C 56 28, 72 20, 68 48 C 66 58, 78 44, 86 38 C 94 32, 92 50, 102 46 C 114 41, 122 24, 130 22 C 134 21, 124 52, 138 46 C 150 40, 160 32, 168 38 C 174 43, 182 36, 198 30" fill="none" stroke="#1E40AF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />' +
      '        <path d="M 38 64 C 82 58, 138 56, 192 60" fill="none" stroke="#1E40AF" stroke-width="1.8" stroke-linecap="round" opacity="0.88" />' +
      "      </svg>" +
      '      <div class="p3-signer-name">' + esc(config.signerName) + "</div>" +
      '      <div class="p3-signer-title">' + esc(config.signerTitle) + "</div>" +
      "    </div>" +
      "  </div>" +
      "</div>"
    );
  }

  function renderPage4(config) {
    return (
      '<div class="card-canvas card-page-4">' +
      '  <div class="card-paper-tex"></div>' +
      '  <div class="card-layer">' +
      '    <div class="p4-center">' + buildYearEmblemSVG(config) + "</div>" +
      "  </div>" +
      "</div>"
    );
  }

  window.CardRenderer = {
    renderAllPages: function (config) {
      var cfg = config || window.CARD_CONFIG || {};
      return [
        renderPage1(cfg),
        renderPage2(cfg),
        renderPage3(cfg),
        renderPage4(cfg),
      ];
    },
  };
})();
