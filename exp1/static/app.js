/* CampusMate front-end — no frameworks, no build step. */
(() => {
  "use strict";

  const MAX_MESSAGE_LENGTH = 500;
  const MIN_TYPING_MS = 320;
  const INITIAL_SUGGESTIONS = [
    "Admission process",
    "Courses offered",
    "Fee structure",
    "Placement records",
  ];
  const WELCOME = {
    role: "bot",
    reply:
      "Hello! 👋 I'm CampusMate, your rule-based campus assistant.\n\n" +
      'Ask me about admissions, courses, fees, exams, hostel, placements, or type "help" to see every topic I can handle.',
    meta: { label: "Welcome" },
    variant: "welcome",
  };
  const BOT_ICON_SVG =
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
    '<path d="M5.2 4.5h13.6A2.7 2.7 0 0 1 21.5 7.2v7.1a2.7 2.7 0 0 1-2.7 2.7h-6.3L7 21v-4H5.2a2.7 2.7 0 0 1-2.7-2.7V7.2a2.7 2.7 0 0 1 2.7-2.7Z" fill="#FFFFFF"/>' +
    '<circle cx="8.2" cy="12.1" r="1.35" fill="#2B4BEE"/>' +
    '<circle cx="12" cy="12.1" r="1.35" fill="#2B4BEE"/>' +
    '<circle cx="15.8" cy="12.1" r="1.35" fill="#2B4BEE"/>' +
    "</svg>";

  const els = {
    form: document.getElementById("chat-form"),
    input: document.getElementById("message-input"),
    sendBtn: document.getElementById("send-btn"),
    messages: document.getElementById("messages"),
    suggestions: document.getElementById("suggestions"),
    clearChat: document.getElementById("clear-chat"),
    statTurns: document.getElementById("stat-turns"),
    statMatched: document.getElementById("stat-matched"),
    statFallbacks: document.getElementById("stat-fallbacks"),
    tabTrace: document.getElementById("tab-trace"),
    tabRulebook: document.getElementById("tab-rulebook"),
    tracePanel: document.getElementById("panel-trace"),
    rulebookPanel: document.getElementById("panel-rulebook"),
    ruleCount: document.getElementById("rule-count"),
    rulebookList: document.getElementById("rulebook-list"),
    traceEmpty: document.getElementById("trace-empty"),
    traceContent: document.getElementById("trace-content"),
    traceRaw: document.getElementById("trace-raw"),
    traceNormalized: document.getElementById("trace-normalized"),
    traceMatchStep: document.getElementById("trace-match-step"),
    traceRuleId: document.getElementById("trace-rule-id"),
    traceRuleName: document.getElementById("trace-rule-name"),
    traceTrigger: document.getElementById("trace-trigger"),
    traceCount: document.getElementById("trace-count"),
    traceLatency: document.getElementById("trace-latency"),
    traceSuggestions: document.getElementById("trace-suggestions"),
    traceWhy: document.getElementById("trace-why"),
    sampleBtn: document.getElementById("sample-btn"),
  };

  const state = {
    busy: false,
    turns: 0,
    matched: 0,
    fallbacks: 0,
    activeTab: "trace",
    rules: [],
    requestId: 0,
    abortController: null,
  };

  const prefersReducedMotion = () =>
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const delay = (ms) => new Promise((resolve) => window.setTimeout(resolve, ms));

  function createEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function focusInput() {
    const isTouch = window.matchMedia("(pointer: coarse)").matches;
    if (!isTouch && document.activeElement !== els.input) {
      els.input.focus({ preventScroll: true });
    }
  }

  function scrollToBottom() {
    window.requestAnimationFrame(() => {
      els.messages.scrollTo({
        top: els.messages.scrollHeight,
        behavior: prefersReducedMotion() ? "auto" : "smooth",
      });
    });
  }

  function setBusy(busy) {
    state.busy = busy;
    els.sendBtn.disabled = busy;
    els.suggestions.querySelectorAll("button").forEach((button) => {
      button.disabled = busy;
    });
    els.rulebookList.querySelectorAll("button").forEach((button) => {
      button.disabled = busy;
    });
  }

  function appendMessage({ role, reply, meta = null, variant = "rule" }) {
    const article = createEl(
      "article",
      `message message-${role}${variant === "error" ? " message-error" : ""} is-new`
    );

    if (role === "bot") {
      const avatar = createEl("div", "msg-avatar");
      avatar.setAttribute("aria-hidden", "true");
      avatar.innerHTML = BOT_ICON_SVG;
      article.appendChild(avatar);
    }

    const stack = createEl("div", "msg-stack");
    const bubble = createEl("div", "bubble");

    const speaker = createEl("span", "sr-only", role === "user" ? "You: " : "CampusMate: ");
    const text = createEl("p", "bubble-text", reply);
    bubble.append(speaker, text);
    stack.appendChild(bubble);

    if (role === "bot" && meta) {
      const metaRow = createEl("div", "msg-meta");
      const pill = createEl("span", "rule-pill");
      if (variant === "fallback") pill.classList.add("is-fallback");
      if (variant === "welcome") pill.classList.add("is-welcome");
      pill.textContent = meta.label ? meta.label : `${meta.id} · ${meta.name}`;
      metaRow.appendChild(pill);
      stack.appendChild(metaRow);
    }

    article.appendChild(stack);
    els.messages.appendChild(article);
    scrollToBottom();
    return article;
  }

  function showTyping() {
    const row = createEl("div", "message message-bot is-new");
    row.setAttribute("aria-label", "CampusMate is typing");

    const avatar = createEl("div", "msg-avatar");
    avatar.setAttribute("aria-hidden", "true");
    avatar.innerHTML = BOT_ICON_SVG;

    const bubble = createEl("div", "bubble typing-bubble");
    bubble.setAttribute("aria-hidden", "true");
    for (let i = 0; i < 3; i += 1) {
      bubble.appendChild(createEl("span", "typing-dot"));
    }

    row.append(avatar, bubble);
    els.messages.appendChild(row);
    scrollToBottom();
    return row;
  }

  function removeTyping(node) {
    if (node && node.parentNode) node.parentNode.removeChild(node);
  }

  function renderSuggestions(suggestions) {
    els.suggestions.replaceChildren();
    const items = (Array.isArray(suggestions) ? suggestions : [])
      .filter((item) => typeof item === "string" && item.trim())
      .slice(0, 5);

    items.forEach((text) => {
      const chip = createEl("button", "chip", text);
      chip.type = "button";
      chip.dataset.prompt = text;
      chip.disabled = state.busy;
      els.suggestions.appendChild(chip);
    });
  }

  function setStat(el, value, animate) {
    const next = String(value);
    if (el.textContent === next) return;
    el.textContent = next;
    if (
      animate &&
      !prefersReducedMotion() &&
      typeof el.animate === "function"
    ) {
      el.animate(
        [
          { transform: "translateY(-3px)", opacity: 0.45 },
          { transform: "translateY(0)", opacity: 1 },
        ],
        { duration: 220, easing: "ease-out" }
      );
    }
  }

  function updateStatsUI(animate = true) {
    setStat(els.statTurns, state.turns, animate);
    setStat(els.statMatched, state.matched, animate);
    setStat(els.statFallbacks, state.fallbacks, animate);
    els.statFallbacks.classList.toggle("has-value", state.fallbacks > 0);
  }

  function resetTrace() {
    els.traceEmpty.hidden = false;
    els.traceContent.hidden = true;
    els.traceContent.classList.remove("is-fresh");
    els.tracePanel.scrollTop = 0;
  }

  function formatLatency(value) {
    const ms = Number(value);
    if (!Number.isFinite(ms) || ms < 0) return "— ms";
    if (ms >= 10) return `${ms.toFixed(1)} ms`;
    if (ms >= 1) return `${ms.toFixed(2)} ms`;
    return `${ms.toFixed(3)} ms`;
  }

  function updateTrace(data) {
    const isFallback = Boolean(data.isFallback);
    const total = Number(data.rule.totalRules) || 0;
    const checked = Number(data.rule.checked) || 0;

    els.traceEmpty.hidden = true;
    els.traceContent.hidden = false;

    els.traceRaw.textContent = data.trace.rawInput;
    els.traceNormalized.textContent = data.trace.normalizedInput || "(empty)";
    els.traceRuleId.textContent = data.rule.id;
    els.traceRuleName.textContent = data.rule.name;
    els.traceMatchStep.classList.toggle("is-match", !isFallback);
    els.traceMatchStep.classList.toggle("is-fallback", isFallback);

    if (isFallback) {
      els.traceTrigger.textContent = "no rule matched → fallback reply";
      els.traceCount.textContent = `Checked all ${total} rules, top to bottom.`;
    } else {
      els.traceTrigger.textContent = `matched keyword: "${data.rule.matchedOn}"`;
      els.traceCount.textContent = `Checked ${checked} of ${total} rules. First match wins.`;
    }

    els.traceLatency.textContent = formatLatency(data.trace.latencyMs);
    const suggestionCount = Array.isArray(data.suggestions)
      ? data.suggestions.length
      : 0;
    els.traceSuggestions.textContent = `${suggestionCount} suggestion${
      suggestionCount === 1 ? "" : "s"
    }`;
    els.traceWhy.textContent = data.trace.why;

    els.traceContent.classList.remove("is-fresh");
    void els.traceContent.offsetWidth;
    els.traceContent.classList.add("is-fresh");
    els.tracePanel.scrollTop = 0;
    switchTab("trace");
  }

  function switchTab(name, { focus = false } = {}) {
    const tabs = [
      { name: "trace", tab: els.tabTrace, panel: els.tracePanel },
      { name: "rulebook", tab: els.tabRulebook, panel: els.rulebookPanel },
    ];
    state.activeTab = name;

    tabs.forEach(({ name: tabName, tab, panel }) => {
      const active = tabName === name;
      tab.classList.toggle("is-active", active);
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      panel.hidden = !active;
      if (active && focus) tab.focus();
    });
  }

  function renderRulebook() {
    els.rulebookList.replaceChildren();

    state.rules.forEach((rule) => {
      const row = createEl(
        "button",
        `rule-row${rule.isFallback ? " is-fallback" : ""}`
      );
      row.type = "button";
      row.dataset.prompt = rule.samplePrompt;
      row.title = `Send sample: ${rule.samplePrompt}`;
      row.setAttribute(
        "aria-label",
        `${rule.id} ${rule.name}. ${rule.description} Tap to ask: ${rule.samplePrompt}`
      );

      const top = createEl("span", "rule-row-top");
      top.append(
        createEl("span", "rule-id", rule.id),
        createEl("span", "rule-row-name", rule.name)
      );
      const go = createEl("span", "rule-row-go", "Try →");
      go.setAttribute("aria-hidden", "true");
      top.appendChild(go);

      row.append(top, createEl("span", "rule-row-desc", rule.description));

      const triggerWrap = createEl("span", "rule-triggers");
      const triggers = Array.isArray(rule.triggers) ? rule.triggers : [];
      if (rule.isFallback) {
        triggerWrap.appendChild(
          createEl("code", "rule-trigger", "catch-all for unmatched input")
        );
      } else {
        triggers.slice(0, 3).forEach((trigger) => {
          triggerWrap.appendChild(createEl("code", "rule-trigger", trigger));
        });
        if (triggers.length > 3) {
          triggerWrap.appendChild(
            createEl("span", "rule-more", `+${triggers.length - 3} more`)
          );
        }
      }
      row.appendChild(triggerWrap);

      row.addEventListener("click", () => sendMessage(rule.samplePrompt));
      els.rulebookList.appendChild(row);
    });
  }

  async function loadRules() {
    try {
      const response = await fetch("/api/rules", {
        headers: { Accept: "application/json" },
      });
      if (!response.ok) throw new Error(`Request failed (${response.status})`);
      const data = await response.json();
      if (!data || !Array.isArray(data.rules)) {
        throw new Error("Unexpected rulebook response");
      }
      state.rules = data.rules;
      els.ruleCount.textContent = String(data.rules.length);
      renderRulebook();
    } catch (_error) {
      els.rulebookList.replaceChildren(
        createEl(
          "p",
          "rulebook-status",
          "Rulebook unavailable. Make sure the Flask server is running, then refresh the page."
        )
      );
    }
  }

  function resetConversation({ focus = true } = {}) {
    state.requestId += 1;
    if (state.abortController) {
      state.abortController.abort();
      state.abortController = null;
    }
    state.turns = 0;
    state.matched = 0;
    state.fallbacks = 0;

    els.messages.replaceChildren();
    setBusy(false);
    updateStatsUI(false);
    appendMessage(WELCOME);
    renderSuggestions(INITIAL_SUGGESTIONS);
    resetTrace();
    switchTab("trace");
    if (focus) focusInput();
  }

  async function sendMessage(rawText) {
    const text = String(rawText ?? "").trim();
    if (!text || state.busy) return;

    if (text.length > MAX_MESSAGE_LENGTH) {
      appendMessage({
        role: "bot",
        reply: `Please keep each message under ${MAX_MESSAGE_LENGTH} characters and try again.`,
        meta: { label: "Input limit" },
        variant: "error",
      });
      return;
    }

    const requestId = state.requestId + 1;
    state.requestId = requestId;
    const controller = new AbortController();
    state.abortController = controller;

    setBusy(true);
    appendMessage({ role: "user", reply: text });
    els.input.value = "";
    const typing = showTyping();
    const startedAt = performance.now();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({ message: text }),
        signal: controller.signal,
      });

      let data = null;
      try {
        data = await response.json();
      } catch (_error) {
        data = null;
      }

      if (!response.ok) {
        throw new Error(
          data && typeof data.error === "string"
            ? data.error
            : `Request failed (${response.status}).`
        );
      }
      if (
        !data ||
        typeof data.reply !== "string" ||
        !data.rule ||
        !data.trace ||
        typeof data.trace.why !== "string"
      ) {
        throw new Error("The server sent an unexpected response.");
      }

      const elapsed = performance.now() - startedAt;
      if (elapsed < MIN_TYPING_MS) {
        await delay(MIN_TYPING_MS - elapsed);
      }
      if (requestId !== state.requestId) return;

      removeTyping(typing);
      appendMessage({
        role: "bot",
        reply: data.reply,
        meta: { id: data.rule.id, name: data.rule.name },
        variant: data.isFallback ? "fallback" : "rule",
      });

      state.turns += 1;
      if (data.isFallback) {
        state.fallbacks += 1;
      } else {
        state.matched += 1;
      }
      updateStatsUI(true);
      updateTrace(data);
      setBusy(false);
      renderSuggestions(data.suggestions);
      focusInput();
    } catch (error) {
      if (error && error.name === "AbortError") return;
      if (requestId !== state.requestId) return;

      removeTyping(typing);
      const messageText =
        error instanceof Error &&
        /^(Messages can be|Type a question)/.test(error.message)
          ? error.message
          : "I couldn't reach the Python rule engine. Make sure the Flask server is running, then try again.";

      appendMessage({
        role: "bot",
        reply: messageText,
        meta: { label: "Connection issue" },
        variant: "error",
      });
      setBusy(false);
      renderSuggestions(INITIAL_SUGGESTIONS);
    } finally {
      if (state.abortController === controller) {
        state.abortController = null;
      }
    }
  }

  function handleTabKeys(event) {
    const keys = ["ArrowLeft", "ArrowRight", "Home", "End"];
    if (!keys.includes(event.key)) return;
    event.preventDefault();

    let next = state.activeTab === "trace" ? "rulebook" : "trace";
    if (event.key === "Home") next = "trace";
    if (event.key === "End") next = "rulebook";
    switchTab(next, { focus: true });
  }

  function bindEvents() {
    els.form.addEventListener("submit", (event) => {
      event.preventDefault();
      sendMessage(els.input.value);
    });

    els.suggestions.addEventListener("click", (event) => {
      const chip = event.target.closest("button[data-prompt]");
      if (chip && !chip.disabled) sendMessage(chip.dataset.prompt);
    });

    els.sampleBtn.addEventListener("click", () => {
      sendMessage("What is the fee for CSE?");
    });

    els.clearChat.addEventListener("click", () => {
      els.clearChat.classList.remove("is-spinning");
      void els.clearChat.offsetWidth;
      els.clearChat.classList.add("is-spinning");
      window.setTimeout(() => els.clearChat.classList.remove("is-spinning"), 420);
      resetConversation({ focus: true });
    });

    els.tabTrace.addEventListener("click", () => switchTab("trace"));
    els.tabRulebook.addEventListener("click", () => switchTab("rulebook"));
    els.tabTrace.addEventListener("keydown", handleTabKeys);
    els.tabRulebook.addEventListener("keydown", handleTabKeys);
  }

  function init() {
    bindEvents();
    resetConversation({ focus: false });
    loadRules();
    focusInput();
  }

  init();
})();
