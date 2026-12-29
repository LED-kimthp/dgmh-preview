// 대구 무형유산 전수교육관 — 공통 스크립트
(function () {
  const ko = document.documentElement.lang !== "en";

  // 모바일 메뉴
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.getElementById("nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    const shut = () => { nav.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); };
    nav.addEventListener("click", (e) => { if (e.target.closest("a")) shut(); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) { shut(); toggle.focus(); } });
  }

  // 연행 원진: 마당 버튼을 원 위에 놓고, 누르면 오른쪽 설명이 바뀜
  const circle = document.querySelector("[data-circle]");
  if (circle) {
    const items = [...circle.querySelectorAll("li")];
    const buttons = items.map((li) => li.querySelector("button"));
    const panel = document.getElementById("madang-panel");
    const n = items.length;
    const r = window.matchMedia("(max-width: 560px)").matches ? 41 : 43;
    items.forEach((li, i) => {
      const a = (-90 + (360 / n) * i) * (Math.PI / 180);
      li.style.left = 50 + r * Math.cos(a) + "%";
      li.style.top = 50 + r * Math.sin(a) + "%";
    });

    const render = (i, focus) => {
      buttons.forEach((b, j) => {
        b.setAttribute("aria-selected", String(i === j));
        b.tabIndex = i === j ? 0 : -1;
      });
      const b = buttons[i];
      panel.querySelector(".step").textContent = ko ? `${i + 1}번째 마당 / 전체 ${n}` : `Part ${i + 1} of ${n}`;
      panel.querySelector("h3").textContent = b.dataset.title;
      const tag = panel.querySelector(".tag");
      tag.hidden = !b.classList.contains("special");
      panel.querySelector(".desc").textContent = b.dataset.desc;
      panel.classList.remove("swap"); void panel.offsetWidth; panel.classList.add("swap");
      if (focus) b.focus();
      current = i;
    };
    let current = 0;
    buttons.forEach((b, i) => {
      b.addEventListener("click", () => render(i, false));
      b.addEventListener("keydown", (e) => {
        const k = e.key;
        if (k === "ArrowRight" || k === "ArrowDown") { e.preventDefault(); render((i + 1) % n, true); }
        if (k === "ArrowLeft" || k === "ArrowUp") { e.preventDefault(); render((i - 1 + n) % n, true); }
        if (k === "Home") { e.preventDefault(); render(0, true); }
        if (k === "End") { e.preventDefault(); render(n - 1, true); }
      });
    });
    document.querySelector("[data-prev]")?.addEventListener("click", () => render((current - 1 + n) % n, false));
    document.querySelector("[data-next]")?.addEventListener("click", () => render((current + 1) % n, false));
    render(0, false);
  }

  // 신청서
  const form = document.getElementById("apply-form");
  if (form) {
    // 프로그램 카드의 "신청하기"에서 넘어오면 그 프로그램을 골라 둠
    const sel = form.elements.program;
    const pre = location.hash.slice(1);
    if (pre && sel && [...sel.options].some((o) => o.value === pre)) {
      sel.value = pre;
      requestAnimationFrame(() => document.getElementById("apply").scrollIntoView());
    }
    document.querySelectorAll("[data-pick]").forEach((a) =>
      a.addEventListener("click", () => { if (sel) sel.value = a.dataset.pick; })
    );

    const msg = ko
      ? { required: "필수 입력 항목입니다.", choose: "필수 선택 항목입니다.", email: "전자우편 주소 형식 확인 필요 (예: name@example.com)", tel: "전화번호 형식 확인 필요 (예: 010-1234-5678)", people: "1명 이상 입력", consent: "개인정보 수집·이용 동의 필요" }
      : { required: "Please fill this in.", choose: "Please choose one.", email: "Check the email format, e.g. name@example.com", tel: "Use digits, spaces, + and - only.", people: "Enter 1 or more.", consent: "Consent to the collection and use of personal information is required." };

    const check = (el) => {
      let text = "";
      const v = (el.value || "").trim();
      if (el.type === "checkbox") { if (el.required && !el.checked) text = msg.consent; }
      else if (el.required && !v) text = el.tagName === "SELECT" ? msg.choose : msg.required;
      else if (v && el.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) text = msg.email;
      else if (v && el.type === "tel" && !/^[0-9+\-\s()]{8,}$/.test(v)) text = msg.tel;
      else if (v && el.type === "number" && Number(v) < 1) text = msg.people;
      const err = document.getElementById(el.id + "-err");
      if (err) err.textContent = text;
      el.setAttribute("aria-invalid", text ? "true" : "false");
      return !text;
    };
    const fields = [...form.querySelectorAll("input, select, textarea")].filter((el) => el.id);
    const dmin = form.querySelector("input[type=date]"); if (dmin) dmin.min = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
    fields.forEach((el) => el.addEventListener(el.type === "checkbox" ? "change" : "blur", () => check(el)));

    if (form.dataset.gform) document.querySelector("[data-pre]")?.remove();
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const bad = fields.filter((el) => !check(el));
      if (bad.length) { bad[0].focus(); return; }
      const data = new FormData(form);
      const rows = [
        [ko ? "프로그램" : "Program", sel.options[sel.selectedIndex].text],
        [ko ? "이름" : "Name", data.get("name")],
        [ko ? "연락처" : "Phone", data.get("tel")],
        [ko ? "전자우편" : "Email", data.get("email") || "-"],
        [ko ? "희망 날짜" : "Preferred date", data.get("date") || "-"],
        [ko ? "인원" : "Number of people", data.get("people")],
        [ko ? "학교·단체 이름" : "School or group name", data.get("group") || "-"],
        [ko ? "진행 언어" : "Session language", data.get("language")],
        [ko ? "문의 내용" : "Message", data.get("note") || "-"],
      ];
      let state = "def";
      // 구글 설문 연결: <form data-gform="…/formResponse">, 각 입력에 data-e="entry.번호"
      if (form.dataset.gform) {
        const body = new URLSearchParams();
        fields.forEach((el) => { if (el.dataset.e && el.type !== "checkbox") body.append(el.dataset.e, el.tagName === "SELECT" ? el.options[el.selectedIndex].text : el.value); });
        const lang = form.querySelector("input[name=language]:checked");
        const le = lang && lang.closest("fieldset").dataset.e;
        if (le) body.append(le, lang.value);
        const btn = form.querySelector("[type=submit]");
        btn.disabled = true;
        try { await fetch(form.dataset.gform, { method: "POST", mode: "no-cors", body }); state = "ok"; } catch (_) { state = "fail"; }
        btn.disabled = false;
      }
      const done = document.getElementById("apply-done");
      const dl = done.querySelector("dl");
      dl.innerHTML = "";
      rows.forEach(([k, v]) => {
        const dt = document.createElement("dt"); dt.textContent = k;
        const dd = document.createElement("dd"); dd.textContent = v;
        dl.append(dt, dd);
      });
      done.querySelectorAll("[data-ok]").forEach((el) => { if (!el.dataset.def) el.dataset.def = el.innerHTML; if (state === "def") el.innerHTML = el.dataset.def; else el.textContent = el.dataset[state]; });
      form.hidden = true;
      done.hidden = false;
      done.querySelector("h3").focus();
    });
    document.querySelector("[data-again]")?.addEventListener("click", () => {
      form.reset();
      fields.forEach((el) => el.setAttribute("aria-invalid", "false"));
      document.getElementById("apply-done").hidden = true;
      form.hidden = false;
      form.elements.program.focus();
    });
  }
})();

