(function () {
  "use strict";

  const data = window.WHOBW_DATA;

  if (!data) {
    document.body.insertAdjacentHTML("afterbegin", '<p class="empty-state">Dashboard data could not be loaded.</p>');
    return;
  }

  const number = new Intl.NumberFormat("en-US");
  const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
  const percent = (value) => `${Number(value).toFixed(2)}%`;

  const queryCopy = {
    activations: {
      number: "Question 1",
      title: "Who activated the most offers?",
      summary: "Count each non-empty activation timestamp and group the results by customer.",
      chartTitle: "Top customers by activated offers",
      chartNote: "Longer bars mean more activations.",
      rows: data.activationLeaders,
      columns: [
        ["Customer ID", "customerId", (v) => v],
        ["Activated offers", "activations", number.format]
      ],
      valueKey: "activations",
      valueFormat: number.format,
      sql: data.sql.activations
    },
    inactive: {
      number: "Question 2",
      title: "Who has not activated an offer recently?",
      summary: `Use the latest date in the snapshot as the reference point, then look back two months. ${number.format(data.inactiveCustomers.length)} customers qualify.`,
      chartTitle: "Inactive customers in the result",
      chartNote: "Missing dates indicate no recorded activation.",
      rows: data.inactiveCustomers,
      columns: [
        ["Customer ID", "customerId", (v) => v],
        ["Latest activation", "latestActivation", (v) => v || "No activation recorded"]
      ],
      valueKey: null,
      valueFormat: (v) => v,
      sql: data.sql.inactive
    },
    conversion: {
      number: "Question 3",
      title: "How often do activated offers get completed?",
      summary: "Divide verified activated offers by all activated offers for each customer. The chart groups customers into easy-to-read rate bands.",
      chartTitle: "Customers by conversion-rate band",
      chartNote: "The overall activation-to-completion rate is shown above.",
      rows: data.conversionLeaders,
      chartRows: data.conversionDistribution,
      columns: [
        ["Customer ID", "customerId", (v) => v],
        ["Activated", "activations", number.format],
        ["Completed", "completions", number.format],
        ["Conversion", "conversionRate", percent]
      ],
      valueKey: "customers",
      valueFormat: number.format,
      sql: data.sql.conversion
    },
    redemption: {
      number: "Question 4",
      title: "Which customers generated the most redemption value?",
      summary: "Multiply each verified redemption count by its offer amount, then sum the result by customer.",
      chartTitle: "Top customers by redemption value",
      chartNote: "Values are rounded to the nearest cent.",
      rows: data.redemptionLeaders,
      columns: [
        ["Customer ID", "customerId", (v) => v],
        ["Redemption value", "redemptionAmount", money.format]
      ],
      valueKey: "redemptionAmount",
      valueFormat: money.format,
      sql: data.sql.redemption
    }
  };

  let activeQuery = "activations";

  function renderMetrics() {
    const metrics = [
      ["Customers", number.format(data.kpis.customers), "Distinct customer IDs"],
      ["Activations", number.format(data.kpis.activations), "Offers with an activation date"],
      ["Completed", number.format(data.kpis.completions), "Activated and verified"],
      ["Redemption value", money.format(data.kpis.redemptionAmount), "Verified amount in the snapshot"]
    ];

    document.getElementById("metric-grid").innerHTML = metrics.map(([label, value, note]) => `
      <div class="metric-card">
        <span>${label}</span>
        <strong>${value}</strong>
        <small>${note}</small>
      </div>
    `).join("");

    document.getElementById("funnel-rate").textContent = `${number.format(data.kpis.completions)} completed · ${percent(data.kpis.conversionRate)} conversion`;
    requestAnimationFrame(() => {
      document.getElementById("funnel-fill").style.width = `${Math.max(data.kpis.conversionRate, 1)}%`;
    });
  }

  function filteredRows(config) {
    const term = document.getElementById("customer-search").value.trim();
    const limit = Number(document.getElementById("result-limit").value);
    const rows = term
      ? config.rows.filter((row) => String(row.customerId).includes(term))
      : config.rows;
    return rows.slice(0, limit);
  }

  function renderChart(config, tableRows) {
    const chart = document.getElementById("chart");
    const sourceRows = activeQuery === "conversion" && !document.getElementById("customer-search").value.trim()
      ? config.chartRows
      : tableRows;

    if (activeQuery === "inactive") {
      chart.innerHTML = `
        <div class="metric-card">
          <span>Customers outside the two-month window</span>
          <strong>${number.format(data.inactiveCustomers.length)}</strong>
          <small>${number.format(data.inactiveWithNoActivation)} have no recorded activation date.</small>
        </div>`;
      return;
    }

    if (!sourceRows.length) {
      chart.innerHTML = '<p class="empty-state">No matching customer found in this dashboard preview.</p>';
      return;
    }

    const valueKey = activeQuery === "conversion" && document.getElementById("customer-search").value.trim()
      ? "conversionRate"
      : config.valueKey;
    const maxValue = Math.max(...sourceRows.map((row) => Number(row[valueKey]) || 0), 1);
    const labelKey = activeQuery === "conversion" && !document.getElementById("customer-search").value.trim()
      ? "label"
      : "customerId";
    const formatter = valueKey === "conversionRate" ? percent : config.valueFormat;

    chart.innerHTML = sourceRows.map((row) => {
      const value = Number(row[valueKey]) || 0;
      const width = value === 0 ? 0.5 : Math.max(2, (value / maxValue) * 100);
      return `
        <div class="bar-row">
          <span class="bar-label" title="${row[labelKey]}">${row[labelKey]}</span>
          <span class="bar-track"><span class="bar-fill" style="width:${width}%"></span></span>
          <span class="bar-value">${formatter(value)}</span>
        </div>`;
    }).join("");
  }

  function renderTable(config, rows) {
    document.getElementById("table-head").innerHTML = `<tr>${config.columns.map(([label]) => `<th scope="col">${label}</th>`).join("")}</tr>`;
    document.getElementById("table-body").innerHTML = rows.length
      ? rows.map((row) => `<tr>${config.columns.map(([, key, formatter]) => `<td>${formatter(row[key])}</td>`).join("")}</tr>`).join("")
      : `<tr><td colspan="${config.columns.length}" class="empty-state">No matching rows</td></tr>`;
    document.getElementById("table-caption").textContent = `Showing ${number.format(rows.length)} result${rows.length === 1 ? "" : "s"}`;
  }

  function renderQuery() {
    const config = queryCopy[activeQuery];
    const rows = filteredRows(config);

    document.getElementById("question-number").textContent = config.number;
    document.getElementById("question-title").textContent = config.title;
    document.getElementById("question-summary").textContent = config.summary;
    document.getElementById("chart-title").textContent = config.chartTitle;
    document.getElementById("chart-note").textContent = config.chartNote;
    document.getElementById("sql-code").textContent = config.sql;

    renderChart(config, rows);
    renderTable(config, rows);
  }

  document.querySelectorAll(".query-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      activeQuery = tab.dataset.query;
      document.querySelectorAll(".query-tab").forEach((item) => {
        const selected = item === tab;
        item.classList.toggle("is-active", selected);
        item.setAttribute("aria-selected", String(selected));
      });
      document.getElementById("customer-search").value = "";
      renderQuery();
    });
  });

  document.getElementById("customer-search").addEventListener("input", renderQuery);
  document.getElementById("result-limit").addEventListener("change", renderQuery);

  renderMetrics();
  renderQuery();
})();
