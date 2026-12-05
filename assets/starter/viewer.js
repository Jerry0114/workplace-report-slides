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

  function image(path, alt, className) {
    const img = element("img", null, className);
    img.src = asset(path);
    img.alt = alt || "";
    return img;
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

    const head = element("header", null, "slide-head");
    const headings = element("div");
    const hero = ["cover", "section", "closing"].includes(kind);
    if (record.kicker && kind !== "section") headings.append(element("p", record.kicker, "kicker"));
    const title = element("h1", record.title);
    if (!hero) headings.append(title);
    head.append(headings);
    if (theme.logo) head.append(image(theme.logo, report.organization || "Logo", "slide-logo"));
    slide.append(head);

    const main = element("div", null, hero ? "slide-main hero" : "slide-main");
    if (kind === "section" && record.kicker) main.append(element("span", record.kicker, "part-pill"));
    if (hero) main.append(title);
    if (record.lead) main.append(element("p", record.lead, "lead"));
    if (hero && record.meta) main.append(element("p", record.meta, "meta"));

    if (kind === "agenda") {
      const grid = element("div", null, "agenda-grid");
      for (const [idx, item] of (record.items || []).entries()) {
        const card = element("article", null, "agenda-card");
        const row = element("div", null, "agenda-head");
        row.append(
          element("span", item.number || String(idx + 1).padStart(2, "0"), "agenda-num"),
          element("strong", item.label)
        );
        card.append(row, element("p", item.text));
        grid.append(card);
      }
      main.append(grid);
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

    if (["summary", "comparison"].includes(kind)) {
      const cards = element("div", null, "cards");
      for (const item of record.items || []) {
        const card = element("article", null, item.recommended ? "is-recommended" : "");
        if (item.value) card.append(element("span", item.value, "metric"));
        if (item.delta) card.append(element("span", item.delta, "delta-tag"));
        card.append(element("h2", item.label));
        if (item.text) card.append(element("p", item.text));
        if (Array.isArray(item.points) && item.points.length) {
          const ul = element("ul", null, "card-points");
          for (const pt of item.points) ul.append(element("li", pt));
          card.append(ul);
        }
        cards.append(card);
      }
      main.append(cards);
    }

    if (kind === "dual") {
      const grid = element("div", null, "dual-grid");
      for (const col of record.columns || []) {
        const panel = element("section", null, "dual-col");
        panel.append(element("div", col.heading, "dual-bar"));
        const body = element("div", null, "dual-body");
        for (const group of col.groups || []) {
          const wrap = element("div", null, "dual-group");
          if (group.label) wrap.append(element("h3", group.label));
          const ul = element("ul");
          for (const pt of group.points || []) ul.append(element("li", pt));
          wrap.append(ul);
          body.append(wrap);
        }
        panel.append(body);
        grid.append(panel);
      }
      main.append(grid);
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
      const wrap = element("div", null, "matrix-wrap");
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
            td.append(element("span", cell.text, "status-pill " + cell.status));
          } else {
            td.textContent = String(cell ?? "");
          }
          tr.append(td);
        }
        tbody.append(tr);
      }
      table.append(tbody);
      wrap.append(table);
      main.append(wrap);
    }

    if (kind === "roadmap") {
      const grid = element("div", null, "roadmap-grid");
      for (const step of record.steps || []) {
        const card = element("article", null, "roadmap-step");
        if (step.phase) card.append(element("span", step.phase, "roadmap-phase"));
        card.append(element("h2", step.label), element("p", step.text));
        if (step.owner) card.append(element("div", step.owner, "roadmap-owner"));
        grid.append(card);
      }
      main.append(grid);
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
    const scale = Math.min(stage.clientWidth / 1920, stage.clientHeight / 1080);
    slide.style.setProperty("--scale", scale);
  }

  function setOverview(open) {
    overview.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) overview.querySelector("button")?.focus();
  }

  for (const [index, record] of slides.entries()) {
    const li = element("li");
    const button = element("button", record.title);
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
  new ResizeObserver(fit).observe(stage);
  draw((Number(capture ? query.get("page") : location.hash.slice(1)) || 1) - 1);
  fit();
})();