// 종목 분류 단추
document.querySelectorAll(".her-filter").forEach((g) => {
  const groups = document.querySelectorAll(".hgroup");
  g.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-filter]");
    if (!b) return;
    g.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    const f = b.dataset.filter;
    groups.forEach((c) => { c.hidden = f !== "all" && c.dataset.kind !== f; });
  });
});

// 스크롤 효과 (움직임 줄이기 설정이면 모두 멈춤)
// 1) 사진은 스크롤보다 천천히, 그 위 글자·상자는 조금 빠르게 움직여 깊이감
// 2) 구역과 종목 카드는 화면에 들어올 때 한 번 떠오름
(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const small = matchMedia("(max-width: 820px)").matches;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const all = (sel) => [...document.querySelectorAll(sel)];
  const items = [];
  const add = (sel, kind, amt, cls) => all(sel).forEach((el) => { el.classList.add(cls); items.push({ el, kind, amt }); });
  add(".mv-bg, .sub-visual > img", "top", 34, "plx");          // 맨 위 사진: 스크롤의 3분의 1 속도
  add(".mv-head", "lift", small ? -26 : -54, "plx-f");          // 그 위 제목 유리판
  add(".mv-cards", "lift", small ? -8 : -20, "plx-f");
  add(".sv-title", "sink", small ? 22 : 36, "plx-f");
  add(".bld-bg, .holder-photo img", "back", 9, "plx");
  add(".hc-photo img", "card", 5, "plx-c");
  add(".bld-front", "front", small ? 14 : 40, "plx-f");
  add(".bld-card", "front", small ? 26 : 84, "plx-f");
  const sticky = (el) => getComputedStyle(el.parentElement).position === "sticky";
  let raf = 0;
  const move = () => {
    raf = 0;
    const vh = innerHeight;
    for (const { el, kind, amt } of items) {
      if (kind === "top" || kind === "lift" || kind === "sink") {
        const box = el.closest(".main-visual, .sub-visual");
        const r = box.getBoundingClientRect();
        if (r.bottom < -40) continue;
        const head = r.top + scrollY;                       // 구역이 문서에서 시작하는 높이
        const p = clamp((scrollY - Math.max(0, head - vh)) / Math.max(1, Math.min(r.height, vh)), 0, 1.2);
        const q = clamp(scrollY / Math.max(1, r.height), 0, 1.2);
        if (kind === "top") {
          el.style.setProperty("--py", sticky(el) ? "0%" : (q * amt).toFixed(2) + "%");
          el.style.setProperty("--ps", (1.1 + q * 0.08).toFixed(3));
        } else {
          el.style.setProperty("--py", (q * amt).toFixed(1) + "px");
          if (kind === "sink") el.style.opacity = (1 - q * 1.3).toFixed(2);
        }
        continue;
      }
      const box = kind === "front" ? el.closest(".bld") : el.parentElement;
      const r = box.getBoundingClientRect();
      if (r.bottom < -160 || r.top > vh + 160) continue;
      const p = clamp((r.top + r.height / 2 - vh / 2) / vh, -1, 1);
      el.style.setProperty("--py", kind === "front" ? (p * amt).toFixed(1) + "px" : kind === "card" ? ((p + 1) * amt * 0.4).toFixed(2) + "%" : (p * -amt).toFixed(2) + "%");
    }
  };
  addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(move); }, { passive: true });
  addEventListener("resize", move);
  move();

  // 제목 뒤 큰 글자: 스크롤에 따라 옆으로 흐름
  const intro = document.querySelector(".page-intro");
  if (intro) {
    const h = intro.querySelector("h1");
    intro.dataset.ghost = (h ? h.textContent : "").trim().split(/\s+/).slice(0, 2).join(" ");
    const slide = () => intro.style.setProperty("--gx", (-scrollY * 0.28).toFixed(1) + "px");
    addEventListener("scroll", slide, { passive: true });
    slide();
  }

  // 등장
  if (!("IntersectionObserver" in window)) return;
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
  const rv = (el, d) => { el.classList.add("rv"); if (d) el.style.setProperty("--d", d + "ms"); io.observe(el); };
  all("main > section:not(.main-visual):not(.sub-visual)").forEach((el) => rv(el, 0));
  all(".hcards").forEach((ul) => [...ul.children].forEach((li, i) => rv(li, Math.min(i, 7) * 55)));
  all(".timeline li, .paths > *").forEach((el, i) => rv(el, (i % 6) * 60));
})();

