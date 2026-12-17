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
      ? { required: "적어 주세요.", choose: "골라 주세요.", email: "이메일 주소 형식을 확인해 주세요. 예: name@example.com", tel: "숫자와 - 만 적어 주세요. 예: 010-1234-5678", people: "1명 이상으로 적어 주세요.", consent: "개인정보 수집·이용에 동의해야 신청할 수 있어요." }
      : { required: "Please fill this in.", choose: "Please choose one.", email: "Check the email format, e.g. name@example.com", tel: "Use digits, spaces, + and - only.", people: "Enter 1 or more.", consent: "Please agree to the use of your personal information to apply." };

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
    fields.forEach((el) => el.addEventListener(el.type === "checkbox" ? "change" : "blur", () => check(el)));

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const bad = fields.filter((el) => !check(el));
      if (bad.length) { bad[0].focus(); return; }
      const data = new FormData(form);
      const rows = [
        [ko ? "프로그램" : "Program", sel.options[sel.selectedIndex].text],
        [ko ? "이름" : "Name", data.get("name")],
        [ko ? "연락처" : "Phone", data.get("tel")],
        [ko ? "이메일" : "Email", data.get("email") || "-"],
        [ko ? "희망 날짜" : "Preferred date", data.get("date") || "-"],
        [ko ? "인원" : "People", data.get("people")],
        [ko ? "단체명" : "Group", data.get("group") || "-"],
        [ko ? "진행 언어" : "Language", data.get("language")],
      ];
      const done = document.getElementById("apply-done");
      const dl = done.querySelector("dl");
      dl.innerHTML = "";
      rows.forEach(([k, v]) => {
        const dt = document.createElement("dt"); dt.textContent = k;
        const dd = document.createElement("dd"); dd.textContent = v;
        dl.append(dt, dd);
      });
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

// 사진: 스크롤보다 조금 천천히, 앞에 놓인 사진·표는 조금 빠르게 움직여 깊이감 (움직임 줄이기 설정이면 멈춤)
(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const small = matchMedia("(max-width: 820px)").matches;
  const set = (sel, kind, amt) => [...document.querySelectorAll(sel)].map((el) => ({ el, kind, amt }));
  const items = [
    ...set(".mv-bg, .sub-visual > img, .bld-bg, .holder-photo img", "back", 5),
    ...set(".hc-photo img", "card", 3.5),
    ...set(".bld-front", "front", small ? 12 : 26),
    ...set(".bld-card", "front", small ? 22 : 54),
  ];
  if (!items.length) return;
  items.forEach((i) => i.el.classList.add(i.kind === "front" ? "plx-f" : i.kind === "card" ? "plx-c" : "plx"));
  let raf = 0;
  const move = () => {
    raf = 0;
    const vh = innerHeight;
    for (const { el, kind, amt } of items) {
      const box = kind === "front" ? el.closest(".bld") : el.parentElement;
      const r = box.getBoundingClientRect();
      if (r.bottom < -120 || r.top > vh + 120) continue;
      const p = Math.max(-1, Math.min(1, (r.top + r.height / 2 - vh / 2) / vh));
      el.style.setProperty("--py", kind === "front" ? (p * amt).toFixed(1) + "px" : kind === "card" ? (-amt - p * amt).toFixed(2) + "%" : (p * -amt).toFixed(2) + "%");
    }
  };
  addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(move); }, { passive: true });
  addEventListener("resize", move);
  move();
})();

// 두 분 사진 카드: 열 때마다 좌우 순서를 바꿈
document.querySelectorAll(".hc-duo").forEach((d) => { if (Math.random() < 0.5) d.append(d.firstElementChild); });
