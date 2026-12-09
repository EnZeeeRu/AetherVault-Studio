/* avs/ui/world_pulse.js — Windshield World Pulse: 0%-Idle-CPU 2D Leaflet + Optional 3D Globe OSINT View (v10.0.0 Ether) */
(function () {
  "use strict";

  const _esc = function (v) {
    return window.AvsDom ? window.AvsDom.escHtml(v) : String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
  };

  const _state = {
    active: false,
    mode: "2d",          // "2d" (Leaflet Lite default) | "3d" (Zero-dep Orthographic Globe Canvas)
    lat: -27.3671,       // Defaults to User Card pin once loaded
    lon: -55.8961,
    radiusKm: 250,
    layers: { quakes: true, satellites: true, flights: true, events: true, weather: true },
    data: { quakes: [], satellites: [], flights: [], events: [], weather: [] },
    credits: [],
    map: null,
    layerGroup: null,
    globeRotLon: -55.9,
    globeRotLat: -27.4,
    globeDragging: false,
    globeLastX: 0,
    globeLastY: 0,
    globePoints: [],
    pinLoaded: false,
  };

  const _LAYER_COLORS = {
    quakes: "#f97316",
    satellites: "#38bdf8",
    flights: "#a78bfa",
    weather: "#34d399",
    events: "#facc15",
  };

  const _LAYER_ICONS = {
    quakes: "🌋",
    satellites: "🛰️",
    flights: "✈️",
    weather: "🌦️",
    events: "🌍",
  };

  async function _loadDefaultPinOnce() {
    if (_state.pinLoaded) return;
    _state.pinLoaded = true;
    try {
      const r = await fetch("/status");
      const d = await r.json();
      const card = (d && d.user_profile_card) || {};
      if (card.latitude != null && card.longitude != null && !isNaN(Number(card.latitude)) && !isNaN(Number(card.longitude))) {
        _state.lat = Number(card.latitude);
        _state.lon = Number(card.longitude);
        _state.globeRotLat = _state.lat;
        _state.globeRotLon = _state.lon;
      }
    } catch (_) {}
  }

  function _ensureLeafletMap() {
    const el = document.getElementById("wp-map-2d");
    if (!el || typeof window.L === "undefined") return false;
    if (!_state.map) {
      _state.map = window.L.map(el, { zoomControl: true, preferCanvas: true }).setView([_state.lat, _state.lon], 5);
      window.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18,
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(_state.map);
      _state.layerGroup = window.L.layerGroup().addTo(_state.map);
      _state.map.on("click", function (ev) {
        if (!ev || !ev.latlng) return;
        _state.lat = Number(ev.latlng.lat.toFixed(4));
        _state.lon = Number(ev.latlng.lng.toFixed(4));
        _updateCoordPill();
      });
    }
    setTimeout(function () {
      try { if (_state.map) _state.map.invalidateSize(); } catch (_) {}
    }, 80);
    return true;
  }

  function _updateCoordPill() {
    const pill = document.getElementById("wp-coords-pill");
    if (pill) {
      pill.innerText = "📍 " + _state.lat.toFixed(3) + ", " + _state.lon.toFixed(3) + " (" + _state.radiusKm + " km)";
    }
  }

  function _renderCreditsBar() {
    const bar = document.getElementById("wp-credits-bar");
    if (!bar) return;
    if (!_state.credits.length) {
      bar.innerHTML = "<span>Sources: USGS · CelesTrak · adsb.fi · GDELT Project · Open-Meteo · OpenStreetMap / Leaflet</span>";
      return;
    }
    bar.innerHTML = "<span>Public Telemetry Credits: </span>" + _state.credits.map(function (c) {
      return "<a href='" + _esc(c.url) + "' target='_blank' rel='noopener' title='" + _esc(c.license || "") + "'>" + _esc(c.name) + "</a>";
    }).join(" · ");
  }

  function _renderInspector(item, layerId) {
    const box = document.getElementById("wp-inspector-body");
    if (!box) return;
    if (!item) {
      box.innerHTML = "<div style='font-size:0.73rem;color:#94a3b8;'>Click any quake, satellite, aircraft, or weather marker on the map/globe to inspect telemetry.</div>";
      return;
    }
    const rows = Object.keys(item).filter(function (k) {
      return k !== "url" && item[k] != null && item[k] !== "";
    }).map(function (k) {
      return "<div class='wp-kv-row'><span>" + _esc(k) + "</span><b>" + _esc(String(item[k])) + "</b></div>";
    }).join("");
    const linkBtn = item.url
      ? "<a href='" + _esc(item.url) + "' target='_blank' rel='noopener'><button class='secondary small-btn' style='margin-top:6px;'>🔗 Open Official Source</button></a>"
      : "";
    box.innerHTML = "<div style='font-weight:700;font-size:0.8rem;margin-bottom:5px;'>" + _esc(_LAYER_ICONS[layerId] || "📍") + " " + _esc(item.title || item.id || "Entity") + "</div>"
      + "<div class='wp-kv-list'>" + rows + "</div>"
      + linkBtn;
  }

  function _renderEventsList() {
    const box = document.getElementById("wp-events-list");
    if (!box) return;
    const evs = _state.data.events || [];
    if (!_state.layers.events) {
      box.innerHTML = "<div style='font-size:0.72rem;color:#94a3b8;'>Events layer toggled OFF.</div>";
      return;
    }
    if (!evs.length) {
      box.innerHTML = "<div style='font-size:0.72rem;color:#94a3b8;'>No recent GDELT events loaded (click Refresh or check Online mode).</div>";
      return;
    }
    box.innerHTML = evs.slice(0, 12).map(function (ev) {
      const u = _esc(ev.url || "");
      return "<div class='wp-event-row'>"
        + "<div style='font-size:0.74rem;font-weight:600;'>" + _esc(ev.title || "Event") + "</div>"
        + "<div style='font-size:0.68rem;color:#94a3b8;display:flex;justify-content:space-between;gap:6px;'>"
        + "<span>" + _esc(ev.domain || "") + (ev.country ? (" · " + _esc(ev.country)) : "") + "</span>"
        + (u ? "<a href='" + u + "' target='_blank' rel='noopener'>Read ↗</a>" : "")
        + "</div></div>";
    }).join("");
  }

  function _render2DMarkers() {
    if (!_state.map || !_state.layerGroup || typeof window.L === "undefined") return;
    _state.layerGroup.clearLayers();
    /* Center pin ring */
    window.L.circle([_state.lat, _state.lon], {
      radius: _state.radiusKm * 1000,
      color: "#38bdf8",
      weight: 1,
      fillOpacity: 0.05,
    }).addTo(_state.layerGroup);

    ["quakes", "satellites", "flights", "weather"].forEach(function (lid) {
      if (!_state.layers[lid]) return;
      const col = _LAYER_COLORS[lid] || "#38bdf8";
      (_state.data[lid] || []).forEach(function (it) {
        if (it.lat == null || it.lon == null) return;
        const rad = lid === "quakes" ? Math.max(5, Math.min(14, Number(it.mag || 3) * 2.1)) : 6;
        const m = window.L.circleMarker([Number(it.lat), Number(it.lon)], {
          radius: rad,
          color: col,
          fillColor: col,
          fillOpacity: 0.72,
          weight: 1.5,
        });
        m.bindTooltip(_LAYER_ICONS[lid] + " " + String(it.title || lid));
        m.on("click", function () { _renderInspector(it, lid); });
        m.addTo(_state.layerGroup);
      });
    });
  }

  /* Zero-dependency interactive 3D Orthographic Globe Canvas (0% idle CPU — redraws only on data or drag) */
  function _project3D(latDeg, lonDeg, cx, cy, r) {
    const phi = (latDeg * Math.PI) / 180;
    const lam = (lonDeg * Math.PI) / 180;
    const phi0 = (_state.globeRotLat * Math.PI) / 180;
    const lam0 = (_state.globeRotLon * Math.PI) / 180;
    const cosc = Math.sin(phi0) * Math.sin(phi) + Math.cos(phi0) * Math.cos(phi) * Math.cos(lam - lam0);
    if (cosc < 0) return null;
    const x = cx + r * Math.cos(phi) * Math.sin(lam - lam0);
    const y = cy - r * (Math.cos(phi0) * Math.sin(phi) - Math.sin(phi0) * Math.cos(phi) * Math.cos(lam - lam0));
    return { x: x, y: y, z: cosc };
  }

  function _draw3DGlobe() {
    const cvs = document.getElementById("wp-globe-3d");
    if (!cvs || _state.mode !== "3d") return;
    const rect = cvs.getBoundingClientRect();
    const w = Math.max(300, Math.floor(rect.width || 560));
    const h = Math.max(280, Math.floor(rect.height || 420));
    if (cvs.width !== w || cvs.height !== h) {
      cvs.width = w;
      cvs.height = h;
    }
    const ctx = cvs.getContext("2d");
    if (!ctx) return;
    ctx.clearRect(0, 0, w, h);

    const cx = w / 2;
    const cy = h / 2;
    const r = Math.min(w, h) * 0.42;

    /* Space backdrop & orbital sphere gradient */
    const grad = ctx.createRadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.12, cx, cy, r);
    grad.addColorStop(0, "#1e3a5f");
    grad.addColorStop(0.65, "#0b192c");
    grad.addColorStop(1, "#050b14");
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.strokeStyle = "rgba(56, 189, 248, 0.55)";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    /* Lat/Lon graticule lines */
    ctx.strokeStyle = "rgba(148, 163, 184, 0.18)";
    ctx.lineWidth = 1;
    for (let lat = -60; lat <= 60; lat += 30) {
      ctx.beginPath();
      let started = false;
      for (let lon = -180; lon <= 180; lon += 10) {
        const pt = _project3D(lat, lon, cx, cy, r);
        if (!pt) { started = false; continue; }
        if (!started) { ctx.moveTo(pt.x, pt.y); started = true; } else { ctx.lineTo(pt.x, pt.y); }
      }
      ctx.stroke();
    }
    for (let lon = -180; lon < 180; lon += 30) {
      ctx.beginPath();
      let started = false;
      for (let lat = -90; lat <= 90; lat += 10) {
        const pt = _project3D(lat, lon, cx, cy, r);
        if (!pt) { started = false; continue; }
        if (!started) { ctx.moveTo(pt.x, pt.y); started = true; } else { ctx.lineTo(pt.x, pt.y); }
      }
      ctx.stroke();
    }

    /* Focus pin */
    const focusPt = _project3D(_state.lat, _state.lon, cx, cy, r);
    if (focusPt) {
      ctx.beginPath();
      ctx.arc(focusPt.x, focusPt.y, 6, 0, Math.PI * 2);
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    /* Plot live telemetry markers */
    _state.globePoints = [];
    ["quakes", "satellites", "flights", "weather"].forEach(function (lid) {
      if (!_state.layers[lid]) return;
      const col = _LAYER_COLORS[lid] || "#38bdf8";
      (_state.data[lid] || []).forEach(function (it) {
        if (it.lat == null || it.lon == null) return;
        const pt = _project3D(Number(it.lat), Number(it.lon), cx, cy, r);
        if (!pt) return;
        const rad = lid === "quakes" ? Math.max(4, Math.min(9, Number(it.mag || 3) * 1.4)) : 4.5;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, rad, 0, Math.PI * 2);
        ctx.fillStyle = col;
        ctx.fill();
        _state.globePoints.push({ x: pt.x, y: pt.y, r: rad + 5, item: it, layer: lid });
      });
    });

    ctx.fillStyle = "#94a3b8";
    ctx.font = "11px sans-serif";
    ctx.fillText("Drag to rotate 3D Globe · Click marker to inspect · 0% idle CPU", 12, h - 10);
  }

  function _bindGlobeEventsOnce() {
    const cvs = document.getElementById("wp-globe-3d");
    if (!cvs || cvs.getAttribute("data-wp-bound") === "1") return;
    cvs.setAttribute("data-wp-bound", "1");
    cvs.addEventListener("mousedown", function (e) {
      _state.globeDragging = true;
      _state.globeLastX = e.clientX;
      _state.globeLastY = e.clientY;
    });
    window.addEventListener("mouseup", function () { _state.globeDragging = false; });
    window.addEventListener("mousemove", function (e) {
      if (!_state.globeDragging || _state.mode !== "3d") return;
      const dx = e.clientX - _state.globeLastX;
      const dy = e.clientY - _state.globeLastY;
      _state.globeLastX = e.clientX;
      _state.globeLastY = e.clientY;
      _state.globeRotLon = ((_state.globeRotLon - dx * 0.45 + 540) % 360) - 180;
      _state.globeRotLat = Math.max(-80, Math.min(80, _state.globeRotLat + dy * 0.45));
      _draw3DGlobe();
    });
    cvs.addEventListener("click", function (e) {
      const rect = cvs.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      for (let i = _state.globePoints.length - 1; i >= 0; i--) {
        const gp = _state.globePoints[i];
        const d2 = (mx - gp.x) * (mx - gp.x) + (my - gp.y) * (my - gp.y);
        if (d2 <= gp.r * gp.r) {
          _renderInspector(gp.item, gp.layer);
          break;
        }
      }
    });
  }

  window.toggleWorldPulseMode = function (mode) {
    _state.mode = mode === "3d" ? "3d" : "2d";
    const m2 = document.getElementById("wp-map-2d");
    const m3 = document.getElementById("wp-globe-3d");
    const b2 = document.getElementById("wp-mode-2d-btn");
    const b3 = document.getElementById("wp-mode-3d-btn");
    if (m2) m2.style.display = _state.mode === "2d" ? "block" : "none";
    if (m3) m3.style.display = _state.mode === "3d" ? "block" : "none";
    if (b2) b2.classList.toggle("active", _state.mode === "2d");
    if (b3) b3.classList.toggle("active", _state.mode === "3d");
    if (_state.mode === "2d") {
      _ensureLeafletMap();
      _render2DMarkers();
    } else {
      _bindGlobeEventsOnce();
      _draw3DGlobe();
    }
  };

  window.toggleWorldPulseLayer = function (layerId, checked) {
    if (!Object.prototype.hasOwnProperty.call(_state.layers, layerId)) return;
    _state.layers[layerId] = Boolean(checked);
    _render2DMarkers();
    _draw3DGlobe();
    _renderEventsList();
  };

  window.refreshWorldPulseFeeds = async function (forceRefresh) {
    if (!_state.active) return;
    const statusPill = document.getElementById("wp-status-pill");
    const radSel = document.getElementById("wp-radius-select");
    const qInp = document.getElementById("wp-events-query");
    if (radSel) _state.radiusKm = Number(radSel.value || 250);
    const evQuery = qInp ? qInp.value.trim() : "";
    _updateCoordPill();
    if (statusPill) { statusPill.className = "avs-pill-amber"; statusPill.innerText = "⏳ Syncing public feeds..."; }

    try {
      const cr = await fetch("/api/world/credits");
      const cd = await cr.json();
      if (cd && Array.isArray(cd.credits)) {
        _state.credits = cd.credits;
        _renderCreditsBar();
      }
    } catch (_) {}

    const activeLayers = Object.keys(_state.layers).filter(function (k) { return _state.layers[k]; });
    let totalItems = 0;
    let offlineHit = false;
    await Promise.all(activeLayers.map(async function (lid) {
      try {
        const qs = new URLSearchParams({
          lat: String(_state.lat),
          lon: String(_state.lon),
          radius_km: String(_state.radiusKm),
          query: evQuery,
          limit: "40",
          force_refresh: forceRefresh ? "true" : "false",
        });
        const r = await fetch("/api/world/feed/" + encodeURIComponent(lid) + "?" + qs.toString());
        const d = await r.json();
        if (d.offline) offlineHit = true;
        _state.data[lid] = Array.isArray(d.items) ? d.items : [];
        totalItems += _state.data[lid].length;
      } catch (_) {
        _state.data[lid] = [];
      }
    }));

    if (statusPill) {
      statusPill.className = offlineHit ? "avs-pill-amber" : "avs-pill-green";
      statusPill.innerText = offlineHit
        ? ("✈️ Offline (" + totalItems + " cached)")
        : ("🟢 " + totalItems + " live entities");
    }
    _render2DMarkers();
    _draw3DGlobe();
    _renderEventsList();
  };

  window.centerWorldPulseOnUserPin = async function () {
    _state.pinLoaded = false;
    await _loadDefaultPinOnce();
    _updateCoordPill();
    if (_state.map) _state.map.setView([_state.lat, _state.lon], 6);
    _draw3DGlobe();
    await window.refreshWorldPulseFeeds(false);
  };

  window.askAiToBriefWorldRegion = async function () {
    const activeLayers = Object.keys(_state.layers).filter(function (k) { return _state.layers[k]; });
    let summaryText = "";
    try {
      const r = await fetch("/api/world/briefing", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          lat: _state.lat,
          lon: _state.lon,
          radius_km: _state.radiusKm,
          layers: activeLayers,
          query: document.getElementById("wp-events-query") ? document.getElementById("wp-events-query").value.trim() : "",
        }),
      });
      const d = await r.json();
      summaryText = (d && d.summary) ? d.summary : "";
    } catch (_) {}

    const promptText = summaryText
      ? ("Give me a concise situational briefing based on this live World Pulse public OSINT snapshot:\n\n" + summaryText)
      : ("Use toolbox.search.world(lat=" + _state.lat + ", lon=" + _state.lon + ", radius_km=" + _state.radiusKm + ") to brief me on earthquakes, flights, satellites, weather, and major events near this region.");

    if (typeof window.switchMainView === "function") window.switchMainView("chat");
    const inp = document.getElementById("user-input");
    if (inp) {
      inp.value = promptText;
      inp.focus();
      inp.dispatchEvent(new Event("input", { bubbles: true }));
    }
    if (typeof window.showToast === "function") window.showToast("🌍 World Pulse briefing loaded into Chat — press Enter to analyze!");
  };

  window.openWorldPulseView = async function () {
    _state.active = true;
    await _loadDefaultPinOnce();
    _updateCoordPill();
    _renderCreditsBar();
    window.toggleWorldPulseMode(_state.mode);
    await window.refreshWorldPulseFeeds(false);
  };

  window.pauseWorldPulseView = function () {
    _state.active = false;
    _state.globeDragging = false;
  };

  window.addEventListener("avs:pin-updated", function (ev) {
    const det = (ev && ev.detail) || {};
    if (det.latitude != null && det.longitude != null && !isNaN(Number(det.latitude)) && !isNaN(Number(det.longitude))) {
      _state.lat = Number(det.latitude);
      _state.lon = Number(det.longitude);
      _state.globeRotLat = _state.lat;
      _state.globeRotLon = _state.lon;
      _state.pinLoaded = true;
      _updateCoordPill();
      if (_state.map) _state.map.setView([_state.lat, _state.lon], 6);
      if (_state.active) window.refreshWorldPulseFeeds(false);
    }
  });
})();