// 두 분 사진 카드: 열 때마다 좌우 순서를 바꿈
document.querySelectorAll(".hc-duo").forEach((d) => { if (Math.random() < 0.5) d.append(d.firstElementChild); });

// 오시는 길: 경로를 가리키면 약도에서 그 길만 또렷하게
(() => {
  const grid = document.querySelector(".way-grid");
  if (!grid) return;
  const items = grid.querySelectorAll(".route[data-r], .stops tr[data-r]");
  let pinned = null;
  const narrow = matchMedia("(max-width: 900px)");
  const show = r => { if (narrow.matches) return; if (r) grid.dataset.on = r; else delete grid.dataset.on; };
  items.forEach(el => {
    const r = el.dataset.r;
    el.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") show(r); });
    el.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") show(pinned); });
    el.addEventListener("focus", () => show(r));
    el.addEventListener("blur", () => show(pinned));
    el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.click(); } });
    el.addEventListener("click", () => {
      if (narrow.matches) return;
      pinned = pinned === r ? null : r;
      items.forEach(i => i.classList.toggle("on", i.dataset.r === pinned));
      show(pinned);
    });
  });
})();

(() => {
  const h = document.querySelector(".site-head"); if (!h) return;
  const f = () => h.classList.toggle("scrolled", scrollY > 8);
  addEventListener("scroll", f, { passive: true }); f();
})();

