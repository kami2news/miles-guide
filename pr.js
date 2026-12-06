/*
 * 広告の枠を出す（マイル早わかり）
 * - pr-links.js の PR_LINKS を読み、リンクがある枠（data-pr-slot）だけを表示する。
 * - 1 つでも枠が出たページでは、題名のすぐ下のお知らせ（data-pr-note）も表示する。
 * - リンクには rel="sponsored" を付ける（検索エンジン向けの広告の印）。
 */
(function () {
  "use strict";
  var config = window.PR_LINKS || {};
  var shown = 0;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  var slots = document.querySelectorAll("[data-pr-slot]");
  Array.prototype.forEach.call(slots, function (slot) {
    var conf = config[slot.getAttribute("data-pr-slot")];
    var links = (conf && conf.links) || [];
    links = links.filter(function (l) { return l && /^https:\/\//.test(l.href || "") && l.label; });
    if (!links.length) return;

    var title = slot.querySelector(".pr__title");
    var lead = slot.querySelector(".pr__lead");
    var list = slot.querySelector(".pr__list");
    if (title && conf.title) title.textContent = conf.title;
    if (lead) lead.textContent = conf.lead || "";

    links.forEach(function (l) {
      var li = el("li", "pr__item");
      var a = el("a", "km1-btn km1-btn--secondary pr__btn", l.label);
      a.href = l.href;
      a.rel = "sponsored noopener";
      li.appendChild(a);
      var who = [];
      if (l.advertiser) who.push("広告主：" + l.advertiser);
      if (l.via) who.push("経由：" + l.via);
      if (who.length) li.appendChild(el("span", "pr__who", who.join("　")));
      if (l.pixel && /^https:\/\//.test(l.pixel)) {
        var img = el("img", "pr__pixel");
        img.src = l.pixel; img.width = 1; img.height = 1; img.alt = ""; img.loading = "lazy";
        li.appendChild(img);
      }
      list.appendChild(li);
    });
    slot.hidden = false;
    shown++;
  });

  if (shown) {
    Array.prototype.forEach.call(document.querySelectorAll("[data-pr-note]"), function (n) { n.hidden = false; });
  }
})();
