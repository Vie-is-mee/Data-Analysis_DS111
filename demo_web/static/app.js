/* DS111 Nhóm 29 — 7-Stage Presentation Script (0:00–5:00) & Live Checkpoint Valuation
   100% real V1.0 Workbook + Power BI + Test analytics & live saved Exp5 checkpoint inference. */

(() => {
  "use strict";

  const PALETTE = {
    navy: "#143A59",
    navySoft: "rgba(20, 58, 89, 0.14)",
    terracotta: "#B4431E",
    terracottaSoft: "rgba(180, 67, 30, 0.14)",
    green: "#1A7F5A",
    greenSoft: "rgba(26, 127, 90, 0.14)",
    amber: "#C86419",
    slate: "#355070",
    ink: "#18191B",
    inkSec: "#4A4D54",
    muted: "#666A73",
    grid: "#E7E4DC",
    border: "#C8C4B8",
    surface: "#FFFFFF",
    classicShade: "rgba(180, 67, 30, 0.08)",
  };

  const CLUSTER_COLORS = {
    all: PALETTE.navy,
    JP: PALETTE.green,
    US: PALETTE.amber,
    DE: "#2A6F97",
  };

  const CLUSTER_NAMES = {
    all: "Toàn thị trường",
    JP: "Cụm Nhật (JP)",
    US: "Cụm Mỹ (US)",
    DE: "Cụm Đức (DE)",
  };

  const SELLER_NAMES = {
    all: "Tất cả kênh",
    dealer: "Đại lý · Dealer",
    private: "Chính chủ · Private",
  };

  const AGE_STEPS = [10, 15, 20, 23, 26, 27, 30, 35, 45, 60, 76];

  const STAGE_META = {
    1: {
      title: "0:00–0:40 · Workbook: Tiền xử lý dữ liệu",
      cue: "Nhật ký 41 bước xử lý (295.451 → 193.399), minh họa quyết định giữ/loại/biến đổi thuộc tính và truy vết công thức cùng kết quả trước/sau.",
    },
    2: {
      title: "0:40–1:20 · Power BI: Tổng quan thị trường",
      cue: "Tổng quan 193.399 tin rao sạch, phân phối giá và các KPI chuẩn, khám phá thị trường theo Top 10 hãng xe và loại xe (Body Type).",
    },
    3: {
      title: "1:20–2:00 · Power BI: Phân tích người bán (Dealer vs Private)",
      cue: "Thao tác lọc trực tiếp Dealer (giá trung vị 13.500 USD) và Private (7.500 USD) để quan sát khác biệt giá rao, bẫy thiếu tình trạng và cơ cấu dữ liệu.",
    },
    4: {
      title: "2:00–2:50 · Power BI: Q2 — Phân tích cụm hãng (JP · US · DE)",
      cue: "So sánh JP, US, DE; quan sát mối liên hệ tuổi, số dặm với giá; phân biệt rõ tương quan động đổi theo bộ lọc và bảng OLS HC3 tham chiếu cố định.",
    },
    5: {
      title: "2:50–3:40 · Power BI: Q3 — Phân tích đời xe & Classic",
      cue: "Kéo phạm vi tuổi xe lên từ 27 năm trở lên để hiển thị nhóm Classic (tuổi 27–76) và minh họa trực quan hiện tượng đảo dấu tương quan.",
    },
    6: {
      title: "3:40–4:25 · Workbook: Lựa chọn biến & 17 Thực nghiệm",
      cue: "Trình bày Feature Ranking, kiểm định VIF 3 bộ biến cùng cơ sở chọn biến Sheet 06, và đối chiếu đầy đủ 17 cấu hình thực nghiệm Exp0–Exp5.",
    },
    7: {
      title: "4:25–5:00 · Kết quả mô hình dự đoán (Test n = 28.999)",
      cue: "Đối chiếu giá thực tế vs giá dự đoán, 5 thước đo đánh giá chính thức, sai số theo 7 phân khúc giá và chuyển sang Tab 2 thử định giá trực tiếp.",
    },
  };

  const LABELS = {
    condition: {
      new: "Mới (New)",
      "like new": "Như mới (Like new)",
      excellent: "Xuất sắc (Excellent)",
      good: "Tốt (Good)",
      fair: "Trung bình (Fair)",
      salvage: "Hư hỏng / Salvage",
      unknown: "Không khai báo",
    },
    title: {
      clean: "Hợp lệ (Clean)",
      rebuilt: "Phục hồi (Rebuilt)",
      salvage: "Tai nạn (Salvage)",
      lien: "Đang thế chấp (Lien)",
      missing: "Thiếu giấy tờ (Missing)",
      "parts only": "Lấy phụ tùng (Parts only)",
      unknown: "Không khai báo",
    },
    fuel: {
      gas: "Xăng (Gas)",
      diesel: "Dầu (Diesel)",
      hybrid: "Hybrid",
      electric: "Xe điện (Electric)",
      other: "Khác (Other)",
      unknown: "Không khai báo",
    },
    transmission: {
      automatic: "Tự động (Automatic)",
      manual: "Số sàn (Manual)",
      other: "Khác (Other)",
      unknown: "Không khai báo",
    },
    drive: {
      "4wd": "4WD / AWD",
      fwd: "Cầu trước (FWD)",
      rwd: "Cầu sau (RWD)",
      unknown: "Không khai báo",
    },
    type: {
      sedan: "Sedan",
      suv: "SUV",
      pickup: "Bán tải (Pickup)",
      truck: "Xe tải nhẹ (Truck)",
      coupe: "Coupe",
      hatchback: "Hatchback",
      wagon: "Wagon",
      van: "Van",
      "mini-van": "Mini-van",
      convertible: "Mui trần (Convertible)",
      offroad: "Địa hình (Offroad)",
      bus: "Xe khách (Bus)",
      other: "Khác (Other)",
      unknown: "Không khai báo",
    },
    brandShort: {
      toyota: "Toyota",
      honda: "Honda",
      ford: "Ford",
      chevrolet: "Chevrolet",
      bmw: "BMW",
      "mercedes-benz": "Mercedes-Benz",
      audi: "Audi",
      JP: "Cụm JP",
      US: "Cụm US",
      DE: "Cụm DE",
    },
  };

  const ACRONYMS = new Set([
    "gm", "gmc", "bmw", "vw", "ram", "sf", "ny", "nj", "la", "dc", "nc", "sc",
    "us", "uk", "ev", "hd", "gt", "amg", "awd", "fwd", "rwd", "suv",
  ]);

  const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ANIM_MS = REDUCED_MOTION ? 0 : 400;

  const state = {
    boot: null,
    activeTab: "viz",
    activeStage: 1,
    renderedStages: new Set(),
    modelInitialized: false,
    lastPrediction: null,
    lastPayload: null,
    activeSampleMeta: null,
    sensMode: "age",
    charts: {},
    priceDisplayVal: 0,
    priceAnimId: null,
    // Per-stage interactive states
    s1Case: "log_price",
    s1Sheet: "all",
    s2Hist: "usd",
    s2Brand: "count",
    s2Type: "count",
    s3Seller: "all",
    s3Hist: "usd",
    s3View: "condition",
    s4Cluster: "all",
    s4Seller: "all",
    s4Axis: "age",
    s4Ols: "cluster",
    s5AgeIdx: 2, // default 20 years (before Classic)
    s5Seller: "all",
    s5Metric: "spearman",
    s6Left: "ranking",
    s6Right: "rmse",
    s7Scatter: "usd",
    s7Right: "bands",
  };

  // =========================================================================
  // Formatting helpers
  // =========================================================================

  function fmtInt(v) {
    if (v === null || v === undefined || !Number.isFinite(Number(v))) return "0";
    return Math.round(Number(v)).toLocaleString("de-DE").replace("-", "−");
  }

  function fmtUsd(v) {
    if (v === null || v === undefined || !Number.isFinite(Number(v))) return "—";
    return `${fmtInt(v)} USD`;
  }

  function fmtDec(v, digits = 1) {
    if (v === null || v === undefined || !Number.isFinite(Number(v))) return "—";
    const num = Number(v);
    const sign = num < 0 ? "−" : "";
    return (
      sign +
      Math.abs(num).toLocaleString("de-DE", {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      })
    );
  }

  function fmtSignedPct(v, digits = 1) {
    if (v === null || v === undefined || !Number.isFinite(Number(v))) return "—";
    const num = Number(v);
    const sign = num > 0 ? "+" : num < 0 ? "−" : "";
    return `${sign}${fmtDec(Math.abs(num), digits)}%`;
  }

  function fmtSignedUsd(v) {
    if (v === null || v === undefined || !Number.isFinite(Number(v))) return "—";
    const num = Math.round(Number(v));
    const sign = num > 0 ? "+" : num < 0 ? "−" : "";
    return `${sign}${Math.abs(num).toLocaleString("de-DE")} USD`;
  }

  function titleCase(str) {
    if (!str) return "";
    return String(str)
      .split(/\s+/)
      .map((word) =>
        word
          .split("-")
          .map((part) => {
            const lo = part.toLowerCase();
            if (ACRONYMS.has(lo)) return part.toUpperCase();
            return part.charAt(0).toUpperCase() + part.slice(1);
          })
          .join("-")
      )
      .join(" ");
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function yearToEra(year) {
    if (year < 2000) return "Classic";
    if (year <= 2010) return "Old";
    if (year <= 2016) return "Mid";
    return "Modern";
  }

  function baseTooltip() {
    return {
      backgroundColor: PALETTE.surface,
      borderColor: PALETTE.border,
      borderWidth: 1,
      padding: [9, 12],
      textStyle: {
        color: PALETTE.ink,
        fontFamily: "Be Vietnam Pro, sans-serif",
        fontSize: 12,
      },
      extraCssText: "box-shadow: 0 4px 12px rgba(24,25,27,0.08); border-radius: 5px;",
    };
  }

  function ensureChart(id) {
    if (state.charts[id]) return state.charts[id];
    const el = document.getElementById(id);
    if (!el || typeof window.echarts === "undefined") return null;
    const chart = window.echarts.init(el, null, { renderer: "canvas" });
    state.charts[id] = chart;
    return chart;
  }

  function resizeAllCharts() {
    Object.values(state.charts).forEach((ch) => {
      if (ch && !ch.isDisposed()) ch.resize();
    });
  }

  // =========================================================================
  // Top-Level Tabs & 7-Stage Presentation Navigation
  // =========================================================================

  function updateTabIndicator() {
    const activeBtn = document.querySelector(".primary-tabs .tab-btn.is-active");
    const indicator = document.querySelector(".primary-tabs .tab-indicator");
    if (!activeBtn || !indicator) return;
    indicator.style.width = `${activeBtn.offsetWidth}px`;
    indicator.style.transform = `translateX(${activeBtn.offsetLeft}px)`;
  }

  function switchTab(tabKey) {
    if (state.activeTab === tabKey) return;
    state.activeTab = tabKey;

    document.querySelectorAll(".primary-tabs .tab-btn").forEach((btn) => {
      const active = btn.dataset.tab === tabKey;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });

    document.querySelectorAll(".tab-panel").forEach((panel) => {
      const active = panel.id === `panel-${tabKey}`;
      panel.classList.toggle("is-active", active);
      panel.hidden = !active;
    });

    updateTabIndicator();

    requestAnimationFrame(() => {
      if (tabKey === "viz") {
        renderStage(state.activeStage);
      } else if (tabKey === "model") {
        if (!state.modelInitialized && state.boot) {
          state.modelInitialized = true;
          runPrediction();
        }
      }
      resizeAllCharts();
    });
  }

  function switchStage(stageNum) {
    const n = Math.min(7, Math.max(1, Number(stageNum)));
    state.activeStage = n;

    document.querySelectorAll(".script-rail .stage-step").forEach((btn) => {
      const isCur = Number(btn.dataset.stage) === n;
      btn.classList.toggle("is-active", isCur);
      if (isCur) btn.setAttribute("aria-current", "step");
      else btn.removeAttribute("aria-current");
    });

    document.querySelectorAll(".script-stage").forEach((el) => {
      const isCur = el.id === `stage-${n}`;
      el.classList.toggle("is-active", isCur);
      el.hidden = !isCur;
    });

    const meta = STAGE_META[n];
    document.getElementById("stage-main-title").textContent = meta.title;
    document.getElementById("stage-main-cue").textContent = meta.cue;
    document.getElementById("stage-counter").textContent = `Chặng ${n} / 7`;
    document.getElementById("btn-stage-prev").disabled = n === 1;
    document.getElementById("btn-stage-next").textContent = n === 7 ? "Sang Tab Định giá →" : "Chặng tiếp theo →";

    requestAnimationFrame(() => {
      renderStage(n);
      resizeAllCharts();
    });
  }

  function renderStage(n) {
    if (!state.boot) return;
    if (n === 1) {
      renderS1Funnel();
      renderS1Case();
      renderS1Log();
      renderS1Samples();
    } else if (n === 2) {
      renderS2Hist();
      renderS2Brands();
      renderS2Types();
      renderS2Scale();
    } else if (n === 3) {
      renderS3All();
    } else if (n === 4) {
      renderS4Dynamic();
      renderS4Ols();
    } else if (n === 5) {
      renderS5All();
    } else if (n === 6) {
      renderS6Left();
      renderS6Right();
    } else if (n === 7) {
      renderS7Scatter();
      renderS7Right();
      renderIntrinsicTable(document.getElementById("intrinsic-search").value);
    }
    state.renderedStages.add(n);
  }

  // =========================================================================
  // STAGE 1 (0:00–0:40): WORKBOOK — TIỀN XỬ LÝ
  // =========================================================================

  function renderS1Funnel() {
    const chart = ensureChart("chart-s1-funnel");
    if (!chart) return;
    const funnel = state.boot.analytics.funnel;
    const shortStage = [
      "Dữ liệu gốc",
      "Lọc thiếu & số dặm lỗi",
      "Lọc miền giá & tin rác",
      "Gộp trùng VIN (V1.0)",
    ];
    const narrow = chart.getWidth() > 0 && chart.getWidth() < 460;
    const rev = funnel.map((r, i) => ({ ...r, short: shortStage[i] || r.stage })).reverse();

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 10, right: narrow ? 20 : 128, top: 18, bottom: 28, containLabel: true },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const r = rev[params[0].dataIndex];
            return `<strong>${r.stage}</strong><br/>Còn lại: <strong>${fmtInt(r.rows)}</strong> tin (${fmtDec(r.pct, 1)}%)` +
              (r.dropped > 0 ? `<br/>Đã loại ở bước này: <strong style="color:${PALETTE.terracotta}">−${fmtInt(r.dropped)}</strong> tin` : "");
          },
        },
        xAxis: {
          type: "value",
          min: 0,
          max: 300000,
          interval: 100000,
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${Math.round(v / 1000)}k` },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "category",
          data: rev.map((r) => r.short),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
        },
        series: [
          {
            type: "bar",
            barWidth: 28,
            data: rev.map((r, i) => ({
              value: r.rows,
              itemStyle: {
                color: i === 0 ? PALETTE.green : i === 3 ? "#8D99A6" : PALETTE.navy,
                borderRadius: [0, 3, 3, 0],
              },
              label: {
                show: true,
                position: narrow ? "insideRight" : "right",
                distance: 6,
                formatter: narrow ? `${fmtInt(r.rows)}` : `${fmtInt(r.rows)} (${fmtDec(r.pct, 1)}%)`,
                color: narrow ? "#FFFFFF" : i === 0 ? PALETTE.green : PALETTE.ink,
                fontWeight: i === 0 || narrow ? 700 : 500,
                fontSize: 11,
                fontFamily: "JetBrains Mono, monospace",
              },
            })),
          },
        ],
      },
      true
    );
  }

  function renderS1Case() {
    const cases = {
      log_price: {
        decision: "BIẾN ĐỔI & GIỮ (Biến mục tiêu huấn luyện)",
        formula: "log_price = ln(price)   [từ Sheet 04_Features · FormulaStore]",
        before: "Giá gốc (price): Skew = +2,838 · đuôi phải kéo dài đến 150.000 USD",
        after: "ln(price): Skew = −0,290 · gần đối xứng, đổi ngược bằng Binned Duan Smearing",
        note: "Biến mô hình nhân (giảm giá theo % mỗi năm) thành tuyến tính cộng tính, giúp cả OLS/Ridge và LightGBM Huber học ổn định hơn hẳn trên toàn miền giá.",
      },
      car_age: {
        decision: "LOẠI year · GIỮ car_age (và car_age² cho OLS/Ridge)",
        formula: "car_age = max(posting_year − year, 0)  |  car_age_squared = car_age²",
        before: "year & car_age: r = −1,000 · VIF = 123.347 (cộng tuyến hoàn hảo vì posting_year = 2026)",
        after: "Bỏ year, giữ car_age + car_age²: R² OLS đơn tăng từ 6,2% → 30,2% (+24,0 điểm %)",
        note: "Quyết định định lượng từ Sheet 06_Selection: car_age đọc trực tiếp là số năm khấu hao; car_age² nắm độ cong chữ U ở xe cổ cho nhánh tuyến tính.",
      },
      odometer: {
        decision: "LOẠI log_odometer · GIỮ odometer gốc",
        formula: "log_odometer = ln(1 + odometer)   [kiểm định bằng r² và CV 5-fold]",
        before: "odometer gốc: Skew = +0,58 · Pearson r = −0,506 (r² = 25,6% trên train)",
        after: "log_odometer: Skew = −4,77 (lệch trái do 1,6% xe <1.000 mi) · r² tụt còn 10,9%",
        note: "Kiểm chứng CV của TV3 trên train V1.0 xác nhận đưa thêm log_odometer cùng odometer gốc làm CV RMSE tăng +131 USD → loại bỏ dứt khoát.",
      },
      vin_missing: {
        decision: "GỘP TRÙNG VIN (−78.413 tin) & GIỮ MÃ THIẾU condition = unknown",
        formula: "Khóa nhóm vehicle_group_id (VIN) · Cờ condition_missing & cylinders_was_missing",
        before: "Trước gộp VIN: 271.812 tin (đại lý 73,8% do đăng lặp nhiều vùng); 132.938 dòng thiếu tình trạng (đếm ở mốc 287.209 tin)",
        after: "Sau gộp VIN: 193.399 tin (đại lý 63,9%); trong đó 6.316 tin được khôi phục hãng từ title/model",
        note: "Không xóa dòng thiếu tình trạng vì trên ABT V1.0 đại lý bỏ trống 50,6% (giá TV 15.082 USD) vs chính chủ 14,9% (6.000 USD); xóa đi sẽ làm méo nghiêm trọng phân phối thị trường.",
      },
    };
    const c = cases[state.s1Case] || cases.log_price;
    document.getElementById("s1-case-detail").innerHTML = `
      <div><span class="pill-pos">${escapeHtml(c.decision)}</span></div>
      <div class="case-formula mono">${escapeHtml(c.formula)}</div>
      <div class="case-grid">
        <div class="case-kv"><span>Trước xử lý</span><strong>${escapeHtml(c.before)}</strong></div>
        <div class="case-kv"><span>Sau xử lý (kết quả đo)</span><strong>${escapeHtml(c.after)}</strong></div>
      </div>
      <p class="case-note">${escapeHtml(c.note)}</p>
    `;
  }

  function renderS1Log() {
    const logs = state.boot.analytics.workbook_log || [];
    const filtered = state.s1Sheet === "all" ? logs : logs.filter((r) => r.sheet === state.s1Sheet);
    document.getElementById("s1-log-tbody").innerHTML = filtered
      .map((r) => {
        const dropped = r.rows_before - r.rows_after;
        const impactCls = dropped > 1000 ? "pill-neg" : r.impact.includes("+") ? "pill-pos" : "pill-neutral";
        return `
          <tr>
            <td class="num">${r.step}</td>
            <td class="mono">${escapeHtml(r.sheet)}</td>
            <td><strong>${escapeHtml(r.action)}</strong></td>
            <td>${escapeHtml(r.reason)}</td>
            <td class="num">${fmtInt(r.rows_before)} → ${fmtInt(r.rows_after)}</td>
            <td><span class="${impactCls}">${escapeHtml(r.impact)}</span></td>
          </tr>`;
      })
      .join("");
  }

  function renderS1Samples() {
    const rows = state.boot.analytics.workbook_sample_compare || [];
    document.getElementById("s1-sample-tbody").innerHTML = rows
      .map((r) => {
        const beforeParts = [];
        const afterParts = [];
        if (r.changed.includes("manufacturer")) {
          beforeParts.push(`hãng: ${r.mfr_raw}`);
          afterParts.push(`hãng: ${r.mfr_clean}`);
        }
        if (r.changed.includes("condition")) {
          beforeParts.push(`tình trạng: ${r.cond_raw}`);
          afterParts.push(`tình trạng: ${r.cond_clean}`);
        }
        if (r.changed.includes("cylinders")) {
          beforeParts.push(`xi-lanh: ${r.cyl_raw}`);
          afterParts.push(`xi-lanh: ${r.cyl_clean}`);
        }
        if (r.changed.includes("type")) {
          beforeParts.push(`loại: ${r.type_raw}`);
          afterParts.push(`loại: ${r.type_clean}`);
        }
        if (r.changed.includes("drive")) {
          beforeParts.push(`dẫn động: ${r.drive_raw || "(trống)"}`);
          afterParts.push(`dẫn động: ${r.drive_clean || "unknown"}`);
        }
        if (!beforeParts.length) {
          beforeParts.push(`giá: ${r.price_raw}`);
          afterParts.push(`tuổi: ${r.car_age} · ln=${fmtDec(r.log_price, 2)}`);
        } else {
          afterParts.push(`tuổi ${r.car_age} · ln=${fmtDec(r.log_price, 2)}`);
        }
        return `
          <tr>
            <td><strong class="mono">${escapeHtml(r.listing_id)}</strong><br/><span style="color:var(--ink-muted);font-size:0.75rem">${escapeHtml(r.changed)}</span></td>
            <td>${escapeHtml(beforeParts.join(" · "))}</td>
            <td><strong style="color:var(--accent-navy)">${escapeHtml(afterParts.join(" · "))}</strong></td>
          </tr>`;
      })
      .join("");
  }

  // =========================================================================
  // STAGE 2 (0:40–1:20): POWER BI — TỔNG QUAN THỊ TRƯỜNG
  // =========================================================================

  function renderHistogramOn(chartId, sliceKey, histMode, subId) {
    const chart = ensureChart(chartId);
    if (!chart) return;
    const s = state.boot.analytics.slices[sliceKey] || state.boot.analytics.slices["all|all"];
    const bins = state.boot.analytics.hist_bins;
    const isUsd = histMode === "usd";
    const labels = isUsd ? bins.usd_labels : bins.log_labels;
    const counts = isUsd ? s.usd_counts : s.log_counts;
    const [cl, sel] = sliceKey.split("|");
    const barColor = sel === "private" ? PALETTE.terracotta : CLUSTER_COLORS[cl] || PALETTE.navy;

    if (subId) {
      const subEl = document.getElementById(subId);
      if (subEl) {
        subEl.textContent = isUsd
          ? `Phân phối giá đến 75.000 USD (${SELLER_NAMES[sel]}): trung vị ${fmtUsd(s.median_price)}, độ lệch phải Skew = ${fmtDec(s.skew_price, 2)}.`
          : `Thang ln(giá) (${SELLER_NAMES[sel]}): phân phối cân đối gần chuẩn (Skew giảm còn ${fmtDec(s.skew_log, 3)}).`;
      }
    }

    let medIdx = 0;
    if (isUsd) {
      medIdx = Math.min(29, Math.max(0, Math.floor((s.median_price || 0) / 2500)));
    } else {
      const logMin = Math.log(500);
      const logMax = Math.log(150000);
      const frac = (Math.log(Math.max(500, s.median_price || 500)) - logMin) / (logMax - logMin);
      medIdx = Math.min(29, Math.max(0, Math.floor(frac * 30)));
    }
    const medAlign = medIdx < 5 ? "left" : medIdx > 24 ? "right" : "center";

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 54, right: 20, top: 44, bottom: 52 },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const p = params[0];
            if (!p) return "";
            return `Khoảng giá: <strong>${p.name}</strong><br/>Số tin: <strong style="color:${barColor}">${fmtInt(p.value)}</strong>`;
          },
        },
        xAxis: {
          type: "category",
          data: labels,
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", interval: 4, rotate: 22 },
        },
        yAxis: {
          type: "value",
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: {
            color: PALETTE.inkSec,
            fontSize: 11,
            fontFamily: "JetBrains Mono, monospace",
            formatter: (v) => (v >= 1000 ? `${(v / 1000).toFixed(v % 1000 === 0 ? 0 : 1)}k` : `${v}`),
          },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series: [
          {
            name: "Số tin",
            type: "bar",
            barCategoryGap: "14%",
            data: counts,
            itemStyle: { color: barColor, borderRadius: [2, 2, 0, 0], opacity: 0.88 },
            markLine: {
              silent: true,
              symbol: ["none", "none"],
              lineStyle: { color: PALETTE.terracotta, width: 1.8, type: "dashed" },
              label: {
                show: true,
                position: "end",
                rotate: 0,
                distance: 8,
                align: medAlign,
                formatter: `Trung vị ${fmtInt(s.median_price)} USD`,
                color: PALETTE.terracotta,
                backgroundColor: "#FFFFFF",
                borderColor: "#E4B5A6",
                borderWidth: 1,
                borderRadius: 3,
                padding: [3, 7],
                fontSize: 11,
                fontWeight: 600,
                fontFamily: "Be Vietnam Pro, sans-serif",
              },
              data: [{ xAxis: medIdx }],
            },
          },
        ],
      },
      true
    );
  }

  function renderS2Hist() {
    renderHistogramOn("chart-s2-hist", "all|all", state.s2Hist, "sub-s2-hist");
  }

  function renderS2Brands() {
    const chart = ensureChart("chart-s2-brands");
    if (!chart) return;
    const isCount = state.s2Brand === "count";
    const rows = state.boot.analytics.market_breakdowns.all.top_brands
      .slice()
      .sort((a, b) => (isCount ? a.n - b.n : a.median_price - b.median_price));

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 10, right: 64, top: 14, bottom: 28, containLabel: true },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (p) => {
            const r = rows[p[0].dataIndex];
            return `<strong>${titleCase(r.name)}</strong><br/>
              Số tin: <strong>${fmtInt(r.n)}</strong><br/>
              Giá trung vị: <strong style="color:${PALETTE.navy}">${fmtUsd(r.median_price)}</strong><br/>
              Tuổi trung vị: <strong>${fmtDec(r.median_age, 1)} năm</strong>`;
          },
        },
        xAxis: {
          type: "value",
          axisLabel: {
            color: PALETTE.inkSec,
            fontSize: 11,
            fontFamily: "JetBrains Mono, monospace",
            formatter: (v) => (v >= 1000 ? `${Math.round(v / 1000)}k` : `${v}`),
          },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "category",
          data: rows.map((r) => titleCase(r.name)),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
        },
        series: [
          {
            type: "bar",
            barWidth: 18,
            data: rows.map((r) => ({
              value: isCount ? r.n : r.median_price,
              itemStyle: {
                color: isCount ? PALETTE.navy : PALETTE.green,
                borderRadius: [0, 3, 3, 0],
              },
              label: {
                show: true,
                position: "right",
                formatter: isCount ? fmtInt(r.n) : `${fmtInt(r.median_price)}`,
                color: PALETTE.inkSec,
                fontSize: 11,
                fontFamily: "JetBrains Mono, monospace",
              },
            })),
          },
        ],
      },
      true
    );
  }

  function renderS2Types() {
    const chart = ensureChart("chart-s2-types");
    if (!chart) return;
    const isCount = state.s2Type === "count";
    const rows = state.boot.analytics.market_breakdowns.all.body_types
      .slice(0, 10)
      .sort((a, b) => (isCount ? a.n - b.n : a.median_price - b.median_price));

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 10, right: 64, top: 14, bottom: 28, containLabel: true },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (p) => {
            const r = rows[p[0].dataIndex];
            return `<strong>${LABELS.type[r.type] || titleCase(r.type)}</strong><br/>
              Số tin: <strong>${fmtInt(r.n)}</strong> (${fmtDec(r.pct, 1)}%)<br/>
              Giá trung vị: <strong style="color:${PALETTE.navy}">${fmtUsd(r.median_price)}</strong><br/>
              Tuổi trung vị: <strong>${fmtDec(r.median_age, 1)} năm</strong>`;
          },
        },
        xAxis: {
          type: "value",
          axisLabel: {
            color: PALETTE.inkSec,
            fontSize: 11,
            fontFamily: "JetBrains Mono, monospace",
            formatter: (v) => (v >= 1000 ? `${Math.round(v / 1000)}k` : `${v}`),
          },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "category",
          data: rows.map((r) => LABELS.type[r.type] || titleCase(r.type)),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
        },
        series: [
          {
            type: "bar",
            barWidth: 18,
            data: rows.map((r) => ({
              value: isCount ? r.n : r.median_price,
              itemStyle: {
                color: isCount ? PALETTE.slate : PALETTE.amber,
                borderRadius: [0, 3, 3, 0],
              },
              label: {
                show: true,
                position: "right",
                formatter: isCount ? fmtInt(r.n) : `${fmtInt(r.median_price)}`,
                color: PALETTE.inkSec,
                fontSize: 11,
                fontFamily: "JetBrains Mono, monospace",
              },
            })),
          },
        ],
      },
      true
    );
  }

  function renderS2Scale() {
    const chart = ensureChart("chart-s2-scale");
    if (!chart) return;
    const sc = state.boot.analytics.q1b.common_scale.slice().reverse();
    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 10, right: 58, top: 18, bottom: 28, containLabel: true },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (p) => {
            const row = sc[p[0].dataIndex];
            return `<strong>${row.feature}</strong><br/>Chỉ số ${row.metric}: <strong>${fmtDec(row.pct, 2)}%</strong> phương sai ln(giá)`;
          },
        },
        xAxis: {
          type: "value",
          min: 0,
          max: 30,
          interval: 10,
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${v}%` },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "category",
          data: sc.map((r) => `${r.feature} (${r.metric})`),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
        },
        series: [
          {
            type: "bar",
            barWidth: 24,
            data: sc.map((r) => ({
              value: r.pct,
              itemStyle: { color: r.metric === "η²" ? PALETTE.navy : PALETTE.green, borderRadius: [0, 3, 3, 0] },
              label: {
                show: true,
                position: "right",
                formatter: `${fmtDec(r.pct, 2)}%`,
                color: PALETTE.ink,
                fontWeight: 600,
                fontSize: 11,
                fontFamily: "JetBrains Mono, monospace",
              },
            })),
          },
        ],
      },
      true
    );
  }

  // =========================================================================
  // STAGE 3 (1:20–2:00): POWER BI — PHÂN TÍCH NGƯỜI BÁN
  // =========================================================================

  function renderS3All() {
    const sel = state.s3Seller;
    const s = state.boot.analytics.slices[`all|${sel}`];
    document.getElementById("s3-active-summary").textContent =
      sel === "all"
        ? "Đang xem: Toàn thị trường · 63,9% Đại lý"
        : sel === "dealer"
        ? `Đang lọc: Dealer · ${fmtInt(s.n)} tin · Trung vị ${fmtUsd(s.median_price)} · 100,0% Đại lý`
        : `Đang lọc: Private · ${fmtInt(s.n)} tin · Trung vị ${fmtUsd(s.median_price)} · 0,0% Đại lý`;

    document.getElementById("card-seller-dealer").classList.toggle("is-highlighted", sel === "dealer");
    document.getElementById("card-seller-private").classList.toggle("is-highlighted-private", sel === "private");

    renderHistogramOn("chart-s3-hist", `all|${sel}`, state.s3Hist, "sub-s3-hist");
    renderS3Struct();
  }

  function renderS3Struct() {
    const chart = ensureChart("chart-s3-struct");
    if (!chart) return;
    const view = state.s3View;
    const subEl = document.getElementById("sub-s3-struct");
    const narrow = chart.getWidth() > 0 && chart.getWidth() < 460;
    const dOp = state.s3Seller === "private" ? 0.38 : 1;
    const pOp = state.s3Seller === "dealer" ? 0.38 : 1;

    if (view === "condition") {
      const cm = state.boot.analytics.q1b.condition_medians;
      subEl.textContent =
        "Bẫy dữ liệu thiếu trên ABT V1.0 (Cramér's V = 0,353): Dealer bỏ trống tình trạng 50,6% (giá TV 15.082 USD) vs Private 14,9% (6.000 USD).";
      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 52, right: 16, top: 38, bottom: 48 },
          legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            axisPointer: { type: "shadow" },
            formatter: (params) => {
              const row = cm[params[0].dataIndex];
              return `<strong>${LABELS.condition[row.condition] || row.condition}</strong> (n=${fmtInt(row.n)})<br/>
                Đại lý: <strong style="color:${PALETTE.navy}">${fmtUsd(row.median_dealer)}</strong><br/>
                Chính chủ: <strong style="color:${PALETTE.terracotta}">${fmtUsd(row.median_private)}</strong>`;
            },
          },
          xAxis: {
            type: "category",
            data: cm.map((c) => (c.condition === "unknown" ? "Không khai báo ★" : c.condition)),
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif", interval: 0, rotate: narrow ? 28 : 14 },
          },
          yAxis: {
            type: "value",
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${Math.round(v / 1000)}k` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          series: [
            {
              name: "Dealer (Đại lý)",
              type: "bar",
              barMaxWidth: 20,
              data: cm.map((c) => c.median_dealer),
              itemStyle: { color: PALETTE.navy, opacity: dOp, borderRadius: [2, 2, 0, 0] },
            },
            {
              name: "Private (Chính chủ)",
              type: "bar",
              barMaxWidth: 20,
              data: cm.map((c) => c.median_private),
              itemStyle: { color: PALETTE.terracotta, opacity: pOp, borderRadius: [2, 2, 0, 0] },
            },
          ],
        },
        true
      );
      return;
    }

    if (view === "era") {
      const dEra = state.boot.analytics.market_breakdowns.dealer.era_mix;
      const pEra = state.boot.analytics.market_breakdowns.private.era_mix;
      subEl.textContent =
        "Dealer tập trung ở xe đời mới Modern (46,2%) trong khi Private tập trung mạnh ở nhóm xe Old + Classic (32,8% + 15,0% = 47,8%).";
      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 48, right: 16, top: 38, bottom: 38 },
          legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            axisPointer: { type: "shadow" },
            formatter: (params) => {
              const idx = params[0].dataIndex;
              return `<strong>Đời xe ${dEra[idx].era}</strong><br/>
                Dealer: <strong style="color:${PALETTE.navy}">${fmtDec(dEra[idx].pct, 1)}%</strong> (${fmtInt(dEra[idx].n)} tin · TV ${fmtUsd(dEra[idx].median_price)})<br/>
                Private: <strong style="color:${PALETTE.terracotta}">${fmtDec(pEra[idx].pct, 1)}%</strong> (${fmtInt(pEra[idx].n)} tin · TV ${fmtUsd(pEra[idx].median_price)})`;
            },
          },
          xAxis: {
            type: "category",
            data: ["Modern (≥2017)", "Mid (2011–16)", "Old (2000–10)", "Classic (<2000)"],
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
          },
          yAxis: {
            type: "value",
            max: 60,
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${v}%` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          series: [
            {
              name: "Dealer (Đại lý)",
              type: "bar",
              barMaxWidth: 28,
              data: dEra.map((e) => e.pct),
              itemStyle: { color: PALETTE.navy, opacity: dOp, borderRadius: [2, 2, 0, 0] },
              label: { show: true, position: "top", formatter: (p) => `${fmtDec(p.value, 1)}%`, color: PALETTE.navy, fontSize: 10.5, fontFamily: "JetBrains Mono, monospace" },
            },
            {
              name: "Private (Chính chủ)",
              type: "bar",
              barMaxWidth: 28,
              data: pEra.map((e) => e.pct),
              itemStyle: { color: PALETTE.terracotta, opacity: pOp, borderRadius: [2, 2, 0, 0] },
              label: { show: true, position: "top", formatter: (p) => `${fmtDec(p.value, 1)}%`, color: PALETTE.terracotta, fontSize: 10.5, fontFamily: "JetBrains Mono, monospace" },
            },
          ],
        },
        true
      );
      return;
    }

    // Body type share comparison
    const dTypes = Object.fromEntries(state.boot.analytics.market_breakdowns.dealer.body_types.map((t) => [t.type, t]));
    const pTypes = Object.fromEntries(state.boot.analytics.market_breakdowns.private.body_types.map((t) => [t.type, t]));
    const cats = ["suv", "sedan", "pickup", "truck", "coupe", "hatchback", "van"];
    subEl.textContent = "Cơ cấu loại xe theo kênh: Dealer dẫn đầu rõ ở phân khúc SUV (33,9% vs 27,0% ở Private), trong khi Private có tỷ trọng xe chưa rõ loại, coupe và bán tải nhỉnh hơn.";
    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 48, right: 16, top: 38, bottom: 38 },
        legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const k = cats[params[0].dataIndex];
            const d = dTypes[k] || { pct: 0, median_price: 0 };
            const p = pTypes[k] || { pct: 0, median_price: 0 };
            return `<strong>${LABELS.type[k] || k}</strong><br/>
              Dealer: <strong style="color:${PALETTE.navy}">${fmtDec(d.pct, 1)}%</strong> (giá TV ${fmtUsd(d.median_price)})<br/>
              Private: <strong style="color:${PALETTE.terracotta}">${fmtDec(p.pct, 1)}%</strong> (giá TV ${fmtUsd(p.median_price)})`;
          },
        },
        xAxis: {
          type: "category",
          data: cats.map((k) => LABELS.type[k]?.split(" (")[0] || titleCase(k)),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: { color: PALETTE.ink, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
        },
        yAxis: {
          type: "value",
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${v}%` },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series: [
          {
            name: "Dealer (Đại lý)",
            type: "bar",
            barMaxWidth: 22,
            data: cats.map((k) => (dTypes[k] ? dTypes[k].pct : 0)),
            itemStyle: { color: PALETTE.navy, opacity: dOp, borderRadius: [2, 2, 0, 0] },
          },
          {
            name: "Private (Chính chủ)",
            type: "bar",
            barMaxWidth: 22,
            data: cats.map((k) => (pTypes[k] ? pTypes[k].pct : 0)),
            itemStyle: { color: PALETTE.terracotta, opacity: pOp, borderRadius: [2, 2, 0, 0] },
          },
        ],
      },
      true
    );
  }

  // =========================================================================
  // STAGE 4 (2:00–2:50): POWER BI — Q2 CỤM HÃNG (ĐỘNG vs OLS TĨNH)
  // =========================================================================

  function renderS4Dynamic() {
    const cl = state.s4Cluster;
    const sel = state.s4Seller;
    const dyn = state.boot.analytics.q2_dynamic[`${cl}|${sel}`] || state.boot.analytics.q2_dynamic["all|all"];

    document.getElementById("s4-dyn-n").textContent = `${fmtInt(dyn.n_1_20)} tin (${fmtUsd(dyn.median_price_1_20)})`;
    document.getElementById("s4-dyn-age-corr").innerHTML = `<span class="dyn-pair">r = ${fmtDec(dyn.pearson_age, 3)}</span> · <span class="dyn-pair">ρ = ${fmtDec(dyn.spearman_age, 3)}</span>`;
    document.getElementById("s4-dyn-odo-corr").innerHTML = `<span class="dyn-pair">r = ${fmtDec(dyn.pearson_odo, 3)}</span> · <span class="dyn-pair">ρ = ${fmtDec(dyn.spearman_odo, 3)}</span>`;

    const chart = ensureChart("chart-s4-dynamic");
    if (!chart) return;
    const isAge = state.s4Axis === "age";
    const clList = cl === "all" ? ["JP", "US", "DE"] : [cl, "all"];

    if (isAge) {
      const selCurves = state.boot.analytics.age_curves[sel] || state.boot.analytics.age_curves.all;
      const series = clList.map((k) => {
        const c = selCurves[k];
        const pts = [];
        for (let i = 0; i < c.age.length; i++) {
          if (c.age[i] >= 1 && c.age[i] <= 20) pts.push([c.age[i], c.median[i], c.n[i]]);
        }
        const isRef = k === "all" && cl !== "all";
        return {
          name: CLUSTER_NAMES[k],
          type: "line",
          smooth: 0.25,
          symbolSize: 5,
          data: pts,
          lineStyle: { color: isRef ? "#9A968A" : CLUSTER_COLORS[k], width: isRef ? 1.6 : 2.4, type: isRef ? "dashed" : "solid" },
          itemStyle: { color: isRef ? "#9A968A" : CLUSTER_COLORS[k] },
        };
      });

      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 56, right: 18, top: 38, bottom: 42 },
          legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            formatter: (params) => {
              if (!params.length) return "";
              const age = params[0].data[0];
              return `<strong>Tuổi ${age} năm</strong> (${SELLER_NAMES[sel]})<br/>` +
                params.map((p) => `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${p.color};margin-right:6px;"></span>${p.seriesName}: <strong>${fmtUsd(p.data[1])}</strong> <span style="color:${PALETTE.muted}">(n=${fmtInt(p.data[2])})</span>`).join("<br/>");
            },
          },
          xAxis: {
            type: "value",
            min: 1,
            max: 20,
            name: "Tuổi xe (năm)",
            nameLocation: "middle",
            nameGap: 25,
            nameTextStyle: { color: PALETTE.muted, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace" },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          yAxis: {
            type: "value",
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${Math.round(v / 1000)}k` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          series,
        },
        true
      );
      return;
    }

    // By Odometer curve comparing clusters dynamically
    const bins = state.boot.analytics.q2_dynamic["all|all"].odo_curve.map((b) => b.bin);
    const series = clList.map((k) => {
      const curve = state.boot.analytics.q2_dynamic[`${k}|${sel}`].odo_curve;
      const isRef = k === "all" && cl !== "all";
      return {
        name: CLUSTER_NAMES[k],
        type: "line",
        smooth: 0.25,
        symbolSize: 5,
        data: curve.map((b) => b.median),
        lineStyle: { color: isRef ? "#9A968A" : CLUSTER_COLORS[k], width: isRef ? 1.6 : 2.4, type: isRef ? "dashed" : "solid" },
        itemStyle: { color: isRef ? "#9A968A" : CLUSTER_COLORS[k] },
      };
    });

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 56, right: 18, top: 38, bottom: 48 },
        legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          formatter: (params) => {
            if (!params.length) return "";
            const bin = params[0].name;
            return `<strong>Số dặm ${bin} miles</strong> (${SELLER_NAMES[sel]})<br/>` +
              params.filter((p) => p.value != null).map((p) => `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${p.color};margin-right:6px;"></span>${p.seriesName}: <strong>${fmtUsd(p.value)}</strong>`).join("<br/>");
          },
        },
        xAxis: {
          type: "category",
          data: bins,
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: { color: PALETTE.inkSec, fontSize: 10.5, fontFamily: "JetBrains Mono, monospace", rotate: 22 },
        },
        yAxis: {
          type: "value",
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${Math.round(v / 1000)}k` },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series,
      },
      true
    );
  }

  function renderS4Ols() {
    const chart = ensureChart("chart-s4-ols");
    if (!chart) return;

    const isCluster = state.s4Ols === "cluster";
    const narrow = chart.getWidth() > 0 && chart.getWidth() < 460;
    const rows = (isCluster ? state.boot.analytics.q2_clusters : state.boot.analytics.q2_brands).slice().reverse();
    const cats = rows.map((r) => LABELS.brandShort[r.group] || titleCase(r.group));

    function makeWhiskerSeries(name, xIdx, yIdx, dataArr, colorFn) {
      return {
        name,
        type: "custom",
        xAxisIndex: xIdx,
        yAxisIndex: yIdx,
        renderItem: (params, api) => {
          const y = api.coord([0, api.value(0)])[1];
          const xLo = api.coord([api.value(1), api.value(0)])[0];
          const xMid = api.coord([api.value(2), api.value(0)])[0];
          const xHi = api.coord([api.value(3), api.value(0)])[0];
          const col = colorFn(params.dataIndex);
          const cap = 4;
          return {
            type: "group",
            children: [
              { type: "line", shape: { x1: xLo, y1: y, x2: xHi, y2: y }, style: { stroke: col, lineWidth: 2 } },
              { type: "line", shape: { x1: xLo, y1: y - cap, x2: xLo, y2: y + cap }, style: { stroke: col, lineWidth: 1.6 } },
              { type: "line", shape: { x1: xHi, y1: y - cap, x2: xHi, y2: y + cap }, style: { stroke: col, lineWidth: 1.6 } },
              { type: "circle", shape: { cx: xMid, cy: y, r: 4.5 }, style: { fill: col, stroke: "#FFFFFF", lineWidth: 1.5 } },
              {
                type: "text",
                style: {
                  text: `${fmtDec(api.value(2), 2)}%`,
                  x: xMid,
                  y: y - 14,
                  textAlign: "center",
                  textVerticalAlign: "bottom",
                  fill: PALETTE.ink,
                  stroke: "#FFFFFF",
                  lineWidth: 3,
                  font: "600 11px 'JetBrains Mono', monospace",
                },
              },
            ],
          };
        },
        data: dataArr,
      };
    }

    const colorForRow = (idx) => {
      const g = rows[idx].group;
      if (g === "JP" || g === "toyota" || g === "honda") return PALETTE.green;
      if (g === "DE" || g === "bmw" || g === "mercedes-benz" || g === "audi") return PALETTE.slate;
      return PALETTE.amber;
    };

    const yearData = rows.map((r, i) => [i, r.year_lo, r.pct_year, r.year_hi, r.n]);
    const mileData = rows.map((r, i) => [i, r.m_lo, r.pct_10k, r.m_hi, r.n]);

    const titles = narrow
      ? [
          { text: "Giảm theo tuổi (%/năm)", left: "center", top: 4, textStyle: { fontSize: 12, fontWeight: 600, color: PALETTE.inkSec, fontFamily: "Be Vietnam Pro, sans-serif" } },
          { text: "Giảm theo số dặm (%/10.000 dặm)", left: "center", top: "52%", textStyle: { fontSize: 12, fontWeight: 600, color: PALETTE.inkSec, fontFamily: "Be Vietnam Pro, sans-serif" } },
        ]
      : [
          { text: "Giảm theo tuổi (%/năm)", left: "30%", top: 4, textAlign: "center", textStyle: { fontSize: 12, fontWeight: 600, color: PALETTE.inkSec, fontFamily: "Be Vietnam Pro, sans-serif" } },
          { text: "Giảm theo số dặm (%/10.000 dặm)", left: "77%", top: 4, textAlign: "center", textStyle: { fontSize: 12, fontWeight: 600, color: PALETTE.inkSec, fontFamily: "Be Vietnam Pro, sans-serif" } },
        ];

    const grids = narrow
      ? [
          { left: 96, right: 20, top: 32, height: "37%" },
          { left: 96, right: 20, top: "59%", height: "35%" },
        ]
      : [
          { left: 102, right: "54%", top: 38, bottom: 34 },
          { left: "56%", right: 22, top: 38, bottom: 34 },
        ];

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        title: titles,
        grid: grids,
        tooltip: {
          ...baseTooltip(),
          trigger: "item",
          formatter: (p) => {
            const r = rows[p.data[0]];
            const lbl = LABELS.brandShort[r.group] || titleCase(r.group);
            return `<strong>${lbl}</strong> (OLS HC3 tĩnh · n = ${fmtInt(r.n)} · tuổi 1–20)<br/>
              Theo tuổi: <strong>${fmtDec(r.pct_year, 2)}%/năm</strong> (KTC 95%: ${fmtDec(r.year_lo, 2)}% đến ${fmtDec(r.year_hi, 2)}%)<br/>
              Theo số dặm: <strong>${fmtDec(r.pct_10k, 2)}%/10k dặm</strong> (KTC 95%: ${fmtDec(r.m_lo, 2)}% đến ${fmtDec(r.m_hi, 2)}%)`;
          },
        },
        xAxis: [
          {
            gridIndex: 0,
            type: "value",
            min: isCluster ? -9 : -10,
            max: isCluster ? -5 : -4,
            interval: isCluster ? 1 : 2,
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${fmtDec(v, 0)}%` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          {
            gridIndex: 1,
            type: "value",
            min: isCluster ? -8 : -10,
            max: isCluster ? -2 : 0,
            interval: 2,
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${fmtDec(v, 0)}%` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
        ],
        yAxis: [
          {
            gridIndex: 0,
            type: "category",
            data: cats,
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisTick: { show: false },
            axisLabel: { color: PALETTE.ink, fontSize: 11, fontWeight: 600, fontFamily: "Be Vietnam Pro, sans-serif" },
          },
          {
            gridIndex: 1,
            type: "category",
            data: cats,
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisTick: { show: false },
            axisLabel: { show: narrow, color: PALETTE.ink, fontSize: 11, fontWeight: 600, fontFamily: "Be Vietnam Pro, sans-serif" },
          },
        ],
        series: [
          makeWhiskerSeries("Theo tuổi", 0, 0, yearData, colorForRow),
          makeWhiskerSeries("Theo số dặm", 1, 1, mileData, colorForRow),
        ],
      },
      true
    );
  }

  // =========================================================================
  // STAGE 5 (2:50–3:40): POWER BI — Q3 ĐỜI XE & CLASSIC FLIP
  // =========================================================================

  function renderS5All() {
    const maxAge = AGE_STEPS[state.s5AgeIdx] || 20;
    const isClassicOpen = maxAge >= 27;
    const win = state.boot.analytics.q3_age_windows[String(maxAge)] || state.boot.analytics.q3_age_windows["20"];

    const sliderEl = document.getElementById("s5-age-slider");
    sliderEl.value = String(state.s5AgeIdx);
    sliderEl.setAttribute("aria-valuetext", `0 đến ${maxAge} năm`);
    document.getElementById("s5-max-age-lbl").textContent = String(maxAge);
    document.getElementById("s5-age-badge").textContent = isClassicOpen
      ? `0 – ${maxAge} năm (Đã mở Classic)`
      : `0 – ${maxAge} năm (Chưa gồm Classic)`;

    document.querySelectorAll("#s5-age-presets .chip").forEach((c) => {
      c.classList.toggle("is-active", Number(c.dataset.idx) === state.s5AgeIdx);
    });

    const banner = document.getElementById("s5-classic-status");
    banner.classList.toggle("is-open", isClassicOpen);
    document.getElementById("s5-stat-total").textContent = fmtInt(win.n_total);
    document.getElementById("s5-stat-classic-n").textContent = fmtInt(win.n_classic);
    document.getElementById("s5-stat-corr-all").textContent = fmtDec(win.spearman_all, 3);

    if (isClassicOpen) {
      document.getElementById("s5-classic-title").textContent =
        maxAge === 27
          ? "Vừa chạm ngưỡng Classic (tuổi 27): bắt đầu xuất hiện 1.457 xe Classic — kéo tiếp lên 35–76 để thấy đảo dấu rõ!"
          : `Đã mở nhóm Classic (tuổi 27–${maxAge}): đường giá bật chữ U và tương quan đảo chiều dương!`;
      document.getElementById("s5-classic-desc").textContent =
        `Đang hiển thị ${fmtInt(win.n_classic)} xe Classic (giá trung vị ${fmtUsd(win.classic_median)}). Trên toàn nhóm Classic (27–76 năm), tương quan tuổi ↔ ln(giá) đảo chiều dương rõ rệt: Spearman +0,427 · Pearson +0,431.`;
      document.getElementById("s5-stat-corr-classic").textContent =
        win.spearman_classic !== null
          ? `+${fmtDec(win.spearman_classic, 3)}`
          : "Cần ≥ 2 năm tuổi";
    } else {
      document.getElementById("s5-classic-title").textContent =
        `Đang ở cửa sổ 0–${maxAge} năm: nhóm Classic (tuổi 27–76) chưa xuất hiện`;
      document.getElementById("s5-classic-desc").textContent =
        "Classic có tuổi từ 27 đến 76. Trên trang web này, kéo thanh trượt tới 27 trở lên (hoặc bấm “Mở Classic ≥27”) để thấy đảo dấu; trên Power BI, khối Q3 luôn hiện đủ 4 đời xe.";
      document.getElementById("s5-stat-corr-classic").textContent = "Chưa mở";
    }

    renderS5Curve(maxAge, isClassicOpen);
    renderS5Eras(isClassicOpen);
  }

  function renderS5Curve(maxAge, isClassicOpen) {
    const chart = ensureChart("chart-s5-curve");
    if (!chart) return;
    const selCurves = state.boot.analytics.age_curves[state.s5Seller] || state.boot.analytics.age_curves.all;
    const narrow = chart.getWidth() > 0 && chart.getWidth() < 460;

    const series = ["JP", "US", "DE", "all"].map((cl, idx) => {
      const c = selCurves[cl];
      const pts = [];
      for (let i = 0; i < c.age.length; i++) {
        if (c.age[i] >= 0 && c.age[i] <= maxAge) pts.push([c.age[i], c.median[i], c.n[i]]);
      }
      return {
        name: CLUSTER_NAMES[cl],
        type: "line",
        smooth: 0.25,
        showSymbol: maxAge <= 26,
        symbolSize: 5,
        data: pts,
        lineStyle: { color: CLUSTER_COLORS[cl], width: cl === "all" ? 2.6 : 2.1 },
        itemStyle: { color: CLUSTER_COLORS[cl] },
        markArea:
          isClassicOpen && idx === 0
            ? {
                silent: true,
                itemStyle: { color: PALETTE.classicShade },
                label: {
                  show: true,
                  position: "insideTopRight",
                  color: PALETTE.terracotta,
                  fontSize: 11,
                  fontWeight: 600,
                  fontFamily: "Be Vietnam Pro, sans-serif",
                  padding: [6, 8],
                },
                data: [[{ name: "Xe cổ Classic (≥27 năm)", xAxis: 27 }, { xAxis: maxAge }]],
              }
            : undefined,
      };
    });

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 58, right: 20, top: narrow ? 52 : 38, bottom: 44 },
        legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          formatter: (params) => {
            if (!params.length) return "";
            const age = params[0].data[0];
            return `<strong>Tuổi ${age} năm</strong> (đời ${2026 - age})<br/>` +
              params.map((p) => `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${p.color};margin-right:6px;"></span>${p.seriesName}: <strong>${fmtUsd(p.data[1])}</strong> <span style="color:${PALETTE.muted}">(n=${fmtInt(p.data[2])})</span>`).join("<br/>");
          },
        },
        xAxis: {
          type: "value",
          min: 0,
          max: maxAge,
          name: "Tuổi xe (năm)",
          nameLocation: "middle",
          nameGap: 26,
          nameTextStyle: { color: PALETTE.muted, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace" },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "value",
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => (v >= 1000 ? `${Math.round(v / 1000)}k` : `${v}`) },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series,
      },
      true
    );
  }

  function renderS5Eras(isClassicOpen) {
    const chart = ensureChart("chart-s5-eras");
    if (!chart) return;
    const isSpearman = state.s5Metric === "spearman";
    const narrowEra = chart.getWidth() > 0 && chart.getWidth() < 460;
    // Chronological order: Modern -> Mid -> Old -> Classic so viewer reads depreciation fading then flipping positive!
    const eras = state.boot.analytics.q3_eras.slice().reverse();

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 48, right: 16, top: 34, bottom: 52 },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const row = eras[params[0].dataIndex];
            return `<strong>${row.era}</strong> (${row.years} · ${row.ages})<br/>
              Số tin: <strong>${fmtInt(row.n)}</strong><br/>
              Spearman ρ: <strong style="color:${row.spearman > 0 ? PALETTE.terracotta : PALETTE.navy}">${row.spearman > 0 ? "+" : ""}${fmtDec(row.spearman, 3)}</strong><br/>
              Pearson r (Power BI): <strong>${row.pearson > 0 ? "+" : ""}${fmtDec(row.pearson, 3)}</strong>`;
          },
        },
        xAxis: {
          type: "category",
          data: eras.map((e) => (narrowEra ? `${e.era}\n(${e.ages.replace(" năm", "")})` : `${e.era}\n(${e.ages})`)),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: { color: PALETTE.ink, fontSize: narrowEra ? 10.5 : 11, fontFamily: "Be Vietnam Pro, sans-serif", lineHeight: 15, interval: 0 },
        },
        yAxis: {
          type: "value",
          min: -0.6,
          max: 0.6,
          interval: 0.3,
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => fmtDec(v, 1) },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series: [
          {
            type: "bar",
            barWidth: 44,
            data: eras.map((e) => {
              const val = isSpearman ? e.spearman : e.pearson;
              const isClassic = e.era === "Classic";
              const mutedClassic = isClassic && !isClassicOpen;
              return {
                value: val,
                itemStyle: {
                  color: isClassic ? (mutedClassic ? "#E2CEC6" : PALETTE.terracotta) : PALETTE.navy,
                  borderRadius: val > 0 ? [3, 3, 0, 0] : [0, 0, 3, 3],
                },
                label: {
                  show: true,
                  position: val > 0 ? "top" : "bottom",
                  formatter: mutedClassic ? "(kéo ≥27 để mở)" : `${val > 0 ? "+" : ""}${fmtDec(val, 3)}`,
                  color: mutedClassic ? PALETTE.muted : val > 0 ? PALETTE.terracotta : PALETTE.navy,
                  fontWeight: mutedClassic ? 500 : 700,
                  fontSize: mutedClassic ? 10.5 : 12,
                  fontFamily: mutedClassic ? "Be Vietnam Pro, sans-serif" : "JetBrains Mono, monospace",
                },
              };
            }),
            markLine: {
              silent: true,
              symbol: "none",
              lineStyle: { color: PALETTE.ink, width: 1 },
              label: { show: false },
              data: [{ yAxis: 0 }],
            },
          },
        ],
      },
      true
    );
  }

  // =========================================================================
  // STAGE 6 (3:40–4:25): WORKBOOK — LỰA CHỌN BIẾN & 17 THỰC NGHIỆM
  // =========================================================================

  function renderS6Left() {
    const view = state.s6Left;
    document.getElementById("chart-s6-ranking").hidden = view !== "ranking";
    document.getElementById("s6-vif-wrap").hidden = view !== "vif";
    document.getElementById("s6-sel-wrap").hidden = view !== "selection";

    if (view === "ranking") {
      const chart = ensureChart("chart-s6-ranking");
      if (!chart) return;
      const rows = state.boot.analytics.ranking.slice().reverse();
      const labelMap = {
        odometer: "#1 · odometer (số dặm)",
        cylinders_num: "#2 · cylinders_num (xi-lanh)",
        miles_per_year: "#3 · miles_per_year (dặm/năm)",
        car_age: "#4 · car_age (tuổi xe)",
      };
      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 10, right: 64, top: 20, bottom: 32, containLabel: true },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            axisPointer: { type: "shadow" },
            formatter: (p) => {
              const r = rows[p[0].dataIndex];
              return `<strong>Hạng #${r.rank} · ${r.feature}</strong> (n=${fmtInt(r.n)})<br/>
                Hệ số chuẩn hóa β (OLS): <strong style="color:${r.beta_ols >= 0 ? PALETTE.green : PALETTE.terracotta}">${r.beta_ols > 0 ? "+" : ""}${fmtDec(r.beta_ols, 4)}</strong><br/>
                VIF trên tập chuẩn hóa: <strong>${fmtDec(r.vif, 3)}</strong> (trong ngưỡng < 5)`;
            },
          },
          xAxis: {
            type: "value",
            min: -0.65,
            max: 0.50,
            interval: 0.25,
            name: "Hệ số hồi quy chuẩn hóa β (thang ln giá)",
            nameLocation: "middle",
            nameGap: 22,
            nameTextStyle: { color: PALETTE.muted, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => fmtDec(v, 2) },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          yAxis: {
            type: "category",
            data: rows.map((r) => labelMap[r.feature] || r.feature),
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: PALETTE.ink, fontSize: 11, fontWeight: 600, fontFamily: "Be Vietnam Pro, sans-serif", margin: 10 },
          },
          series: [
            {
              type: "bar",
              barWidth: 28,
              data: rows.map((r) => {
                const insideBar = r.beta_ols <= -0.35;
                return {
                  value: r.beta_ols,
                  itemStyle: {
                    color: r.beta_ols >= 0 ? PALETTE.green : PALETTE.terracotta,
                    borderRadius: r.beta_ols >= 0 ? [0, 3, 3, 0] : [3, 0, 0, 3],
                  },
                  label: {
                    show: true,
                    position: insideBar ? "insideRight" : r.beta_ols >= 0 ? "right" : "left",
                    distance: insideBar ? 8 : 6,
                    formatter: `${r.beta_ols > 0 ? "+" : ""}${fmtDec(r.beta_ols, 3)} (VIF ${fmtDec(r.vif, 2)})`,
                    color: insideBar ? "#FFFFFF" : r.beta_ols >= 0 ? PALETTE.green : PALETTE.terracotta,
                    fontWeight: 700,
                    fontSize: 11,
                    fontFamily: "JetBrains Mono, monospace",
                  },
                };
              }),
              markLine: { silent: true, symbol: "none", lineStyle: { color: PALETTE.ink, width: 1 }, label: { show: false }, data: [{ xAxis: 0 }] },
            },
          ],
        },
        true
      );
      chart.resize();
      return;
    }

    if (view === "vif") {
      const vifs = state.boot.analytics.workbook_vif_sets || [];
      document.getElementById("s6-vif-tbody").innerHTML = vifs
        .map((r) => {
          const cls = r.flag.includes("Nghiêm") ? "pill-neg" : r.flag.includes("Cảnh") ? "pill-neutral" : "pill-pos";
          return `
            <tr>
              <td>${escapeHtml(r.set)}</td>
              <td class="mono"><strong>${escapeHtml(r.feature)}</strong></td>
              <td class="num">${r.vif >= 100 ? fmtInt(r.vif) : fmtDec(r.vif, 2)}</td>
              <td><span class="${cls}">${escapeHtml(r.flag)}</span></td>
            </tr>`;
        })
        .join("");
      return;
    }

    const sels = state.boot.analytics.workbook_selection || [];
    const pill = (d) => (d === "Giữ" ? "pill-pos" : d === "Bỏ" ? "pill-neg" : "pill-neutral");
    document.getElementById("s6-sel-tbody").innerHTML = sels
      .map(
        (r) => `
        <tr>
          <td class="mono"><strong>${escapeHtml(r.col)}</strong></td>
          <td class="mono">${escapeHtml(r.metric)}${r.value !== null ? `: ${fmtDec(r.value * 100, 1)}%` : ""}</td>
          <td><span class="${pill(r.ols_decision)}">${escapeHtml(r.ols_decision)}</span></td>
          <td><span class="${pill(r.tree_decision)}">${escapeHtml(r.tree_decision)}</span></td>
          <td>${escapeHtml(r.evidence)}</td>
        </tr>`
      )
      .join("");
  }

  function renderS6Right() {
    const view = state.s6Right;
    const chartBox = document.getElementById("chart-s6-ablation");
    const tblWrap = document.getElementById("s6-ab-table-wrap");
    chartBox.hidden = view === "table";
    tblWrap.hidden = view !== "table";

    const abOrig = state.boot.analytics.ablation;
    if (view === "table") {
      document.getElementById("s6-ab-tbody").innerHTML = abOrig
        .map((r) => {
          const isW = r.model_id === "Exp5_LightGBM_Huber_Reg";
          return `
            <tr${isW ? ' style="background:#e6f4ee;font-weight:600"' : ""}>
              <td class="mono">${escapeHtml(r.model_id)}${isW ? " ★" : ""}</td>
              <td class="num">${fmtInt(r.cv_rmse)}</td>
              <td class="num">${fmtInt(r.cv_mae)}</td>
              <td class="num">${fmtDec(r.train_r2, 4)}</td>
              <td class="num">${fmtDec(r.cv_r2, 4)}</td>
              <td class="num">${fmtDec(r.gap, 4)}</td>
            </tr>`;
        })
        .join("");
      return;
    }

    const chart = ensureChart("chart-s6-ablation");
    if (!chart) return;
    const ab = abOrig.slice().reverse();
    const narrow = chart.getWidth() > 0 && chart.getWidth() < 460;
    const displayModel = (id) =>
      narrow
        ? id.replace("LightGBM", "LGBM").replace("DecisionTree", "DTree").replace("RandomForest", "RF").replace("WearAdjHier", "Hier")
        : id;

    if (view === "rmse") {
      const cap = 16000;
      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 8, right: narrow ? 72 : 104, top: 14, bottom: 28, containLabel: true },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            axisPointer: { type: "shadow" },
            formatter: (params) => {
              const r = ab[params[0].dataIndex];
              return `<strong>${r.model_id}</strong> (${r.stage})<br/>
                CV RMSE: <strong style="color:${PALETTE.navy}">${fmtUsd(r.cv_rmse)}</strong>${r.cv_rmse > cap ? ' <span style="color:' + PALETTE.terracotta + '">(bùng nổ đuôi)</span>' : ""}<br/>
                CV MAE: <strong>${fmtUsd(r.cv_mae)}</strong><br/>
                Train R²: <strong>${fmtDec(r.train_r2, 4)}</strong> · CV R²: <strong>${fmtDec(r.cv_r2, 4)}</strong>`;
            },
          },
          xAxis: {
            type: "value",
            min: 0,
            max: cap,
            interval: narrow ? 8000 : 4000,
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${Math.round(v / 1000)}k` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          yAxis: {
            type: "category",
            data: ab.map((r) => displayModel(r.model_id)),
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisTick: { show: false },
            axisLabel: { color: PALETTE.ink, fontSize: narrow ? 10 : 11, fontFamily: "JetBrains Mono, monospace" },
          },
          series: [
            {
              type: "bar",
              barWidth: 14,
              data: ab.map((r) => {
                const isWinner = r.model_id === "Exp5_LightGBM_Huber_Reg";
                const isClipped = r.cv_rmse > cap;
                const isExp5 = String(r.stage || "").startsWith("Exp5");
                return {
                  value: Math.min(r.cv_rmse, cap),
                  itemStyle: {
                    color: isWinner ? PALETTE.green : isClipped ? PALETTE.terracotta : isExp5 ? PALETTE.navy : "#7A8FA3",
                    borderRadius: [0, 3, 3, 0],
                  },
                  label: {
                    show: true,
                    position: "right",
                    formatter: isClipped
                      ? `${fmtInt(r.cv_rmse)} →`
                      : isWinner
                      ? narrow
                        ? `${fmtInt(r.cv_rmse)} ★`
                        : `${fmtInt(r.cv_rmse)} ★ Chốt`
                      : fmtInt(r.cv_rmse),
                    color: isWinner ? PALETTE.green : isClipped ? PALETTE.terracotta : PALETTE.inkSec,
                    fontWeight: isWinner || isClipped ? 700 : 500,
                    fontSize: narrow ? 10 : 11,
                    fontFamily: "JetBrains Mono, monospace",
                  },
                };
              }),
            },
          ],
        },
        true
      );
      chart.resize();
      return;
    }

    // Train R² vs CV R²
    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 8, right: 32, top: 32, bottom: 28, containLabel: true },
        legend: { top: 2, right: 12, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const r = ab[params[0].dataIndex];
            return `<strong>${r.model_id}</strong><br/>
              Train R²: <strong>${fmtDec(r.train_r2, 4)}</strong><br/>
              CV R²: <strong style="color:${r.cv_r2 < 0 ? PALETTE.terracotta : PALETTE.green}">${fmtDec(r.cv_r2, 4)}</strong><br/>
              Chênh lệch (Train − CV): <strong>${fmtDec(r.gap, 4)}</strong>`;
          },
        },
        xAxis: {
          type: "value",
          min: 0,
          max: 1.0,
          interval: 0.2,
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => fmtDec(v, 1) },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "category",
          data: ab.map((r) => displayModel(r.model_id)),
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.ink, fontSize: narrow ? 10 : 11, fontFamily: "JetBrains Mono, monospace" },
        },
        series: [
          {
            name: "Train R²",
            type: "bar",
            barWidth: 7,
            data: ab.map((r) => Math.max(0, r.train_r2)),
            itemStyle: { color: "#A9B7C6", borderRadius: [0, 2, 2, 0] },
          },
          {
            name: "CV R² (5-fold)",
            type: "bar",
            barWidth: 7,
            data: ab.map((r) => {
              const isNeg = r.cv_r2 < 0;
              return {
                value: Math.max(0, r.cv_r2),
                itemStyle: { color: r.model_id === "Exp5_LightGBM_Huber_Reg" ? PALETTE.green : PALETTE.navy, borderRadius: [0, 2, 2, 0] },
                label: isNeg
                  ? {
                      show: true,
                      position: "right",
                      distance: 6,
                      formatter: narrow ? "CV R² âm" : "CV R² âm (bùng nổ ngoại suy)",
                      color: PALETTE.terracotta,
                      fontSize: 10.5,
                      fontWeight: 600,
                      fontFamily: "Be Vietnam Pro, sans-serif",
                    }
                  : { show: false },
              };
            }),
          },
        ],
      },
      true
    );
    chart.resize();
  }

  // =========================================================================
  // STAGE 7 (4:25–5:00): KẾT QUẢ MÔ HÌNH DỰ ĐOÁN
  // =========================================================================

  function renderS7Scatter() {
    const chart = ensureChart("chart-s7-scatter");
    if (!chart) return;
    const isUsd = state.s7Scatter === "usd";
    const pts = state.boot.analytics.actual_vs_pred_scatter || [];

    const norm = [];
    const traps = [];
    pts.forEach((p) => {
      const [act, pred, yr, mfr, mod, ape, isTrap] = p;
      const x = isUsd ? Math.min(act, 100000) : Number(Math.log(Math.max(act, 1)).toFixed(3));
      const y = isUsd ? Math.min(pred, 100000) : Number(Math.log(Math.max(pred, 1)).toFixed(3));
      const item = [x, y, act, pred, yr, mfr, mod, ape];
      if (isTrap) traps.push(item);
      else norm.push(item);
    });

    const diag = isUsd ? [[0, 0], [100000, 100000]] : [[6.2, 6.2], [11.8, 11.8]];
    const narrowSc = chart.getWidth() > 0 && chart.getWidth() < 460;

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: narrowSc ? 56 : 64, right: 18, top: narrowSc ? 58 : 38, bottom: 44 },
        legend: {
          top: 0,
          left: narrowSc ? "center" : undefined,
          right: narrowSc ? undefined : 8,
          itemGap: narrowSc ? 8 : 12,
          textStyle: { color: PALETTE.inkSec, fontSize: narrowSc ? 10 : 11, fontFamily: "Be Vietnam Pro, sans-serif" },
        },
        tooltip: {
          ...baseTooltip(),
          trigger: "item",
          formatter: (p) => {
            if (!p.data || p.data.length < 8) return "";
            const [, , act, pred, yr, mfr, mod, ape] = p.data;
            return `<strong>${yr} ${titleCase(mfr)} ${escapeHtml(mod)}</strong><br/>
              Giá thực tế: <strong>${fmtUsd(act)}</strong><br/>
              Dự báo Exp5: <strong style="color:${PALETTE.navy}">${fmtUsd(pred)}</strong><br/>
              Sai số APE: <strong style="color:${ape > 100 ? PALETTE.terracotta : PALETTE.green}">${fmtDec(ape, 1)}%</strong>`;
          },
        },
        xAxis: {
          type: "value",
          min: isUsd ? 0 : 6.2,
          max: isUsd ? 100000 : 11.8,
          name: isUsd ? "Giá thực tế (USD)" : "ln(Giá thực tế)",
          nameLocation: "middle",
          nameGap: 26,
          nameTextStyle: { color: PALETTE.muted, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: {
            color: PALETTE.inkSec,
            fontSize: 11,
            fontFamily: "JetBrains Mono, monospace",
            formatter: (v) => (isUsd ? `${Math.round(v / 1000)}k` : fmtDec(v, 1)),
          },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "value",
          min: isUsd ? 0 : 6.2,
          max: isUsd ? 100000 : 11.8,
          name: isUsd ? "Dự báo (USD)" : "ln(Dự báo)",
          nameLocation: "middle",
          nameGap: narrowSc ? 40 : 46,
          nameTextStyle: { color: PALETTE.muted, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: {
            color: PALETTE.inkSec,
            fontSize: 11,
            fontFamily: "JetBrains Mono, monospace",
            formatter: (v) => (isUsd ? `${Math.round(v / 1000)}k` : fmtDec(v, 1)),
          },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series: [
          {
            name: "Đường lý tưởng y = x",
            type: "line",
            data: diag,
            symbol: "none",
            silent: true,
            lineStyle: { color: PALETTE.inkSec, type: "dashed", width: 1.4 },
          },
          {
            name: "Xe tập Test bình thường",
            type: "scatter",
            data: norm,
            symbolSize: 5.5,
            itemStyle: { color: "rgba(20, 58, 89, 0.42)" },
          },
          {
            name: "Bẫy tin trả góp (≤1.5k)",
            type: "scatter",
            symbol: "triangle",
            data: traps,
            symbolSize: 8.5,
            itemStyle: { color: PALETTE.terracotta, borderColor: "#FFFFFF", borderWidth: 1 },
          },
        ],
      },
      true
    );
  }

  function renderS7Right() {
    const view = state.s7Right;
    const chartBox = document.getElementById("chart-s7-right");
    const trapsWrap = document.getElementById("s7-traps-wrap");
    chartBox.hidden = view === "traps";
    trapsWrap.hidden = view !== "traps";

    if (view === "traps") {
      const traps = state.boot.analytics.lease_traps;
      document.getElementById("s7-traps-tbody").innerHTML = traps
        .map(
          (t) => `
          <tr>
            <td><strong>${t.year} ${escapeHtml(titleCase(t.manufacturer))}</strong> ${escapeHtml(t.model)}</td>
            <td class="num">${fmtInt(t.odometer)} mi</td>
            <td>${t.seller === "dealer" ? "Đại lý" : "Chính chủ"}</td>
            <td class="num"><strong>${fmtUsd(t.actual)}</strong></td>
            <td class="num">${fmtUsd(t.predicted)}</td>
            <td class="num"><span class="pill-neg">${fmtInt(t.ape)}%</span></td>
          </tr>`
        )
        .join("");
      return;
    }

    const chart = ensureChart("chart-s7-right");
    if (!chart) return;
    const narrow = chart.getWidth() > 0 && chart.getWidth() < 460;

    if (view === "bands") {
      const pb = state.boot.analytics.price_bands;
      const yCap = 120;
      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 48, right: 16, top: narrow ? 56 : 44, bottom: 40 },
          legend: { top: 2, right: 8, textStyle: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" } },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            axisPointer: { type: "shadow" },
            formatter: (params) => {
              const row = pb[params[0].dataIndex];
              return `<strong>Dải giá ${row.band} USD</strong> (${fmtInt(row.n)} tin · ${fmtDec(row.pct_n, 1)}% tập Test)<br/>
                MdAPE (trung vị): <strong style="color:${PALETTE.navy}">${fmtDec(row.mdape, 1)}%</strong><br/>
                MAPE (trung bình): <strong style="color:${PALETTE.terracotta}">${fmtDec(row.mape, 1)}%</strong><br/>
                Đóng góp vào tổng MAPE: <strong>${fmtDec(row.mape_share, 1)}%</strong> · MAE: <strong>${fmtUsd(row.mae)}</strong>`;
            },
          },
          xAxis: {
            type: "category",
            data: pb.map((r) => r.band),
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisLabel: { color: PALETTE.ink, fontSize: narrow ? 10 : 11, fontFamily: "JetBrains Mono, monospace", interval: 0, rotate: narrow ? 20 : 0 },
          },
          yAxis: {
            type: "value",
            max: yCap,
            interval: 30,
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${v}%` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          series: [
            {
              name: "MdAPE (trung vị %)",
              type: "bar",
              barMaxWidth: 26,
              barGap: "18%",
              data: pb.map((r) => {
                const clipped = r.mdape > yCap;
                return {
                  value: Math.min(r.mdape, yCap),
                  label: {
                    show: clipped || r.band === "10k–25k" || r.band === "25k–50k",
                    position: clipped && !narrow ? "insideTop" : "top",
                    offset: clipped && narrow ? [-4, -14] : [0, 0],
                    distance: clipped && !narrow ? 6 : 4,
                    formatter: clipped ? `${fmtDec(r.mdape, 0)}%` : `${fmtDec(r.mdape, 1)}%`,
                    color: clipped && !narrow ? "#FFFFFF" : PALETTE.navy,
                    fontSize: clipped ? 9.5 : 10.5,
                    fontWeight: 700,
                    fontFamily: "JetBrains Mono, monospace",
                  },
                };
              }),
              itemStyle: { color: PALETTE.navy, borderRadius: [2, 2, 0, 0] },
            },
            {
              name: "MAPE (trung bình %)",
              type: "bar",
              barMaxWidth: 26,
              data: pb.map((r) => ({
                value: Math.min(r.mape, yCap),
                label: {
                  show: r.mape > yCap,
                  position: "top",
                  offset: narrow ? [12, 0] : [0, 0],
                  distance: 4,
                  formatter: `${fmtDec(r.mape, 0)}% ↑`,
                  color: PALETTE.terracotta,
                  fontSize: 10,
                  fontWeight: 700,
                  fontFamily: "JetBrains Mono, monospace",
                },
              })),
              itemStyle: { color: PALETTE.terracotta, borderRadius: [2, 2, 0, 0] },
            },
          ],
        },
        true
      );
      chart.resize();
      return;
    }

    if (view === "gain") {
      const GAIN_SHORT = {
        "Mã hóa phân cấp phần dư dòng xe & vùng (Exp5)": "Phân cấp dòng xe & vùng",
        "Tuổi xe & Khấu hao 3 chế độ": "Tuổi xe & Khấu hao 3 chặng",
        "Số dặm & Độ lệch cùng tuổi": "Số dặm & Lệch cùng tuổi",
        "Thông số kỹ thuật (động cơ, kiểu dáng, dẫn động)": "Động cơ, kiểu dáng, dẫn động",
        "Tình trạng xe & Pháp lý (Title)": "Tình trạng & Pháp lý",
        "Loại người bán (Dealer vs Private)": "Kênh bán (Đại lý/Chính chủ)",
        "Hãng xe & Bang (One-Hot)": "Hãng xe & Bang (One-Hot)",
        "Tín hiệu phiên bản / tải nặng từ tên dòng xe": "Tín hiệu phiên bản từ tên",
      };
      const fi = state.boot.analytics.feature_importance.slice().reverse();
      chart.setOption(
        {
          animationDuration: ANIM_MS,
          grid: { left: 10, right: 54, top: 14, bottom: 28, containLabel: true },
          tooltip: {
            ...baseTooltip(),
            trigger: "axis",
            axisPointer: { type: "shadow" },
            formatter: (p) => {
              const r = fi[p[0].dataIndex];
              return `<strong>${r.pillar}</strong><br/>Tỷ trọng Gain: <strong style="color:${PALETTE.navy}">${fmtDec(r.pct, 2)}%</strong>`;
            },
          },
          xAxis: {
            type: "value",
            min: 0,
            max: 40,
            interval: 10,
            axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${v}%` },
            splitLine: { lineStyle: { color: PALETTE.grid } },
          },
          yAxis: {
            type: "category",
            data: fi.map((r) => GAIN_SHORT[r.pillar] || r.pillar),
            axisLine: { lineStyle: { color: PALETTE.border } },
            axisTick: { show: false },
            axisLabel: { color: PALETTE.ink, fontSize: narrow ? 10 : 11, fontFamily: "Be Vietnam Pro, sans-serif" },
          },
          series: [
            {
              type: "bar",
              barWidth: 20,
              data: fi.map((r, i) => ({
                value: r.pct,
                itemStyle: { color: i === fi.length - 1 ? PALETTE.navy : i === fi.length - 2 ? PALETTE.terracotta : "#6E859B", borderRadius: [0, 3, 3, 0] },
                label: { show: true, position: "right", formatter: `${fmtDec(r.pct, 1)}%`, color: PALETTE.ink, fontWeight: i >= fi.length - 2 ? 700 : 500, fontSize: 11, fontFamily: "JetBrains Mono, monospace" },
              })),
            },
          ],
        },
        true
      );
      chart.resize();
      return;
    }

    // Economic slopes
    const ECON_SHORT = {
      is_dealer: "Phụ trội Đại lý vs Chính chủ",
      cylinders_num: "Số xi-lanh động cơ (+1)",
      tok_performance: "Bản thể thao (AMG/GT/911)",
      tok_heavy_duty: "Bản tải nặng (HD/2500/3500)",
      tok_hybrid_ev: "Hybrid / Xe điện",
      tok_luxury_trim: "Bản cao cấp (Limited/Denali)",
      slope_age_25_plus: "Tăng giá xe cổ (>25 năm)",
      tok_awd_4wd: "AWD / 4WD trong tên xe",
      tok_commercial_van: "Van thương mại (Sprinter)",
      odometer_10k: "Khấu hao số dặm (+10k mi)",
      rel_odometer_10k: "Lệch số dặm cùng tuổi (+10k)",
      slope_age_15_25: "Khấu hao tuổi 15–25 năm",
      slope_age_0_15: "Khấu hao tuổi 0–15 năm",
    };
    const eff = state.boot.analytics.economic_effects.slice().sort((a, b) => a.pct - b.pct);
    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 10, right: 56, top: 14, bottom: 28, containLabel: true },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (p) => {
            const r = eff[p[0].dataIndex];
            return `<strong>${r.factor}</strong><br/>Tác động ước lượng: <strong style="color:${r.pct >= 0 ? PALETTE.green : PALETTE.terracotta}">${fmtSignedPct(r.pct, 2)}</strong> (${r.unit})`;
          },
        },
        xAxis: {
          type: "value",
          min: -16,
          max: 24,
          interval: 8,
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => `${v > 0 ? "+" : ""}${v}%` },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "category",
          data: eff.map((r) => ECON_SHORT[r.key] || r.factor),
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.ink, fontSize: narrow ? 10 : 11, fontFamily: "Be Vietnam Pro, sans-serif", margin: 10 },
        },
        series: [
          {
            type: "bar",
            barWidth: 14,
            data: eff.map((r) => ({
              value: r.pct,
              itemStyle: { color: r.pct >= 0 ? PALETTE.green : PALETTE.terracotta, borderRadius: r.pct >= 0 ? [0, 3, 3, 0] : [3, 0, 0, 3] },
              label: { show: true, position: r.pct >= 0 ? "right" : "left", distance: 5, formatter: fmtSignedPct(r.pct, 1), color: r.pct >= 0 ? PALETTE.green : PALETTE.terracotta, fontWeight: 600, fontSize: 10.5, fontFamily: "JetBrains Mono, monospace" },
            })),
            markLine: { silent: true, symbol: "none", lineStyle: { color: PALETTE.ink, width: 1 }, label: { show: false }, data: [{ xAxis: 0 }] },
          },
        ],
      },
      true
    );
    chart.resize();
  }

  function renderIntrinsicTable(query = "") {
    const rows = state.boot.analytics.intrinsic_models;
    const q = query.trim().toLowerCase();
    const filtered = q
      ? rows.filter((r) => r.manufacturer.toLowerCase().includes(q) || r.stem.toLowerCase().includes(q))
      : rows;

    const tbody = document.getElementById("intrinsic-tbody");
    if (!filtered.length) {
      tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--ink-muted);padding:20px;">Không tìm thấy dòng xe khớp với “${escapeHtml(query)}”.</td></tr>`;
      return;
    }

    tbody.innerHTML = filtered
      .slice(0, 120)
      .map((r) => {
        const cls = r.premium_pct >= 0 ? "pill-pos" : "pill-neg";
        return `
          <tr>
            <td><strong>${escapeHtml(titleCase(r.manufacturer))}</strong> · <span class="mono">${escapeHtml(r.stem)}</span></td>
            <td class="num">${fmtInt(r.n)}</td>
            <td class="num">${fmtDec(r.median_age, 1)} năm</td>
            <td class="num">${fmtInt(r.median_price)}</td>
            <td class="num"><span class="${cls} mono">${fmtSignedPct(r.premium_pct, 1)}</span></td>
          </tr>`;
      })
      .join("");
  }

  // =========================================================================
  // TAB 2: LIVE CHECKPOINT MODEL VALUATION WORKBENCH
  // =========================================================================

  function populateSelect(el, items, labelMap, selectedVal) {
    el.innerHTML = "";
    items.forEach((val) => {
      const opt = document.createElement("option");
      opt.value = val;
      opt.textContent = (labelMap && labelMap[val]) || titleCase(val);
      el.appendChild(opt);
    });
    if (selectedVal !== undefined && selectedVal !== null) {
      ensureOptionAndSelect(el, String(selectedVal), labelMap);
    }
  }

  function ensureOptionAndSelect(el, val, labelMap) {
    const exists = Array.from(el.options).some((o) => o.value === val);
    if (!exists && val) {
      const opt = document.createElement("option");
      opt.value = val;
      opt.textContent = (labelMap && labelMap[val]) || titleCase(val);
      el.appendChild(opt);
    }
    el.value = val;
  }

  function updateModelSuggestions(mfr) {
    const dl = document.getElementById("model-suggestions");
    const list = (state.boot?.options?.models_by_manufacturer?.[mfr]) || [];
    dl.innerHTML = list.map((m) => `<option value="${escapeHtml(m)}"></option>`).join("");
  }

  function updateRegionSelect(stCode, preferredRegion) {
    const regEl = document.getElementById("in-region");
    const regs = (state.boot?.options?.regions_by_state?.[stCode]) || ["unknown"];
    populateSelect(regEl, regs, null, preferredRegion || regs[0]);
  }

  function syncRangeBadges() {
    const year = Math.min(2027, Math.max(1950, parseInt(document.getElementById("in-year").value, 10) || 2019));
    const odo = Math.min(500000, Math.max(0, parseFloat(document.getElementById("in-odometer").value) || 0));
    const age = Math.max(2026 - year, 0);
    const era = yearToEra(year);
    const mpy = odo / Math.max(age, 1);

    document.getElementById("badge-age-era").textContent = `${age} năm · ${era}`;
    document.getElementById("badge-mpy").textContent = `${fmtInt(mpy)} mi/năm`;
  }

  function clearActiveSample() {
    state.activeSampleMeta = null;
    document.querySelectorAll("#preset-list .preset-btn").forEach((b) => b.classList.remove("is-active"));
    document.getElementById("actual-compare-banner").hidden = true;
  }

  function fillFormFromSample(sample, presetIdx = -1) {
    const mfrEl = document.getElementById("in-manufacturer");
    ensureOptionAndSelect(mfrEl, sample.manufacturer_clean);
    updateModelSuggestions(sample.manufacturer_clean);

    document.getElementById("in-model").value = sample.model_clean || "";
    document.getElementById("in-year").value = sample.year;
    document.getElementById("range-year").value = Math.min(2026, Math.max(1955, sample.year));
    document.getElementById("in-odometer").value = sample.odometer;
    document.getElementById("range-odometer").value = Math.min(300000, Math.max(0, sample.odometer));

    ensureOptionAndSelect(document.getElementById("in-condition"), sample.condition_clean, LABELS.condition);
    ensureOptionAndSelect(document.getElementById("in-title"), sample.title_status_clean, LABELS.title);
    ensureOptionAndSelect(document.getElementById("in-type"), sample.type, LABELS.type);
    ensureOptionAndSelect(document.getElementById("in-fuel"), sample.fuel, LABELS.fuel);
    ensureOptionAndSelect(document.getElementById("in-transmission"), sample.transmission, LABELS.transmission);
    ensureOptionAndSelect(document.getElementById("in-drive"), sample.drive, LABELS.drive);

    const cylVal = sample.cylinders_num === null || sample.cylinders_num === undefined ? "" : String(Math.round(sample.cylinders_num));
    ensureOptionAndSelect(document.getElementById("in-cylinders"), cylVal);

    const stateEl = document.getElementById("in-state");
    ensureOptionAndSelect(stateEl, sample.state);
    updateRegionSelect(sample.state, sample.region);

    const sellerVal = sample.seller_type === "private" ? "private" : "dealer";
    const radio = document.querySelector(`input[name="seller_type"][value="${sellerVal}"]`);
    if (radio) radio.checked = true;

    syncRangeBadges();

    document.querySelectorAll("#preset-list .preset-btn").forEach((btn, i) => {
      btn.classList.toggle("is-active", i === presetIdx);
    });

    if (sample.actual_price_usd) {
      state.activeSampleMeta = {
        title: `${sample.year} ${titleCase(sample.manufacturer_clean)} ${sample.model_clean} · ${fmtInt(sample.odometer)} mi (${sample.seller_type === "dealer" ? "Đại lý" : "Chính chủ"})`,
        actual_price_usd: sample.actual_price_usd,
      };
    } else {
      state.activeSampleMeta = null;
    }
  }

  function readFormPayload() {
    const sellerRadio = document.querySelector('input[name="seller_type"]:checked');
    const cylRaw = document.getElementById("in-cylinders").value;
    const payload = {
      manufacturer_clean: document.getElementById("in-manufacturer").value,
      model_clean: document.getElementById("in-model").value.trim() || "unknown",
      year: parseInt(document.getElementById("in-year").value, 10) || 2019,
      odometer: parseFloat(document.getElementById("in-odometer").value) || 0,
      condition_clean: document.getElementById("in-condition").value,
      title_status_clean: document.getElementById("in-title").value,
      type: document.getElementById("in-type").value,
      seller_type: sellerRadio ? sellerRadio.value : "dealer",
      cylinders_num: cylRaw === "" ? null : parseFloat(cylRaw),
      fuel: document.getElementById("in-fuel").value,
      transmission: document.getElementById("in-transmission").value,
      drive: document.getElementById("in-drive").value,
      state: document.getElementById("in-state").value,
      region: document.getElementById("in-region").value,
    };
    if (state.activeSampleMeta && state.activeSampleMeta.actual_price_usd) {
      payload.actual_price_usd = state.activeSampleMeta.actual_price_usd;
    }
    return payload;
  }

  function animatePrice(targetVal) {
    const el = document.getElementById("out-price");
    if (state.priceAnimId) cancelAnimationFrame(state.priceAnimId);
    if (REDUCED_MOTION || state.priceDisplayVal === 0) {
      state.priceDisplayVal = targetVal;
      el.textContent = fmtInt(targetVal);
      return;
    }
    const startVal = state.priceDisplayVal;
    const delta = targetVal - startVal;
    const duration = 340;
    const t0 = performance.now();

    function step(now) {
      const p = Math.min(1, (now - t0) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = fmtInt(startVal + delta * eased);
      if (p < 1) {
        state.priceAnimId = requestAnimationFrame(step);
      } else {
        state.priceDisplayVal = targetVal;
        el.textContent = fmtInt(targetVal);
        state.priceAnimId = null;
      }
    }
    state.priceAnimId = requestAnimationFrame(step);
  }

  async function runPrediction() {
    const btn = document.getElementById("btn-predict");
    const errEl = document.getElementById("form-error");
    errEl.hidden = true;
    btn.disabled = true;
    const payload = readFormPayload();
    state.lastPayload = payload;

    try {
      const res = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Lỗi suy luận mô hình.");
      state.lastPrediction = data;
      renderPredictionResult(data, payload);
    } catch (err) {
      errEl.textContent = err.message || "Không thể kết nối máy chủ định giá.";
      errEl.hidden = false;
    } finally {
      btn.disabled = false;
    }
  }

  function renderPredictionResult(res, payload) {
    animatePrice(res.predicted_usd);

    const rangeEl = document.getElementById("out-range");
    const capSuffix = res.band_mdape_pct > 25 ? ", giới hạn hiển thị ±25%" : "";
    rangeEl.innerHTML = `Khoảng tham khảo hiệu chỉnh (dải ${escapeHtml(res.price_band)} · MdAPE ${fmtDec(res.band_mdape_pct, 1)}%${capSuffix}): <strong class="mono">${fmtInt(res.range_low_usd)} – ${fmtInt(res.range_high_usd)} USD</strong>`;

    document.getElementById("out-ridge").textContent = fmtUsd(res.ridge_usd);
    const ridgeDiffPct = res.predicted_usd > 0 ? ((res.ridge_usd - res.predicted_usd) / res.predicted_usd) * 100 : 0;
    document.getElementById("out-ridge-diff").textContent = `Lệch ${fmtSignedPct(ridgeDiffPct, 1)} so với LightGBM`;

    const peerEl = document.getElementById("out-peer-median");
    const peerMetaEl = document.getElementById("out-peer-meta");
    if (res.peer) {
      peerEl.textContent = fmtUsd(res.peer.median_price);
      peerMetaEl.textContent = `n=${fmtInt(res.peer.n)} tin · 50% giữa ${fmtInt(res.peer.q1)}–${fmtInt(res.peer.q3)} USD`;
    } else {
      peerEl.textContent = "Dòng xe hiếm";
      peerMetaEl.textContent = "Chưa đủ 5 tin trong ABT (dùng lùi cấp)";
    }

    const banner = document.getElementById("actual-compare-banner");
    const trapNote = document.getElementById("ab-trap-note");
    if (res.actual_comparison && state.activeSampleMeta) {
      const cmp = res.actual_comparison;
      banner.hidden = false;
      banner.classList.toggle("is-warning", cmp.is_lease_trap || cmp.ape_pct > 35);

      document.getElementById("ab-car-title").textContent = state.activeSampleMeta.title;
      document.getElementById("ab-actual").textContent = fmtUsd(cmp.actual_usd);
      document.getElementById("ab-diff").textContent = fmtSignedUsd(cmp.diff_usd);
      document.getElementById("ab-ape").textContent = `${fmtDec(cmp.ape_pct, 1)}%`;

      if (cmp.is_lease_trap) {
        trapNote.hidden = false;
        trapNote.textContent =
          "Phát hiện bẫy tin trả góp / tiền đặt cọc: tin rao xe đời mới với giá ≤ 1.500 USD trong khi Exp5 định giá đúng mặt bằng thực tế.";
      } else if (cmp.ape_pct > 35) {
        trapNote.hidden = false;
        trapNote.textContent =
          "Sai số cao hơn trung vị: xe thuộc phân khúc đặc thù (xe cổ, bản hiếm hoặc tình trạng ngoại lệ ngoài thuộc tính bảng).";
      } else {
        trapNote.hidden = true;
      }
    } else {
      banner.hidden = true;
    }

    const an = res.anatomy;
    const h = an.hierarchy;
    const badge = document.getElementById("out-tier-badge");
    badge.textContent = `Tầng ${h.level}/5 · ${h.label}`;
    badge.classList.toggle("is-backoff", h.is_backoff);

    const flagsHtml =
      an.triggered_flags.length > 0
        ? an.triggered_flags.map((f) => `<span class="pill-pos">${escapeHtml(f)}</span>`).join(" ")
        : '<span class="pill-neutral">Phiên bản phổ thông</span>';

    const premClass = an.intrinsic_premium_pct > 2 ? "pill-pos" : an.intrinsic_premium_pct < -2 ? "pill-neg" : "pill-neutral";
    const regClass = an.region_premium_pct > 1.5 ? "pill-pos" : an.region_premium_pct < -1.5 ? "pill-neg" : "pill-neutral";
    const relOdoSign = an.rel_odometer_by_age > 0 ? "+" : an.rel_odometer_by_age < 0 ? "−" : "";
    const relOdoNote =
      an.rel_odometer_by_age > 15000
        ? "Chạy nhiều hơn mức bình thường cùng tuổi"
        : an.rel_odometer_by_age < -15000
        ? "Chạy ít hơn mặt bằng cùng tuổi"
        : "Sát mặt bằng số dặm của xe cùng tuổi";

    const cylNote = res.cylinders_was_imputed
      ? `Tự điền trong fold = ${fmtDec(res.imputed_cylinders, 0)} xi-lanh`
      : `Khai báo trực tiếp ${fmtDec(res.imputed_cylinders, 0)} xi-lanh`;

    document.getElementById("anatomy-tbody").innerHTML = `
      <tr>
        <td><strong>Chuẩn hóa tên dòng xe</strong></td>
        <td class="mono">${escapeHtml(an.model_stem)} <span style="color:var(--ink-muted)">/ ${escapeHtml(an.model_stem2)}</span></td>
        <td>Gộp 19.379 tên rao tự do về gốc chuẩn giúp khớp tin dày (96,7% train có n ≥ 10).</td>
      </tr>
      <tr>
        <td><strong>Khớp phân cấp 5 tầng</strong></td>
        <td><span class="mono">Tầng ${h.level}/5</span> · <code>${escapeHtml(h.key)}</code></td>
        <td>${h.is_backoff ? `Tự lùi cấp an toàn về tầng ${h.level} (gốc có ${fmtInt(h.train_stem_count)} tin train).` : `Khớp trực tiếp ở tầng chi tiết nhất (gốc có ${fmtInt(h.train_stem_count)} tin train).`}</td>
      </tr>
      <tr>
        <td><strong>Tín hiệu phần dư giá của dòng xe</strong></td>
        <td><span class="${premClass} mono">${fmtSignedPct(an.intrinsic_premium_pct, 1)}</span></td>
        <td>Chênh lệch giá so với mô hình nền theo tuổi, số dặm &amp; xi-lanh.</td>
      </tr>
      <tr>
        <td><strong>Lệch số dặm cùng tuổi &amp; Vùng</strong></td>
        <td><span class="mono">${relOdoSign}${fmtInt(Math.abs(an.rel_odometer_by_age))} mi</span> · Vùng <span class="${regClass} mono">${fmtSignedPct(an.region_premium_pct, 1)}</span></td>
        <td>${escapeHtml(relOdoNote)}.</td>
      </tr>
      <tr>
        <td><strong>Tín hiệu phiên bản từ tên xe</strong></td>
        <td>${flagsHtml}</td>
        <td>Nhận diện bản hiệu năng cao, tải nặng, cao cấp hoặc hybrid/EV.</td>
      </tr>
      <tr>
        <td><strong>Binned Duan &amp; Xi-lanh</strong></td>
        <td class="mono">Nhóm ${an.duan_bin}/10 · ×${fmtDec(an.duan_factor, 4)}</td>
        <td>Hiệu chỉnh đổi ngược từ ln(giá) sang USD · ${escapeHtml(cylNote)}.</td>
      </tr>
    `;

    renderSensitivityChart(res, payload);
  }

  function renderSensitivityChart(res, payload) {
    const chart = ensureChart("chart-sensitivity");
    if (!chart) return;

    const isAge = state.sensMode === "age";
    const xData = isAge ? res.sensitivity.by_age.ages : res.sensitivity.by_odometer.odometers;
    const yData = isAge ? res.sensitivity.by_age.prices : res.sensitivity.by_odometer.prices;
    const curX = isAge ? res.car_age : Math.round(payload.odometer);
    const curY = res.predicted_usd;

    const seriesPoints = xData.map((x, i) => [x, yData[i]]);
    const xMin = isAge ? 1 : 0;
    const xMax = isAge ? 35 : 260000;
    const clampedX = Math.min(xMax, Math.max(xMin, curX));
    const xFrac = (clampedX - xMin) / (xMax - xMin);
    const labelAlign = xFrac < 0.22 ? "left" : xFrac > 0.78 ? "right" : "center";

    const markArea = isAge
      ? {
          silent: true,
          itemStyle: { color: PALETTE.classicShade },
          label: {
            show: true,
            position: "insideBottomRight",
            color: PALETTE.terracotta,
            fontSize: 11,
            fontWeight: 500,
            fontFamily: "Be Vietnam Pro, sans-serif",
            padding: [0, 8, 8, 0],
          },
          data: [[{ name: "Vùng Classic (≥27 năm)", xAxis: 27 }, { xAxis: 35 }]],
        }
      : undefined;

    chart.setOption(
      {
        animationDuration: ANIM_MS,
        grid: { left: 58, right: 24, top: 44, bottom: 42 },
        tooltip: {
          ...baseTooltip(),
          trigger: "axis",
          formatter: (params) => {
            const pt = params[0];
            if (!pt) return "";
            const xv = pt.data[0];
            const yv = pt.data[1];
            const xLbl = isAge ? `Tuổi xe: <strong>${xv} năm</strong> (đời ${2026 - xv})` : `Số dặm: <strong>${fmtInt(xv)} dặm</strong>`;
            return `${xLbl}<br/>Dự báo Exp5: <strong style="color:${PALETTE.navy}">${fmtUsd(yv)}</strong>`;
          },
        },
        xAxis: {
          type: "value",
          min: xMin,
          max: xMax,
          interval: isAge ? 5 : 50000,
          name: isAge ? "Tuổi xe (năm)" : "Số dặm (miles)",
          nameLocation: "middle",
          nameGap: 26,
          nameTextStyle: { color: PALETTE.muted, fontSize: 11, fontFamily: "Be Vietnam Pro, sans-serif" },
          axisLine: { lineStyle: { color: PALETTE.border } },
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", showMaxLabel: isAge, formatter: (v) => (isAge ? `${v}` : `${Math.round(v / 1000)}k`) },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        yAxis: {
          type: "value",
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: { color: PALETTE.inkSec, fontSize: 11, fontFamily: "JetBrains Mono, monospace", formatter: (v) => (v >= 1000 ? `${Math.round(v / 1000)}k` : `${v}`) },
          splitLine: { lineStyle: { color: PALETTE.grid } },
        },
        series: [
          {
            name: "Đường dự báo Exp5",
            type: "line",
            smooth: 0.25,
            data: seriesPoints,
            showSymbol: true,
            symbolSize: 6,
            lineStyle: { color: PALETTE.navy, width: 2.5 },
            itemStyle: { color: PALETTE.navy, borderColor: "#FFFFFF", borderWidth: 1.5 },
            areaStyle: {
              color: {
                type: "linear",
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                  { offset: 0, color: "rgba(20, 58, 89, 0.16)" },
                  { offset: 1, color: "rgba(20, 58, 89, 0.01)" },
                ],
              },
            },
            markArea,
            markLine: {
              silent: true,
              symbol: ["none", "none"],
              lineStyle: { color: PALETTE.terracotta, type: "dashed", width: 1.5 },
              label: {
                show: true,
                position: "end",
                rotate: 0,
                distance: 8,
                align: labelAlign,
                formatter: isAge ? `Xe hiện tại: ${curX} năm` : `Xe hiện tại: ${fmtInt(curX)} mi`,
                color: PALETTE.terracotta,
                backgroundColor: "#FFFFFF",
                borderColor: "#E4B5A6",
                borderWidth: 1,
                borderRadius: 3,
                padding: [3, 7],
                fontSize: 11,
                fontWeight: 600,
                fontFamily: "Be Vietnam Pro, sans-serif",
              },
              data: [{ xAxis: clampedX }],
            },
          },
          {
            name: "Vị trí xe hiện tại",
            type: "scatter",
            data: [[clampedX, curY]],
            symbolSize: 11,
            z: 6,
            itemStyle: { color: PALETTE.terracotta, borderColor: "#FFFFFF", borderWidth: 2 },
            tooltip: {
              formatter: () =>
                `<strong>Xe đang định giá</strong><br/>${isAge ? `Tuổi: ${curX} năm` : `Số dặm: ${fmtInt(curX)} mi`}<br/>Dự báo: <strong style="color:${PALETTE.terracotta}">${fmtUsd(curY)}</strong>`,
            },
          },
        ],
      },
      true
    );
  }

  // =========================================================================
  // Event Wiring
  // =========================================================================

  function wireToggle(attr, stateKey, onChange) {
    document.querySelectorAll(`[${attr}]`).forEach((btn) => {
      btn.addEventListener("click", () => {
        state[stateKey] = btn.getAttribute(attr);
        document.querySelectorAll(`[${attr}]`).forEach((b) => b.classList.toggle("is-active", b === btn));
        onChange();
      });
    });
  }

  function wireChipGroup(containerId, stateKey, attrName, onChange) {
    const wrap = document.getElementById(containerId);
    if (!wrap) return;
    wrap.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        state[stateKey] = chip.getAttribute(attrName);
        wrap.querySelectorAll(".chip").forEach((c) => c.classList.toggle("is-active", c === chip));
        onChange();
      });
    });
  }

  function wireAllEvents() {
    // Primary Tabs
    const tabs = Array.from(document.querySelectorAll(".primary-tabs .tab-btn"));
    tabs.forEach((btn, idx) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
      btn.addEventListener("keydown", (e) => {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          const next = tabs[(idx + (e.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length];
          next.focus();
          switchTab(next.dataset.tab);
        }
      });
    });

    // 7-Stage Presentation Stepper & Prev/Next
    document.querySelectorAll(".script-rail .stage-step").forEach((btn) => {
      btn.addEventListener("click", () => switchStage(Number(btn.dataset.stage)));
    });
    document.getElementById("btn-stage-prev").addEventListener("click", () => {
      if (state.activeStage > 1) switchStage(state.activeStage - 1);
    });
    document.getElementById("btn-stage-next").addEventListener("click", () => {
      if (state.activeStage < 7) switchStage(state.activeStage + 1);
      else switchTab("model");
    });
    document.getElementById("btn-jump-live").addEventListener("click", () => switchTab("model"));

    // Keyboard shortcut Alt+Left / Alt+Right for smooth live presentation stepping
    window.addEventListener("keydown", (e) => {
      if (state.activeTab === "viz" && e.altKey && (e.key === "ArrowRight" || e.key === "ArrowLeft")) {
        e.preventDefault();
        if (e.key === "ArrowRight" && state.activeStage < 7) switchStage(state.activeStage + 1);
        if (e.key === "ArrowLeft" && state.activeStage > 1) switchStage(state.activeStage - 1);
      }
    });

    // Stage 1 controls
    wireChipGroup("s1-case-tabs", "s1Case", "data-case", renderS1Case);
    wireChipGroup("s1-log-filter", "s1Sheet", "data-sheet", renderS1Log);

    // Stage 2 controls
    wireToggle("data-s2hist", "s2Hist", renderS2Hist);
    wireToggle("data-s2brand", "s2Brand", renderS2Brands);
    wireToggle("data-s2type", "s2Type", renderS2Types);

    // Stage 3 controls
    wireChipGroup("s3-seller-filter", "s3Seller", "data-val", renderS3All);
    wireToggle("data-s3hist", "s3Hist", () => renderHistogramOn("chart-s3-hist", `all|${state.s3Seller}`, state.s3Hist, "sub-s3-hist"));
    wireToggle("data-s3view", "s3View", renderS3Struct);

    // Stage 4 controls
    wireChipGroup("s4-cluster-filter", "s4Cluster", "data-val", renderS4Dynamic);
    wireChipGroup("s4-seller-filter", "s4Seller", "data-val", renderS4Dynamic);
    wireToggle("data-s4axis", "s4Axis", renderS4Dynamic);
    wireToggle("data-s4ols", "s4Ols", renderS4Ols);

    // Stage 5 controls (live age slider + presets + seller + metric)
    document.getElementById("s5-age-slider").addEventListener("input", (e) => {
      state.s5AgeIdx = parseInt(e.target.value, 10) || 0;
      renderS5All();
    });
    document.querySelectorAll("#s5-age-presets .chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        state.s5AgeIdx = parseInt(chip.dataset.idx, 10) || 2;
        renderS5All();
      });
    });
    wireToggle("data-s5seller", "s5Seller", renderS5All);
    wireToggle("data-s5metric", "s5Metric", renderS5All);

    // Stage 6 controls
    wireToggle("data-s6left", "s6Left", renderS6Left);
    wireToggle("data-s6right", "s6Right", renderS6Right);

    // Stage 7 controls
    wireToggle("data-s7sc", "s7Scatter", renderS7Scatter);
    wireToggle("data-s7right", "s7Right", renderS7Right);
    document.getElementById("intrinsic-search").addEventListener("input", (e) => renderIntrinsicTable(e.target.value));

    // Tab 2 Valuation Form controls
    const mfrEl = document.getElementById("in-manufacturer");
    const stateEl = document.getElementById("in-state");
    const yearEl = document.getElementById("in-year");
    const rangeYear = document.getElementById("range-year");
    const odoEl = document.getElementById("in-odometer");
    const rangeOdo = document.getElementById("range-odometer");
    const form = document.getElementById("valuation-form");

    mfrEl.addEventListener("change", () => {
      updateModelSuggestions(mfrEl.value);
      clearActiveSample();
    });
    stateEl.addEventListener("change", () => {
      updateRegionSelect(stateEl.value);
      clearActiveSample();
    });
    yearEl.addEventListener("input", () => {
      const v = parseInt(yearEl.value, 10);
      if (Number.isFinite(v)) rangeYear.value = Math.min(2026, Math.max(1955, v));
      syncRangeBadges();
      clearActiveSample();
    });
    rangeYear.addEventListener("input", () => {
      yearEl.value = rangeYear.value;
      syncRangeBadges();
      clearActiveSample();
    });
    odoEl.addEventListener("input", () => {
      const v = parseFloat(odoEl.value);
      if (Number.isFinite(v)) rangeOdo.value = Math.min(300000, Math.max(0, v));
      syncRangeBadges();
      clearActiveSample();
    });
    rangeOdo.addEventListener("input", () => {
      odoEl.value = rangeOdo.value;
      syncRangeBadges();
      clearActiveSample();
    });
    form.querySelectorAll("input, select").forEach((ctrl) => {
      if (![mfrEl, stateEl, yearEl, rangeYear, odoEl, rangeOdo].includes(ctrl)) {
        ctrl.addEventListener("change", clearActiveSample);
      }
    });
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      runPrediction();
    });

    wireToggle("data-sens", "sensMode", () => {
      if (state.lastPrediction && state.lastPayload) renderSensitivityChart(state.lastPrediction, state.lastPayload);
    });

    document.getElementById("btn-random-test").addEventListener("click", async () => {
      const btn = document.getElementById("btn-random-test");
      btn.disabled = true;
      try {
        const res = await fetch("/api/random-test");
        if (!res.ok) throw new Error("Không tải được xe ngẫu nhiên");
        const sample = await res.json();
        fillFormFromSample(sample, -1);
        await runPrediction();
      } catch (err) {
        console.error(err);
      } finally {
        btn.disabled = false;
      }
    });

    // Resize handling
    updateTabIndicator();
    let resizeTimer = null;
    window.addEventListener("resize", () => {
      updateTabIndicator();
      resizeAllCharts();
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        if (state.activeTab === "viz") renderStage(state.activeStage);
        else if (state.lastPrediction && state.lastPayload) renderSensitivityChart(state.lastPrediction, state.lastPayload);
      }, 120);
    });
  }

  // =========================================================================
  // Bootstrap
  // =========================================================================

  async function bootstrap() {
    wireAllEvents();
    const statusEl = document.getElementById("engine-status");

    try {
      const res = await fetch("/api/bootstrap");
      if (!res.ok) throw new Error("Không tải được dữ liệu khởi tạo.");
      state.boot = await res.json();

      // Hydrate Tab 2 form selects & curated real unseen Test presets
      const opts = state.boot.options;
      populateSelect(document.getElementById("in-manufacturer"), opts.manufacturers, null, "toyota");
      populateSelect(document.getElementById("in-condition"), opts.conditions, LABELS.condition, "good");
      populateSelect(document.getElementById("in-title"), opts.title_statuses, LABELS.title, "clean");
      populateSelect(document.getElementById("in-type"), opts.types, LABELS.type, "sedan");
      populateSelect(document.getElementById("in-fuel"), opts.fuels, LABELS.fuel, "gas");
      populateSelect(document.getElementById("in-transmission"), opts.transmissions, LABELS.transmission, "automatic");
      populateSelect(document.getElementById("in-drive"), opts.drives, LABELS.drive, "fwd");
      populateSelect(
        document.getElementById("in-state"),
        opts.states,
        Object.fromEntries(opts.states.map((s) => [s, s.toUpperCase()])),
        "ca"
      );
      updateRegionSelect("ca");
      updateModelSuggestions("toyota");

      const presetList = document.getElementById("preset-list");
      presetList.innerHTML = "";
      state.boot.curated_samples.forEach((sample, idx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "preset-btn" + (sample.actual_price_usd <= 1500 && sample.year >= 2022 ? " is-trap" : "");
        btn.textContent = sample.label;
        btn.addEventListener("click", () => {
          fillFormFromSample(sample, idx);
          runPrediction();
        });
        presetList.appendChild(btn);
      });

      if (state.boot.curated_samples.length > 0) {
        fillFormFromSample(state.boot.curated_samples[0], 0);
      } else {
        document.getElementById("in-model").value = "camry le";
        syncRangeBadges();
      }

      // Populate checkpoint parity metrics on Tab 2 header
      const pr = state.boot.analytics.parity_report;
      if (pr) {
        document.getElementById("hm-parity-r2").textContent = fmtDec(pr.live_test_r2, 4);
        document.getElementById("hm-parity-rmse").textContent = `${fmtInt(pr.live_test_rmse)} USD`;
        document.getElementById("hm-parity-diff").textContent = `r = ${fmtDec(pr.corr_vs_archived, 4)} · MdAPE ${fmtDec(pr.live_test_mdape, 2)}%`;
      }

      // Render Stage 1 immediately on launch
      renderStage(1);
    } catch (err) {
      statusEl.textContent = "Lỗi kết nối máy chủ mô hình";
      console.error(err);
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