// 은은한 움직임 (2026-12-18): 줄 단위 등장, 종목 사진이 포인터를 따라 살짝 움직임
(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return;
  const rows = document.querySelectorAll(".pan-row, .route, .stops tbody tr, .way-meta > div, .facts > div, .program, .wsteps li, .greet-vow li, .chron-y, .section h2, .holder-text > *, .prose > p, .steps > *, .info > *, .edu-row, .levels > *, .facts dl > div, .about-meta > div");
  const io = new IntersectionObserver((es) => {
    let k = 0;
    es.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.style.setProperty("--rd", Math.min(k++, 7) * 55 + "ms");
      e.target.classList.add("in"); io.unobserve(e.target);
    });
  }, { rootMargin: "0px 0px -6% 0px", threshold: 0.05 });
  rows.forEach((el) => { if (el.closest(".main-visual")) return; el.classList.add("ri"); io.observe(el); });

  if (!matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  document.querySelectorAll(".hc").forEach((card) => {
    const img = card.querySelector(".hc-photo img"); if (!img) return;
    card.addEventListener("pointermove", (e) => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height;
      img.parentElement.style.setProperty("--mx", (-x * 3.2).toFixed(2) + "%");
      img.parentElement.style.setProperty("--my", (y * 1.6).toFixed(2) + "%");
      card.style.setProperty("--tx", (x * 3).toFixed(2) + "deg");
    });
    card.addEventListener("pointerleave", () => { img.parentElement.style.setProperty("--mx", "0%"); img.parentElement.style.setProperty("--my", "0%"); card.style.setProperty("--tx", "0deg"); });
  });
})();

(() => {
  const han = document.querySelector(".holder-han"); if (!han || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const box = han.closest(".holder"); let raf = 0;
  const f = () => { raf = 0; const r = box.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; han.style.setProperty("--hy", (((r.top + r.height / 2) - innerHeight / 2) * -0.12).toFixed(1) + "px"); };
  addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(f); }, { passive: true }); f();
})();

/* 나타나는 효과 안전장치: 관찰자가 늦어도 화면에 들어온 요소는 보이게 */
(() => {
  let t = 0;
  const sweep = () => { t = 0; document.querySelectorAll(".ri:not(.in), .rv:not(.in)").forEach((el) => { const r = el.getBoundingClientRect(); if (r.top < innerHeight * 0.96 && r.bottom > 0) el.classList.add("in"); }); };
  const kick = () => { if (!t) t = setTimeout(sweep, 180); };
  addEventListener("scroll", kick, { passive: true }); addEventListener("resize", kick); addEventListener("load", kick); setTimeout(sweep, 700);
})();

