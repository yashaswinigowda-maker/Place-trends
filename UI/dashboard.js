(function () {
  "use strict";

  var state = { data: null, range: 4, companies: [] };
  var colors = ["#a63aff", "#13d8eb", "#ffba32", "#4386ff", "#17c4ad", "#eb4cae"];
  var routeNames = ["home", "analytics", "companies", "students", "departments", "salaries", "ai-insights", "about"];
  var numberFormat = new Intl.NumberFormat("en-US");

  function escapeHtml(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (char) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char];
    });
  }

  function number(value) {
    return numberFormat.format(Number(value) || 0);
  }

  function lpa(value) {
    return value == null || !Number.isFinite(Number(value)) ? "N/A" : Number(value).toFixed(2) + " LPA";
  }

  function showStatus(message) {
    var status = document.getElementById("data-status");
    status.textContent = message;
    status.hidden = !message;
  }

  function routeFromHash() {
    var route = window.location.hash.replace(/^#/, "");
    if (route === "overview" || route === "") route = "home";
    if (routeNames.indexOf(route) === -1) route = "home";

    document.querySelectorAll("[data-view]").forEach(function (view) {
      view.hidden = view.dataset.view !== route;
    });
    document.querySelectorAll("[data-nav]").forEach(function (link) {
      if (link.dataset.nav === route) {
        link.setAttribute("aria-current", "page");
      } else {
        link.removeAttribute("aria-current");
      }
    });

    var mobileNav = document.getElementById("mobile-nav");
    var menuToggle = document.getElementById("menu-toggle");
    mobileNav.hidden = true;
    menuToggle.setAttribute("aria-expanded", "false");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function chartSvg(rows, height) {
    if (!rows.length) return '<p class="loading-note">No placement records are available.</p>';

    var width = 660;
    var top = 24;
    var bottom = height - 33;
    var left = 50;
    var right = width - 18;
    var maxRecords = Math.max.apply(null, rows.map(function (row) { return Number(row.records) || 0; }));
    var maxCompanies = Math.max.apply(null, rows.map(function (row) { return Number(row.unique_companies) || 0; }));
    var scaleMax = Math.max(1, Math.ceil(maxRecords / 100) * 100);
    var usableHeight = bottom - top;
    var step = (right - left) / rows.length;
    var barWidth = Math.min(42, step * 0.32);
    var bars = "";
    var points = [];
    var xLabels = "";
    var yLabels = "";

    for (var tick = 0; tick <= 4; tick += 1) {
      var value = Math.round((scaleMax / 4) * tick);
      var y = bottom - usableHeight * tick / 4;
      yLabels += '<line class="grid-line" x1="' + left + '" y1="' + y + '" x2="' + right + '" y2="' + y + '"></line>' +
        '<text class="axis-label" x="' + (left - 8) + '" y="' + (y + 3) + '" text-anchor="end">' + number(value) + '</text>';
    }

    rows.forEach(function (row, index) {
      var center = left + step * (index + 0.5);
      var records = Number(row.records) || 0;
      var companies = Number(row.unique_companies) || 0;
      var barHeight = usableHeight * records / scaleMax;
      var pointY = bottom - usableHeight * (maxCompanies ? companies / maxCompanies : 0);
      bars += '<rect x="' + (center - barWidth / 2) + '" y="' + (bottom - barHeight) + '" width="' + barWidth + '" height="' + barHeight + '" rx="8" fill="url(#barFill)"></rect>' +
        '<text class="chart-label value" x="' + center + '" y="' + (bottom - barHeight - 8) + '" text-anchor="middle">' + number(records) + '</text>';
      points.push(center + "," + pointY);
      xLabels += '<text class="chart-label" x="' + center + '" y="' + (bottom + 19) + '" text-anchor="middle">' + escapeHtml(row.academic_year) + '</text>';
    });

    var pointMarkup = rows.map(function (row, index) {
      var center = left + step * (index + 0.5);
      var companyCount = Number(row.unique_companies) || 0;
      var pointY = bottom - usableHeight * (maxCompanies ? companyCount / maxCompanies : 0);
      return '<circle class="trend-point" cx="' + center + '" cy="' + pointY + '" r="4"></circle>';
    }).join("");

    return '<svg viewBox="0 0 ' + width + " " + height + '" role="img" aria-label="Placement records and companies by academic year">' +
      '<defs><linearGradient id="barFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#b849ff"></stop><stop offset="53%" stop-color="#7657ff"></stop><stop offset="100%" stop-color="#18cfe9"></stop></linearGradient></defs>' +
      yLabels + bars + '<polyline class="trend-line" points="' + points.join(" ") + '"></polyline>' + pointMarkup + xLabels + "</svg>";
  }

  function renderTrend(range) {
    if (!state.data) return;
    var rows = state.data.annual.slice(-range);
    document.getElementById("trend-chart").innerHTML = chartSvg(rows, 235);
    document.getElementById("analytics-chart").innerHTML = chartSvg(state.data.annual, 365);
  }

  function renderCompanies() {
    if (!state.data) return;
    var rows = state.data.companies.slice(0, 5);
    document.getElementById("top-companies").innerHTML = rows.length ? rows.map(function (company) {
      var name = escapeHtml(company.company_name);
      var initial = escapeHtml((company.company_name || "?").trim().charAt(0).toUpperCase());
      return '<article class="company-tile"><span class="company-logo">' + initial + '</span><strong title="' + name + '">' + name + '</strong><small>' + number(company.recruitment_count) + ' records</small></article>';
    }).join("") : '<p class="loading-note">No recruiter records are available.</p>';

    var count = document.getElementById("company-count");
    count.textContent = number(state.data.companies.length) + " recruiters in verified records";
    state.companies = state.data.companies;
    renderCompanyTable("");
  }

  function renderCompanyTable(query) {
    var filtered = state.companies.filter(function (company) {
      return !query || (company.company_name || "").toLowerCase().indexOf(query.toLowerCase()) >= 0;
    });
    var table = document.getElementById("company-table");
    if (!filtered.length) {
      table.innerHTML = '<tr><td colspan="5">No companies match that search.</td></tr>';
      return;
    }
    table.innerHTML = filtered.map(function (company) {
      return "<tr><td>" + escapeHtml(company.company_name) + "</td><td>" + number(company.recruitment_count) +
        "</td><td>" + escapeHtml(company.active_years || "—") + "</td><td>" + escapeHtml(company.branches_hired || "—") +
        '</td><td><span class="status-pill">' + escapeHtml(company.recruiter_tier || "Recorded") + "</span></td></tr>";
    }).join("");
  }

  function renderBranches() {
    if (!state.data) return;
    var branches = state.data.branches;
    var total = branches.reduce(function (sum, branch) { return sum + (Number(branch.records) || 0); }, 0);
    var gradient = [];
    var cursor = 0;
    var legend = "";
    var bars = "";
    var table = "";

    branches.forEach(function (branch, index) {
      var share = total ? (Number(branch.records) || 0) / total * 100 : 0;
      var next = cursor + share;
      gradient.push(colors[index % colors.length] + " " + cursor.toFixed(2) + "% " + next.toFixed(2) + "%");
      cursor = next;
      if (index < 6) {
        legend += '<div class="legend-row"><i style="--legend-color:' + colors[index % colors.length] + '"></i><span>' +
          escapeHtml(branch.branch) + '</span><b>' + share.toFixed(1) + "%</b></div>";
      }
      bars += '<div class="dept-bar-row"><span>' + escapeHtml(branch.branch) + '</span><span class="dept-bar-track"><i style="width:' +
        share.toFixed(2) + '%"></i></span><span class="dept-bar-value">' + number(branch.records) + " · " + share.toFixed(1) + "%</span></div>";
      table += "<tr><td>" + escapeHtml(branch.branch) + "</td><td>" + number(branch.records) + "</td><td>" +
        number(branch.unique_students) + "</td><td>" + number(branch.unique_companies) + "</td><td>" + share.toFixed(1) + "%</td></tr>";
    });

    document.getElementById("department-donut").style.background = "conic-gradient(" + gradient.join(",") + ")";
    document.getElementById("donut-total").textContent = number(total);
    document.getElementById("department-legend").innerHTML = legend || '<p class="loading-note">No department records.</p>';
    document.getElementById("department-bars").innerHTML = bars || '<p class="loading-note">No department records.</p>';
    document.getElementById("department-table").innerHTML = table || '<tr><td colspan="5">No department records.</td></tr>';
  }

  function renderAnnual() {
    if (!state.data) return;
    var annual = state.data.annual;
    document.getElementById("annual-table").innerHTML = annual.map(function (row) {
      return "<tr><td>" + escapeHtml(row.academic_year) + '</td><td><span class="status-pill">' +
        escapeHtml(row.status) + "</span></td><td>" + number(row.records) + "</td><td>" +
        number(row.unique_students) + "</td><td>" + number(row.unique_companies) + "</td></tr>";
    }).join("");
    document.getElementById("student-table").innerHTML = annual.map(function (row) {
      return "<tr><td>" + escapeHtml(row.academic_year) + "</td><td>" + number(row.unique_students) +
        "</td><td>" + number(row.records) + "</td><td>" + number(row.unique_companies) +
        '</td><td><span class="status-pill">' + escapeHtml(row.status) + "</span></td></tr>";
    }).join("");
  }

  function renderInsights() {
    if (!state.data) return;
    var list = document.getElementById("insight-list");
    list.innerHTML = state.data.insights.map(function (insight, index) {
      return '<article class="insight-card"><div class="insight-meta"><span><span class="icon">auto_awesome</span> Dataset insight</span><span>' +
        String(index + 1).padStart(2, "0") + "</span></div><p>" + escapeHtml(insight) + "</p></article>";
    }).join("") || '<p class="loading-note">No insights are available for the current dataset.</p>';
  }

  function renderSalaryHistogram(element, distribution) {
    var maxCount = Math.max.apply(null, distribution.map(function (item) { return Number(item.count) || 0; })) || 1;
    element.innerHTML = distribution.map(function (item) {
      var count = Number(item.count) || 0;
      var width = count ? Math.max(2, count / maxCount * 100) : 0;
      return '<div class="histogram-row"><span class="histogram-range">' + escapeHtml(item.range) +
        '</span><span class="histogram-track"><i class="histogram-bar" style="width:' + width.toFixed(1) +
        '%"></i></span><b class="histogram-count">' + number(count) + "</b></div>";
    }).join("") || '<p class="loading-note">No synthetic salary values are available.</p>';
  }

  function renderSalaryDemo(salaryDemo) {
    var hasValues = salaryDemo && salaryDemo.available && salaryDemo.kpis;
    if (!hasValues) {
      document.getElementById("metric-highest-salary").textContent = "N/A";
      document.getElementById("metric-average-salary").textContent = "N/A";
      document.getElementById("salary-average").textContent = "N/A";
      document.getElementById("salary-highest").textContent = "N/A";
      document.getElementById("salary-count").textContent = "0";
      document.getElementById("salary-home-distribution").innerHTML =
        '<p class="loading-note">Synthetic salary data is not available.</p>';
      document.getElementById("salary-distribution").innerHTML =
        '<p class="loading-note">Synthetic salary data is not available.</p>';
      document.getElementById("salary-year-table").innerHTML =
        '<tr><td colspan="4">No synthetic salary data is available.</td></tr>';
      document.getElementById("salary-branch-table").innerHTML =
        '<tr><td colspan="4">No synthetic salary data is available.</td></tr>';
      document.getElementById("salary-company-table").innerHTML =
        '<tr><td colspan="4">No synthetic salary data is available.</td></tr>';
      return;
    }

    var kpis = salaryDemo.kpis;
    document.getElementById("metric-highest-salary").textContent = lpa(kpis.max_lpa);
    document.getElementById("metric-average-salary").textContent = lpa(kpis.avg_lpa);
    document.getElementById("salary-average").textContent = lpa(kpis.avg_lpa);
    document.getElementById("salary-highest").textContent = lpa(kpis.max_lpa);
    document.getElementById("salary-count").textContent = number(kpis.count);
    renderSalaryHistogram(document.getElementById("salary-home-distribution"), salaryDemo.distribution);
    renderSalaryHistogram(document.getElementById("salary-distribution"), salaryDemo.distribution);

    document.getElementById("salary-year-table").innerHTML = salaryDemo.by_year.map(function (row) {
      return "<tr><td>" + escapeHtml(row.Academic_Year) + "</td><td>" + lpa(row.Avg_LPA) +
        "</td><td>" + lpa(row.Max_LPA) + "</td><td>" + number(row.Records) + "</td></tr>";
    }).join("") || '<tr><td colspan="4">No synthetic salary data is available.</td></tr>';
    document.getElementById("salary-branch-table").innerHTML = salaryDemo.by_branch.map(function (row) {
      return "<tr><td>" + escapeHtml(row.Branch) + "</td><td>" + lpa(row.Avg_LPA) +
        "</td><td>" + lpa(row.Max_LPA) + "</td><td>" + number(row.Records) + "</td></tr>";
    }).join("") || '<tr><td colspan="4">No synthetic salary data is available.</td></tr>';
    document.getElementById("salary-company-table").innerHTML = salaryDemo.top_companies.map(function (row) {
      return "<tr><td>" + escapeHtml(row.Company) + "</td><td>" + lpa(row.Avg_LPA) +
        "</td><td>" + lpa(row.Max_LPA) + "</td><td>" + number(row.Records) + "</td></tr>";
    }).join("") || '<tr><td colspan="4">No synthetic salary data is available.</td></tr>';
  }

  function renderDashboard() {
    var data = state.data;
    if (!data) return;
    var kpis = data.kpis;
    document.getElementById("metric-students").textContent = number(kpis.unique_students);
    document.getElementById("metric-companies").textContent = number(kpis.companies);
    renderSalaryDemo(data.salary_demo);
    renderTrend(state.range);
    renderCompanies();
    renderBranches();
    renderAnnual();
    renderInsights();
  }

  function showAnswer(target, text, isError) {
    target.textContent = text;
    target.classList.toggle("error-message", Boolean(isError));
  }

  async function askAgent(query, form) {
    var answerTargets = document.querySelectorAll("[data-chat-answer]");
    answerTargets.forEach(function (target) { showAnswer(target, "Checking the placement data…", false); });
    var submit = form.querySelector('button[type="submit"]');
    submit.disabled = true;
    try {
      var response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: query })
      });
      var result = await response.json();
      if (!response.ok) throw new Error(result.error || "The agent request failed.");
      if (!result.answer) throw new Error("The agent returned no answer.");
      answerTargets.forEach(function (target) { showAnswer(target, result.answer, false); });
    } catch (error) {
      answerTargets.forEach(function (target) { showAnswer(target, "Unable to get an answer: " + error.message, true); });
    } finally {
      submit.disabled = false;
    }
  }

  function initializeInteractions() {
    window.addEventListener("hashchange", routeFromHash);
    routeFromHash();

    var menuToggle = document.getElementById("menu-toggle");
    var mobileNav = document.getElementById("mobile-nav");
    menuToggle.addEventListener("click", function () {
      mobileNav.hidden = !mobileNav.hidden;
      menuToggle.setAttribute("aria-expanded", String(!mobileNav.hidden));
    });

    document.querySelectorAll("[data-range]").forEach(function (button) {
      button.addEventListener("click", function () {
        state.range = Number(button.dataset.range);
        document.querySelectorAll("[data-range]").forEach(function (item) {
          item.setAttribute("aria-pressed", String(item === button));
        });
        renderTrend(state.range);
      });
    });

    document.getElementById("theme-toggle").addEventListener("click", function () {
      document.body.classList.toggle("light-mode");
    });
    document.getElementById("assistant-close").addEventListener("click", function () {
      var panel = document.getElementById("assistant-panel");
      var collapsed = panel.classList.toggle("assistant-collapsed");
      document.getElementById("assistant-close").setAttribute("aria-label", collapsed ? "Expand assistant" : "Collapse assistant");
      document.getElementById("assistant-close").querySelector(".icon").textContent = collapsed ? "open_in_full" : "close";
    });

    document.querySelectorAll("[data-chat-form]").forEach(function (form) {
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        var input = form.querySelector("[data-chat-input]");
        var query = input.value.trim();
        if (!query) {
          input.focus();
          return;
        }
        askAgent(query, form);
      });
    });

    document.querySelectorAll("[data-question]").forEach(function (button) {
      button.addEventListener("click", function () {
        var input = document.getElementById("assistant-input");
        input.value = button.dataset.question;
        askAgent(input.value, document.querySelector(".assistant-form"));
      });
    });

    document.getElementById("company-search").addEventListener("input", function (event) {
      renderCompanyTable(event.target.value.trim());
    });
    document.getElementById("voice-button").addEventListener("click", function () {
      showStatus("Voice input is not configured. Type your question in the assistant field.");
      window.setTimeout(function () { showStatus(""); }, 4500);
    });
  }

  async function loadDashboard() {
    try {
      var response = await fetch("/api/dashboard");
      var payload = await response.json();
      if (!response.ok) throw new Error(payload.error || "Dashboard data request failed.");
      if (!payload.kpis || !Array.isArray(payload.annual) || !Array.isArray(payload.branches) ||
          !Array.isArray(payload.companies) || !payload.salary_demo || !Array.isArray(payload.salary_demo.distribution) ||
          !Array.isArray(payload.salary_demo.by_year) || !Array.isArray(payload.salary_demo.by_branch) ||
          !Array.isArray(payload.salary_demo.top_companies)) {
        throw new Error("Dashboard data response is incomplete.");
      }
      state.data = payload;
      renderDashboard();
      showStatus("");
    } catch (error) {
      showStatus("Dashboard data could not be loaded: " + error.message);
      document.querySelectorAll(".loading-note").forEach(function (item) {
        item.textContent = "Data unavailable. Check the Python server and processed dataset.";
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    initializeInteractions();
    loadDashboard();
  });
})();
