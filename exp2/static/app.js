/**
 * CampusMate v2 — Frontend logic (Skill 02: Keyword Matching)
 * Vanilla ES modules, no build step. Accessible, responsive, safe rendering.
 */

(function () {
  "use strict";

  // ---------- DOM references ----------
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const sendBtn = document.getElementById("send-btn");
  const clearBtn = document.getElementById("clear-btn");
  const messagesEl = document.getElementById("chat-messages");
  const suggestionsEl = document.getElementById("chat-suggestions");
  const errorEl = document.getElementById("chat-error");
  const inspectorContent = document.getElementById("inspector-content");
  const inspectorStatus = document.getElementById("inspector-status");
  const intentDetails = document.getElementById("intent-details");
  const intentDetailContent = document.getElementById("intent-detail-content");
  const statMessages = document.getElementById("stat-messages");
  const statMatched = document.getElementById("stat-matched");
  const statFallback = document.getElementById("stat-fallback");
  const statLatency = document.getElementById("stat-latency");

  // ---------- State ----------
  let stats = { messages: 0, matched: 0, fallback: 0, totalLatency: 0 };
  let pendingRequest = false;
  let intentList = [];

  // ---------- Helpers ----------
  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function formatLatency(ms) {
    return Number(ms).toFixed(3);
  }

  function confidenceClass(conf) {
    if (conf >= 0.8) return "high";
    if (conf >= 0.5) return "med";
    return "low";
  }

  function confidenceLabel(conf) {
    if (conf >= 0.8) return "High";
    if (conf >= 0.5) return "Medium";
    return "Low";
  }

  function showError(msg) {
    errorEl.textContent = msg;
    errorEl.hidden = false;
    errorEl.classList.add("visible");
    setTimeout(() => {
      errorEl.classList.remove("visible");
      setTimeout(() => { errorEl.hidden = true; }, 200);
    }, 4000);
  }

  function updateStats() {
    statMessages.textContent = stats.messages;
    statMatched.textContent = stats.matched;
    statFallback.textContent = stats.fallback;
    statLatency.textContent = stats.messages ? formatLatency(stats.totalLatency / stats.messages) : "0.0";
  }

  function renderSuggestions(suggestions) {
    suggestionsEl.innerHTML = "";
    if (!suggestions || !suggestions.length) return;
    const frag = document.createDocumentFragment();
    suggestions.slice(0, 5).forEach(text => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "suggestion-chip";
      btn.textContent = text;
      btn.addEventListener("click", () => {
        input.value = text;
        form.dispatchEvent(new Event("submit", { cancelable: true }));
      });
      frag.appendChild(btn);
    });
    suggestionsEl.appendChild(frag);
  }

  // ---------- Message rendering ----------
  function createMessageElement(resp, isUser = false) {
    const wrapper = document.createElement("div");
    wrapper.className = `message ${isUser ? "user" : "bot"} ${resp.isFallback ? "fallback" : ""}`;
    wrapper.dataset.intent = resp.intent?.id ?? "fallback";

    // Bubble
    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    if (!isUser) {
      const pill = document.createElement("span");
      pill.className = "intent-pill";
      pill.dataset.intent = resp.intent?.id ?? "fallback";
      pill.textContent = resp.intent?.id ?? "fallback";
      bubble.appendChild(pill);
    }

    // Safe HTML rendering: we only allow our own markup (line breaks)
    const lines = resp.reply.split("\n");
    lines.forEach((line, i) => {
      if (i > 0) bubble.appendChild(document.createElement("br"));
      // Bold markdown **text**
      const parts = line.split(/(\*\*[^*]+\*\*)/);
      parts.forEach(part => {
        if (part.startsWith("**") && part.endsWith("**")) {
          const strong = document.createElement("strong");
          strong.textContent = part.slice(2, -2);
          bubble.appendChild(strong);
        } else {
          bubble.appendChild(document.createTextNode(part));
        }
      });
    });

    wrapper.appendChild(bubble);

    // Trace details (hidden by default)
    const trace = document.createElement("div");
    trace.className = "message-trace";
    trace.hidden = true;
    trace.innerHTML = `
      <details>
        <summary>Trace <span class="trace-badge ${resp.isFallback ? "fallback" : "matched"}">${resp.isFallback ? "fallback" : "matched"}</span></summary>
        <div class="trace-field"><span class="trace-label">Raw input:</span> <span class="trace-value">${escapeHtml(resp.trace.rawInput)}</span></div>
        <div class="trace-field"><span class="trace-label">Normalized:</span> <span class="trace-value">${escapeHtml(resp.trace.normalizedInput)}</span></div>
        <div class="trace-field"><span class="trace-label">Matched intent:</span> <span class="trace-value">${resp.intent?.id ?? "none"}</span></div>
        <div class="trace-field"><span class="trace-label">Matched keyword:</span> <span class="trace-value">${resp.trace.matchedKeyword ? `"${escapeHtml(resp.trace.matchedKeyword)}"` : "none"}</span></div>
        <div class="trace-field"><span class="trace-label">Intents checked:</span> <span class="trace-value">${resp.trace.intentsChecked} / ${resp.trace.totalIntents}</span></div>
        <div class="trace-field"><span class="trace-label">Latency:</span> <span class="trace-value">${formatLatency(resp.trace.latencyMs)} ms</span></div>
        <div class="trace-field"><span class="trace-label">Confidence:</span> <span class="trace-value">${resp.trace.confidence.toFixed(2)}</span></div>
        <div class="trace-field"><span class="trace-label">Why:</span> <span class="trace-value">${escapeHtml(resp.trace.why)}</span></div>
      </details>
    `;
    wrapper.appendChild(trace);

    // Click bubble to toggle trace
    bubble.addEventListener("click", () => {
      trace.hidden = !trace.hidden;
    });

    return wrapper;
  }

  function addMessage(resp, isUser = false) {
    const el = createMessageElement(resp, isUser);
    messagesEl.appendChild(el);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return el;
  }

  // ---------- Inspector rendering ----------
  function renderInspector(resp) {
    const t = resp.trace;
    const isFallback = resp.isFallback;

    inspectorStatus.textContent = isFallback ? "Fallback" : `Matched: ${resp.intent?.name ?? "unknown"}`;
    inspectorStatus.className = "badge " + (isFallback ? "" : "");
    if (isFallback) {
      inspectorStatus.style.background = "var(--coral-tint)";
      inspectorStatus.style.color = "var(--coral-dark)";
      inspectorStatus.style.borderColor = "var(--coral-tint-line)";
    } else {
      inspectorStatus.style.background = "var(--mint-tint)";
      inspectorStatus.style.color = "var(--mint-dark)";
      inspectorStatus.style.borderColor = "var(--mint-tint-line)";
    }

    inspectorContent.innerHTML = `
      <div class="trace-row">
        <span class="trace-label">Raw input:</span>
        <span class="trace-value">${escapeHtml(t.rawInput)}</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Normalized:</span>
        <span class="trace-value">${escapeHtml(t.normalizedInput)}</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Matched intent:</span>
        <span class="trace-value ${isFallback ? "fallback" : "highlight"}">${resp.intent?.id ?? "none"}</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Matched keyword:</span>
        <span class="trace-value ${isFallback ? "fallback" : "highlight"}">${t.matchedKeyword ? `"${escapeHtml(t.matchedKeyword)}"` : "none"}</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Intents checked:</span>
        <span class="trace-value">${t.intentsChecked} / ${t.totalIntents}</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Latency:</span>
        <span class="trace-value">${formatLatency(t.latencyMs)} ms</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Confidence:</span>
        <span class="trace-value confidence">${t.confidence.toFixed(2)} (${confidenceLabel(t.confidence)})</span>
      </div>
      <div class="trace-row">
        <span class="trace-label">Confidence bar:</span>
        <div class="confidence-bar" style="flex:1;">
          <div class="confidence-bar-fill ${confidenceClass(t.confidence)}" style="width: ${Math.round(t.confidence * 100)}%"></div>
        </div>
      </div>
      <div class="trace-row">
        <span class="trace-label">Why:</span>
        <span class="trace-value">${escapeHtml(t.why)}</span>
      </div>
    `;

    // Intent details
    if (resp.intent) {
      intentDetails.hidden = false;
      intentDetailContent.innerHTML = `
        <div class="detail-row"><span class="detail-label">ID:</span><span class="detail-value">${escapeHtml(resp.intent.id)}</span></div>
        <div class="detail-row"><span class="detail-label">Name:</span><span class="detail-value">${escapeHtml(resp.intent.name)}</span></div>
        <div class="detail-row"><span class="detail-label">Description:</span><span class="detail-value">${escapeHtml(resp.intent.description)}</span></div>
        <div class="detail-row"><span class="detail-label">Priority:</span><span class="detail-value">${resp.intent.priority}</span></div>
        <div class="detail-row"><span class="detail-label">Confidence:</span><span class="detail-value">${resp.intent.confidence.toFixed(2)}</span></div>
        <div class="detail-row"><span class="detail-label">Keywords (${resp.intent.keywords.length}):</span>
          <div class="keyword-list" style="flex:1;">
            ${resp.intent.keywords.map(k => `<span class="keyword-tag">${escapeHtml(k)}</span>`).join("")}
          </div>
        </div>
        <div class="detail-row"><span class="detail-label">Suggestions:</span>
          <div class="keyword-list" style="flex:1;">
            ${resp.intent.suggestions.map(s => `<span class="keyword-tag" style="background:var(--mint-tint);border-color:var(--mint-tint-line);color:var(--mint-dark);">${escapeHtml(s)}</span>`).join("")}
          </div>
        </div>
      `;
    } else {
      intentDetails.hidden = true;
    }
  }

  // ---------- Load intents for left panel ----------
  async function loadIntents() {
    try {
      const res = await fetch("/api/intents", { credentials: "same-origin" });
      if (!res.ok) throw new Error("Failed to load intents");
      const data = await res.json();
      intentList = data.intents || [];
      renderIntentChips(intentList);
    } catch (e) {
      console.warn("Could not load intents:", e);
    }
  }

  function renderIntentChips(intents) {
    const list = document.getElementById("intent-list");
    if (!list) return;
    list.innerHTML = "";
    const frag = document.createDocumentFragment();
    intents.forEach(intent => {
      if (intent.id === "fallback") return;
      const li = document.createElement("li");
      li.textContent = intent.name;
      li.title = `${intent.id} — ${intent.keywords.length} keywords — priority ${intent.priority}`;
      li.addEventListener("click", () => {
        input.value = intent.suggestions?.[0] ?? intent.keywords[0] ?? "";
        form.dispatchEvent(new Event("submit", { cancelable: true }));
      });
      frag.appendChild(li);
    });
    list.appendChild(frag);
  }

  // ---------- Send message ----------
  async function sendMessage(message) {
    if (pendingRequest) return;
    pendingRequest = true;
    sendBtn.disabled = true;
    input.disabled = true;
    clearBtn.disabled = true;

    // User message
    addMessage({ reply: message, isFallback: false, intent: null, trace: { rawInput: message, normalizedInput: "", intentsChecked: 0, totalIntents: 0, latencyMs: 0, confidence: 0, why: "", matchedKeyword: null }, suggestions: [] }, true);

    // Clear suggestions while loading
    renderSuggestions([]);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
        credentials: "same-origin",
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ error: "Request failed" }));
        throw new Error(err.error || `HTTP ${res.status}`);
      }

      const resp = await res.json();

      // Bot response
      addMessage(resp);

      // Update inspector
      renderInspector(resp);

      // Update stats
      stats.messages++;
      if (resp.isFallback) stats.fallback++; else stats.matched++;
      stats.totalLatency += resp.trace.latencyMs;
      updateStats();

      // Suggestions
      renderSuggestions(resp.suggestions);

    } catch (err) {
      showError(err.message || "Network error. Check console.");
      // Add error as bot message for context
      addMessage({
        reply: "Sorry, something went wrong. Please try again.",
        isFallback: true,
        intent: null,
        trace: { rawInput: message, normalizedInput: "", intentsChecked: 0, totalIntents: 0, latencyMs: 0, confidence: 0, why: "Network/API error", matchedKeyword: null },
        suggestions: ["Try again", "What can you do?"],
      });
    } finally {
      pendingRequest = false;
      sendBtn.disabled = false;
      input.disabled = false;
      clearBtn.disabled = false;
      input.focus();
    }
  }

  // ---------- Event listeners ----------
  form.addEventListener("submit", e => {
    e.preventDefault();
    const msg = input.value.trim();
    if (!msg) return;
    input.value = "";
    sendMessage(msg);
  });

  clearBtn.addEventListener("click", () => {
    if (pendingRequest) return;
    messagesEl.innerHTML = "";
    suggestionsEl.innerHTML = "";
    inspectorContent.innerHTML = '<p class="placeholder">Send a message to see the trace.</p>';
    inspectorStatus.textContent = "Waiting…";
    inspectorStatus.style.background = "";
    inspectorStatus.style.color = "";
    inspectorStatus.style.borderColor = "";
    intentDetails.hidden = true;
    stats = { messages: 0, matched: 0, fallback: 0, totalLatency: 0 };
    updateStats();
    // Re-add welcome message
    addMessage({
      reply: "Hello! 👋 I'm <strong>CampusMate v2</strong>, your keyword-matching campus assistant.\n\nAsk me about admissions, courses, fees, exams, hostel, placements, or type <kbd>help</kbd> to see every topic I can handle.",
      isFallback: false,
      intent: { id: "greeting", name: "Greeting" },
      trace: { rawInput: "(initial greeting)", normalizedInput: "(initial greeting)", intentsChecked: 0, totalIntents: 0, latencyMs: 0, confidence: 0.95, why: "Welcome message — no matching performed.", matchedKeyword: null },
      suggestions: ["What can you do?", "Courses offered", "Fee structure", "Admission process"],
    });
  });

  // Keyboard: Escape clears input
  input.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      input.blur();
      input.value = "";
    }
  });

  // ---------- Init ----------
  async function init() {
    await loadIntents();
    // Health check
    try {
      const res = await fetch("/api/health");
      if (res.ok) {
        const h = await res.json();
        console.log("CampusMate v2 health:", h);
      }
    } catch (e) {
      console.warn("Health check failed:", e);
    }
    input.focus();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();