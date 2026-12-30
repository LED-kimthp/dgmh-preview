/* 교육 시간표: 달력, 요일별 목록, 종목 쪽의 이달 수업일, 영상 불러오기
   자료는 assets/edu-data.js (tools/build_edu.py 가 data/edu.json 에서 만듦) */
(() => {
  const E = window.EDU;
  const en = document.documentElement.lang === "en";
  const pad = (n) => String(n).padStart(2, "0");
  const DOW = en ? ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] : ["월", "화", "수", "목", "금", "토", "일"];
  const DOWL = en ? ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"] : ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"];
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

  /* ---- 영상: 누르면 불러오기 ---- */
  document.addEventListener("click", (e) => {
    const b = e.target.closest(".yt-play"); if (!b) return;
    const fig = b.closest("[data-yt]"); if (!fig) return;
    const f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + fig.dataset.yt + "?autoplay=1&rel=0";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true;
    f.title = (fig.querySelector("figcaption b") || {}).textContent || "video";
    b.replaceWith(f); fig.classList.add("playing");
  });

  if (!E) return;
  const ymKey = (y, m) => y + "-" + pad(m);
  const iso = (y, m, d) => y + "-" + pad(m) + "-" + pad(d);
  const dim = (y, m) => new Date(y, m, 0).getDate();
  const dowOf = (y, m, d) => (new Date(y, m - 1, d).getDay() + 6) % 7 + 1;          // 1=월 … 7=일
  const now = new Date();
  const today = iso(now.getFullYear(), now.getMonth() + 1, now.getDate());
  let Y = now.getFullYear(), M = now.getMonth() + 1;
  if (ymKey(Y, M) < E.first) { [Y, M] = E.first.split("-").map(Number); }
  else if (ymKey(Y, M) > E.last) { [Y, M] = E.last.split("-").map(Number); }

  /* 그 달에 수업이 열리는 날과 휴관으로 빠지는 날 */
  function datesFor(day, nth, y, m) {
    const open = [], shut = [];
    for (let d = 1, n = dim(y, m); d <= n; d++) {
      if (dowOf(y, m, d) !== day) continue;
      if (nth && Math.ceil(d / 7) !== nth) continue;
      (E.closed[iso(y, m, d)] ? shut : open).push(d);
    }
    return { open, shut };
  }
  const monthLabel = (y, m) => en ? MON[m - 1] + " " + y : y + "년 " + m + "월";
  const dayList = (a) => en ? a.join(", ") : a.join("·") + "일";

  /* ---- 종목 쪽: 이달 수업일 ---- */
  document.querySelectorAll("[data-edu-dates]").forEach((el) => {
    const [day, nth] = el.dataset.eduDates.split(",").map(Number);
    const r = datesFor(day, nth || 0, Y, M);
    let h = (en ? MON[M - 1] + " " : M + "월 ") + (r.open.length ? "<b>" + dayList(r.open) + "</b>" : "<b>" + (en ? "no class" : "수업 없음") + "</b>");
    if (r.shut.length) h += " <small>" + (en ? "closed " + r.shut.join(", ") : r.shut.join("·") + "일 휴관") + "</small>";
    el.innerHTML = h;
  });
  document.querySelectorAll("[data-edu-month]").forEach((el) => { el.textContent = monthLabel(Y, M); });

  /* ---- 배우기·체험: 달력과 그날 목록 ---- */
  const box = document.querySelector("[data-tt]"); if (!box) return;
  const cal = box.querySelector("[data-tt-cal]"), tools = box.querySelector("[data-tt-tools]");
  const selItem = box.querySelector("[data-tt-item]"), chkFree = box.querySelector("[data-tt-free]");
  const head = box.querySelector("[data-tt-date]"), sub = box.querySelector("[data-tt-sub]"), msg = box.querySelector("[data-tt-msg]");
  const panels = [...box.querySelectorAll(".tt-wd")];
  const rows = [...box.querySelectorAll(".tt-row")];
  let picked = 0;      // 고른 날짜(일)

  const want = new URLSearchParams(location.search).get("item");
  if (want && selItem && [...selItem.options].some((o) => o.value === want)) selItem.value = want;

  const rowOn = (r, d) => {
    if (selItem.value && r.dataset.s !== selItem.value) return false;
    if (chkFree.checked && r.dataset.free !== "1") return false;
    if (d && r.dataset.nth && Math.ceil(d / 7) !== +r.dataset.nth) return false;
    return true;
  };
  const countOn = (d) => {
    if (E.closed[iso(Y, M, d)]) return 0;
    const w = dowOf(Y, M, d);
    return rows.filter((r) => +r.closest(".tt-wd").dataset.wd === w && rowOn(r, d)).length;
  };
  const firstPick = () => {
    if (today.slice(0, 7) === ymKey(Y, M)) return +today.slice(8);
    for (let d = 1, n = dim(Y, M); d <= n; d++) if (countOn(d)) return d;
    return 1;
  };

  function drawCal() {
    const n = dim(Y, M), lead = dowOf(Y, M, 1) - 1, filtered = !!(selItem.value || chkFree.checked);
    let h = '<div class="tt-cal-hd"><button type="button" class="tt-nav" data-step="-1" aria-label="' + (en ? "Previous month" : "이전 달") + '"' + (ymKey(Y, M) <= E.first ? " disabled" : "") + '></button>' +
      '<strong aria-live="polite">' + monthLabel(Y, M) + '</strong>' +
      '<button type="button" class="tt-nav tt-next" data-step="1" aria-label="' + (en ? "Next month" : "다음 달") + '"' + (ymKey(Y, M) >= E.last ? " disabled" : "") + '></button></div>';
    h += '<table class="tt-cal-t' + (filtered ? " is-filtered" : "") + '"><caption class="sr-only">' + monthLabel(Y, M) + '</caption><thead><tr>';
    DOW.forEach((d, i) => { h += '<th scope="col" class="w' + (i + 1) + '"><button type="button" data-wd="' + (i + 1) + '" aria-label="' + DOWL[i] + '">' + d + '</button></th>'; });
    h += '</tr></thead><tbody><tr>';
    for (let i = 0; i < lead; i++) h += '<td></td>';
    for (let d = 1; d <= n; d++) {
      const w = dowOf(Y, M, d), key = iso(Y, M, d), shut = E.closed[key], c = shut ? 0 : countOn(d);
      const label = (en ? MON[M - 1] + " " + d + ", " + DOWL[w - 1] : M + "월 " + d + "일 " + DOWL[w - 1]) + (shut ? ", " + (en ? "closed" : shut) : ", " + (en ? c + " classes" : "수업 " + c + "개"));
      h += '<td class="w' + w + '"><button type="button" class="tt-d' + (shut ? " shut" : "") + (c ? " has" : "") + (key === today ? " today" : "") + '" data-d="' + d + '" aria-pressed="' + (d === picked) + '" aria-label="' + label + '"' + (d === picked ? "" : ' tabindex="-1"') + '><b>' + d + '</b>' + (shut ? '<i>' + (en ? "closed" : "휴관") + '</i>' : '') + '</button></td>';
      if (w === 7 && d < n) h += '</tr><tr>';
    }
    h += '</tr></tbody></table>';
    cal.innerHTML = h;
  }

  function drawDay() {
    const w = dowOf(Y, M, picked), shut = E.closed[iso(Y, M, picked)];
    let shown = 0;
    panels.forEach((p) => {
      const on = +p.dataset.wd === w && !shut;
      let n = 0;
      p.querySelectorAll(".tt-row").forEach((r) => { const ok = on && rowOn(r, picked); r.hidden = !ok; if (ok) n++; });
      p.hidden = !on || !n; if (on) shown = n;
    });
    head.textContent = en ? DOWL[w - 1] + ", " + MON[M - 1] + " " + picked : M + "월 " + picked + "일 " + DOWL[w - 1];
    const all = datesFor(w, 0, Y, M);
    sub.innerHTML = (en ? DOWL[w - 1] + "s in " + MON[M - 1] + ": " : M + "월의 " + DOWL[w - 1] + " ") + all.open.concat(all.shut).sort((a, b) => a - b)
      .map((d) => all.shut.includes(d) ? "<s>" + d + "</s>" : d === picked ? "<b>" + d + "</b>" : d).join(en ? ", " : "·") + (en ? "" : "일") +
      (all.shut.length ? " <small>" + (en ? "closed " + all.shut.join(", ") : all.shut.join("·") + "일 휴관") + "</small>" : "");
    msg.hidden = !!shown;
    if (!shown) msg.textContent = shut ? (en ? "Closed" : "휴관일") : (en ? "No classes" : "수업 없음");
    box.dataset.count = shown;
  }

  function pick(d, focus) {
    picked = Math.max(1, Math.min(dim(Y, M), d));
    drawCal(); drawDay();
    if (focus) { const b = cal.querySelector('.tt-d[data-d="' + picked + '"]'); if (b) b.focus(); }
  }
  function step(k) {
    let y = Y, m = M + k;
    if (m < 1) { m = 12; y--; } else if (m > 12) { m = 1; y++; }
    if (ymKey(y, m) < E.first || ymKey(y, m) > E.last) return;
    Y = y; M = m; picked = 0; picked = firstPick();
    drawCal(); drawDay();
    const b = cal.querySelector('.tt-nav[data-step="' + k + '"]'); if (b && !b.disabled) b.focus();
  }

  cal.addEventListener("click", (e) => {
    const nav = e.target.closest(".tt-nav"); if (nav) { step(+nav.dataset.step); return; }
    const d = e.target.closest(".tt-d"); if (d) { pick(+d.dataset.d, true); return; }
    const wd = e.target.closest("th button");
    if (wd) {                                   // 요일 머리: 그 요일의 가장 가까운 수업일
      const w = +wd.dataset.wd, n = dim(Y, M);
      let from = picked, hit = 0;
      for (let d = from + 1; d <= n; d++) if (dowOf(Y, M, d) === w && !E.closed[iso(Y, M, d)]) { hit = d; break; }
      if (!hit) for (let d = 1; d <= n; d++) if (dowOf(Y, M, d) === w && !E.closed[iso(Y, M, d)]) { hit = d; break; }
      if (hit) pick(hit, true);
    }
  });
  cal.addEventListener("keydown", (e) => {
    const b = e.target.closest(".tt-d"); if (!b) return;
    const k = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key];
    if (k === undefined) return;
    const d = +b.dataset.d + k;
    if (d < 1 || d > dim(Y, M)) return;
    e.preventDefault(); pick(d, true);
  });
  [selItem, chkFree].forEach((c) => c.addEventListener("change", () => {
    if (!countOn(picked)) { for (let d = 1, n = dim(Y, M); d <= n; d++) if (countOn(d)) { picked = d; break; } }
    drawCal(); drawDay();
  }));

  box.classList.add("on");
  cal.hidden = false; tools.hidden = false; head.hidden = false; sub.hidden = false;
  picked = firstPick();
  if (!countOn(picked)) { for (let d = picked, n = dim(Y, M); d <= n; d++) if (countOn(d)) { picked = d; break; } }
  drawCal(); drawDay();
})();
