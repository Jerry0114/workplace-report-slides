(() => {
  const { report, slides } = window.REPORT_DECK;
  const theme = window.REPORT_THEME;
  const byId = (id) => document.getElementById(id);
  const slide = byId("slide");
  const viewer = byId("viewer");
  const stage = byId("stage");
  const overview = byId("overview");
  const toggle = byId("overview-toggle");
  const query = new URLSearchParams(location.search);
  const capture = query.has("capture");
  document.documentElement.classList.toggle("capture", capture);
  document.documentElement.lang = report.lang || "zh-CN";
  if (theme.mode === "optimize") slide.dataset.optimized = "true";
  document.title = report.title;
  for (const key of ["accent", "ink", "paper"]) {
    if (/^#[0-9a-f]{6}$/i.test(theme[key])) slide.style.setProperty("--" + key, theme[key]);
  }

  function asset(relative) {
    if (typeof relative !== "string" || !relative || /^[a-z]+:|^[\\/]/i.test(relative) ||
        relative.split(/[\\/]/).includes("..") || /[%?#]/.test(relative)) {
      throw new Error("素材必须使用汇报目录内的相对路径");
    }
    return relative.split("/").map(encodeURIComponent).join("/");
  }

  function element(tag, content, className) {
    const node = document.createElement(tag);
    if (content != null) node.textContent = content;
    if (className) node.className = className;
    return node;
  }

  function svgEl(tag, attrs = {}, textContent) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    if (textContent != null) node.textContent = textContent;
    return node;
  }

  function image(path, alt, className) {
    const img = element("img", null, className);
    img.src = asset(path);
    img.alt = alt || "";
    return img;
  }

  function statusPill(label, type = "done") {
    return element("span", label, "status-pill " + type);
  }

  function buildComboChart(record) {
    const bars = record.bars || [];
    const maxVal = Number(record.maxValue || 80);
    const W = 1040;
    const H = 640;
    const padL = 94;
    const padR = 36;
    const baseY = 540;
    const topY = 96;
    const plotH = baseY - topY;
    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}` });

    // Grid lines
    for (const tick of [20, 40, 60, 80]) {
      if (tick > maxVal) continue;
      const y = baseY - (tick / maxVal) * plotH;
      svg.append(
        svgEl("line", { x1: padL, y1: y, x2: W - padR, y2: y, stroke: "#E2E8F0", "stroke-width": 1.5, "stroke-dasharray": "6 6" }),
        svgEl("text", { x: padL - 16, y: y + 8, "text-anchor": "end", "font-size": 24, fill: "#8E99B2" }, `${tick}%`)
      );
    }
    svg.append(svgEl("line", { x1: padL, y1: baseY, x2: W - padR, y2: baseY, stroke: "#CBD5E1", "stroke-width": 2 }));

    const step = (W - padL - padR) / Math.max(1, bars.length);
    const points = [];

    if (typeof record.milestoneIndex === "number" && record.milestoneLabel) {
      const mx = padL + step * record.milestoneIndex;
      svg.append(
        svgEl("line", { x1: mx, y1: 68, x2: mx, y2: baseY, stroke: "#4B63E8", "stroke-width": 2.5, "stroke-dasharray": "8 6" }),
        svgEl("rect", { x: mx - 180, y: 24, width: 360, height: 46, rx: 23, fill: "#EEF1FD", stroke: "#B9C7F5", "stroke-width": 1.5 }),
        svgEl("text", { x: mx, y: 55, "text-anchor": "middle", "font-size": 24, "font-weight": 700, fill: "#2537B8" }, record.milestoneLabel)
      );
    }

    bars.forEach((bar, i) => {
      const cx = padL + step * (i + 0.5);
      const bw = 110;
      const val = Number(bar.value || 0);
      const bh = Math.max(6, (val / maxVal) * plotH);
      const y = baseY - bh;
      const fill = bar.highlight ? "#2537B8" : bar.active ? "#4B63E8" : "#B9C7F5";
      const labelColor = bar.highlight || bar.active ? "#162473" : "#5B6478";
      svg.append(
        svgEl("rect", { x: cx - bw / 2, y, width: bw, height: bh, rx: 10, fill }),
        svgEl("text", { x: cx, y: y - 20, "text-anchor": "middle", "font-size": 30, "font-weight": 800, fill: labelColor }, bar.display || `${val}%`),
        svgEl("text", { x: cx, y: baseY + 46, "text-anchor": "middle", "font-size": 25, "font-weight": bar.highlight ? 700 : 500, fill: bar.highlight ? "#2537B8" : "#5B6478" }, bar.label)
      );
      points.push(`${cx},${y}`);
    });

    if (points.length >= 2) {
      svg.append(svgEl("polyline", { points: points.join(" "), fill: "none", stroke: "#162473", "stroke-width": 4.5, "stroke-linecap": "round", "stroke-linejoin": "round" }));
      points.forEach((pt, idx) => {
        const [x, y] = pt.split(",");
        svg.append(svgEl("circle", { cx: x, cy: y, r: bars[idx]?.highlight ? 9 : 7, fill: "#FFFFFF", stroke: bars[idx]?.highlight ? "#2537B8" : "#162473", "stroke-width": 4 }));
      });
    }

    return svg;
  }

  let page = 0;

  function draw(index) {
    page = Math.max(0, Math.min(slides.length - 1, index));
    const record = slides[page];
    const { kind } = record;
    slide.id = "slide";
    slide.className = "slide " + kind;
    slide.dataset.slideId = record.id;
    slide.dataset.ready = "false";
    const background = theme.backgrounds?.[kind] || theme.backgrounds?.content;
    slide.style.backgroundImage = background ? "url(" + JSON.stringify(asset(background)) + ")" : "";
    slide.replaceChildren();

    const hero = ["cover", "section", "closing"].includes(kind);
    const head = element("header", null, "slide-head");
    const headings = element("div", null, "slide-head-left");
    const title = element("h1");
    if (kind === "cover" && Array.isArray(record.titleLines)) {
      title.textContent = record.titleLines[0] || "";
      if (record.titleLines[1]) title.append(element("span", record.titleLines[1], "accent-line"));
    } else {
      title.textContent = record.title;
    }

    if (!hero && kind !== "agenda") headings.append(title);
    head.append(headings);
    if (theme.logo && kind !== "section" && kind !== "closing") {
      head.append(image(theme.logo, report.organization || "Logo", "slide-logo"));
    }
    slide.append(head);

    const main = element("div", null, hero ? "slide-main hero" : "slide-main");

    if (kind === "cover") {
      const brandRow = element("div", null, "cover-brand-row");
      if (theme.logo) brandRow.append(image(theme.logo, "Brand Mark"));
      if (record.kicker) brandRow.append(element("p", record.kicker, "kicker"));
      main.append(brandRow, element("div", null, "hero-accent-bar"), title);
    } else if (kind === "section") {
      if (record.kicker) main.append(element("span", record.kicker, "part-pill"));
      main.append(element("div", null, "hero-accent-bar"), title);
    } else if (kind === "closing") {
      main.append(element("div", null, "hero-accent-bar"), title);
    }

    if (hero && record.lead) main.append(element("p", record.lead, "lead"));
    if (hero && record.meta) main.append(element("p", record.meta, "meta"));

    if (record.statusBanner) {
      const banner = element("div", null, "status-banner" + (record.statusBanner.type === "pilot" ? " is-pilot" : ""));
      if (record.statusBanner.pill) banner.append(statusPill(record.statusBanner.pill, record.statusBanner.type === "pilot" ? "pilot" : "primary"));
      banner.append(element("span", record.statusBanner.text));
      main.append(banner);
    }

    if (kind === "agenda") {
      const split = element("div", null, "agenda-split");
      const intro = element("div", null, "agenda-intro");
      intro.append(
        title,
        element("p", record.kicker || "CONTENTS", "agenda-en"),
        element("div", null, "hero-accent-bar"),
        element("p", record.lead || "", "agenda-desc")
      );
      const grid = element("div", null, "agenda-grid");
      for (const [idx, item] of (record.items || []).entries()) {
        const card = element("article", null, "agenda-card");
        const row = element("div", null, "agenda-head");
        row.append(element("span", item.number || String(idx + 1).padStart(2, "0"), "agenda-num"), element("strong", item.label));
        card.append(row, element("div", null, "agenda-rule"), element("p", item.text));
        grid.append(card);
      }
      split.append(intro, grid);
      main.append(split);
    }

    if (kind === "summary") {
      const cols = element("div", null, "summary-columns");
      for (const item of record.items || []) {
        const col = element("article", null, "summary-col");
        if (item.statusLabel) col.append(statusPill(item.statusLabel, item.statusType || "done"));
        if (item.value) col.append(element("span", item.value, "metric"));
        col.append(element("h2", item.label));
        if (item.text) col.append(element("p", item.text));
        cols.append(col);
      }
      main.append(cols);
    }

    if (kind === "chart") {
      const layout = element("div", null, "chart-layout");
      const left = element("section", null, "chart-panel");
      const cHead = element("div", null, "chart-head");
      cHead.append(element("h2", record.chartTitle || "核心趋势走势"));
      const legend = element("div", null, "chart-legend");
      const l1 = element("span", null, "legend-item");
      l1.append(element("span", null, "legend-swatch"), document.createTextNode(record.barLegend || "完成率"));
      const l2 = element("span", null, "legend-item");
      l2.append(element("span", null, "legend-line"), document.createTextNode(record.lineLegend || "提升趋势"));
      legend.append(l1, l2);
      cHead.append(legend);
      const svgWrap = element("div", null, "chart-svg-wrap");
      svgWrap.append(buildComboChart(record));
      left.append(cHead, svgWrap);

      const right = element("aside", null, "insight-panel");
      right.append(element("h2", record.insightTitle || "关键洞察"));
      for (const [idx, ins] of (record.insights || []).entries()) {
        const item = element("div", null, "insight-item");
        const iHead = element("div", null, "insight-item-head");
        iHead.append(element("span", String(idx + 1).padStart(2, "0"), "insight-num"), element("strong", ins.label));
        item.append(iHead, element("p", ins.text));
        right.append(item);
      }
      layout.append(left, right);
      main.append(layout);
    }

    if (kind === "case") {
      const grid = element("div", null, "case-grid");
      const prob = record.problem || {};
      const dark = element("section", null, "case-dark");
      if (prob.badge) dark.append(statusPill(prob.badge, "primary"));
      dark.append(element("h2", prob.heading || "改版前卡点"), element("div", null, "hero-accent-bar"));
      const pList = element("ul", null, "case-dark-list");
      for (const pt of prob.points || []) {
        const li = element("li");
        li.append(element("strong", pt.label), element("span", pt.text));
        pList.append(li);
      }
      dark.append(pList);

      const mid = element("section", null, "case-middle");
      mid.append(element("h2", record.middleHeading || "关键做法"));
      for (const [idx, act] of (record.actions || []).entries()) {
        const row = element("div", null, "case-step");
        row.append(element("span", String(idx + 1).padStart(2, "0"), "case-step-num"));
        const txt = element("div");
        txt.append(element("strong", act.label), element("p", act.text));
        row.append(txt);
        mid.append(row);
      }

      const res = record.results || {};
      const right = element("aside", null, "case-result");
      const top = element("div");
      if (res.badge) top.append(statusPill(res.badge, "done"));
      top.append(element("h2", res.heading || "已验证实绩"));
      for (const st of res.stats || []) {
        const block = element("div", null, "case-stat");
        block.append(element("strong", st.value), element("span", st.label));
        top.append(block);
      }
      right.append(top);
      if (res.note) {
        const box = element("div", null, "case-note-box");
        box.append(element("strong", "关键经验："), document.createTextNode(res.note));
        right.append(box);
      }
      grid.append(dark, mid, right);
      main.append(grid);
    }

    if (kind === "comparison") {
      const cards = element("div", null, "cards");
      for (const item of record.items || []) {
        const card = element("article", null, item.recommended ? "is-recommended" : "");
        const topRow = element("div", null, "card-top-row");
        if (item.badge) topRow.append(statusPill(item.badge, item.recommended ? "primary" : "planned"));
        topRow.append(element("h2", item.label));
        card.append(topRow);
        if (Array.isArray(item.rows) && item.rows.length) {
          const rows = element("div", null, "card-rows");
          for (const r of item.rows) {
            const row = element("div", null, "card-row" + (r.tone ? " is-" + r.tone : ""));
            row.append(element("strong", r.key), element("span", r.text));
            rows.append(row);
          }
          card.append(rows);
        }
        cards.append(card);
      }
      main.append(cards);
    }

    if (kind === "dual") {
      const grid = element("div", null, "dual-grid");
      const leftData = record.teamPanel || {};
      const left = element("section", null, "dual-col-ice");
      left.append(element("h2", leftData.heading || "跨职能运行状态"));
      for (const member of leftData.members || []) {
        const row = element("div", null, "team-row" + (member.statusType === "risk" ? " is-bottleneck" : ""));
        const top = element("div", null, "team-row-top");
        top.append(element("strong", member.role), statusPill(member.statusLabel, member.statusType || "done"));
        row.append(top, element("p", member.detail));
        left.append(row);
      }

      const right = element("section", null, "dual-right");
      const pts = element("div");
      for (const [idx, pt] of (record.highlights || []).entries()) {
        const block = element("div", null, "dual-point");
        block.append(element("span", String(idx + 1).padStart(2, "0"), "dual-point-badge" + (pt.tone === "risk" ? " is-risk" : "")));
        const body = element("div");
        body.append(element("h3", pt.label, pt.tone === "risk" ? "is-risk" : ""), element("p", pt.text));
        block.append(body);
        pts.append(block);
      }
      right.append(pts);
      if (record.resourceAsk) {
        const ask = element("div", null, "resource-ask-card");
        ask.append(statusPill(record.resourceAsk.badge || "明确资源诉求", "primary"));
        ask.append(element("h3", record.resourceAsk.title), element("p", record.resourceAsk.detail));
        right.append(ask);
      }
      grid.append(left, right);
      main.append(grid);
    }

    if (kind === "roadmap") {
      const wrap = element("div", null, "roadmap-wrap");
      const timeline = element("div", null, "roadmap-timeline");
      for (const [idx, step] of (record.steps || []).entries()) {
        const cls = "roadmap-step" + (step.statusType === "planned" ? " is-planned" : idx === 2 ? " is-next" : "");
        const col = element("article", null, cls);
        const headNode = element("div", null, "roadmap-node-head");
        headNode.append(
          element("span", step.phase, "roadmap-phase"),
          element("span", String(idx + 1).padStart(2, "0"), "roadmap-circle"),
          statusPill(step.statusLabel, step.statusType || "done")
        );
        col.append(headNode, element("h2", step.label), element("p", step.text));
        timeline.append(col);
      }
      wrap.append(timeline);
      main.append(wrap);
    }

    if (kind === "actions") {
      const list = element("ul", null, "action-list");
      for (const item of record.items || []) {
        const row = element("li");
        row.append(element("strong", item.label), element("span", item.text));
        list.append(row);
      }
      main.append(list);
    }

    if (kind === "evidence") {
      const evidence = element("div", null, "evidence-grid");
      const box = element("div", null, "evidence-points");
      const points = element("ul");
      for (const item of record.points || []) points.append(element("li", item));
      box.append(points);
      evidence.append(box);
      const figure = element("figure");
      figure.append(image(record.image, record.alt));
      if (record.caption) figure.append(element("figcaption", record.caption));
      evidence.append(figure);
      main.append(evidence);
    }

    if (kind === "matrix") {
      const table = element("table", null, "matrix-table");
      const thead = element("thead");
      const headRow = element("tr");
      for (const colName of record.headers || []) headRow.append(element("th", colName));
      thead.append(headRow);
      table.append(thead);
      const tbody = element("tbody");
      for (const row of record.rows || []) {
        const tr = element("tr");
        for (const cell of row) {
          const td = element("td");
          if (cell && typeof cell === "object" && cell.status) {
            td.append(statusPill(cell.text, cell.status));
          } else {
            td.textContent = String(cell ?? "");
          }
          tr.append(td);
        }
        tbody.append(tr);
      }
      table.append(tbody);
      main.append(table);
    }

    if (record.actionBar) {
      const bar = element("div", null, "action-bar");
      if (record.actionBar.label) bar.append(element("strong", record.actionBar.label));
      bar.append(element("span", record.actionBar.text));
      main.append(bar);
    }

    if (record.takeaway) {
      const bar = element("div", null, "takeaway");
      if (record.takeawayLabel) bar.append(element("strong", record.takeawayLabel));
      bar.append(document.createTextNode(record.takeaway));
      main.append(bar);
    }

    slide.append(main);
    const footer = element("footer", null, "slide-footer");
    footer.hidden = Boolean(theme.hideFooter);
    footer.append(element("span", report.footer || report.title), element("span", String(page + 1).padStart(2, "0")));
    slide.append(footer);
    byId("position").textContent = (page + 1) + " / " + slides.length;
    byId("previous").disabled = page === 0;
    byId("next").disabled = page === slides.length - 1;
    if (!capture) history.replaceState(null, "", "#" + (page + 1));
    slide.dataset.ready = "true";
  }

  function fit() {
    const pad = capture || document.fullscreenElement ? 0 : 28;
    const availW = Math.max(1, stage.clientWidth - pad);
    const availH = Math.max(1, stage.clientHeight - pad);
    const scale = Math.min(availW / 1920, availH / 1080);
    slide.style.setProperty("--scale", String(scale));
  }

  function setOverview(open) {
    overview.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) overview.querySelector("button")?.focus();
  }

  for (const [index, record] of slides.entries()) {
    const li = element("li");
    const button = element("button", `${String(index + 1).padStart(2, "0")} · ${record.title}`);
    button.type = "button";
    button.addEventListener("click", () => {
      draw(index);
      setOverview(false);
      toggle.focus();
    });
    li.append(button);
    byId("slide-list").append(li);
  }

  async function fullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await viewer.requestFullscreen();
    } catch {
      byId("position").textContent = (page + 1) + " / " + slides.length + " · 浏览器未允许全屏";
    }
  }

  byId("previous").onclick = () => draw(page - 1);
  byId("next").onclick = () => draw(page + 1);
  toggle.onclick = () => setOverview(overview.hidden);
  byId("fullscreen").onclick = fullscreen;
  document.addEventListener("keydown", (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey || (!overview.hidden && event.key !== "Escape")) return;
    if (event.key === " " && event.target.closest("button")) return;
    if (["ArrowRight", "ArrowDown", "PageDown", " "].includes(event.key)) draw(page + 1);
    else if (["ArrowLeft", "ArrowUp", "PageUp"].includes(event.key)) draw(page - 1);
    else if (event.key === "Home") draw(0);
    else if (event.key === "End") draw(slides.length - 1);
    else if (event.key.toLowerCase() === "f") fullscreen();
    else if (event.key === "Escape") setOverview(false);
    else return;
    event.preventDefault();
  });
  addEventListener("hashchange", () => draw((Number(location.hash.slice(1)) || 1) - 1));
  addEventListener("resize", fit);
  document.addEventListener("fullscreenchange", fit);
  new ResizeObserver(fit).observe(stage);
  draw((Number(capture ? query.get("page") : location.hash.slice(1)) || 1) - 1);
  fit();
})();
