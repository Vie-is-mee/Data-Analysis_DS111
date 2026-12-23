/* DS111 Studio — landing động, khung app có sidebar, phòng trưng bày Power BI/Workbook,
   bảng lệnh Ctrl K và nhãn giá trị tự động cho mọi biểu đồ ECharts.
   Nạp SAU echarts và TRƯỚC app.js. Không sửa logic app.js: chỉ điều khiển qua các nút gốc. */
(() => {
  "use strict";

  const RM = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (v) =>
    String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const num = (v) => (v === null || v === undefined || v === "" ? NaN : Number(v));
  function fmt(v, d = 0) {
    const n = num(v);
    if (!Number.isFinite(n)) return "—";
    return n.toLocaleString("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d }).replace("-", "−");
  }
  const fold = (s) => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toLowerCase();

  // =======================================================================
  // 1. Nhãn giá trị trên biểu đồ ECharts (bọc echarts.init → setOption)
  // =======================================================================
  function compact(v) {
    const a = Math.abs(v);
    if (a >= 1e6) return fmt(v / 1e6, 1) + "M";
    if (a >= 1e4) return fmt(v / 1e3, 1).replace(/,0$/, "") + "k";
    if (a >= 100 || Number.isInteger(v)) return fmt(v, 0);
    if (a >= 10) return fmt(v, 1);
    return fmt(v, a < 1 ? 3 : 2);
  }
  function pickVal(p, horiz) {
    let v = p && p.value;
    if (Array.isArray(v)) v = horiz ? v[0] : v[1];
    if (v && typeof v === "object" && "value" in v) v = v.value;
    const n = num(v);
    return Number.isFinite(n) ? n : null;
  }
  const LABEL_STYLE = { color: "#2f3640", fontSize: 11, fontWeight: 600, fontFamily: "JetBrains Mono, monospace" };

  function axisType(opt, chart, key, idx) {
    let a = opt[key];
    if (a === undefined) {
      try { a = chart.getOption()[key]; } catch (e) { a = undefined; }
    }
    if (Array.isArray(a)) a = a[idx || 0];
    return (a && a.type) || "";
  }

  function augment(opt, chart) {
    if (!opt || typeof opt !== "object" || !opt.series) return;
    const series = Array.isArray(opt.series) ? opt.series : [opt.series];
    let needRight = false;
    // nhiều đường (>= 3): chỉ gắn nhãn cho 1 đường đại diện (ưu tiên "Toàn …") để không chồng chữ
    const lines = series.filter((s) => s && s.type === "line" && Array.isArray(s.data) && s.data.length > 0);
    let labelLine = null;
    if (lines.length >= 3) labelLine = lines.find((s) => /^To[aà]n/i.test(String(s.name || ""))) || lines[0];
    series.forEach((s) => {
      if (!s || typeof s !== "object" || s.label !== undefined) return;
      const data = Array.isArray(s.data) ? s.data : [];
      const n = data.length;
      if (s.type === "bar") {
        if (s.stack || n === 0 || n > 40) return;
        const horiz = axisType(opt, chart, "yAxis", s.yAxisIndex) === "category";
        const pos = horiz ? "right" : "top";
        const neg = horiz ? "left" : "bottom";
        s.label = {
          show: true, position: pos, distance: 5, ...LABEL_STYLE, fontSize: n > 18 ? 9.5 : 11,
          formatter: (p) => { const v = pickVal(p, horiz); return v === null ? "" : compact(v); },
        };
        s.labelLayout = s.labelLayout || { hideOverlap: true };
        if (data.some((d) => (pickVal({ value: d }, horiz) ?? 0) < 0)) {
          s.data = data.map((d) => {
            const v = pickVal({ value: d }, horiz);
            if (v === null || v >= 0) return d;
            const base = d && typeof d === "object" && !Array.isArray(d) ? d : { value: d };
            return base.label ? base : { ...base, label: { position: neg } };
          });
        }
        if (horiz) needRight = true;
      } else if (s.type === "line") {
        if (labelLine && s !== labelLine) return;
        if (n > 0 && n <= 14) {
          s.label = {
            show: true, position: "top", distance: 6, ...LABEL_STYLE, fontSize: 10.5,
            formatter: (p) => { const v = pickVal(p, false); return v === null ? "" : compact(v); },
          };
          s.labelLayout = s.labelLayout || { hideOverlap: true };
        } else if (n > 14 && n <= 120) {
          // đường dài: nhãn thưa (mỗi ~1/5 trục + điểm cuối), ẩn nhãn chồng nhau
          const step = Math.ceil(n / 5);
          s.label = {
            show: true, position: "top", distance: 6, ...LABEL_STYLE, fontSize: 10.5,
            formatter: (p) => {
              const i = p.dataIndex;
              if (!((i > 0 && i % step === 0) || i === n - 1)) return "";
              const v = pickVal(p, false); return v === null ? "" : compact(v);
            },
          };
          s.labelLayout = s.labelLayout || { hideOverlap: true };
        }
      }
    });
    if (needRight && opt.grid && !Array.isArray(opt.grid)) {
      const r = opt.grid.right;
      if (r === undefined || (typeof r === "number" && r < 56)) opt.grid.right = 56;
    }
    if (opt.animationDuration === undefined) opt.animationDuration = RM ? 0 : 900;
    if (opt.animationEasing === undefined) opt.animationEasing = "cubicOut";
  }

  (function patchEcharts() {
    const ec = window.echarts;
    if (!ec || ec.__studioPatched) return;
    const init = ec.init;
    ec.init = function (...args) {
      const ch = init.apply(this, args);
      const so = ch.setOption;
      ch.setOption = function (opt, ...rest) {
        try { augment(opt, ch); } catch (e) { console.warn("studio label", e); }
        return so.call(this, opt, ...rest);
      };
      return ch;
    };
    ec.__studioPatched = true;
  })();

  // =======================================================================
  // 2. Danh mục ảnh trưng bày (bản gốc trong repo, không vẽ lại)
  // =======================================================================
  const SRC = { pbi: "Power BI", wb: "Workbook", md: "Mô hình" };
  const GALLERY = [
    { id: "pbi_tong_quan", src: "pbi", stage: 2, title: "Trang 1 · Thị trường xe cũ: giá và chất lượng dữ liệu", note: "Bộ lọc cụm hãng, loại người bán, bang; 4 thẻ KPI, phân phối giá, giá theo 14 loại xe, theo tình trạng và 4 mốc làm sạch.", facts: ["193.399 tin", "Giá trung vị 10.999 USD", "63,9% đại lý"] },
    { id: "pbi_khau_hao", src: "pbi", stage: 4, title: "Trang 2 · Tuổi xe, cụm hãng và đời xe", note: "Khối Q2: giá trung vị theo tuổi 1–20 của JP, US, DE và độ dốc OLS có kiểm soát. Khối Q3: Pearson theo 4 đời xe.", facts: ["Khối Q2 n = 80.594", "−9,8% mỗi năm tuổi (liên hệ biên)"] },
    { id: "pbi_classic", src: "pbi", stage: 5, title: "Trang 2 · Khối Q3, nhóm Classic đổi dấu", note: "Rê chuột vào cột Classic. Khối Q3 không chịu bộ lọc tuổi của Q2 nên luôn hiện đủ 4 đời xe.", facts: ["Classic n = 14.579", "Pearson +0,431"] },
    { id: "pbi_tt_lam_sach", src: "pbi", stage: 1, title: "Tooltip · Các bước trong từng mốc làm sạch", note: "Rê chuột vào mốc Lọc miền giá trị: 8 bước có loại dòng, từ 287.209 xuống 271.812.", facts: ["−15.397 tin", "Lọc giá −12.825"] },
    { id: "pbi_tt_7_hang", src: "pbi", stage: 4, title: "Tooltip · Độ dốc có kiểm soát của 7 hãng", note: "Kết quả OLS từ Python, tuổi 1–20, kiểm soát số dặm và loại xe; không đổi theo bộ lọc.", facts: ["Audi −8,18%/năm", "Toyota −6,25%/năm"] },
    { id: "pbi_quan_he", src: "pbi", stage: 2, title: "Mô hình dữ liệu · Fact_Listings và 4 bảng chiều", note: "Bốn quan hệ nhiều–một tới Dim_Condition, Dim_Manufacturer, Dim_State, Dim_YearEra (ảnh chụp 09/12).", facts: ["4 quan hệ Fact–Dim Active"] },
    { id: "wb_pheu", src: "wb", stage: 1, title: "Phễu làm sạch 295.451 → 193.399 tin", note: "41 bước trong Sheet 00_Log; bước gộp tin trùng VIN bỏ nhiều nhất.", facts: ["Giữ 65,5%", "−78.413 tin trùng VIN"] },
    { id: "wb_chon_bien", src: "wb", stage: 6, title: "Chọn biến · r² riêng của số dặm và tuổi xe", note: "Sheet 06_Selection: giữ odometer, bỏ log_odometer; car_age cần thêm car_age² trong OLS.", facts: ["odometer 25,6%", "car_age + car_age² 30,2%"] },
    { id: "eda_q1_phan_phoi", src: "wb", stage: 2, title: "Q1 · Phân phối giá trên thang USD và thang log", note: "Giá lệch phải mạnh; lấy log đưa về gần đối xứng nên mô hình học trên ln(giá).", facts: ["Trung vị 10.999 USD"] },
    { id: "eda_q1_tuong_quan", src: "wb", stage: 2, title: "Q1 · Pearson và Spearman của các biến số với giá", note: "Khoảng cách Pearson–Spearman cho thấy quan hệ đơn điệu nhưng cong.", facts: ["KTC 95%"] },
    { id: "eda_q2_cum_hang", src: "wb", stage: 4, title: "Q2 · Độ dốc có kiểm soát trong ba cụm hãng", note: "OLS log giá, kiểm soát số dặm và loại xe, tuổi 1–20, sai số chuẩn HC3.", facts: ["JP −6,54%/năm", "US −7,04%/năm", "DE −7,39%/năm"] },
    { id: "eda_q3_doi_xe", src: "wb", stage: 5, title: "Q3 · Liên hệ tuổi–giá đổi dấu giữa các đời xe", note: "Spearman dương ở Classic (<2000), âm dần ở Old, Mid, Modern.", facts: ["Classic +0,427", "Modern −0,526"] },
    { id: "md_ablation", src: "md", stage: 6, title: "Đối chiếu 17 cấu hình Exp0–Exp5", note: "CV RMSE (càng thấp càng tốt) và chẩn đoán underfit/overfit qua Train vs CV R².", facts: ["17 cấu hình"] },
    { id: "md_ridge", src: "md", stage: 6, title: "Đường kiểm định Ridge theo hệ số điều chuẩn", note: "Train và CV R² theo α; CV RMSE thấp nhất tại α = 1.", facts: ["α tối ưu = 1"] },
    { id: "md_thuc_vs_du", src: "md", stage: 7, title: "Giá thực tế và giá dự đoán trên tập Test", note: "Exp5 LightGBM Huber, mật độ điểm theo thang log; đường chéo là dự đoán đúng.", facts: ["Test n = 28.999"] },
    { id: "md_sai_so_phan_khuc", src: "md", stage: 7, title: "Sai số theo 7 phân khúc giá", note: "MAPE và MdAPE theo dải giá; phân khúc ≤1,5k đóng góp lớn nhất vào MAPE tổng.", facts: ["MAPE 40,0%", "MdAPE 16,0%"] },
    { id: "md_phan_du", src: "md", stage: 7, title: "Phần dư theo giá dự báo", note: "Phần dư quanh 0, tản rộng hơn ở xe giá cao.", facts: ["Test n = 28.999"] },
    { id: "md_phan_phoi", src: "md", stage: 7, title: "Phân phối giá thực tế và giá dự báo", note: "Hai đường mật độ gần trùng; trung vị dự báo nhỉnh hơn giá thật.", facts: ["Trung vị thật 10.999", "Dự báo 11.515"] },
    { id: "md_dong_gop", src: "md", stage: 7, title: "Đóng góp theo nhóm đặc trưng (Gain)", note: "Mã hóa phân cấp dòng xe và vùng đóng góp nhiều nhất, tiếp theo là tuổi và số dặm.", facts: ["33,3% mã hóa phân cấp", "30,7% tuổi xe"] },
  ];
  const GROUPS = [
    { key: "pbi", label: "Trang Power BI", sub: "Ảnh chụp báo cáo .pbix của nhóm" },
    { key: "wb", label: "Workbook và EDA", sub: "Hình xuất từ pipeline Python theo các sheet workbook" },
    { key: "md", label: "Biểu đồ mô hình", sub: "Đánh giá checkpoint V1.0 trên tập Test" },
  ];
  const STAGES = {
    1: { label: "Làm sạch dữ liệu", src: "Workbook", t: "0:00" },
    2: { label: "Toàn cảnh thị trường", src: "Power BI", t: "0:40" },
    3: { label: "Đại lý và chính chủ", src: "Power BI", t: "1:20" },
    4: { label: "Khấu hao theo cụm hãng", src: "Power BI", t: "2:00" },
    5: { label: "Đời xe và nhóm Classic", src: "Power BI", t: "2:50" },
    6: { label: "Chọn biến và thực nghiệm", src: "Workbook", t: "3:40" },
    7: { label: "Mô hình trên tập Test", src: "Mô hình", t: "4:25" },
  };
  const img = (id, thumb) => `/static/gallery/${id}${thumb ? "_t" : ""}.webp`;

  function cardHTML(g, i) {
    const facts = (g.facts || []).map((f) => `<em>${esc(f)}</em>`).join("");
    return `<button type="button" class="g-card sc" data-gid="${esc(g.id)}" style="animation-delay:${Math.min(i, 10) * 45}ms" aria-label="${esc("Xem lớn: " + g.title)}">
      <span class="th"><span class="src ${esc(g.src)}">${esc(SRC[g.src])}</span><img src="${img(g.id, true)}" alt="${esc(g.title)}" loading="lazy" decoding="async"></span>
      <span class="meta"><b>${esc(g.title)}</b><span>${esc(g.note)}</span><span class="facts">${facts}</span></span>
    </button>`;
  }

  // =======================================================================
  // 3. Tiện ích chung: tooltip, toast, đếm số, spotlight, nút hút chuột
  // =======================================================================
  let tipEl, toastEl, toastTimer;
  function tip(on, el, text) {
    if (!tipEl) return;
    if (!on) { tipEl.classList.remove("on"); return; }
    tipEl.textContent = text;
    const r = el.getBoundingClientRect();
    const w = tipEl.offsetWidth;
    tipEl.style.left = Math.min(window.innerWidth - w - 8, r.right + 10) + "px";
    tipEl.style.top = Math.max(8, r.top + r.height / 2 - 15) + "px";
    tipEl.classList.add("on");
  }
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("on"), 2200);
  }
  function countTo(el, target, digits, suffix = "") {
    const end = num(target);
    if (!Number.isFinite(end)) { el.textContent = "—"; return; }
    if (RM) { el.textContent = fmt(end, digits) + suffix; return; }
    const t0 = performance.now(), dur = 1300;
    const step = (t) => {
      const k = Math.min(1, (t - t0) / dur);
      const e = 1 - Math.pow(1 - k, 4);
      el.textContent = fmt(end * e, digits) + suffix;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  function wirePointerFx() {
    document.addEventListener("pointermove", (e) => {
      const card = e.target.closest && e.target.closest(".g-card");
      if (card) {
        const r = card.getBoundingClientRect();
        card.style.setProperty("--mx", e.clientX - r.left + "px");
        card.style.setProperty("--my", e.clientY - r.top + "px");
      }
    }, { passive: true });
    if (RM) return;
    $$(".magnet").forEach((b) => {
      b.addEventListener("pointermove", (e) => {
        const r = b.getBoundingClientRect();
        b.style.setProperty("--tx", ((e.clientX - r.left) / r.width - 0.5) * 8 + "px");
        b.style.setProperty("--ty", ((e.clientY - r.top) / r.height - 0.5) * 6 + "px");
      });
      b.addEventListener("pointerleave", () => { b.style.setProperty("--tx", "0px"); b.style.setProperty("--ty", "0px"); });
    });
  }

  // =======================================================================
  // 4. Điều hướng app: sidebar, breadcrumb, gallery, model
  // =======================================================================
  const LS = { rail: "ds111.sb.rail", groups: "ds111.sb.groups" };
  let current = "s1";
  let galleryFilter = "all";

  function inApp() { return document.body.classList.contains("in-app"); }

  function enterApp(target) {
    document.body.classList.add("in-app");
    window.scrollTo(0, 0);
    if (location.hash !== "#studio") history.replaceState(null, "", "#studio");
    route(target || "s1");
    requestAnimationFrame(() => window.dispatchEvent(new Event("resize")));
  }
  function leaveApp() {
    document.body.classList.remove("in-app", "sb-open");
    history.replaceState(null, "", location.pathname);
    window.scrollTo(0, 0);
    startScene();
  }

  function hideGallery() {
    const g = $("#panel-gallery");
    if (g && !g.hidden) {
      g.hidden = true;
      document.body.classList.remove("show-gallery");
      return true;
    }
    return false;
  }

  function route(key) {
    const wasGallery = hideGallery();
    document.body.classList.remove("sb-open");
    if (/^s[1-7]$/.test(key)) {
      $("#tab-btn-viz")?.click();
      $(`.script-rail .stage-step[data-stage="${key.slice(1)}"]`)?.click();
    } else if (key === "model") {
      $("#tab-btn-model")?.click();
    } else if (key.startsWith("g-")) {
      showGallery(key.slice(2));
    }
    if (wasGallery && !key.startsWith("g-")) requestAnimationFrame(() => window.dispatchEvent(new Event("resize")));
    window.scrollTo({ top: 0, behavior: RM ? "auto" : "smooth" });
    syncActive();
  }

  function deriveCurrent() {
    const g = $("#panel-gallery");
    if (g && !g.hidden) return "g-" + galleryFilter;
    const modelActive = $("#tab-btn-model")?.classList.contains("is-active");
    if (modelActive) return "model";
    const st = $(".script-rail .stage-step.is-active");
    return "s" + (st ? st.dataset.stage : "1");
  }

  function syncActive() {
    current = deriveCurrent();
    $$(".sb-item").forEach((b) => {
      const on = b.dataset.go === current;
      b.classList.toggle("on", on);
      if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
    // mở nhóm chứa mục đang chọn
    const act = $(`.sb-item[data-go="${current}"]`);
    const grp = act && act.closest(".sb-group");
    if (grp && !grp.classList.contains("open") && !document.body.classList.contains("sb-rail")) setGroup(grp, true);
    movePill();
    // breadcrumb
    const crumbA = $("#crumb-a"), crumbB = $("#crumb-b");
    if (crumbA && crumbB) {
      if (current.startsWith("s")) { crumbA.textContent = "Câu chuyện dữ liệu"; crumbB.textContent = STAGES[current.slice(1)].label; }
      else if (current === "model") { crumbA.textContent = "Mô hình"; crumbB.textContent = "Định giá trực tiếp"; }
      else { crumbA.textContent = "Phòng trưng bày"; const gg = GROUPS.find((x) => "g-" + x.key === current); crumbB.textContent = gg ? gg.label : "Tất cả hình"; }
    }
  }

  function movePill() {
    const pill = $(".sb-pill"), nav = $(".sb-nav");
    if (!pill || !nav) return;
    let target = $(`.sb-item[data-go="${current}"]`);
    const grp = target && target.closest(".sb-group");
    const rail = document.body.classList.contains("sb-rail") && window.innerWidth > 900;
    if (grp && (!grp.classList.contains("open") || rail)) target = $(".sb-ghead", grp);
    if (!target || target.offsetParent === null) { pill.style.opacity = "0"; return; }
    const tr = target.getBoundingClientRect(), nr = nav.getBoundingClientRect();
    pill.style.opacity = "1";
    pill.style.height = tr.height + "px";
    pill.style.transform = `translateY(${tr.top - nr.top + nav.scrollTop}px)`;
    $$(".sb-ghead").forEach((h) => h.classList.toggle("on", h === target));
  }

  function setGroup(grp, open) {
    grp.classList.toggle("open", open);
    $(".sb-ghead", grp).setAttribute("aria-expanded", open ? "true" : "false");
    const saved = JSON.parse(localStorage.getItem(LS.groups) || "{}");
    saved[grp.dataset.group] = open;
    localStorage.setItem(LS.groups, JSON.stringify(saved));
    setTimeout(movePill, RM ? 0 : 470);
    movePill();
  }

  const ICONS = {
    story: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-7"/></svg>',
    gallery: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 15l5-5 4 4 3-3 6 6"/><circle cx="15.5" cy="8.5" r="1.5"/></svg>',
    model: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>',
    chev: '<svg class="sb-chev" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
    rail: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9 4v16M15 10l-2 2 2 2"/></svg>',
  };

  function buildSidebar() {
    const stageItems = Object.entries(STAGES).map(([n, s]) =>
      `<button type="button" class="sb-item" data-go="s${n}" data-tip="${esc(s.label)}"><span class="sb-label">${esc(s.label)}</span><span class="sb-meta">${esc(s.t)}</span></button>`
    ).join("");
    const galItems = [{ key: "all", label: "Tất cả hình", n: GALLERY.length }].concat(GROUPS.map((g) => ({ key: g.key, label: g.label, n: GALLERY.filter((x) => x.src === g.key).length })))
      .map((g) => `<button type="button" class="sb-item" data-go="g-${g.key}"><span class="sb-label">${esc(g.label)}</span><span class="sb-meta">${g.n}</span></button>`).join("");
    const sb = document.createElement("aside");
    sb.className = "sb";
    sb.id = "sb";
    sb.setAttribute("aria-label", "Điều hướng Studio");
    sb.innerHTML = `
      <div class="sb-head"><svg class="logo-mark" viewBox="0 0 40 40" aria-hidden="true"><use href="#logo-sym"/></svg><div class="t"><b>DS111 Studio</b><small>Định giá xe cũ · Nhóm 29</small></div></div>
      <nav class="sb-nav">
        <span class="sb-pill" aria-hidden="true"></span>
        <div class="sb-sec">Thuyết trình</div>
        <div class="sb-group" data-group="story">
          <button type="button" class="sb-ghead" aria-expanded="false" data-tip="Câu chuyện dữ liệu">${ICONS.story}<span class="sb-label">Câu chuyện dữ liệu</span>${ICONS.chev}</button>
          <div class="sb-items"><div>${stageItems}</div></div>
        </div>
        <div class="sb-group" data-group="gallery">
          <button type="button" class="sb-ghead" aria-expanded="false" data-tip="Phòng trưng bày">${ICONS.gallery}<span class="sb-label">Phòng trưng bày</span>${ICONS.chev}</button>
          <div class="sb-items"><div>${galItems}</div></div>
        </div>
        <div class="sb-sec">Mô hình</div>
        <button type="button" class="sb-item" data-go="model" data-tip="Định giá trực tiếp">${ICONS.model}<span class="sb-label">Định giá trực tiếp</span></button>
      </nav>
      <div class="sb-foot">
        <button type="button" class="sb-item" data-act="home" data-tip="Trang giới thiệu">${ICONS.home}<span class="sb-label">Trang giới thiệu</span></button>
        <button type="button" class="sb-item sb-collapse" data-act="rail" data-tip="Mở rộng menu" aria-label="Thu gọn menu">${ICONS.rail}<span class="sb-label">Thu gọn menu</span></button>
        <div class="status" id="sb-status"><i aria-hidden="true"></i><span class="t">Đang nạp checkpoint…</span></div>
      </div>`;
    document.body.appendChild(sb);
    const scrim = document.createElement("div");
    scrim.className = "sb-scrim";
    scrim.addEventListener("click", () => document.body.classList.remove("sb-open"));
    document.body.appendChild(scrim);

    const saved = JSON.parse(localStorage.getItem(LS.groups) || "{}");
    $$(".sb-group", sb).forEach((g) => { if (saved[g.dataset.group]) { g.classList.add("open"); $(".sb-ghead", g).setAttribute("aria-expanded", "true"); } });
    if (localStorage.getItem(LS.rail) === "1") document.body.classList.add("sb-rail");
    updateRailBtn();

    sb.addEventListener("click", (e) => {
      const head = e.target.closest(".sb-ghead");
      if (head) {
        const grp = head.closest(".sb-group");
        if (document.body.classList.contains("sb-rail") && window.innerWidth > 900) { toggleRail(false); setGroup(grp, true); return; }
        setGroup(grp, !grp.classList.contains("open"));
        return;
      }
      const it = e.target.closest(".sb-item");
      if (!it) return;
      if (it.dataset.go) route(it.dataset.go);
      else if (it.dataset.act === "home") leaveApp();
      else if (it.dataset.act === "rail") toggleRail();
    });
    sb.addEventListener("mouseover", (e) => {
      const t = e.target.closest("[data-tip]");
      if (t && document.body.classList.contains("sb-rail") && window.innerWidth > 900) tip(true, t, t.dataset.tip);
    });
    sb.addEventListener("mouseout", (e) => { if (e.target.closest("[data-tip]")) tip(false); });
    sb.addEventListener("focusin", (e) => {
      const t = e.target.closest("[data-tip]");
      if (t && document.body.classList.contains("sb-rail") && window.innerWidth > 900) tip(true, t, t.dataset.tip);
    });
    sb.addEventListener("focusout", () => tip(false));
  }
  function updateRailBtn() {
    const b = $('.sb-item[data-act="rail"]');
    if (!b) return;
    const rail = document.body.classList.contains("sb-rail");
    $(".sb-label", b).textContent = rail ? "Mở rộng menu" : "Thu gọn menu";
    b.setAttribute("aria-label", rail ? "Mở rộng menu" : "Thu gọn menu");
    b.dataset.tip = rail ? "Mở rộng menu" : "Thu gọn menu";
    $("svg", b).style.transform = rail ? "scaleX(-1)" : "";
  }
  function toggleRail(force) {
    const on = typeof force === "boolean" ? force : !document.body.classList.contains("sb-rail");
    document.body.classList.toggle("sb-rail", on);
    localStorage.setItem(LS.rail, on ? "1" : "0");
    updateRailBtn();
    tip(false);
    setTimeout(() => { movePill(); window.dispatchEvent(new Event("resize")); }, RM ? 0 : 480);
  }

  function buildTopbar() {
    const inner = $(".topbar-inner");
    if (!inner) return;
    const left = document.createElement("div");
    left.style.cssText = "display:flex;align-items:center;gap:14px;min-width:0";
    left.innerHTML = `<button type="button" class="tb-btn tb-burger" aria-label="Mở menu"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
      <nav class="crumbs" aria-label="Vị trí hiện tại"><span id="crumb-a">Câu chuyện dữ liệu</span><span class="sep" aria-hidden="true">/</span><b id="crumb-b">Làm sạch dữ liệu</b></nav>`;
    inner.prepend(left);
    $(".tb-burger", left).addEventListener("click", () => document.body.classList.toggle("sb-open"));
    const meta = $(".topbar-meta");
    if (meta) {
      const k = document.createElement("button");
      k.type = "button";
      k.className = "tb-btn";
      k.setAttribute("aria-label", "Tìm nhanh (Ctrl K)");
      k.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><span class="tb-txt">Tìm nhanh</span><kbd>Ctrl K</kbd>`;
      k.addEventListener("click", openCmdk);
      meta.prepend(k);
    }
  }

  // Tách "0:00–0:40 · Tiêu đề" thành chip thời gian + tiêu đề (giữ nguyên app.js)
  function watchStageTitle() {
    const h = $("#stage-main-title");
    if (!h) return;
    const apply = () => {
      if (h.querySelector(".tchip")) return;
      const m = /^(\d:\d\d–\d:\d\d)\s*·\s*(.+)$/.exec(h.textContent.trim());
      if (m) h.innerHTML = `<span class="tchip">${esc(m[1])}</span>${esc(m[2])}`;
    };
    apply();
    new MutationObserver(apply).observe(h, { childList: true, characterData: true, subtree: true });
  }

  // =======================================================================
  // 5. Phòng trưng bày + đối chiếu bản gốc trong từng chặng
  // =======================================================================
  function buildGalleryPanel() {
    const main = $("#main-content");
    if (!main) return;
    const sec = document.createElement("section");
    sec.id = "panel-gallery";
    sec.className = "studio-panel";
    sec.hidden = true;
    sec.setAttribute("aria-labelledby", "gal-title");
    const tabs = [{ key: "all", label: "Tất cả", n: GALLERY.length }].concat(GROUPS.map((g) => ({ key: g.key, label: g.label, n: GALLERY.filter((x) => x.src === g.key).length })));
    sec.innerHTML = `
      <div class="gal-head">
        <div><h1 id="gal-title">Phòng trưng bày</h1><p>Ảnh gốc từ Power BI, Workbook và báo cáo mô hình. Bấm để xem cỡ lớn, phóng to từng chi tiết.</p></div>
        <div class="gal-tabs" role="tablist" aria-label="Lọc theo nguồn">${tabs.map((t) => `<button type="button" role="tab" data-f="${t.key}" aria-selected="false">${esc(t.label)}<span>${t.n}</span></button>`).join("")}<i class="ind" aria-hidden="true"></i></div>
      </div>
      <div class="g-grid" id="g-grid"></div>`;
    main.appendChild(sec);
    $$(".gal-tabs button", sec).forEach((b) => b.addEventListener("click", () => { showGallery(b.dataset.f); syncActive(); }));
  }

  function showGallery(filter) {
    galleryFilter = ["all", "pbi", "wb", "md"].includes(filter) ? filter : "all";
    const sec = $("#panel-gallery");
    sec.hidden = false;
    document.body.classList.add("show-gallery");
    $$(".gal-tabs button", sec).forEach((b) => {
      const on = b.dataset.f === galleryFilter;
      b.classList.toggle("on", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
      if (on) {
        const ind = $(".gal-tabs .ind", sec);
        requestAnimationFrame(() => { ind.style.width = b.offsetWidth + "px"; ind.style.transform = `translateX(${b.offsetLeft}px)`; });
      }
    });
    const grid = $("#g-grid");
    const groups = galleryFilter === "all" ? GROUPS : GROUPS.filter((g) => g.key === galleryFilter);
    let i = 0;
    grid.innerHTML = groups.map((g) => {
      const items = GALLERY.filter((x) => x.src === g.key);
      return `<div class="g-group-title"><b>${esc(g.label)}</b><span>${esc(g.sub)} · ${items.length} hình</span></div>` + items.map((x) => cardHTML(x, i++)).join("");
    }).join("");
  }

  function buildExhibits() {
    for (let n = 1; n <= 7; n++) {
      const stage = $(`#stage-${n}`);
      const items = GALLERY.filter((g) => g.stage === n);
      if (!stage || !items.length) continue;
      const box = document.createElement("section");
      box.className = "exhibit";
      box.setAttribute("aria-label", "Bản gốc đối chiếu");
      const srcs = [...new Set(items.map((x) => SRC[x.src]))].join(", ");
      box.innerHTML = `<div class="exhibit-head"><div><h2>Bản gốc đối chiếu</h2><p>${esc(srcs)} · ${items.length} hình gắn với chặng này</p></div>
        <button type="button" class="btn-x ghost sm" data-go-gal="all">Mở phòng trưng bày <span class="arr" aria-hidden="true">→</span></button></div>
        <div class="exhibit-row g-grid">${items.map((g, i) => cardHTML(g, i)).join("")}</div>`;
      stage.appendChild(box);
    }
  }

  // Lightbox
  let lb, lbList = [], lbIdx = 0;
  function buildLightbox() {
    lb = document.createElement("dialog");
    lb.className = "lb";
    lb.setAttribute("aria-label", "Xem hình cỡ lớn");
    lb.innerHTML = `
      <div class="lb-top"><span class="src" id="lb-src"></span><b id="lb-title"></b><span class="cnt" id="lb-cnt"></span>
        <button type="button" class="lb-ico" data-lb="prev" aria-label="Hình trước"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 6l-6 6 6 6"/></svg></button>
        <button type="button" class="lb-ico" data-lb="next" aria-label="Hình sau"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 6l6 6-6 6"/></svg></button>
        <button type="button" class="lb-ico" data-lb="close" aria-label="Đóng"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
      <div class="lb-body" id="lb-body" title="Bấm để phóng to"><img id="lb-img" alt=""></div>
      <div class="lb-foot"><p id="lb-note"></p><span class="facts" id="lb-facts"></span><button type="button" class="btn-x primary sm" id="lb-go">Mở chặng liên quan <span class="arr" aria-hidden="true">→</span></button></div>`;
    document.body.appendChild(lb);
    lb.addEventListener("click", (e) => {
      if (e.target === lb) { lb.close(); return; }
      const b = e.target.closest("[data-lb]");
      if (b) { const a = b.dataset.lb; if (a === "close") lb.close(); else showLb(lbIdx + (a === "next" ? 1 : -1)); }
    });
    $("#lb-body", lb).addEventListener("click", () => $("#lb-body", lb).classList.toggle("zoom"));
    lb.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") { e.preventDefault(); showLb(lbIdx + 1); }
      if (e.key === "ArrowLeft") { e.preventDefault(); showLb(lbIdx - 1); }
    });
    $("#lb-go", lb).addEventListener("click", () => {
      const g = lbList[lbIdx];
      lb.close();
      if (!inApp()) enterApp("s" + g.stage); else route("s" + g.stage);
    });
    document.addEventListener("click", (e) => {
      const c = e.target.closest(".g-card[data-gid]");
      if (c) {
        const scope = c.closest(".g-grid");
        const ids = scope ? $$(".g-card[data-gid]", scope).map((x) => x.dataset.gid) : [c.dataset.gid];
        openLb(ids, c.dataset.gid);
        return;
      }
      const gg = e.target.closest("[data-go-gal]");
      if (gg) route("g-" + gg.dataset.goGal);
    });
  }
  function openLb(ids, id) {
    lbList = ids.map((x) => GALLERY.find((g) => g.id === x)).filter(Boolean);
    lbIdx = Math.max(0, lbList.findIndex((g) => g.id === id));
    showLb(lbIdx);
    if (!lb.open) lb.showModal();
  }
  function showLb(i) {
    if (!lbList.length) return;
    lbIdx = (i + lbList.length) % lbList.length;
    const g = lbList[lbIdx];
    const im = $("#lb-img", lb);
    im.style.opacity = "0";
    im.onload = () => { im.style.opacity = "1"; };
    im.src = img(g.id, false);
    im.alt = g.title;
    $("#lb-body", lb).classList.remove("zoom");
    $("#lb-src", lb).textContent = SRC[g.src];
    $("#lb-title", lb).textContent = g.title;
    $("#lb-cnt", lb).textContent = `${lbIdx + 1} / ${lbList.length}`;
    $("#lb-note", lb).textContent = g.note;
    $("#lb-facts", lb).innerHTML = (g.facts || []).map((f) => `<em>${esc(f)}</em>`).join("");
    $("#lb-go", lb).firstChild.textContent = `Mở chặng “${STAGES[g.stage].label}” `;
  }

  // =======================================================================
  // 6. Bảng lệnh Ctrl K
  // =======================================================================
  let cmdk, cmdSel = 0, cmdItems = [];
  function commands() {
    const list = [];
    Object.entries(STAGES).forEach(([n, s]) => list.push({ label: s.label, hint: s.src + " · " + s.t, run: () => goto("s" + n) }));
    list.push({ label: "Định giá trực tiếp một chiếc xe", hint: "Mô hình", run: () => goto("model") });
    list.push({ label: "Phòng trưng bày: tất cả hình", hint: GALLERY.length + " hình", run: () => goto("g-all") });
    GROUPS.forEach((g) => list.push({ label: "Phòng trưng bày: " + g.label, hint: "Lọc", run: () => goto("g-" + g.key) }));
    GALLERY.forEach((g) => list.push({ label: g.title, hint: SRC[g.src], run: () => { if (!inApp()) enterApp("g-" + g.src); openLb(GALLERY.filter((x) => x.src === g.src).map((x) => x.id), g.id); } }));
    list.push({ label: "Thu gọn / mở rộng menu", hint: "Giao diện", run: () => { if (!inApp()) enterApp(); toggleRail(); } });
    list.push({ label: "Về trang giới thiệu", hint: "Landing", run: () => leaveApp() });
    return list;
  }
  function goto(k) { if (!inApp()) enterApp(k); else route(k); }
  function buildCmdk() {
    cmdk = document.createElement("dialog");
    cmdk.className = "cmdk";
    cmdk.setAttribute("aria-label", "Tìm nhanh");
    cmdk.innerHTML = `<input type="text" placeholder="Gõ tên chặng, biểu đồ, Power BI…" aria-label="Tìm lệnh" autocomplete="off" spellcheck="false"><ul role="listbox"></ul>`;
    document.body.appendChild(cmdk);
    const input = $("input", cmdk);
    input.addEventListener("input", () => { cmdSel = 0; renderCmdk(); });
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") { e.preventDefault(); cmdSel = Math.min(cmdItems.length - 1, cmdSel + 1); renderCmdk(false); }
      else if (e.key === "ArrowUp") { e.preventDefault(); cmdSel = Math.max(0, cmdSel - 1); renderCmdk(false); }
      else if (e.key === "Enter") { e.preventDefault(); runCmd(cmdSel); }
    });
    cmdk.addEventListener("click", (e) => {
      if (e.target === cmdk) { cmdk.close(); return; }
      const li = e.target.closest("li[data-i]");
      if (li) runCmd(Number(li.dataset.i));
    });
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && (e.key === "k" || e.key === "K")) { e.preventDefault(); openCmdk(); }
    });
  }
  function openCmdk() {
    if (lb && lb.open) lb.close();
    if (cmdk.open) return;
    $("input", cmdk).value = "";
    cmdSel = 0;
    renderCmdk();
    cmdk.showModal();
    $("input", cmdk).focus();
  }
  function renderCmdk(refilter = true) {
    if (refilter) {
      const q = fold($("input", cmdk).value.trim());
      cmdItems = commands().filter((c) => !q || q.split(/\s+/).every((w) => fold(c.label + " " + c.hint).includes(w)));
    }
    const ul = $("ul", cmdk);
    if (!cmdItems.length) { ul.innerHTML = `<li class="empty" aria-disabled="true">Không có kết quả. Thử “power bi”, “khấu hao”, “định giá”.</li>`; return; }
    ul.innerHTML = cmdItems.map((c, i) => `<li role="option" data-i="${i}" class="${i === cmdSel ? "on" : ""}" aria-selected="${i === cmdSel}">${esc(c.label)}<small>${esc(c.hint)}</small></li>`).join("");
    const on = $("li.on", ul);
    if (on) on.scrollIntoView({ block: "nearest" });
  }
  function runCmd(i) {
    const c = cmdItems[i];
    if (!c) return;
    cmdk.close();
    c.run();
  }

  // =======================================================================
  // 7. Landing: số thật, cảnh định giá trực tiếp, sticky story, reveal
  // =======================================================================
  let boot = null;
  function fillMeta(meta, analytics) {
    $$("[data-meta]").forEach((el) => {
      const v = meta ? meta[el.dataset.meta] : undefined;
      const f = el.dataset.fmt;
      if (v === undefined || v === null) { el.textContent = "—"; return; }
      if (f === "raw") { el.textContent = String(v); return; }
      const d = f === "int" ? 0 : f === "d1" ? 1 : f === "d2" ? 2 : f === "d3" ? 3 : 4;
      if (el.hasAttribute("data-count")) { el.dataset.target = v; el.dataset.digits = d; el.textContent = fmt(0, d); }
      else el.textContent = fmt(v, d);
    });
    $$("[data-abl]").forEach((el) => { el.textContent = analytics && analytics.ablation ? String(analytics.ablation.length) : "—"; });
    const pr = analytics && analytics.parity_report;
    const li = $("#ln-parity");
    if (li) {
      li.textContent = pr
        ? `Checkpoint demo chấm lại tập Test: R² ${fmt(pr.live_test_r2, 4)} so với ${fmt(pr.locked_test_r2, 4)} đã khóa; lệch trung vị ${fmt(pr.median_abs_diff_vs_archived_usd, 0)} USD mỗi xe (r = ${fmt(pr.corr_vs_archived, 3)}).`
        : "Chưa đọc được báo cáo đối chiếu checkpoint.";
    }
    // phễu mini
    const mf = $("#mini-funnel");
    if (mf && analytics && Array.isArray(analytics.funnel)) {
      const max = analytics.funnel[0] ? analytics.funnel[0].rows : 1;
      mf.innerHTML = analytics.funnel.map((s, i) => `<i style="width:${Math.max(8, (s.rows / max) * 100)}%;animation-delay:${i * 120}ms"></i>`).join("");
    }
    // dòng chữ chạy
    const m = meta || {};
    ROT_LINES = [
      `Làm sạch ${fmt(m.raw_rows)} tin rao trong 41 bước có nhật ký.`,
      `Khám phá khấu hao trên hai trang Power BI, DAX khớp ${m.dax_parity || "—"}.`,
      `Định giá bằng LightGBM Huber, sai số trung vị ${fmt(m.test_mdape, 1)}%.`,
    ];
    startRotator();
    // marquee
    const mq = $("#ln-marquee");
    if (mq) {
      const words = [`${fmt(m.raw_rows)} tin rao Craigslist`, "Workbook 41 bước", "Power BI 2 trang", `DAX ${m.dax_parity || "—"}`, "17 cấu hình Exp0–Exp5", "LightGBM Huber", `Test n = ${fmt(m.test_rows)}`, `R² ${fmt(m.test_r2, 4)}`];
      const row = words.map((w) => `<span>${esc(w)}</span>`).join("");
      mq.innerHTML = row + row;
    }
  }

  let ROT_LINES = [], rotTimer = null;
  function startRotator() {
    const el = $("#ln-rot-text");
    if (!el || !ROT_LINES.length) return;
    clearTimeout(rotTimer);
    if (RM) { el.textContent = ROT_LINES[0]; return; }
    let li = 0, ci = 0, del = false;
    const tick = () => {
      if (inApp()) { rotTimer = setTimeout(tick, 800); return; }
      const s = ROT_LINES[li];
      if (!del) { ci++; el.textContent = s.slice(0, ci); if (ci >= s.length) { del = true; rotTimer = setTimeout(tick, 2200); return; } rotTimer = setTimeout(tick, 32); }
      else { ci -= 2; el.textContent = s.slice(0, Math.max(0, ci)); if (ci <= 0) { del = false; li = (li + 1) % ROT_LINES.length; rotTimer = setTimeout(tick, 300); return; } rotTimer = setTimeout(tick, 14); }
    };
    tick();
  }

  function splitWords() {
    let k = 0;
    $$("[data-words]").forEach((line) => {
      const words = line.textContent.trim().split(/\s+/);
      line.innerHTML = words.map((w) => `<span class="w" style="animation-delay:${120 + k++ * 70}ms">${esc(w)}</span>`).join(" ");
    });
  }

  // Cảnh hero: gọi /api/predict thật cho vài xe Test
  let scenes = [], sceneIdx = 0, sceneTimer = null;
  async function loadScenes() {
    const samples = (boot && boot.curated_samples) || [];
    const pick = samples.filter((s) => !(s.actual_price_usd <= 1500 && s.year >= 2022)).slice(0, 3);
    const out = [];
    for (const s of pick) {
      try {
        const r = await fetch("/api/predict", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(s) });
        if (!r.ok) throw new Error("HTTP " + r.status);
        out.push({ s, r: await r.json() });
        scenes = out;
        renderDots();
        if (out.length === 1) showScene(0);
      } catch (e) {
        console.warn("predict", e);
      }
    }
    scenes = out;
    renderDots();
    if (!scenes.length) {
      $("#sp-name").textContent = "Chưa gọi được mô hình";
      $("#sp-sub").textContent = "Kiểm tra máy chủ rồi tải lại trang.";
      return;
    }
    startScene();
  }
  function renderDots() {
    const dots = $("#scene-dots");
    if (!dots) return;
    dots.innerHTML = scenes.map((_, i) => `<button type="button" class="${i === sceneIdx ? "on" : ""}" aria-label="Xe mẫu ${i + 1}"></button>`).join("");
    $$("button", dots).forEach((b, i) => b.addEventListener("click", () => { showScene(i); startScene(); }));
  }
  function startScene() {
    clearInterval(sceneTimer);
    if (RM || scenes.length < 2) return;
    sceneTimer = setInterval(() => { if (!inApp() && !document.hidden) showScene(sceneIdx + 1); }, 7000);
  }
  function showScene(i) {
    if (!scenes.length) return;
    sceneIdx = (i + scenes.length) % scenes.length;
    const { s, r } = scenes[sceneIdx];
    const scene = $("#scene");
    scene.classList.add("is-swapping");
    $$("#scene-dots button").forEach((b, k) => b.classList.toggle("on", k === sceneIdx));
    setTimeout(() => {
      const name = s.label || [s.manufacturer_clean, s.model_clean].filter(Boolean).join(" ");
      $("#sp-name").textContent = name;
      $("#sp-sub").textContent = `Đời ${s.year} · ${fmt(s.odometer)} dặm · ${String(s.state || "").toUpperCase()} · ${s.seller_type === "private" ? "chính chủ" : "đại lý"}`;
      drawCurve(r, s);
      scene.classList.remove("is-swapping");
      const act = num(s.actual_price_usd), pred = num(r.predicted_usd);
      countTo($("#sp-actual"), act, 0, " USD");
      countTo($("#sp-pred"), pred, 0, " USD");
      const lo = num(r.range_low_usd), hi = num(r.range_high_usd);
      const a = Math.min(lo, act) * 0.9, b = Math.max(hi, act) * 1.06;
      const pct = (v) => ((v - a) / (b - a)) * 100;
      $("#sp-fill").style.left = pct(lo) + "%";
      $("#sp-fill").style.width = pct(hi) - pct(lo) + "%";
      $("#sp-mk").style.left = `calc(${pct(act)}% - 1.5px)`;
      $("#sp-lo").textContent = fmt(lo) + " USD";
      $("#sp-hi").textContent = fmt(hi) + " USD";
      const ape = Number.isFinite(act) && act > 0 ? (Math.abs(pred - act) / act) * 100 : NaN;
      countTo($("#tag-ape"), ape, 1, "%");
      $("#tag-band").textContent = `phân khúc ${r.price_band || "—"}`;
    }, RM ? 0 : 380);
  }
  function drawCurve(r, s) {
    const svg = $("#sp-svg");
    if (!svg) return;
    const ages = (r.sensitivity && r.sensitivity.by_age && r.sensitivity.by_age.ages) || [];
    const prices = (r.sensitivity && r.sensitivity.by_age && r.sensitivity.by_age.prices) || [];
    $$(".dyn", svg).forEach((n) => n.remove());
    if (ages.length < 2) return;
    const W = 520, H = 190, L = 8, R = 512, T = 26, B = 160;
    const maxA = Math.max(...ages), maxP = Math.max(...prices) * 1.08;
    const x = (a) => L + (a / maxA) * (R - L);
    const y = (p) => B - (p / maxP) * (B - T);
    const pts = ages.map((a, i) => [x(a), y(prices[i])]);
    const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
    const NS = "http://www.w3.org/2000/svg";
    const mk = (tag, attrs) => { const n = document.createElementNS(NS, tag); n.setAttribute("class", "dyn " + (attrs.class || "")); Object.entries(attrs).forEach(([k, v]) => k !== "class" && n.setAttribute(k, v)); svg.appendChild(n); return n; };
    mk("line", { class: "ax", x1: L, x2: R, y1: B, y2: B });
    mk("path", { class: "area", d: d + ` L${R} ${B} L${L} ${B} Z` });
    const path = mk("path", { class: "curve", d });
    if (!RM) {
      const len = path.getTotalLength();
      path.style.strokeDasharray = len;
      path.style.strokeDashoffset = len;
      path.getBoundingClientRect();
      path.style.transition = "stroke-dashoffset 1.4s cubic-bezier(.16,1,.3,1)";
      path.style.strokeDashoffset = "0";
    }
    [0, Math.round(maxA / 2), maxA].forEach((a) => { const t = mk("text", { class: "tick", x: x(a), y: H - 8, "text-anchor": a === 0 ? "start" : a === maxA ? "end" : "middle" }); t.textContent = a + " năm"; });
    const age = num(r.car_age);
    if (Number.isFinite(age)) {
      const ap = Math.min(maxA, Math.max(0, age));
      // nội suy giá trên đường cong tại tuổi hiện tại
      let py = prices[0];
      for (let i = 1; i < ages.length; i++) { if (ages[i] >= ap) { const k = (ap - ages[i - 1]) / (ages[i] - ages[i - 1]); py = prices[i - 1] + k * (prices[i] - prices[i - 1]); break; } }
      const cx = x(ap), cy = y(py);
      const c = mk("circle", { class: "pt", cx, cy, r: 7 });
      if (!RM) { c.style.opacity = "0"; c.style.transition = "opacity .4s 1.1s"; requestAnimationFrame(() => { c.style.opacity = "1"; }); }
      const lbl = mk("text", { class: "ptlbl", x: Math.min(cx + 12, R - 90), y: Math.max(cy - 12, 14) });
      lbl.textContent = `Tuổi ${age} · ${fmt(r.predicted_usd)}`;
    }
    mk("text", { class: "tick", x: L, y: 14 }).textContent = "Giá mô hình theo tuổi xe (USD)";
  }

  function wireLanding() {
    splitWords();
    $$("[data-enter]").forEach((b) => b.addEventListener("click", () => enterApp(b.dataset.enter)));
    const nav = $("#ln-nav");
    const onScroll = () => nav && nav.classList.toggle("is-scrolled", window.scrollY > 24);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    // reveal + đếm số khi vào khung nhìn
    const io = new IntersectionObserver((ents) => {
      ents.forEach((en) => {
        if (!en.isIntersecting) return;
        en.target.classList.add("in");
        $$("[data-count]", en.target).forEach((c) => { if (c.dataset.target && !c.dataset.done) { c.dataset.done = "1"; countTo(c, c.dataset.target, Number(c.dataset.digits || 0)); } });
        io.unobserve(en.target);
      });
    }, { threshold: 0.15 });
    $$(".reveal").forEach((el) => io.observe(el));
    // sticky story
    const frames = $$(".story-frame figure");
    const chs = $$(".chapter");
    const io2 = new IntersectionObserver((ents) => {
      ents.forEach((en) => {
        if (!en.isIntersecting) return;
        const k = Number(en.target.dataset.ch);
        chs.forEach((c) => c.classList.toggle("on", c === en.target));
        frames.forEach((f, i) => f.classList.toggle("on", i === k));
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    chs.forEach((c) => io2.observe(c));
    // dải trưng bày trên landing
    const strip = $("#ln-show-strip");
    if (strip) {
      const pick = ["pbi_tong_quan", "pbi_khau_hao", "pbi_classic", "wb_pheu", "eda_q2_cum_hang", "eda_q3_doi_xe", "md_thuc_vs_du", "md_sai_so_phan_khuc"];
      strip.innerHTML = pick.map((id, i) => cardHTML(GALLERY.find((g) => g.id === id), i)).join("");
      const sub = $("#ln-s-sub");
      const cnt = (k) => GALLERY.filter((x) => x.src === k).length;
      if (sub) sub.textContent = `${cnt("pbi")} ảnh Power BI, ${cnt("wb")} hình Workbook và EDA, ${cnt("md")} biểu đồ mô hình. Bấm vào hình để xem cỡ lớn.`;
    }
  }

  // =======================================================================
  // 7b. Form định giá liên kết: hãng → dòng xe → cấu hình hợp lệ (từ ABT V1.0)
  // =======================================================================
  const LINK_FIELDS = [
    { id: "in-type", key: "type", label: "kiểu dáng" },
    { id: "in-drive", key: "drive", label: "dẫn động" },
    { id: "in-fuel", key: "fuel", label: "nhiên liệu" },
    { id: "in-transmission", key: "transmission", label: "hộp số" },
    { id: "in-cylinders", key: "cylinders_num", label: "xi-lanh" },
  ];
  let MP = null;

  function profileOf() {
    if (!MP) return null;
    const mfr = String($("#in-manufacturer")?.value || "").trim().toLowerCase();
    const model = String($("#in-model")?.value || "").trim().toLowerCase();
    return { mfr, model, p: MP.profiles[`${mfr}|${model}`] || null };
  }

  function fillModelList() {
    const dl = $("#model-suggestions");
    const mfr = String($("#in-manufacturer")?.value || "").toLowerCase();
    if (!dl || !MP) return;
    const list = MP.models_by_manufacturer[mfr] || [];
    dl.innerHTML = list.map((m) => `<option value="${esc(m)}">${esc(fmt(MP.profiles[mfr + "|" + m].n))} tin</option>`).join("");
  }

  // keepCurrent: giá trị do mẫu Test thật đặt vào thì giữ nguyên, chỉ khóa các lựa chọn còn lại
  function applyLinkFilter(keepCurrent) {
    const r = profileOf();
    const hint = $("#model-link-hint");
    if (!r) return;
    const changed = [];
    LINK_FIELDS.forEach((f) => {
      const sel = $("#" + f.id);
      if (!sel) return;
      const allowed = r.p ? new Set(r.p[f.key].concat(["unknown", ""])) : null;
      const cur = sel.value;
      $$("option", sel).forEach((o) => {
        const ok = !allowed || allowed.has(o.value) || (keepCurrent && o.value === cur);
        o.disabled = !ok;
        o.hidden = !ok;
      });
      if (allowed && !allowed.has(cur) && !keepCurrent && r.p[f.key].length) {
        sel.value = r.p[f.key][0];
        sel.dispatchEvent(new Event("change", { bubbles: true }));
        changed.push(f.label);
        sel.classList.remove("auto-set");
        void sel.offsetWidth;
        sel.classList.add("auto-set");
      }
    });
    if (hint) {
      if (r.p) {
        const UP = new Set(["bmw", "gmc", "ram", "vw", "mini", "amg", "gt", "hd", "suv"]);
        const name = `${r.mfr} ${r.model}`.split(" ").map((w) => (UP.has(w) ? w.toUpperCase() : w.charAt(0).toUpperCase() + w.slice(1))).join(" ");
        hint.className = "link-hint ok";
        hint.textContent = `Lọc theo ${fmt(r.p.n)} tin ${name} trong dữ liệu · thường gặp đời ${r.p.year[0]}–${r.p.year[1]}` +
          (changed.length ? ` · đã chỉnh ${changed.join(", ")} cho khớp` : "");
        const y = num($("#in-year")?.value);
        if (Number.isFinite(y) && (y < r.p.year[0] - 1 || y > r.p.year[1] + 1)) {
          hint.className = "link-hint warn";
          hint.textContent += ` · năm ${y} hiếm gặp ở dòng này`;
        }
      } else if (r.model) {
        hint.className = "link-hint warn";
        hint.textContent = "Dòng xe này có dưới 20 tin hoặc gõ chưa khớp: không lọc cấu hình, mô hình sẽ dùng mức hãng và kiểu dáng.";
      } else {
        hint.className = "link-hint";
        hint.textContent = "Chọn dòng xe trong danh sách để tự lọc cấu hình hợp lệ.";
      }
    }
  }

  async function initLinkedForm() {
    const mfr = $("#in-manufacturer"), model = $("#in-model");
    if (!mfr || !model) return;
    const lbl = $('label[for="in-model"]');
    if (lbl) lbl.textContent = "Dòng xe (lọc theo hãng)";
    const hint = document.createElement("p");
    hint.id = "model-link-hint";
    hint.className = "link-hint";
    hint.setAttribute("aria-live", "polite");
    const field = model.closest(".field") || model.parentElement;
    field.appendChild(hint);
    model.setAttribute("aria-describedby", "model-link-hint");
    try {
      const r = await fetch("/static/model_profiles.json");
      if (!r.ok) throw new Error("HTTP " + r.status);
      MP = await r.json();
    } catch (e) {
      hint.textContent = "Chưa tải được hồ sơ dòng xe: form không lọc tự động.";
      return;
    }
    // Đổi hãng: chọn dòng phổ biến nhất của hãng mới (tránh BMW + camry), rồi lọc cấu hình
    mfr.addEventListener("change", () => setTimeout(() => {
      fillModelList();
      const list = MP.models_by_manufacturer[String(mfr.value).toLowerCase()] || [];
      const cur = String(model.value).trim().toLowerCase();
      if (!list.includes(cur)) model.value = list[0] || "";
      applyLinkFilter(false);
    }, 0));
    model.addEventListener("change", () => applyLinkFilter(false));
    model.addEventListener("input", () => {
      const r = profileOf();
      if (r && r.p) applyLinkFilter(false);
    });
    $("#in-year")?.addEventListener("change", () => applyLinkFilter(true));
    // Mẫu Test thật / ngẫu nhiên: app.js đặt giá trị không phát sự kiện → bắt lúc kết quả vẽ lại
    const out = $("#anatomy-tbody");
    if (out) new MutationObserver(() => { fillModelList(); applyLinkFilter(true); }).observe(out, { childList: true });
    fillModelList();
    applyLinkFilter(true);
  }

  // =======================================================================
  // 8. Khởi động
  // =======================================================================
  async function init() {
    // Messenger/Facebook gắn ?fbclid=… vào link: xoá khỏi thanh địa chỉ, giữ #studio nếu có
    if (location.search) history.replaceState(null, "", location.pathname + location.hash);
    document.body.classList.add("studio");
    tipEl = document.createElement("div"); tipEl.id = "tip"; tipEl.setAttribute("role", "tooltip"); document.body.appendChild(tipEl);
    toastEl = document.createElement("div"); toastEl.className = "toast"; toastEl.setAttribute("role", "status"); document.body.appendChild(toastEl);
    buildSidebar();
    buildTopbar();
    buildGalleryPanel();
    buildExhibits();
    buildLightbox();
    buildCmdk();
    watchStageTitle();
    wireLanding();
    wirePointerFx();
    initLinkedForm();
    // Trên landing, "Bỏ qua tới nội dung chính" nhảy tới tiêu đề hero (app đang ẩn)
    const skip = $(".skip-link");
    if (skip) skip.addEventListener("click", (e) => {
      if (inApp()) return;
      e.preventDefault();
      const h = $("#ln-title");
      h.tabIndex = -1;
      h.focus();
    });

    // đồng bộ sidebar khi app.js tự đổi chặng/tab (nút Chặng tiếp theo, Alt+→)
    const mo = new MutationObserver(() => syncActive());
    $$(".script-rail .stage-step, .primary-tabs .tab-btn").forEach((b) => mo.observe(b, { attributes: true, attributeFilter: ["class"] }));
    window.addEventListener("resize", () => movePill());
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && document.body.classList.contains("sb-open")) document.body.classList.remove("sb-open");
    });

    if (location.hash === "#studio") enterApp("s1");
    else syncActive();

    try {
      const res = await fetch("/api/bootstrap");
      if (!res.ok) throw new Error("HTTP " + res.status);
      boot = await res.json();
      const meta = boot.analytics && boot.analytics.meta;
      fillMeta(meta, boot.analytics);
      $$(".reveal.in [data-count]").forEach((c) => { if (c.dataset.target && !c.dataset.done) { c.dataset.done = "1"; countTo(c, c.dataset.target, Number(c.dataset.digits || 0)); } });
      const st = $("#sb-status");
      if (st) st.querySelector(".t").textContent = `Checkpoint ${meta && meta.version ? meta.version : ""} · sẵn sàng`;
      loadScenes();
    } catch (e) {
      console.error(e);
      fillMeta(null, null);
      const st = $("#sb-status");
      if (st) { st.classList.add("err"); st.querySelector(".t").textContent = "Mất kết nối máy chủ"; }
      $("#sp-name").textContent = "Chưa kết nối được máy chủ";
      $("#sp-sub").textContent = "Đợi vài giây rồi tải lại trang.";
      toast("Không tải được dữ liệu. Kiểm tra máy chủ rồi tải lại.");
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
