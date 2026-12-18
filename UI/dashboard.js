(function () {
  "use strict";

  var state = { data: null, range: 4, companies: [] };
  var colors = ["#a63aff", "#13d8eb", "#ffba32", "#4386ff", "#17c4ad", "#eb4cae"];
  var routeNames = ["home", "analytics", "companies", "students", "departments", "salaries", "ai-insights", "about"];
  var numberFormat = new Intl.NumberFormat("en-US");
  var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var recognition = null;
  var recognitionActive = false;
  var recognitionToken = 0;
  var finalTranscript = "";
  var voiceTranscriptPending = false;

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

  function setVoiceState(nextState, message) {
    var card = document.getElementById("voice-card");
    var status = document.getElementById("voice-status");
    var error = document.getElementById("voice-error");
    var stop = document.getElementById("voice-stop");
    if (!card || !status) return;
    card.dataset.voiceState = nextState;
    card.classList.toggle("voice-listening", nextState === "LISTENING");
    card.classList.toggle("voice-processing", nextState === "PROCESSING");
    card.classList.toggle("voice-speaking", nextState === "SPEAKING");
    card.classList.toggle("voice-error-state", nextState === "ERROR");
    status.textContent = message || ({
      IDLE: "Ready to listen",
      LISTENING: "Listening… Speak now",
      PROCESSING: "Processing your question…",
      SPEAKING: "Speaking answer…",
      ERROR: "Voice unavailable"
    }[nextState] || "Ready to listen");
    error.hidden = nextState !== "ERROR";
    error.textContent = nextState === "ERROR" ? (message || "Voice input is unavailable.") : "";
    stop.hidden = nextState !== "LISTENING";
  }

  function styleChatTables(container) {
    container.querySelectorAll("table").forEach(function (table) {
      if (!table.parentElement.classList.contains("chat-table-scroll")) {
        var wrapper = document.createElement("div");
        wrapper.className = "chat-table-scroll";
        table.parentNode.insertBefore(wrapper, table);
        wrapper.appendChild(table);
      }
      table.classList.add("chat-table");
      var rows = Array.from(table.rows);
      if (!rows.length) return;
      var headers = Array.from(rows[0].cells);
      headers.forEach(function (header, columnIndex) {
        var cells = rows.slice(1).map(function (row) { return row.cells[columnIndex]; }).filter(Boolean);
        var headingSuggestsNumber = /\b(records?|count|students?|companies|recruiters|share|percent|salary|lpa|offers)\b/i.test(header.textContent);
        var cellsAreNumeric = cells.length && cells.every(function (cell) {
          return /^[-+]?[$₹]?\s*[\d,]+(?:\.\d+)?\s*(?:%|lpa|offers?|records?)?$/i.test(cell.textContent.trim());
        });
        if (headingSuggestsNumber || cellsAreNumeric) {
          header.classList.add("numeric-cell");
          cells.forEach(function (cell) { cell.classList.add("numeric-cell"); });
        }
      });
    });
  }

  function renderMarkdown(target, markdown) {
    if (!window.marked || !window.DOMPurify) {
      target.textContent = "This answer could not be safely formatted. Please try again.";
      return false;
    }
    var renderer = new window.marked.Renderer();
    renderer.html = function () { return ""; };
    var rendered = window.marked.parse(markdown, { gfm: true, breaks: true, renderer: renderer });
    target.innerHTML = window.DOMPurify.sanitize(rendered, { USE_PROFILES: { html: true } });
    styleChatTables(target);
    return true;
  }

  function addSpeechControls(container) {
    var controls = document.createElement("div");
    controls.className = "speech-controls";
    controls.setAttribute("aria-label", "Answer playback controls");
    [
      ["play", "replay", "Replay answer"],
      ["pause", "pause", "Pause speech"],
      ["resume", "play_arrow", "Resume speech"],
      ["stop", "stop", "Stop speech"]
    ].forEach(function (item) {
      var button = document.createElement("button");
      button.type = "button";
      button.className = "speech-control";
      button.dataset.speechAction = item[0];
      button.setAttribute("aria-label", item[2]);
      button.title = item[2];
      button.innerHTML = '<span class="icon">' + item[1] + "</span>";
      controls.appendChild(button);
    });
    container.appendChild(controls);
  }

  function renderAnswer(target, result) {
    target.replaceChildren();
    target.classList.remove("error-message");
    var body = document.createElement("div");
    body.className = "chat-answer-body";
    renderMarkdown(body, result.answer);
    target.appendChild(body);

    var meta = document.createElement("div");
    meta.className = "answer-meta";
    var evidenceMatched = !result.evidence || result.evidence.matched !== false;
    var verification = evidenceMatched ? (result.badge || "Verified against dataset") : "No matching placement evidence";
    var sources = result.evidence && Array.isArray(result.evidence.source_files)
      ? result.evidence.source_files
      : [];
    meta.textContent = evidenceMatched
      ? verification + (sources.length ? " · Source: " + sources.join(", ") : " · Source: verified PlaceTrends placement records")
      : verification;
    if (result.status === "llm_error" || result.status === "missing_api_key") {
      meta.textContent += " · AI narrative unavailable; showing verified local results";
    }
    target.appendChild(meta);
    addSpeechControls(target);
  }

  function appendUserMessage(messages, text) {
    var bubble = document.createElement("div");
    bubble.className = "message-bubble user-message";
    bubble.textContent = text;
    messages.appendChild(bubble);
    messages.scrollTop = messages.scrollHeight;
  }

  function appendAssistantMessage(messages, result) {
    var row = document.createElement("div");
    row.className = "assistant-message-row";
    var bubble = document.createElement("div");
    bubble.className = "answer-box assistant-answer";
    row.appendChild(bubble);
    renderAnswer(bubble, result);
    messages.appendChild(row);
    messages.scrollTop = messages.scrollHeight;
    return bubble.querySelector(".chat-answer-body");
  }

  function getSpokenAnswer(answerBody) {
    var content = answerBody.cloneNode(true);
    content.querySelectorAll(".speech-controls, .answer-meta").forEach(function (element) { element.remove(); });
    var tableSummaries = [];
    content.querySelectorAll("table").forEach(function (table) {
      var rows = Array.from(table.rows);
      var headers = rows.length ? Array.from(rows[0].cells).map(function (cell) { return cell.textContent.trim(); }) : [];
      rows.slice(1).forEach(function (row) {
        var values = Array.from(row.cells).map(function (cell) { return cell.textContent.trim(); });
        if (values.length < 2) return;
        var metric = headers[1] || headers.slice(1).join(", ");
        var label = values[0];
        var value = values[1];
        if (/records?|offers?|count|placements?/i.test(metric)) {
          var additionalMetrics = headers.slice(2).map(function (header, index) {
            return values[index + 2] ? header + ": " + values[index + 2] : "";
          }).filter(Boolean);
          tableSummaries.push(label + " has " + value + " " + metric.toLowerCase() +
            (additionalMetrics.length ? ", " + additionalMetrics.join(", ") : "") + ".");
        } else {
          tableSummaries.push(label + ": " + headers.slice(1).map(function (header, index) {
            return header + " " + (values[index + 1] || "");
          }).join(", ") + ".");
        }
      });
      table.remove();
    });
    var prose = content.textContent.replace(/<\/?[a-z][^>]*>/gi, "").replace(/\s+/g, " ").trim();
    return [prose].concat(tableSummaries).filter(Boolean).join(" ");
  }

  function speakAnswer(text) {
    if (!("speechSynthesis" in window) || !window.SpeechSynthesisUtterance) {
      setVoiceState("ERROR", "Speech playback is unavailable in this browser. Text chat still works.");
      return;
    }
    if (!text.trim()) {
      setVoiceState("ERROR", "There is no answer text to read aloud.");
      return;
    }
    window.speechSynthesis.cancel();
    var utterance = new window.SpeechSynthesisUtterance(text);
    utterance.lang = "en-IN";
    var voices = window.speechSynthesis.getVoices();
    var englishVoice = voices.find(function (voice) { return /^en(-|_)/i.test(voice.lang); });
    if (englishVoice) utterance.voice = englishVoice;
    utterance.onstart = function () { setVoiceState("SPEAKING"); };
    utterance.onend = function () { setVoiceState("IDLE"); };
    utterance.onerror = function (event) {
      if (event.error !== "canceled" && event.error !== "interrupted") {
        setVoiceState("ERROR", "Speech playback failed. You can still read the answer.");
      }
    };
    window.speechSynthesis.speak(utterance);
  }

  function setAssistantStatus(isOnline) {
    var status = document.getElementById("assistant-status");
    if (!status) return;
    status.classList.toggle("assistant-offline", !isOnline);
    status.lastChild.textContent = isOnline ? " Online" : " Offline";
  }

  async function askAgent(query, form) {
    var isAssistant = form.classList.contains("assistant-form");
    var messages = document.getElementById("assistant-messages");
    var target = form.parentElement.querySelector("[data-chat-answer]");
    var input = form.querySelector("[data-chat-input]");
    var submit = form.querySelector('button[type="submit"]');
    var fromVoice = isAssistant && voiceTranscriptPending;
    if (!query.trim() || recognitionActive) return;

    if (isAssistant) {
      appendUserMessage(messages, query);
      var loading = document.createElement("div");
      loading.className = "assistant-message-row loading-message";
      loading.textContent = "Analysing verified placement records…";
      messages.appendChild(loading);
      messages.scrollTop = messages.scrollHeight;
    } else {
      target.textContent = "Checking the placement data…";
      target.classList.remove("error-message");
    }
    if (fromVoice) setVoiceState("PROCESSING");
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

      if (isAssistant) {
        loading.remove();
        var answerBody = appendAssistantMessage(messages, result);
        input.value = "";
        var backendUnavailable = result.status === "llm_error" || result.status === "missing_api_key";
        if (fromVoice && backendUnavailable) {
          setVoiceState("ERROR", "AI narrative unavailable; reading the verified local response.");
          speakAnswer(getSpokenAnswer(answerBody));
        } else if (fromVoice) {
          speakAnswer(getSpokenAnswer(answerBody));
        } else {
          setVoiceState("IDLE");
        }
      } else {
        renderAnswer(target, result);
      }
      voiceTranscriptPending = false;
      setAssistantStatus(!backendUnavailable);
    } catch (error) {
      setAssistantStatus(false);
      if (isAssistant) {
        loading.remove();
        var errorRow = document.createElement("div");
        errorRow.className = "answer-box assistant-answer error-message";
        errorRow.textContent = "Unable to get an answer: " + error.message;
        messages.appendChild(errorRow);
        messages.scrollTop = messages.scrollHeight;
      } else {
        target.textContent = "Unable to get an answer: " + error.message;
        target.classList.add("error-message");
      }
      if (fromVoice) setVoiceState("ERROR", "The PlaceTrends AI backend is unavailable. Please try again.");
      voiceTranscriptPending = false;
    } finally {
      submit.disabled = false;
    }
  }

  function startVoiceRecognition() {
    if (!SpeechRecognition) {
      setVoiceState("ERROR", "Speech recognition is unsupported. Text chat works; Chrome or Edge is recommended.");
      return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setVoiceState("ERROR", "Microphone access requires a secure browser context. Text chat is still available.");
      return;
    }
    if (recognitionActive || recognition) return;

    var token = ++recognitionToken;
    finalTranscript = "";
    voiceTranscriptPending = false;
    setVoiceState("IDLE", "Requesting microphone permission…");
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
      stream.getTracks().forEach(function (track) { track.stop(); });
      if (token !== recognitionToken) return;

      var active = createRecognitionInstance("en-IN", token);
      startRecognitionInstance(active, token);
    }).catch(function (error) {
      if (token !== recognitionToken) return;
      var message = error.name === "NotFoundError" || error.name === "DevicesNotFoundError"
        ? "No microphone was detected. Connect a microphone and try again."
        : error.name === "NotAllowedError" || error.name === "PermissionDeniedError" || error.name === "SecurityError"
          ? "Microphone permission denied. Allow microphone access in browser settings."
          : "Microphone could not be started. Check browser permissions and try again.";
      setVoiceState("ERROR", message);
    });
  }

  function createRecognitionInstance(language, token) {
    var active = new SpeechRecognition();
    recognition = active;
    active.lang = language;
    active.interimResults = true;
    active.maxAlternatives = 1;
    active.onstart = function () {
      recognitionActive = true;
      setVoiceState("LISTENING");
    };
    active.onresult = function (event) {
      var finalText = "";
      for (var index = 0; index < event.results.length; index += 1) {
        if (event.results[index].isFinal) finalText += event.results[index][0].transcript;
      }
      finalTranscript = finalText.trim();
      if (finalTranscript) {
        document.getElementById("assistant-input").value = finalTranscript;
        voiceTranscriptPending = true;
      }
    };
    active.onerror = function (event) {
      if (event.error === "aborted" && !recognitionActive) return;
      var messagesByError = {
        "not-allowed": "Microphone permission denied. Allow microphone access in browser settings.",
        "service-not-allowed": "Speech recognition is blocked by browser permissions.",
        "audio-capture": "No microphone was detected. Connect a microphone and try again.",
        "network": "Speech recognition needs a network connection. Check your connection and retry.",
        "no-speech": "No speech was detected. Try again and speak clearly.",
        "language-not-supported": "Speech recognition does not support this language.",
        "language-unavailable": "English (India) is unavailable. Retrying with English (US)…"
      };
      if ((event.error === "language-unavailable" || event.error === "language-not-supported") && active.lang === "en-IN") {
        active.onend = null;
        recognitionActive = false;
        startRecognitionInstance(createRecognitionInstance("en-US", token), token);
        return;
      }
      recognitionActive = false;
      setVoiceState("ERROR", messagesByError[event.error] || "Speech recognition failed: " + event.error + ".");
    };
    active.onend = function () {
      recognitionActive = false;
      if (recognition === active) recognition = null;
      if (token !== recognitionToken) return;
      if (finalTranscript) {
        voiceTranscriptPending = true;
        setVoiceState("IDLE", "Transcript ready — review it, then send");
      } else if (cardHasState("LISTENING")) {
        setVoiceState("ERROR", "No complete speech transcript was captured. Please try again.");
      }
    };
    return active;
  }

  function startRecognitionInstance(active, token) {
    if (token !== recognitionToken) return;
    try {
      active.start();
    } catch (error) {
      recognition = null;
      recognitionActive = false;
      setVoiceState("ERROR", "Speech recognition could not start. Try again.");
    }
  }

  function cardHasState(expected) {
    return document.getElementById("voice-card").dataset.voiceState === expected;
  }

  function stopVoiceRecognition() {
    recognitionToken += 1;
    var active = recognition;
    recognition = null;
    recognitionActive = false;
    voiceTranscriptPending = Boolean(finalTranscript);
    if (active) {
      try { active.stop(); } catch (error) {
        try { active.abort(); } catch (abortError) { /* The recognition session may already have ended. */ }
      }
    }
    if (finalTranscript) {
      setVoiceState("IDLE", "Transcript ready — review it, then send");
    } else {
      setVoiceState("IDLE", "Listening stopped");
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
    document.getElementById("voice-button").addEventListener("click", startVoiceRecognition);
    document.getElementById("voice-stop").addEventListener("click", stopVoiceRecognition);
    document.getElementById("new-chat-button").addEventListener("click", function () {
      if (recognition) stopVoiceRecognition();
      else recognitionToken += 1;
      if ("speechSynthesis" in window) window.speechSynthesis.cancel();
      document.getElementById("assistant-messages").innerHTML =
        '<div class="message-bubble">Hello! I’m your PlaceTrends AI Agent. Ask me about placements, companies, departments, or available data.</div>';
      document.getElementById("assistant-input").value = "";
      voiceTranscriptPending = false;
      setVoiceState("IDLE");
    });
    document.addEventListener("click", function (event) {
      var button = event.target.closest("[data-speech-action]");
      if (!button) return;
      if (button.dataset.speechAction === "play") speakAnswer(getSpokenAnswer(button.closest(".assistant-answer, .answer-box").querySelector(".chat-answer-body")));
      if (button.dataset.speechAction === "pause" && "speechSynthesis" in window) window.speechSynthesis.pause();
      if (button.dataset.speechAction === "resume" && "speechSynthesis" in window) window.speechSynthesis.resume();
      if (button.dataset.speechAction === "stop" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        setVoiceState("IDLE", "Speech stopped");
      }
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
      setAssistantStatus(true);
      showStatus("");
    } catch (error) {
      setAssistantStatus(false);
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