/* 게시판 목록: 쪽 넘김과 제목 검색 */
(() => {
  const list = document.querySelector("[data-list]"); if (!list) return;
  const pager = document.querySelector("[data-pager]"), q = document.querySelector("[data-q]"), all = [...list.children];
  const per = list.classList.contains("bd-grid") ? 16 : 15; let page = Math.max(1, Math.floor(+(new URLSearchParams(location.search).get("p")) || 1)), shown = all;
  const empty = document.createElement("p"); empty.className = "bd-empty"; empty.textContent = "해당하는 글이 없습니다."; empty.hidden = true; list.after(empty);
  const btn = (label, p, cur, dis) => { const b = document.createElement("button"); b.type = "button"; b.textContent = label; if (cur) b.setAttribute("aria-current", "page"); b.disabled = !!dis; b.onclick = () => { page = p; draw(true); }; return b; };
  const draw = (jump) => {
    const pages = Math.max(1, Math.ceil(shown.length / per)); page = Math.min(page, pages);
    all.forEach((li) => (li.hidden = true)); shown.slice((page - 1) * per, page * per).forEach((li) => (li.hidden = false));
    empty.hidden = shown.length > 0; pager.replaceChildren();
    if (pages > 1) { const from = Math.max(1, Math.min(page - 2, pages - 4)), to = Math.min(pages, from + 4);
      pager.append(btn("이전", page - 1, false, page === 1)); for (let i = from; i <= to; i++) pager.append(btn(String(i), i, i === page)); pager.append(btn("다음", page + 1, false, page === pages)); }
    if (jump) { history.replaceState(null, "", page > 1 ? "?p=" + page : location.pathname); list.closest("section").scrollIntoView({ block: "start" }); }
  };
  const filt = () => { const k = q.value.trim().toLowerCase(); shown = k ? all.filter((li) => ((li.querySelector("b") || li).textContent).toLowerCase().includes(k)) : all; };
  if (q) { q.addEventListener("input", () => { filt(); page = 1; draw(false); history.replaceState(null, "", location.pathname); }); if (q.value) filt(); }
  draw(false);
})();

/* 디테일: 연행 순서 진행, 연혁 큰 해, 게시판 새 글 */
(() => {
  const pan = document.querySelector(".pan");
  if (pan) { const rows = [...pan.querySelectorAll(".pan-row")]; let t = 0;
    const f = () => { t = 0; const mid = innerHeight * 0.5; let best = -1, bd = 1e9; rows.forEach((r, i) => { const b = r.getBoundingClientRect(), d = Math.abs((b.top + b.bottom) / 2 - mid); if (d < bd) { bd = d; best = i; } });
      const pr = pan.getBoundingClientRect(), on = pr.top < mid && pr.bottom > mid; rows.forEach((r, i) => r.classList.toggle("now", on && i === best));
      pan.style.setProperty("--pp", (Math.max(0, Math.min(1, (mid - pr.top) / pr.height)) * 100).toFixed(1) + "%"); };
    addEventListener("scroll", () => { if (!t) t = setTimeout(f, 60); }, { passive: true }); f(); }
  document.querySelectorAll(".bd-list time").forEach((tm) => { const d = new Date(tm.textContent.trim().replace(/\./g, "-")); if (!isNaN(d) && (Date.now() - d) / 864e5 < 30) { const i = document.createElement("i"); i.className = "bd-new"; i.title = "새 글"; tm.closest("a").querySelector("b").append(i); } });
})();
document.querySelectorAll(".timeline").forEach((t) => { if ([...t.querySelectorAll("time")].some((x) => x.textContent.trim().length > 6)) t.classList.add("tl-date"); });

