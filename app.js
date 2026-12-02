// Dynamic data loader, interactive tabs, lightbox, and experiment log helper
(function () {
  const themeBtn = document.getElementById("themeToggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      document.body.classList.toggle("dark");
      themeBtn.textContent = document.body.classList.contains("dark")
        ? "Switch to Light Mode"
        : "Switch to Dark Mode";
    });
  }

  // Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const group = btn.closest(".tab-container");
      group.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      group.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const target = group.querySelector(`#${btn.dataset.target}`);
      if (target) target.classList.add("active");
    });
  });

  // Lightbox
  const modal = document.getElementById("lightboxModal");
  const modalImg = document.getElementById("lightboxImg");
  const modalCap = document.getElementById("lightboxCap");
  const modalClose = document.getElementById("lightboxClose");

  function openLightbox(src, caption) {
    modalImg.src = src;
    modalCap.textContent = caption;
    modal.classList.add("open");
  }

  document.addEventListener("click", (e) => {
    const card = e.target.closest(".fig-card");
    if (card) {
      const img = card.querySelector("img");
      const title = card.querySelector(".fig-cap strong")?.textContent || "";
      if (img) openLightbox(img.src, title);
    }
  });

  if (modalClose) modalClose.addEventListener("click", () => modal.classList.remove("open"));
  if (modal) {
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.remove("open");
    });
  }

  // Render CSV table helper
  function renderTable(containerId, rows, columns) {
    const el = document.getElementById(containerId);
    if (!el || !rows || rows.length === 0) return;
    let html = "<table><thead><tr>";
    columns.forEach((c) => { html += `<th>${c.label}</th>`; });
    html += "</tr></thead><tbody>";
    rows.forEach((r) => {
      html += "<tr>";
      columns.forEach((c) => {
        let v = r[c.key] ?? "";
        if (c.round !== undefined && !isNaN(parseFloat(v))) {
          v = parseFloat(v).toFixed(c.round);
        }
        html += `<td>${v}</td>`;
      });
      html += "</tr>";
    });
    html += "</tbody></table>";
    el.innerHTML = html;
  }

  // Load results.json
  fetch("data/results.json")
    .then((r) => r.json())
    .then((data) => {
      const k = data.kpis || {};
      const setTxt = (id, val) => {
        const el = document.getElementById(id);
        if (el && val !== undefined) el.textContent = val;
      };
      setTxt("kpiEvents", k.events);
      setTxt("kpiCleanPicks", `${(k.clean_picks || 0).toLocaleString()} / ${(k.raw_picks || 0).toLocaleString()}`);
      setTxt("kpiPeriods", `${k.period_min_s}–${k.period_max_s} s`);
      setTxt("kpiBestR", k.best_checkerboard_r);
      setTxt("kpiNodes", k.inverted_nodes);
      setTxt("kpiNodeRms", `${k.mean_node_rms_km_s} km/s`);
      setTxt("lastSynced", `Last synced: ${data.last_synced}`);

      const t = data.tables || {};
      renderTable("tableMisfit", t.inversion_misfit, [
        { key: "period_s", label: "Period (s)" },
        { key: "n_raypaths", label: "Active Paths" },
        { key: "reference_vel_km_s", label: "Ref U₀ (km/s)", round: 3 },
        { key: "rms_initial_s", label: "Initial RMS (s)", round: 2 },
        { key: "rms_final_s", label: "Final RMS (s)", round: 2 },
        { key: "variance_reduction_pct", label: "Var. Red. (%)", round: 1 },
        { key: "min_vel_km_s", label: "Min U (km/s)", round: 2 },
        { key: "max_vel_km_s", label: "Max U (km/s)", round: 2 },
      ]);

      renderTable("tableCheckerboard", t.checkerboard_summary, [
        { key: "checkerboard", label: "Grid" },
        { key: "period_s", label: "Period (s)" },
        { key: "n_paths", label: "Paths" },
        { key: "pearson_r_active", label: "Pearson r" },
        { key: "pct_cells_R_ge_0.7", label: "Cells R ≥ 0.7 (%)" },
        { key: "pct_cells_R_ge_0.5", label: "Cells R ≥ 0.5 (%)" },
      ]);

      renderTable("tableVsStats", t.vs_3d_stats, [
        { key: "layer_idx", label: "Layer" },
        { key: "depth_center_km", label: "Depth Center (km)" },
        { key: "n_nodes", label: "Active Nodes" },
        { key: "vs_min", label: "Min Vs (km/s)" },
        { key: "vs_mean", label: "Mean Vs (km/s)" },
        { key: "vs_max", label: "Max Vs (km/s)" },
        { key: "vs_std", label: "Std Vs (km/s)" },
      ]);

      renderTable("tableQcEvents", t.qc_by_event, [
        { key: "event", label: "Event ID" },
        { key: "stations", label: "Stations" },
        { key: "raw_picks", label: "Raw Picks" },
        { key: "clean_picks", label: "Clean Picks" },
        { key: "min_period", label: "T min (s)" },
        { key: "max_period", label: "T max (s)" },
        { key: "mean_velocity", label: "Mean U (km/s)", round: 2 },
        { key: "pass_rate_%", label: "Pass Rate (%)" },
      ]);
    })
    .catch((err) => console.error("Failed to load results.json", err));

  // Load notes.json & handle local log additions
  let currentNotes = null;
  function renderNotes(notes) {
    currentNotes = notes;
    const list = document.getElementById("experimentLogList");
    if (!list || !notes) return;
    list.innerHTML = (notes.experiment_log || [])
      .map(
        (entry) => `
      <div class="card" style="margin-bottom:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
          <strong style="font-size:15.5px;">${entry.title}</strong>
          <span class="badge">${entry.date}</span>
        </div>
        <p style="margin:6px 0;font-size:14px;">${entry.summary}</p>
        <p style="margin:4px 0 0;font-size:13px;color:var(--text-muted);"><strong>Next Action:</strong> ${entry.next_action}</p>
      </div>`
      )
      .join("");
  }

  fetch("data/notes.json")
    .then((r) => r.json())
    .then(renderNotes)
    .catch((err) => console.error("Failed to load notes.json", err));

  const addLogForm = document.getElementById("addLogForm");
  if (addLogForm) {
    addLogForm.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!currentNotes) currentNotes = { experiment_log: [] };
      const newEntry = {
        date: document.getElementById("logDate").value || new Date().toISOString().slice(0, 10),
        title: document.getElementById("logTitle").value,
        summary: document.getElementById("logSummary").value,
        next_action: document.getElementById("logNext").value,
      };
      currentNotes.experiment_log.unshift(newEntry);
      renderNotes(currentNotes);
      // Trigger download of updated notes.json so user can drop it into data/notes.json
      const blob = new Blob([JSON.stringify(currentNotes, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "notes.json";
      a.click();
      addLogForm.reset();
    });
  }
})();
