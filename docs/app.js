/*
 * Chicken Run Recompiled - static site renderer for docs/data/tracker.json
 * No dependencies, no tracking. Works from file:// via the inline fallback
 * markup baked into index.html (see docs/tools/sync_fallback.mjs).
 */
(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.ChickenRunTracker = api;
  }
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";

  var TRACKER_URL = "data/tracker.json";
  var TICK_SVG =
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
    '<path d="M4 12.6l5.2 5.6L20 5.4" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>' +
    "</svg>";

  function esc(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function fmtInt(n) {
    var s = String(Math.round(Number(n) || 0));
    return s.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  function fmt1(n) {
    return (Math.round((Number(n) || 0) * 10) / 10).toFixed(1);
  }

  function pctText(n) {
    var r = Math.round((Number(n) || 0) * 10) / 10;
    return (Math.abs(r - Math.round(r)) < 0.05 ? String(Math.round(r)) : r.toFixed(1)) + "%";
  }

  function pctWidth(n) {
    return Math.max(0, Math.min(100, Number(n) || 0)).toFixed(2).replace(/\.?0+$/, "") + "%";
  }

  function chip(state, label) {
    return '<span class="chip chip-' + esc(state || "wip") + '">' + esc(label || state || "") + "</span>";
  }

  function summary(data) {
    var tracks = (data && data.tracks) || [];
    var totalWeight = 0;
    var earned = 0;
    var verified = 0;
    var untested = 0;
    tracks.forEach(function (t) {
      var w = Number(t.weight) || 0;
      var v = Math.max(0, Math.min(100, Number(t.value) || 0));
      totalWeight += w;
      earned += (w * v) / 100;
      if (t.state === "verified") verified += 1;
      if (t.state === "untested") untested += 1;
    });
    var weighted = totalWeight > 0 ? (earned / totalWeight) * 100 : 0;
    var declared = data && data.overall ? Number(data.overall.percent) : NaN;
    var mismatch = isFinite(declared) && Math.abs(declared - weighted) > 0.05;
    // The workstreams are the evidence; if overall.percent drifts from them, show the computed value.
    var pct = isFinite(declared) && !mismatch ? declared : weighted;
    return {
      tracks: tracks,
      totalWeight: totalWeight,
      earned: earned,
      weighted: weighted,
      declared: declared,
      mismatch: mismatch,
      pct: pct,
      verifiedTracks: verified,
      untestedTracks: untested,
      totalTracks: tracks.length
    };
  }

  function renderMeta(data, live) {
    var m = (data && data.meta) || {};
    var pill = live
      ? '<span class="led led-good" aria-hidden="true"></span> Live from <code>docs/data/tracker.json</code>'
      : '<span class="led led-warn" aria-hidden="true"></span> Built-in snapshot (inline fallback)';
    var stage = [m.version, m.stage].filter(Boolean).join(" · ");
    return (
      '<p class="meta-pill">' + pill + "</p>" +
      (m.snapshot ? '<span class="meta-item">Snapshot ' + esc(m.snapshot) + "</span>" : "") +
      (stage ? '<span class="meta-item">' + esc(stage) + "</span>" : "")
    );
  }

  function renderPlanStamp(data) {
    var s = summary(data);
    var pct = pctText(s.pct);
    var label = "Tracker stamp: " + pct + " done. " + s.verifiedTracks + " of " + s.totalTracks + " workstreams verified.";
    return (
      '<div class="plan-stamp" role="img" aria-label="' + esc(label) + '">' +
      '<span class="plan-stamp-big">TRACKER: ' + esc(pct) + "</span>" +
      "<small>" + esc(s.verifiedTracks + " OF " + s.totalTracks + " WORKSTREAMS VERIFIED") + "</small>" +
      "</div>"
    );
  }

  function renderPlanChecklist(data) {
    var items = (data && data.milestones) || [];
    var verified = items.filter(function (m) { return m.state === "verified"; });
    var untested = items.filter(function (m) { return m.state !== "verified"; });

    function item(m) {
      var done = m.state === "verified";
      var box = done
        ? '<span class="plan-box plan-box-on" aria-hidden="true">' + TICK_SVG + "</span>"
        : '<span class="plan-box" aria-hidden="true"></span>';
      return (
        '<li class="plan-item ' + (done ? "is-done" : "is-open") + '">' +
        box +
        "<div><strong>" + esc(m.label) + "</strong>" +
        (m.note ? '<span class="plan-note">' + esc(m.note) + "</span>" : "") +
        "</div></li>"
      );
    }

    return (
      '<div class="plan-group">' +
      '<h3 class="plan-group-title"><span class="plan-key plan-key-done" aria-hidden="true"></span>Done &amp; verified <span class="plan-count">' + verified.length + "</span></h3>" +
      '<ul class="plan-list">' + verified.map(item).join("") + "</ul>" +
      "</div>" +
      '<div class="plan-group">' +
      '<h3 class="plan-group-title"><span class="plan-key plan-key-open" aria-hidden="true"></span>Not yet tested <span class="plan-count">' + untested.length + "</span></h3>" +
      '<ul class="plan-list">' + untested.map(item).join("") + "</ul>" +
      "</div>"
    );
  }

  function renderOverall(data) {
    var s = summary(data);
    var pct = s.pct;
    var shown = pctText(pct);
    var overall = (data && data.overall) || {};
    var summaryLine =
      "<strong>" + esc(fmt1(pct) + "%") + " weighted completion</strong> · " + s.verifiedTracks + " of " + s.totalTracks + " workstreams verified · " + s.untestedTracks + " untested";
    var ariaText =
      (overall.label || "Completion tracker") + ": " + shown + " weighted (" + s.verifiedTracks + " of " + s.totalTracks + " workstreams verified, " + s.untestedTracks + " untested)";

    var calcRows = s.tracks.map(function (t) {
      var w = Number(t.weight) || 0;
      var v = Math.max(0, Math.min(100, Number(t.value) || 0));
      return (
        "<li><span>" + esc(t.label) + (t.state === "untested" ? " <em>(untested)</em>" : "") + "</span>" +
        "<b>" + w + " × " + v + "% = " + fmt1((w * v) / 100) + "</b></li>"
      );
    }).join("");

    var warn = s.mismatch
      ? '<p class="calc-warn">Heads up: <code>tracker.json</code> declares <code>overall.percent</code> = ' + esc(String(s.declared)) +
        ", but the workstreams compute to " + esc(fmt1(s.weighted)) + "%. The computed value is shown above; update <code>overall.percent</code> to match.</p>"
      : "";

    return (
      '<div class="overall">' +
      '<div class="overall-figure">' +
      '<span class="overall-num" aria-hidden="true">' + esc(shown) + "</span>" +
      '<span class="overall-cap"><span class="led led-good" aria-hidden="true"></span> ' + esc(overall.label || "Completion tracker") + "</span>" +
      "</div>" +
      '<div class="overall-side">' +
      '<div class="overall-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + esc(String(Math.round(pct * 10) / 10)) + '" aria-valuetext="' + esc(ariaText) + '">' +
      '<div class="overall-fill" style="width:' + pctWidth(pct) + '"></div>' +
      "</div>" +
      '<div class="overall-scale" aria-hidden="true"><span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span></div>' +
      '<p class="overall-summary">' + summaryLine + "</p>" +
      (overall.note ? '<p class="overall-note">' + esc(overall.note) + "</p>" : "") +
      warn +
      '<details class="calc"><summary>How the ' + esc(shown) + " is counted</summary>" +
      '<ul class="calc-list">' + calcRows + "</ul>" +
      '<p class="calc-total">Weighted total: ' + esc(fmt1(s.earned)) + " / " + s.totalWeight + " = " + esc(fmt1(s.weighted)) + "%</p>" +
      "</details>" +
      "</div>" +
      "</div>"
    );
  }

  function renderStats(data) {
    var stats = (data && data.stats) || [];
    return stats.map(function (st) {
      return (
        '<article class="stat-card" data-stat="' + esc(st.id) + '">' +
        '<div class="stat-top"><h4 class="stat-label">' + esc(st.label) + "</h4>" + chip(st.state, st.state_label) + "</div>" +
        '<p class="stat-value">' + esc(st.value) + "</p>" +
        '<p class="stat-detail">' + esc(st.detail) + "</p>" +
        "</article>"
      );
    }).join("");
  }

  function renderTracks(data) {
    var tracks = (data && data.tracks) || [];
    return tracks.map(function (t) {
      var value = Math.max(0, Math.min(100, Number(t.value) || 0));
      var state = t.state || "wip";
      var untested = state === "untested";
      var pctLabel = untested ? "0%" : value + "%";
      var aria = t.label + ": " + value + " percent, " + (t.state_label || state) + " (weight " + t.weight + " of 100)";
      return (
        '<article class="track-card is-' + esc(state) + '">' +
        '<div class="track-head">' +
        '<h4 class="track-name">' + esc(t.label) + "</h4>" +
        chip(state, t.state_label) +
        '<span class="track-pct" aria-hidden="true">' + esc(pctLabel) + "</span>" +
        "</div>" +
        '<div class="track-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + value + '" aria-valuetext="' + esc(aria) + '">' +
        '<div class="track-fill" style="width:' + pctWidth(value) + '"></div>' +
        "</div>" +
        '<p class="track-note">' + esc(t.note) + "</p>" +
        '<p class="track-weight">Weight ' + esc(String(t.weight)) + " / 100 · " + esc(t.state_label || state) + "</p>" +
        "</article>"
      );
    }).join("");
  }

  function renderMilestoneRows(data) {
    var items = (data && data.milestones) || [];
    return items.map(function (m) {
      var done = m.state === "verified";
      var mark = done
        ? '<span class="box-check" aria-hidden="true">' + TICK_SVG + "</span>"
        : '<span class="box-empty" aria-hidden="true"></span>';
      return (
        '<tr class="' + (done ? "row-verified" : "row-untested") + '">' +
        '<td class="cell-check">' + mark + "</td>" +
        '<td class="cell-label">' + esc(m.label) + "</td>" +
        "<td>" + chip(m.state, done ? "VERIFIED" : "UNTESTED") + "</td>" +
        '<td class="cell-note">' + esc(m.note || "") + "</td>" +
        "</tr>"
      );
    }).join("");
  }

  function renderRunRows(data) {
    var runs = (data && data.runs) || [];
    return runs.map(function (r) {
      var done = r.result === "passed";
      var mark = done
        ? '<span class="box-check" aria-hidden="true">' + TICK_SVG + "</span>"
        : '<span class="box-empty" aria-hidden="true"></span>';
      return (
        '<tr class="' + (done ? "row-verified" : "row-untested") + '">' +
        '<td class="cell-check">' + mark + "</td>" +
        '<td class="cell-label">' + esc(r.label || r.id || "") + "</td>" +
        "<td>" + chip(done ? "verified" : "wip", r.platform || "") + "</td>" +
        '<td class="cell-note">' + esc(r.note || "") + "</td>" +
        "</tr>"
      );
    }).join("");
  }

  function renderOverlayRows(data) {
    var rows = (data && data.overlays) || [];
    return rows.map(function (o) {
      var hex = "0x" + (Number(o.size) || 0).toString(16).toUpperCase();
      return (
        "<tr>" +
        '<td class="mono cell-slot">' + esc(String(o.slot)) + "</td>" +
        '<td><span class="member-name">' + esc(o.name) + "</span></td>" +
        '<td class="cell-role">' + esc(o.role) + "</td>" +
        '<td class="mono">' + esc(String(o.archive_index)) + "</td>" +
        '<td class="mono cell-size">' + fmtInt(o.size) + ' <span class="hex">' + esc(hex) + "</span></td>" +
        '<td class="mono cell-code"><span>' + esc(o.code_start_file) + '</span> <span class="arrow" aria-hidden="true">→</span> <span>' + esc(o.code_start_ram) + "</span></td>" +
        '<td class="mono">' + esc(o.crc32) + "</td>" +
        "<td>" + chip(o.state, o.state_label) + "</td>" +
        "</tr>"
      );
    }).join("");
  }

  function renderChecksumRows(data) {
    var rows = (data && data.checksums) || [];
    return rows.map(function (c) {
      var canCopy = c.copy !== false && c.value;
      var copyBtn = canCopy
        ? '<button type="button" class="copy-btn" data-copy="' + esc(c.value) + '" aria-label="Copy ' + esc(c.algo) + ' checksum for ' + esc(c.item) + '"><span class="copy-text">Copy</span></button>'
        : "";
      var cls = canCopy ? "hash" : "hash hash-note";
      return (
        "<tr>" +
        '<td class="cell-item">' + esc(c.item) + "</td>" +
        '<td><span class="algo">' + esc(c.algo) + "</span></td>" +
        '<td class="cell-hash"><span class="' + cls + '">' + esc(c.value) + "</span>" + copyBtn + "</td>" +
        "</tr>"
      );
    }).join("");
  }

  var BLOCKS = {
    "plan-stamp": renderPlanStamp,
    "plan-checklist": renderPlanChecklist,
    "tracker-meta": renderMeta,
    "overall": renderOverall,
    "stats": renderStats,
    "tracks": renderTracks,
    "milestone-rows": renderMilestoneRows,
    "run-rows": renderRunRows,
    "overlay-rows": renderOverlayRows,
    "checksum-rows": renderChecksumRows
  };

  function validate(data) {
    if (!data || typeof data !== "object") {
      throw new Error("tracker.json is not an object");
    }
    if (!Array.isArray(data.tracks) || !Array.isArray(data.milestones) || !Array.isArray(data.overlays)) {
      throw new Error("tracker.json is missing tracks, milestones or overlays");
    }
    return data;
  }

  function renderAll(data, live) {
    Object.keys(BLOCKS).forEach(function (key) {
      if (typeof document === "undefined") {
        return;
      }
      var el = document.getElementById(key);
      if (el) {
        el.innerHTML = BLOCKS[key](data, live === true);
      }
    });
  }

  function copyText(text) {
    if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(
        function () { return true; },
        function () { return legacyCopy(text); }
      );
    }
    return Promise.resolve(legacyCopy(text));
  }

  function legacyCopy(text) {
    try {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-1000px";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand("copy");
      document.body.removeChild(ta);
      return ok;
    } catch (err) {
      return false;
    }
  }

  function selectHashText(btn) {
    try {
      var cell = btn.closest ? btn.closest("td") : null;
      var hashEl = cell ? cell.querySelector(".hash") : null;
      if (!hashEl || !window.getSelection || !document.createRange) {
        return;
      }
      var range = document.createRange();
      range.selectNodeContents(hashEl);
      var sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
    } catch (err) {
      /* selection is a convenience only */
    }
  }

  function initCopyButtons() {
    document.addEventListener("click", function (ev) {
      var target = ev.target;
      var btn = target && target.closest ? target.closest(".copy-btn") : null;
      if (!btn) {
        return;
      }
      var text = btn.getAttribute("data-copy") || "";
      var label = btn.querySelector(".copy-text") || btn;
      copyText(text).then(function (ok) {
        btn.classList.toggle("is-copied", !!ok);
        if (ok) {
          label.textContent = "Copied";
          window.setTimeout(function () {
            btn.classList.remove("is-copied");
            label.textContent = "Copy";
          }, 1600);
        } else {
          // Clipboard blocked (e.g. http on a LAN address): select the hash so Ctrl+C works.
          selectHashText(btn);
          label.textContent = "Press Ctrl+C";
          window.setTimeout(function () {
            label.textContent = "Copy";
          }, 2400);
        }
      });
    });
  }

  function initScrollSpy() {
    if (!("IntersectionObserver" in window)) {
      return;
    }
    var links = Array.prototype.slice.call(document.querySelectorAll('.main-nav a[href^="#"]'));
    var map = {};
    links.forEach(function (a) {
      map[a.getAttribute("href").slice(1)] = a;
    });
    var sections = Object.keys(map)
      .map(function (id) { return document.getElementById(id); })
      .filter(Boolean);
    if (!sections.length) {
      return;
    }
    function setActive(id) {
      links.forEach(function (a) {
        var on = a === map[id];
        a.classList.toggle("is-active", on);
        if (on) {
          a.setAttribute("aria-current", "location");
        } else {
          a.removeAttribute("aria-current");
        }
      });
    }
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            setActive(entry.target.id);
          }
        });
      },
      { rootMargin: "-42% 0px -54% 0px", threshold: 0 }
    );
    sections.forEach(function (section) { io.observe(section); });
  }

  function showFallback(reason) {
    document.documentElement.classList.add("tracker-fallback");
    var meta = document.getElementById("tracker-meta");
    if (meta) {
      meta.setAttribute(
        "title",
        "Live tracker.json could not be loaded (" + (reason || "fetch unavailable") + "). Showing the inline snapshot baked into index.html; serve this folder over HTTP for live data."
      );
    }
    if (typeof console !== "undefined" && console.warn) {
      console.warn("[tracker] using inline fallback:", reason);
    }
  }

  function loadTracker() {
    if (typeof fetch !== "function") {
      showFallback("fetch unavailable");
      return;
    }
    fetch(TRACKER_URL, { cache: "no-store" })
      .then(function (res) {
        if (!res.ok) {
          throw new Error("HTTP " + res.status);
        }
        return res.json();
      })
      .then(function (data) {
        validate(data);
        renderAll(data, true);
        document.documentElement.classList.add("tracker-live");
      })
      .catch(function (err) {
        showFallback(err && err.message ? err.message : String(err));
      });
  }

  function init() {
    if (typeof document === "undefined") {
      return;
    }
    initCopyButtons();
    initScrollSpy();
    loadTracker();
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", init);
    } else {
      init();
    }
  }

  return {
    BLOCKS: BLOCKS,
    TRACKER_URL: TRACKER_URL,
    summary: summary,
    renderMeta: renderMeta,
    renderAll: renderAll
  };
});