/* 추가 이펙트 */
(() => {
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // 모바일: 화면 가운데 띠에 들어온 종목 카드가 반응
  const cards = [...document.querySelectorAll(".hc")];
  if (cards.length && !calm && matchMedia("(hover: none), (pointer: coarse)").matches) {
    document.documentElement.classList.add("touch");
    const ph = cards.map((c) => [c, c.querySelector(".hc-photo")]).filter((x) => x[1]); let t = 0;
    const f = () => { t = 0; const H = innerHeight, mid = H * 0.46;
      ph.forEach(([c, p]) => { const r = p.getBoundingClientRect(); if (!r.height || r.bottom < -80 || r.top > H + 80) return;
        const k = Math.max(0, 1 - Math.abs(r.top + r.height / 2 - mid) / (H * 0.42)); p.style.setProperty("--k", (k * k * (3 - 2 * k)).toFixed(3)); c.classList.toggle("act", k > 0.72); }); };
    addEventListener("scroll", () => { if (!t) t = requestAnimationFrame(f); }, { passive: true }); addEventListener("resize", f); addEventListener("load", f); setTimeout(f, 400); f();
  }
  // 1 분류 단추: 카드가 제자리로 미끄러지듯 정렬
  document.querySelectorAll(".her-filter").forEach((g) => {
    if (calm) return; let before = new Map();
    g.addEventListener("click", (e) => { if (!e.target.closest("button[data-filter]")) return; before = new Map(cards.map((c) => [c, c.getBoundingClientRect()])); }, true);
    g.addEventListener("click", (e) => { if (!e.target.closest("button[data-filter]")) return;
      cards.forEach((c, i) => { const o = before.get(c), n = c.getBoundingClientRect(); if (!n.height) return;
        if (!o || !o.height) c.animate([{ opacity: 0, transform: "translateY(14px) scale(.96)" }, { opacity: 1, transform: "none" }], { duration: 520, delay: (i % 7) * 35, easing: "cubic-bezier(.22,1,.36,1)", fill: "backwards" });
        else if (Math.abs(o.top - n.top) > 1 || Math.abs(o.left - n.left) > 1) c.animate([{ transform: `translate(${o.left - n.left}px, ${o.top - n.top}px)` }, { transform: "none" }], { duration: 560, easing: "cubic-bezier(.22,1,.36,1)" }); });
    });
  });
  // 3 한자 드러내기
  const han = document.querySelector(".holder-han");
  if (han && !calm) { const f = () => { const r = han.getBoundingClientRect(); han.style.setProperty("--hp", Math.max(0, Math.min(1, (innerHeight * 0.92 - r.top) / (r.height + innerHeight * 0.25))).toFixed(3)); };
    addEventListener("scroll", f, { passive: true }); addEventListener("resize", f); f(); }
  // 4 유리판 기울기
  const mv = document.querySelector(".main-visual");
  if (mv && !calm && matchMedia("(hover: hover)").matches) { const cs = [...mv.querySelectorAll(".mv-card")];
    mv.addEventListener("pointermove", (e) => cs.forEach((c) => { const r = c.getBoundingClientRect(), dx = (e.clientX - (r.left + r.width / 2)) / innerWidth, dy = (e.clientY - (r.top + r.height / 2)) / innerHeight, d = Math.hypot(dx, dy) || 1;
      c.style.setProperty("--ax", (-dy / d).toFixed(3)); c.style.setProperty("--ay", (dx / d).toFixed(3)); c.style.setProperty("--ang", Math.min(4, d * 9).toFixed(2) + "deg"); }));
    mv.addEventListener("pointerleave", () => cs.forEach((c) => c.style.setProperty("--ang", "0deg"))); }
  // 7 지도: 고른 경로가 그려짐
  const grid = document.querySelector(".way-grid");
  if (grid && !calm) { let last = "";
    new MutationObserver(() => { const r = grid.dataset.on || ""; if (r === last) return; last = r; if (!r) return;
      grid.querySelectorAll(".wmap path[data-r]").forEach((p) => { if (!p.dataset.r.split(" ").includes(r) || !/m-walk|m-bus/.test(p.getAttribute("class"))) return;
        const len = p.getTotalLength(); p.animate([{ strokeDasharray: `0 ${len}` }, { strokeDasharray: `${len} 0` }], { duration: Math.min(1600, 500 + len * 1.2), easing: "cubic-bezier(.4,0,.2,1)" }); });
    }).observe(grid, { attributes: true, attributeFilter: ["data-on"] }); }
})();

