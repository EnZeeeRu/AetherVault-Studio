/* avs/ui/composer.js — Brave Leo Floating Composer, Custom /Skills, Unified +/📎 Menu & View Switcher */
(function () {
  window.customSkillsList = [];
  window.activeMainView = "chat";

  window.switchMainView = function (viewName) {
    window.activeMainView = viewName || "chat";
    const chatBox = document.getElementById("chat-box");
    const leoWrap = document.getElementById("leo-composer-wrap");
    const spellBar = document.getElementById("spellcheck-bar");
    const searchView = document.getElementById("view-search");
    const cloudView = document.getElementById("view-cloud");
    const tgView = document.getElementById("view-telegram");
    const worldView = document.getElementById("view-world");

    const isChat = (viewName === "chat");
    if (chatBox) chatBox.style.display = isChat ? "flex" : "none";
    if (leoWrap) leoWrap.style.display = isChat ? "flex" : "none";
    if (spellBar && !isChat) spellBar.style.display = "none";
    if (searchView) searchView.classList.toggle("active", viewName === "search");
    if (cloudView) cloudView.classList.toggle("active", viewName === "cloud");
    if (tgView) tgView.classList.toggle("active", viewName === "telegram");
    if (worldView) worldView.classList.toggle("active", viewName === "world");

    document.querySelectorAll(".avs-view-btn").forEach(b => {
      b.classList.toggle("active", b.getAttribute("data-view") === viewName);
    });
    // Give Search, Explorer & Telegram full widescreen breathing room by auto-hiding the right Control Sidebar
    document.body.classList.toggle("avs-view-wide", !isChat);
    if (viewName === "cloud" && typeof window.refreshCloudView === "function") window.refreshCloudView();
    if (viewName === "telegram" && typeof window.renderTelegramMirror === "function") window.renderTelegramMirror();
    if (viewName === "world" && typeof window.openWorldPulseView === "function") window.openWorldPulseView();
    if (viewName !== "world" && typeof window.pauseWorldPulseView === "function") window.pauseWorldPulseView();
    if (typeof closeAllMobileSidebars === "function") closeAllMobileSidebars();
  };

  function _syncDrawerToggleVisuals() {
    const collapsed = document.body.classList.contains("studio-drawer-collapsed") || document.body.classList.contains("avs-view-wide");
    const btn = document.getElementById("desktop-drawer-toggle-btn");
    if (btn) {
      btn.title = collapsed ? "Open Studio HUD Controls (Ctrl+\\)" : "Hide Studio HUD Controls (Ctrl+\\)";
      btn.classList.toggle("hud-drawer-open", !collapsed);
      const lbl = btn.querySelector(".hud-drawer-lbl");
      if (lbl) lbl.textContent = collapsed ? "HUD" : "Hide";
    }
    const edge = document.getElementById("avs-right-edge-handle");
    if (edge) {
      edge.style.display = collapsed ? "flex" : "none";
    }
  }

  window.toggleDesktopStudioDrawer = function (forceOpen) {
    if (typeof forceOpen === "boolean") {
      document.body.classList.remove("avs-view-wide");
      document.body.classList.toggle("studio-drawer-collapsed", !forceOpen);
    } else if (document.body.classList.contains("avs-view-wide")) {
      document.body.classList.remove("avs-view-wide");
      document.body.classList.remove("studio-drawer-collapsed");
    } else {
      document.body.classList.toggle("studio-drawer-collapsed");
    }
    const collapsed = document.body.classList.contains("studio-drawer-collapsed");
    try { localStorage.setItem("avs_drawer_collapsed", collapsed ? "1" : "0"); } catch (e) {}
    _syncDrawerToggleVisuals();
  };

  window.toggleLeoPopover = function (popId, evt) {
    if (evt) evt.stopPropagation();
    const target = document.getElementById(popId);
    if (!target) return;
    const willOpen = !target.classList.contains("open");
    document.querySelectorAll(".leo-popover.open").forEach(p => p.classList.remove("open"));
    if (willOpen) {
      target.classList.add("open");
      if (popId === "leo-skills-popover") loadAndRenderSkillsMenu();
    }
  };

  document.addEventListener("click", (e) => {
    if (!e.target.closest || !e.target.closest("#leo-composer")) {
      document.querySelectorAll(".leo-popover.open").forEach(p => p.classList.remove("open"));
    }
  });

  window.loadAndRenderSkillsMenu = async function () {
    try {
      const res = await fetch("/api/skills");
      const data = await res.json();
      if (data.ok && Array.isArray(data.skills)) window.customSkillsList = data.skills;
    } catch (e) {}
    const box = document.getElementById("leo-skills-scroll");
    if (!box) return;
    const byCat = {};
    (window.customSkillsList || []).forEach(s => {
      const cat = s.category || "Quick Actions";
      if (!byCat[cat]) byCat[cat] = [];
      byCat[cat].push(s);
    });
    let html = "";
    Object.keys(byCat).forEach(cat => {
      html += `<div class="leo-pop-cat">${escapeHtml(cat)}</div>`;
      byCat[cat].forEach(s => {
        const sid = escapeHtml(s.id).replace(/'/g, "&#39;");
        html += `
          <div class="leo-pop-item" onclick="applyCustomSkill('${sid}')">
            <span>${escapeHtml(s.label)}</span>
            <span class="del-btn" onclick="event.stopPropagation(); deleteCustomSkill('${sid}')" title="Remove shortcut">×</span>
          </div>`;
      });
    });
    box.innerHTML = html || '<div style="padding:10px;color:#9ca3af;font-size:0.78rem;">No quick actions yet. Click + New below!</div>';
  };

  window.applyCustomSkill = function (skillId) {
    const sk = (window.customSkillsList || []).find(s => s.id === skillId);
    document.querySelectorAll(".leo-popover.open").forEach(p => p.classList.remove("open"));
    if (!sk) return;
    const inp = document.getElementById("user-input");
    if (!inp) return;
    const cur = inp.value.trim();
    if (sk.prompt.endsWith("\n\n")) {
      inp.value = cur ? (sk.prompt + cur) : sk.prompt;
      inp.focus();
      if (typeof autoResizeChatInput === "function") autoResizeChatInput(inp);
    } else {
      inp.value = sk.prompt;
      if (typeof sendMessage === "function") sendMessage();
    }
  };

  window.createCustomSkillPrompt = async function () {
    const label = prompt("Quick Action name (e.g. 'Dialogue Polish', 'Check Lore'):");
    if (!label || !label.trim()) return;
    const category = prompt("Category (e.g. 'Lore & Writing', 'Rewrite', 'PC & Media'):", "Lore & Writing") || "Custom";
    const promptTxt = prompt("Prompt text (end with space/newline to wrap your input, or write a standalone command):", "Polish this dialogue in-character:\n\n");
    if (!promptTxt || !promptTxt.trim()) return;
    await fetch("/api/skills/save", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ label: label.trim(), category: category.trim(), prompt: promptTxt }),
    });
    await loadAndRenderSkillsMenu();
  };

  window.deleteCustomSkill = async function (skillId) {
    await fetch("/api/skills/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: skillId }),
    });
    await loadAndRenderSkillsMenu();
  };

  window.runQuickStarterPrompt = function (promptText) {
    const inp = document.getElementById("user-input");
    if (!inp) return;
    inp.value = String(promptText || "");
    inp.focus();
    inp.dispatchEvent(new Event("input", { bubbles: true }));
    if (typeof window.sendMessage === "function") window.sendMessage();
  };

  window.renderWelcomeStageIfEmpty = function () {
    const box = document.getElementById("chat-box");
    if (!box || box.children.length > 1) return;
    if (box.querySelector(".avs-welcome-stage")) return;
    const aiName = (window.workspaceConfig || {}).ai_name || "Aether";
    const stage = document.createElement("div");
    stage.className = "avs-welcome-stage";
    stage.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;">
        <div style="display:flex;align-items:center;gap:10px;">
          <img src="/logo.svg" style="width:34px;height:34px;" alt="AVS">
          <div>
            <div style="font-weight:700;font-size:1.02rem;color:#fff;">Welcome to ${escapeHtml(aiName)} · AetherVault Studio (Ether)</div>
            <div style="font-size:0.76rem;color:#9ca3af;">Local LLMs, Image &amp; Music Studio, PC Tools, Explorer &amp; World Pulse — drop any file or tap a starter below.</div>
          </div>
        </div>
        <button class="secondary small-btn" onclick="this.closest('.avs-welcome-stage').remove()">Hide</button>
      </div>
      <div class="avs-quickstart-strip">
        <button type="button" class="avs-qs-step" onclick="openStudioModal('tab-models')"><span>1</span> Pick Brain or HF Model</button>
        <button type="button" class="avs-qs-step" onclick="openStudioModal('tab-theme')"><span>2</span> Pick Theme &amp; Look</button>
        <button type="button" class="avs-qs-step" onclick="openUserCardInSettings(false)"><span>3</span> Set Persona &amp; Pin</button>
      </div>
      <div class="avs-starter-grid">
        <div class="avs-starter-card" onclick="runQuickStarterPrompt('Check my PC specs, RAM, and GPU status.')">
          <div style="font-weight:700;font-size:0.82rem;color:#38bdf8;">📊 Check My PC Specs</div>
          <div style="font-size:0.73rem;color:#9ca3af;margin-top:3px;">Test live ArVOS hardware &amp; system telemetry in one click.</div>
        </div>
        <div class="avs-starter-card" onclick="runQuickStarterPrompt('Search today\'s top technology news and summarize the highlights.')">
          <div style="font-weight:700;font-size:0.82rem;color:#34d399;">🌐 Search Today&apos;s News</div>
          <div style="font-size:0.73rem;color:#9ca3af;margin-top:3px;">Runs live web search with grounded inline source chips.</div>
        </div>
        <div class="avs-starter-card" onclick="runQuickStarterPrompt('Generate an atmospheric image of a neon rainy cyber cafe at night.')">
          <div style="font-weight:700;font-size:0.82rem;color:var(--accent-soft);">🎨 Generate an Image</div>
          <div style="font-size:0.73rem;color:#9ca3af;margin-top:3px;">Uses your active local Diffusers / .safetensors + LoRA checkpoint.</div>
        </div>
        <div class="avs-starter-card" onclick="runQuickStarterPrompt('Compose a 12-second chill lo-fi synthwave track.')">
          <div style="font-weight:700;font-size:0.82rem;color:#fbbf24;">🎵 Compose a Lo-Fi Track</div>
          <div style="font-size:0.73rem;color:#9ca3af;margin-top:3px;">Uses local ACE-Step / MusicGen / Stable Audio or built-in synth.</div>
        </div>
      </div>`;
    box.appendChild(stage);
  };

  setInterval(() => {
    const mPill = document.getElementById("leo-model-pill");
    const modePill = document.getElementById("leo-mode-pill");
    const topModel = document.getElementById("active-model-label");
    if (mPill && topModel) {
      const clean = (topModel.innerText || "Automatic").replace(/^(🧠 Model:|☁️ API:)\s*/, "").trim();
      mPill.innerText = (clean || "Automatic").slice(0, 24) + " ▾";
    }
    if (modePill) {
      modePill.innerText = (window.currentWorkspaceMode === "roleplay") ? "🎭 Roleplay" : "🛠️ Assistant";
    }
    const sPill = document.getElementById("leo-stream-pill");
    if (sPill) {
      const isStr = Boolean(window.workspaceConfig && window.workspaceConfig.stream_tokens === true);
      sPill.innerText = isStr ? "🌊 Stream" : "📋 Status";
      sPill.style.borderColor = isStr ? "#38bdf8" : "var(--accent-soft)";
    }
  }, 1500);

  try {
    const savedDrawer = localStorage.getItem("avs_drawer_collapsed");
    // Gemini-style clean canvas default: start collapsed on desktop unless explicitly pinned open ("0")
    if (savedDrawer === null || savedDrawer === "1") {
      document.body.classList.add("studio-drawer-collapsed");
    }
    _syncDrawerToggleVisuals();
  } catch (e) {}
  document.addEventListener("keydown", function (ev) {
    if ((ev.ctrlKey || ev.metaKey) && ev.key === "\\") {
      ev.preventDefault();
      window.toggleDesktopStudioDrawer();
    }
  });
})();
  window.applyQuickModelSwitch = function (modeVal) {
    const bm = document.getElementById("brain-mode-select");
    if (bm && modeVal) {
      bm.value = modeVal;
      if (typeof window.changeBrainMode === "function") window.changeBrainMode();
    }
  };
