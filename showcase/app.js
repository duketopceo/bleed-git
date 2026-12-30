(function () {
  "use strict";

  const data = window.BLEED_GIT_DATA;
  if (!data) {
    return;
  }

  const byId = (id) => document.getElementById(id);

  const escapeHtml = (value) =>
    String(value).replace(/[&<>"']/g, (character) => {
      const map = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      };
      return map[character];
    });

  const fmt = (value, digits) =>
    Number(value).toLocaleString("en-US", {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    });

  const bench = data.benchmark;

  const chartModes = {
    speedup: {
      label: "Speedup",
      title: "Speedup by case",
      sub: "Stock median wall time divided by Blood median wall time. Higher is better.",
      note: "Speedup = stock median ÷ Blood median. The dashed marker marks 1.0× parity.",
    },
    time: {
      label: "Wall time",
      title: "Median wall time by case",
      sub: "Lower is better. Blood and stock medians in milliseconds.",
      note: "Lower is better. Each pair shares one millisecond scale.",
    },
    rss: {
      label: "Peak RSS",
      title: "Peak RSS by case",
      sub: "Lower is better. Peak resident set size in MiB.",
      note: "Lower is better. Each pair shares one mebibyte scale.",
    },
  };

  let chartMode = "speedup";

  function renderBenchmarkStats() {
    const summary = bench.summary;
    const cards = [
      {
        value: fmt(summary.aggregate_ratio, 3),
        unit: "×",
        label: "Aggregate wall-time ratio",
        detail: `${fmt(summary.total_blood_ms, 0)} ms Blood vs ${fmt(summary.total_stock_ms, 0)} ms stock`,
      },
      {
        value: fmt(summary.geomean_speedup, 3),
        unit: "×",
        label: "Geomean speedup",
        detail: `Per-case ratio across ${summary.count} cases`,
      },
      {
        value: fmt(summary.min_speedup.value, 2),
        unit: "×",
        label: "Smallest speedup",
        detail: summary.min_speedup.id,
      },
      {
        value: fmt(summary.max_blood_rss, 1),
        unit: "MiB",
        label: "Peak Blood RSS",
        detail: `${fmt(summary.min_rss_margin.value, 1)} MiB smallest margin vs stock`,
      },
    ];

    byId("stat-grid").innerHTML = cards
      .map(
        (card) => `
        <div class="stat">
          <span class="stat-value">${escapeHtml(card.value)}<span class="stat-unit">${escapeHtml(card.unit)}</span></span>
          <span class="stat-label">${escapeHtml(card.label)}</span>
          <p class="stat-detail">${escapeHtml(card.detail)}</p>
        </div>`
      )
      .join("");
  }

  function axisFor(mode) {
    if (mode === "speedup") {
      const maxValue = Math.max(...bench.cases.map((item) => item.speedup));
      const max = Math.max(1, Math.ceil(maxValue));
      const ticks = Array.from({ length: max + 1 }, (_, index) => index);
      return {
        max,
        labels: ticks.map((value) => (value === 0 ? "0" : `${value}×`)),
      };
    }

    if (mode === "time") {
      const rawMax = Math.max(
        ...bench.cases.map((item) => Math.max(item.blood_ms, item.stock_ms))
      );
      const step = 500;
      const max = Math.max(step, Math.ceil(rawMax / step) * step);
      const count = Math.round(max / step);
      const ticks = Array.from({ length: count + 1 }, (_, index) => index * step);
      return {
        max,
        labels: ticks.map((value, index) =>
          index === ticks.length - 1 ? `${fmt(value, 0)} ms` : fmt(value, 0)
        ),
      };
    }

    const rawMax = Math.max(
      ...bench.cases.map((item) => Math.max(item.blood_rss, item.stock_rss))
    );
    const step = 5;
    const max = Math.max(step, Math.ceil(rawMax / step) * step);
    const count = Math.round(max / step);
    const ticks = Array.from({ length: count + 1 }, (_, index) => index * step);
    return {
      max,
      labels: ticks.map((value, index) =>
        index === ticks.length - 1 ? `${fmt(value, 0)} MiB` : fmt(value, 0)
      ),
    };
  }

  function widthPercent(value, max) {
    return Math.max(0, Math.min(100, (value / max) * 100)).toFixed(2);
  }

  function renderChart() {
    const titleEl = byId("chart-title");
    const subEl = byId("chart-sub");
    const noteEl = byId("chart-note");
    const legendEl = byId("chart-legend");
    const axisEl = byId("chart-axis");
    const chartEl = byId("chart");
    const modeSwitchEl = byId("mode-switch");
    const config = chartModes[chartMode];
    const axis = axisFor(chartMode);

    titleEl.textContent = config.title;
    subEl.textContent = config.sub;
    noteEl.textContent = config.note;

    modeSwitchEl.querySelectorAll("button[data-mode]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.mode === chartMode));
    });

    const axisMarkup = `<div class="axis-track">${axis.labels
      .map((label) => `<span>${escapeHtml(label)}</span>`)
      .join("")}</div>`;

    if (chartMode === "speedup") {
      legendEl.innerHTML = `
        <span class="legend-item"><span class="swatch blood"></span>Speedup</span>
        <span class="legend-item"><span class="swatch parity"></span>1.0× parity marker</span>`;

      chartEl.style.setProperty("--parity-x", `${(1 / axis.max) * 100}%`);
      axisEl.className = "chart-axis chart-axis--single";
      axisEl.innerHTML = `<span></span>${axisMarkup}<span></span>`;
      chartEl.className = "chart chart--single";
      chartEl.innerHTML = bench.cases
        .map((item) => {
          const width = widthPercent(item.speedup, axis.max);
          return `
            <div class="bar-row single">
              <span class="bar-label">${escapeHtml(item.id)}</span>
              <div class="bar-track single" aria-hidden="true">
                <span class="parity-marker" style="left: var(--parity-x)"></span>
                <span class="bar-fill speed" style="width: ${width}%"></span>
              </div>
              <span class="bar-value">${fmt(item.speedup, 2)}×</span>
            </div>`;
        })
        .join("");

      chartEl.setAttribute(
        "aria-label",
        `Horizontal bar chart of speedup for ${bench.summary.count} benchmark cases. Speedups range from ${fmt(bench.summary.min_speedup.value, 2)}x to ${fmt(bench.summary.max_speedup.value, 2)}x, with a geometric mean of ${fmt(bench.summary.geomean_speedup, 2)}x.`
      );
      return;
    }

    const isTime = chartMode === "time";
    const digits = isTime ? 2 : 1;
    const bloodKey = isTime ? "blood_ms" : "blood_rss";
    const stockKey = isTime ? "stock_ms" : "stock_rss";
    const unit = isTime ? "ms" : "MiB";
    const stockLabel = bench.stock_version.replace(/^git version\s+/, "");

    legendEl.innerHTML = `
      <span class="legend-item"><span class="swatch blood"></span>Blood</span>
      <span class="legend-item"><span class="swatch stock"></span>Stock Git ${escapeHtml(stockLabel)}</span>`;

    chartEl.style.removeProperty("--parity-x");
    axisEl.className = "chart-axis chart-axis--paired";
    axisEl.innerHTML = `<span></span>${axisMarkup}`;
    chartEl.className = "chart chart--paired";
    chartEl.innerHTML = bench.cases
      .map((item) => {
        const bloodValue = item[bloodKey];
        const stockValue = item[stockKey];
        const bloodWidth = widthPercent(bloodValue, axis.max);
        const stockWidth = widthPercent(stockValue, axis.max);
        return `
          <div class="bar-row paired">
            <span class="bar-label">${escapeHtml(item.id)}</span>
            <div class="bar-pair">
              <div class="bar-line" title="Blood ${escapeHtml(fmt(bloodValue, digits))} ${unit}">
                <div class="bar-track"><span class="bar-fill blood" style="width: ${bloodWidth}%"></span></div>
                <span class="bar-num">${fmt(bloodValue, digits)}</span>
              </div>
              <div class="bar-line" title="Stock ${escapeHtml(fmt(stockValue, digits))} ${unit}">
                <div class="bar-track"><span class="bar-fill stock" style="width: ${stockWidth}%"></span></div>
                <span class="bar-num">${fmt(stockValue, digits)}</span>
              </div>
            </div>
          </div>`;
      })
      .join("");

    chartEl.setAttribute(
      "aria-label",
      `Paired horizontal bar chart of ${
        isTime ? "median wall time in milliseconds" : "peak resident set size in MiB"
      } for ${bench.summary.count} cases. Blood is at or below stock in every case.`
    );
  }

  function initChartControls() {
    const modeSwitchEl = byId("mode-switch");
    modeSwitchEl.innerHTML = Object.entries(chartModes)
      .map(
        ([key, config]) =>
          `<button type="button" class="mode-btn" data-mode="${key}" aria-controls="chart" aria-pressed="${
            key === chartMode
          }">${escapeHtml(config.label)}</button>`
      )
      .join("");

    modeSwitchEl.addEventListener("click", (event) => {
      const target = event.target.closest("button[data-mode]");
      if (!target || target.dataset.mode === chartMode) {
        return;
      }
      chartMode = target.dataset.mode;
      renderChart();
    });
  }

  function renderTable() {
    const rows = bench.cases
      .map(
        (item) => `
          <tr>
            <th scope="row">${escapeHtml(item.id).replace(/_/g, "_<wbr>")}</th>
            <td>${fmt(item.blood_ms, 2)}</td>
            <td>${fmt(item.stock_ms, 2)}</td>
            <td class="win">${fmt(item.speedup, 2)}×</td>
            <td>${fmt(item.blood_rss, 1)}</td>
            <td>${fmt(item.stock_rss, 1)}</td>
          </tr>`
      )
      .join("");

    byId("benchmark-table").innerHTML = `
      <caption>All ${bench.summary.count} cases. Sorted by speedup.</caption>
      <thead>
        <tr>
          <th scope="col">Case</th>
          <th scope="col">Blood ms</th>
          <th scope="col">Stock ms</th>
          <th scope="col">Speedup</th>
          <th scope="col">Blood RSS MiB</th>
          <th scope="col">Stock RSS MiB</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>`;
  }

  function renderMethod() {
    const wallWins = bench.cases.filter((item) => item.blood_ms <= item.stock_ms).length;
    const rssWins = bench.cases.filter((item) => item.blood_rss <= item.stock_rss).length;
    const facts = [
      ["Host", `${bench.host} · ${bench.os}`],
      ["Runs", `${bench.runs} measured · ${bench.warmup} warmup`],
      ["Blood", `${bench.blood_version} · ${fmt(bench.binary_bytes.blood, 0)} bytes`],
      [
        "Stock",
        `${bench.stock_version} · ${fmt(bench.binary_bytes.stock, 0)} bytes + ${fmt(
          bench.binary_bytes.stock_exec_dir,
          0
        )}-byte exec dir`,
      ],
      [
        "Fixture",
        `${fmt(bench.fixture.source_files, 0)} files · ${fmt(
          bench.fixture.source_bytes,
          0
        )} bytes · ${fmt(bench.fixture.objects, 0)} objects · pack ${fmt(
          bench.fixture.pack_bytes,
          0
        )} bytes`,
      ],
      [
        "Gate",
        `${wallWins}/${bench.summary.count} wall · ${rssWins}/${bench.summary.count} RSS · 0 waivers`,
      ],
    ];

    byId("method-facts").innerHTML = facts
      .map(([term, value]) => `<dt>${escapeHtml(term)}</dt><dd>${escapeHtml(value)}</dd>`)
      .join("");
  }

  function renderGates() {
    const summary = data.gate_summary;
    const statusLabels = { pass: "PASS", open: "OPEN", not_run: "NOT RUN" };
    const statusClass = (status) => status.replace(/_/g, "-");

    byId("gate-pass-count").textContent = summary.pass;
    byId("gate-total-count").textContent = summary.total;
    byId("verify-caption").textContent = `Captured ${data.verification.captured} on ${data.verification.host}. Commands and outcomes are shown verbatim.`;

    byId("gate-breakdown").innerHTML = [
      `<span class="gate-count pass">${summary.pass} pass</span>`,
      `<span class="gate-count open">${summary.open} open</span>`,
      `<span class="gate-count not-run">${summary.not_run} not run</span>`,
    ].join("");

    byId("gate-grid").innerHTML = data.verification.gates
      .map(
        (gate) => `
          <article class="gate${gate.status === "open" ? " is-open" : ""}">
            <span class="gate-status ${statusClass(gate.status)}">${escapeHtml(
              statusLabels[gate.status] || gate.status
            )}</span>
            <div class="gate-body">
              <p class="gate-label">${escapeHtml(gate.label)}</p>
              <code class="gate-command">${escapeHtml(gate.command)}</code>
              <p class="gate-outcome">${escapeHtml(gate.outcome)}</p>
            </div>
          </article>`
      )
      .join("");
  }

  function renderSurface() {
    const commands = data.commands;
    const total = commands.total;
    const segments = [
      { key: "implemented", label: "Implemented", value: commands.counts.implemented, swatch: "impl" },
      { key: "partial", label: "Partial", value: commands.counts.partial, swatch: "partial" },
      { key: "deferred", label: "Deferred", value: commands.counts.deferred, swatch: "deferred" },
    ];

    const bar = byId("surface-bar");
    bar.innerHTML = segments
      .map(
        (segment) =>
          `<span class="surface-seg ${segment.key}" style="width: ${(
            (segment.value / total) *
            100
          ).toFixed(2)}%"></span>`
      )
      .join("");
    bar.setAttribute(
      "aria-label",
      `Command status bar: ${commands.implemented} implemented, ${commands.counts.partial} partial, ${commands.counts.deferred} deferred out of ${total} names.`
    );

    byId("surface-legend").innerHTML = segments
      .map(
        (segment) =>
          `<span class="legend-item"><span class="swatch ${segment.swatch}"></span><span><span class="count">${segment.value}</span> ${escapeHtml(
            segment.label
          )} · ${fmt((segment.value / total) * 100, 1)}%</span></span>`
      )
      .join("");

    const renderExceptions = (items) =>
      items
        .map(
          (item) => `
            <article class="exception">
              <h4 class="exception-name">${escapeHtml(item.name)}</h4>
              <p class="exception-note">${escapeHtml(item.note)}</p>
            </article>`
        )
        .join("");

    byId("partial-list").innerHTML = renderExceptions(commands.partial);
    byId("deferred-list").innerHTML = renderExceptions(commands.deferred);

    byId("limit-grid").innerHTML = data.verification.limits
      .map(
        (limit) => `
          <article class="limit-card">
            <p class="limit-label">${escapeHtml(limit.label)}</p>
            <h3 class="limit-title">${escapeHtml(limit.title)}</h3>
            <p class="limit-body">${escapeHtml(limit.body)}</p>
          </article>`
      )
      .join("");
  }

  function renderImplementation() {
    const source = data.source;
    const stats = [
      { value: fmt(source.files, 0), label: ".blood files" },
      { value: fmt(source.lines, 0), label: "source lines" },
      { value: fmt(source.package_count, 0), label: "packages" },
      { value: "0", label: "FFI · shims · shell-outs" },
    ];

    byId("impl-stats").innerHTML = stats
      .map(
        (stat) => `
          <div class="impl-stat">
            <span class="impl-stat-value">${escapeHtml(stat.value)}</span>
            <span class="impl-stat-label">${escapeHtml(stat.label)}</span>
          </div>`
      )
      .join("");

    byId("unit-grid").innerHTML = data.units
      .map(
        (unit) => `
          <article class="unit-card">
            <span class="unit-id">U${String(unit.number).padStart(2, "0")}</span>
            <h4 class="unit-title">${escapeHtml(unit.title)}</h4>
          </article>`
      )
      .join("");
  }

  function renderRelease() {
    const release = data.verification.release;
    const columns = [
      { key: "ready", title: "Ready now", marker: "ready" },
      { key: "before", title: "Before v0.1.0 tag", marker: "before" },
      { key: "after", title: "After v0.1.0", marker: "after" },
    ];

    byId("release-lists").innerHTML = columns
      .map((column) => {
        const items = release[column.key] || [];
        return `
          <div class="release-col">
            <div class="release-col-head">
              <h3>${escapeHtml(column.title)}</h3>
              <span class="release-count">${items.length} item${items.length === 1 ? "" : "s"}</span>
            </div>
            <ul class="release-list">
              ${items
                .map(
                  (item) => `
                    <li class="release-item">
                      <span class="marker ${column.marker}" aria-hidden="true"></span>
                      <span>${escapeHtml(item)}</span>
                    </li>`
                )
                .join("")}
            </ul>
          </div>`;
      })
      .join("");
  }

  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (error) {
        // Fall through to the selection-based fallback.
      }
    }

    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.top = "-1000px";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.focus();
    area.select();

    let copied = false;
    try {
      copied = document.execCommand("copy");
    } catch (error) {
      copied = false;
    }
    document.body.removeChild(area);
    return copied;
  }

  function initCopyButtons() {
    document.querySelectorAll(".copy-btn").forEach((button) => {
      button.hidden = false;
      button.addEventListener("click", async () => {
        const text = button.getAttribute("data-copy") || "";
        const label = button.textContent;
        const copied = await copyText(text);
        button.textContent = copied ? "Copied" : "Copy failed";

        if (!copied) {
          const block = button.closest(".command-block");
          const code = block ? block.querySelector("pre code") : null;
          if (code) {
            const range = document.createRange();
            range.selectNodeContents(code);
            const selection = window.getSelection();
            if (selection) {
              selection.removeAllRanges();
              selection.addRange(range);
            }
          }
        }

        window.setTimeout(() => {
          button.textContent = label;
        }, 1600);
      });
    });
  }

  renderBenchmarkStats();
  initChartControls();
  renderChart();
  renderTable();
  renderMethod();
  renderGates();
  renderSurface();
  renderImplementation();
  renderRelease();
  initCopyButtons();
})();