/* 모바일 약도: 화면에 읽고 있는 경로를 약도에 표시 */
(() => {
  const grid = document.querySelector(".way-grid"), map = grid && grid.querySelector(".way-map"); if (!map) return;
  const cap = map.querySelector("figcaption") || map.appendChild(document.createElement("figcaption"));
  const now = document.createElement("b"); now.className = "way-now"; cap.prepend(now);
  const items = [...grid.querySelectorAll(".route[data-r], .stops tr[data-r]")], mq = matchMedia("(max-width: 900px)");
  const label = (el) => { const h = el.querySelector("h3, th"); if (!h) { now.textContent = ""; return; }
    const c = h.cloneNode(true), sum = c.querySelector(".sum"), sm = c.querySelector("small"); if (sum) sum.remove(); if (sm) sm.remove();
    c.querySelectorAll(".ln, .sb").forEach((x) => x.after(" ")); now.textContent = c.textContent.replace(/\s+/g, " ").trim();
    const sub = sum ? sum.textContent : (el.querySelector("td:last-child") || {}).textContent; if (sub) { const m = document.createElement("small"); m.textContent = sub.replace(/\s+/g, " ").trim(); now.append(m); } };
  let t = 0, cur = null;
  const f = () => { t = 0; if (!mq.matches) { if (cur) { cur = null; items.forEach((i) => i.classList.remove("on")); delete grid.dataset.on; now.textContent = ""; } return; } const mb = map.getBoundingClientRect(), top = mb.bottom, mid = top + (innerHeight - top) * 0.4; let best = null, bd = 1e9;
    items.forEach((el) => { const r = el.getBoundingClientRect(); if (!r.height || r.bottom < top || r.top > innerHeight) return; const d = Math.abs(Math.max(r.top, Math.min(mid, r.bottom)) - mid); if (d < bd) { bd = d; best = el; } });
    if (best === cur) return; cur = best; items.forEach((i) => i.classList.toggle("on", i === best));
    if (best) { grid.dataset.on = best.dataset.r; label(best); } else { delete grid.dataset.on; now.textContent = ""; } };
  addEventListener("scroll", () => { if (!t) t = setTimeout(f, 90); }, { passive: true }); addEventListener("resize", f); addEventListener("load", f); f();
})();

/* 공연 영상: 누르면 그 시각부터 재생 */
(() => {
  const fig = document.querySelector(".pan-video[data-yt]"); if (!fig) return;
  const play = (t) => { let f = fig.querySelector("iframe");
    const src = "https://www.youtube-nocookie.com/embed/" + fig.dataset.yt + "?autoplay=1&rel=0&start=" + (t | 0);
    if (!f) { f = document.createElement("iframe"); f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true; f.title = (fig.querySelector("figcaption b") || {}).textContent || "video"; const b = fig.querySelector(".pv-play"); b.replaceWith(f); fig.classList.add("playing"); }
    f.src = src; fig.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); };
  document.addEventListener("click", (e) => { const b = e.target.closest(".pv-play, .pv-t"); if (b) play(+b.dataset.t || 0); });
})();

