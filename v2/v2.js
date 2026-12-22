/* 시안 B: 머리 선, 메뉴, 오늘 관람 상태, 종목 분류, 보유자 미리 보기, 주소 복사 */
(function () {
  "use strict";
  var d = document, T = window.V2 || {};
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };

  /* 처음 열릴 때 한 번 */
  /* 가려진 탭에서는 rAF가 돌지 않으므로 타이머로 건다 */
  setTimeout(function () { d.documentElement.classList.add("ready"); }, 60);

  /* 머리: 내려가면 아래 선 */
  var head = $("[data-head]");
  if (head) {
    var onScroll = function () { head.classList.toggle("on", window.scrollY > 8); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* 메뉴(좁은 화면) */
  var mb = $("[data-menu]"), nav = $("#nav");
  if (mb && nav) {
    var setMenu = function (open) { nav.classList.toggle("open", open); mb.setAttribute("aria-expanded", open ? "true" : "false"); };
    mb.addEventListener("click", function () { setMenu(!nav.classList.contains("open")); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) { setMenu(false); mb.focus(); } });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
  }

  /* 오늘 관람 상태: 서울 시각 기준. 전시실 매일 9:00~18:00, 휴관일은 아래 목록 */
  var CLOSED = ["01-01", "2027-02-05", "2027-02-06", "2027-02-07", "2027-09-14", "2027-09-15", "2027-09-16"];
  var now = $("[data-now]");
  if (now && window.Intl) {
    var paint = function () {
      var p = {};
      try {
        new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false })
          .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
      } catch (e) { return; }
      var md = p.month + "-" + p.day, ymd = p.year + "-" + md, min = (+p.hour % 24) * 60 + +p.minute;
      var shut = CLOSED.indexOf(md) > -1 || CLOSED.indexOf(ymd) > -1;
      var txt, cls;
      if (shut) { txt = T.shut; cls = "is-shut"; }
      else if (min < 540) { txt = T.pre.replace("%s", "9:00"); cls = "is-shut"; }
      else if (min < 1080) { txt = T.open + ", " + T.until.replace("%s", "18:00"); cls = "is-open"; }
      else { txt = T.post; cls = "is-shut"; }
      now.className = "now " + cls;
      now.lastElementChild.textContent = txt;
      now.hidden = false;
    };
    paint();
    setInterval(paint, 60000);
  }

  /* 종목 분류 */
  var fbtn = $$("[data-f]"), grps = $$(".grp");
  fbtn.forEach(function (b) {
    b.addEventListener("click", function () {
      var k = b.getAttribute("data-f");
      fbtn.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      grps.forEach(function (g) { g.hidden = !(k === "all" || g.getAttribute("data-k") === k); });
    });
  });

  /* 보유자 미리 보기(넓은 화면): 줄에 올리거나 초점이 가면 왼쪽 틀의 사진이 바뀜 */
  var pv = $("[data-pv]"), rows = $$(".row");
  if (pv && rows.length) {
    var frame = $(".pv-frame", pv), cap = $$(".pv-cap > *", pv), layers = {}, cur = null;
    var show = function (row) {
      if (row === cur) return;
      if (cur) cur.classList.remove("cur");
      cur = row; row.classList.add("cur");
      var key = row.getAttribute("data-im");
      if (!layers[key]) {
        var box = d.createElement("div");
        box.className = "pv-im" + (row.getAttribute("data-fill") === "1" ? " fill" : "");
        key.split("|").forEach(function (src) { var im = new Image(); im.alt = ""; im.decoding = "async"; im.src = src; box.appendChild(im); });
        frame.appendChild(box); layers[key] = box;
        box.getBoundingClientRect();
      }
      Object.keys(layers).forEach(function (k) { layers[k].classList.toggle("on", k === key); });
      cap[0].textContent = row.getAttribute("data-n");
      cap[1].textContent = row.getAttribute("data-d");
      cap[2].textContent = row.getAttribute("data-g");
    };
    var wide = window.matchMedia("(min-width: 56.01rem)");
    rows.forEach(function (r) {
      r.addEventListener("mouseenter", function () { if (wide.matches) show(r); });
      r.addEventListener("focusin", function () { if (wide.matches) show(r); });
    });
    var first = $('.row[data-im*="gosan-nongak"]') || rows[0];
    if (wide.matches) show(first);
    wide.addEventListener && wide.addEventListener("change", function (e) { if (e.matches && !cur) show(first); });
  }

  /* 주소 복사 */
  $$("[data-copy]").forEach(function (b) {
    var label = b.textContent, t;
    b.addEventListener("click", function () {
      var src = $("[data-addr]", b.parentNode);
      if (!src || !navigator.clipboard) return;
      navigator.clipboard.writeText(src.textContent.trim()).then(function () {
        b.textContent = b.getAttribute("data-ok"); b.classList.add("ok");
        clearTimeout(t); t = setTimeout(function () { b.textContent = label; b.classList.remove("ok"); }, 1800);
      });
    });
  });
})();