/* 배치도: 호실과 사진을 서로 짚어 줌 */
(() => {
  const sec = document.getElementById("layout"); if (!sec) return;
  const set = (no) => sec.querySelectorAll("[data-room]").forEach((el) => el.classList.toggle("on", !!no && el.dataset.room === no));
  sec.addEventListener("pointerover", (e) => { const el = e.target.closest("[data-room]"); set(el ? el.dataset.room : ""); });
  sec.addEventListener("pointerleave", () => set(""));
  sec.addEventListener("focusin", (e) => { const el = e.target.closest("[data-room]"); if (el) set(el.dataset.room); });
  sec.addEventListener("click", (e) => { const el = e.target.closest("[data-room]"); if (el) set(el.dataset.room); });
})();

/* 조직도: 화면에 들어오면 위에서부터 선이 그려지고 칸이 차례로 나타남. 끝나면 표시를 떼어 평소 상태로 */
(() => {
  const oc = document.querySelector(".orgc");
  if (!oc || matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return;
  oc.classList.add("anim");
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    io.disconnect(); oc.classList.add("in");
    setTimeout(() => oc.classList.remove("anim", "in"), 2600);
  }), { rootMargin: "0px 0px -10% 0px", threshold: 0.2 });
  io.observe(oc);
})();

/* 배치도 팝업: 개요 표의 '배치도' 단추. 쪽을 넘기지 않고 관람 안내의 배치도를 가져와 그 자리에 띄움.
   가져오지 못하면 원래대로 관람 안내로 이동 */
(() => {
  const SEL = 'a[data-pop="plan"]';
  if (!document.querySelector(SEL) || !("HTMLDialogElement" in window) || !("DOMParser" in window)) return;
  const en = document.documentElement.lang === "en", root = document.documentElement;
  let dlg, body, last, loaded = null;
  const load = (href) => loaded || (loaded = fetch(href.split("#")[0])
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.text(); })
    .then((t) => { const p = new DOMParser().parseFromString(t, "text/html").querySelector("#layout .plan-paper"); if (!p) throw new Error("no plan"); return p; })
    .catch((e) => { loaded = null; throw e; }));
  const build = () => {
    dlg = document.createElement("dialog"); dlg.className = "plan-pop"; dlg.setAttribute("aria-labelledby", "plan-pop-h");
    dlg.innerHTML = '<div class="plan-pop-in"><header><h2 id="plan-pop-h">' + (en ? "Floor plan" : "교육관 배치도") + '</h2><button type="button" class="plan-pop-x" aria-label="' + (en ? "Close" : "닫기") + '"></button></header><div class="plan-pop-body"></div></div>';
    document.body.appendChild(dlg); body = dlg.querySelector(".plan-pop-body");
    dlg.querySelector(".plan-pop-x").addEventListener("click", () => dlg.close());
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", () => { root.classList.remove("pop-open"); document.body.style.paddingRight = ""; if (last) last.focus({ preventScroll: true }); });
    const set = (no) => body.querySelectorAll("[data-room]").forEach((el) => el.classList.toggle("on", !!no && el.dataset.room === no));
    body.addEventListener("pointerover", (e) => { const el = e.target.closest("[data-room]"); set(el ? el.dataset.room : ""); });
    body.addEventListener("pointerleave", () => set(""));
    body.addEventListener("focusin", (e) => { const el = e.target.closest("[data-room]"); if (el) set(el.dataset.room); });
    body.addEventListener("click", (e) => { const el = e.target.closest("[data-room]"); if (el) set(el.dataset.room); });
  };
  const warm = (e) => { const a = e.target.closest && e.target.closest(SEL); if (a) load(a.href).catch(() => {}); };
  document.addEventListener("pointerover", warm); document.addEventListener("focusin", warm); document.addEventListener("touchstart", warm, { passive: true });
  document.addEventListener("click", (e) => {
    const a = e.target.closest(SEL); if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault(); last = a;
    load(a.href).then((p) => {
      if (!dlg) build();
      if (!body.firstChild) body.appendChild(document.importNode(p, true));
      if (dlg.open) return;
      document.body.style.paddingRight = (window.innerWidth - root.clientWidth) + "px"; root.classList.add("pop-open");
      dlg.showModal(); body.scrollTop = 0;
    }).catch(() => { location.href = a.href; });
  });
})();
