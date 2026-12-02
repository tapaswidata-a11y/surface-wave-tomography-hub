#!/usr/bin/env python3
"""
sync_results.py
=============================================================================
Synchronizes the latest figures, CSV tables, and posters from:
  - /home/tapaswi/PhD/Weeklydevelopment/Surface_wave/Tomography_tutorial/
  - /home/tapaswi/Thesis/Poster_*.png
into:
  - ./assets/figures/
  - ./data/results.json

Run this script whenever you re-run Steps 1-6 with new events or parameters!
"""

import csv
import json
import shutil
from datetime import datetime
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent
ASSETS_FIG_DIR = SITE_DIR / "assets" / "figures"
DATA_DIR = SITE_DIR / "data"
TUTORIAL_DIR = Path("/home/tapaswi/PhD/Weeklydevelopment/Surface_wave/Tomography_tutorial")
THESIS_DIR = Path("/home/tapaswi/Thesis")

FIGURE_SOURCES = {
    # Step 1
    "step1_raw_vs_clean.png": TUTORIAL_DIR / "01_Data_Extraction_and_QC/figures/fig1_dispersion_raw_vs_clean.png",
    "step1_qc_breakdown.png": TUTORIAL_DIR / "01_Data_Extraction_and_QC/figures/fig2_qc_rejection_breakdown.png",
    "step1_path_count.png": TUTORIAL_DIR / "01_Data_Extraction_and_QC/figures/fig3_path_count_by_period.png",
    # Step 2
    "step2_raypaths.png": TUTORIAL_DIR / "02_Raypath_Coverage/figures/fig1_great_circle_raypaths.png",
    "step2_hit_heatmap.png": TUTORIAL_DIR / "02_Raypath_Coverage/figures/fig2_hit_count_heatmap.png",
    "step2_azimuth_gap.png": TUTORIAL_DIR / "02_Raypath_Coverage/figures/fig3_azimuthal_gap_map.png",
    # Step 3
    "step3_abs_vel.png": TUTORIAL_DIR / "03_2D_Tomography/figures/fig1_absolute_group_velocity_maps.png",
    "step3_rel_pert.png": TUTORIAL_DIR / "03_2D_Tomography/figures/fig2_relative_perturbation_maps.png",
    "step3_lcurve.png": TUTORIAL_DIR / "03_2D_Tomography/figures/fig3_l_curve_tradeoff.png",
    "step3_residuals.png": TUTORIAL_DIR / "03_2D_Tomography/figures/fig4_traveltime_residuals_fit.png",
    # Step 4
    "step4_cb_1p0deg.png": TUTORIAL_DIR / "04_Checkerboard_Resolution/figures/fig_checkerboard_1p0deg_recovery.png",
    "step4_cb_1p5deg.png": TUTORIAL_DIR / "04_Checkerboard_Resolution/figures/fig_checkerboard_1p5deg_recovery.png",
    "step4_zelt_r.png": TUTORIAL_DIR / "04_Checkerboard_Resolution/figures/fig_zelt_resolvability_maps.png",
    # Step 5
    "step5_1d_ref.png": TUTORIAL_DIR / "05_Depth_Inversion/figures/fig1_1d_regional_vs_and_fit.png",
    "step5_sample_nodes.png": TUTORIAL_DIR / "05_Depth_Inversion/figures/fig2_sample_node_inversions.png",
    # Step 6
    "step6_depth_slices.png": TUTORIAL_DIR / "06_3D_Velocity_Model/figures/fig1_vs_depth_slices.png",
    "step6_cross_sections.png": TUTORIAL_DIR / "06_3D_Velocity_Model/figures/fig2_vs_cross_sections.png",
    # Posters
    "poster1_liang_2026.png": THESIS_DIR / "Poster_1_Liang_2026_Tomography_Workflow.png",
    "poster2_borah_2013.png": THESIS_DIR / "Poster_2_Borah_2013_Tomography_Workflow.png",
    "poster3_action_plan.png": THESIS_DIR / "Poster_3_PhD_Tomography_Action_Plan.png",
    "poster4_results.png": THESIS_DIR / "Poster_4_Completed_Tomography_Workflow_and_Results.png",
}

CSV_SOURCES = {
    "qc_by_event": TUTORIAL_DIR / "01_Data_Extraction_and_QC/tables/qc_summary_by_event.csv",
    "inversion_misfit": TUTORIAL_DIR / "03_2D_Tomography/tables/inversion_misfit_summary.csv",
    "checkerboard_summary": TUTORIAL_DIR / "04_Checkerboard_Resolution/tables/checkerboard_resolution_summary.csv",
    "vs_3d_stats": TUTORIAL_DIR / "06_3D_Velocity_Model/tables/vs_3d_summary_stats.csv",
    "depth_nodes": TUTORIAL_DIR / "05_Depth_Inversion/tables/depth_inversion_summary.csv",
}


def read_csv_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    ASSETS_FIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    copied = {}
    for dest_name, src_path in FIGURE_SOURCES.items():
        if src_path.exists():
            shutil.copy2(src_path, ASSETS_FIG_DIR / dest_name)
            copied[dest_name] = f"assets/figures/{dest_name}"
        else:
            print(f"Warning: missing figure {src_path}")

    qc_rows = read_csv_rows(CSV_SOURCES["qc_by_event"])
    misfit_rows = read_csv_rows(CSV_SOURCES["inversion_misfit"])
    cb_rows = read_csv_rows(CSV_SOURCES["checkerboard_summary"])
    vs_stats_rows = read_csv_rows(CSV_SOURCES["vs_3d_stats"])
    depth_nodes_rows = read_csv_rows(CSV_SOURCES["depth_nodes"])

    # Compute KPI summary
    n_events = len(qc_rows)
    total_clean_picks = sum(int(float(r["clean_picks"])) for r in qc_rows) if qc_rows else 0
    total_raw_picks = sum(int(float(r["raw_picks"])) for r in qc_rows) if qc_rows else 0
    periods = [float(r["period_s"]) for r in misfit_rows] if misfit_rows else []
    best_r = max((float(r["pearson_r_active"]) for r in cb_rows), default=0.0)
    n_nodes = len(depth_nodes_rows)
    mean_node_rms = (
        round(sum(float(r["rms_km_s"]) for r in depth_nodes_rows) / n_nodes, 4)
        if n_nodes > 0
        else 0.0
    )

    payload = {
        "last_synced": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "kpis": {
            "events": n_events,
            "raw_picks": total_raw_picks,
            "clean_picks": total_clean_picks,
            "period_min_s": min(periods) if periods else 0,
            "period_max_s": max(periods) if periods else 0,
            "best_checkerboard_r": best_r,
            "inverted_nodes": n_nodes,
            "mean_node_rms_km_s": mean_node_rms,
        },
        "figures": copied,
        "tables": {
            "qc_by_event": qc_rows,
            "inversion_misfit": misfit_rows,
            "checkerboard_summary": cb_rows,
            "vs_3d_stats": vs_stats_rows,
        },
    }

    out_json = DATA_DIR / "results.json"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Synced {len(copied)} figures and {len(payload['tables'])} tables -> {out_json}")

    # Create editable notes.json if not present
    notes_json = DATA_DIR / "notes.json"
    if not notes_json.exists():
        default_notes = {
            "study_title": "Surface Wave Tomography of the Indo-Burma Ranges & Surrounding Basins",
            "researcher": "Tapaswi",
            "current_phase": "20-Event Prototype Complete (Steps 1–6)",
            "experiment_log": [
                {
                    "date": "2026-12-02",
                    "title": "20-Event Prototype Pipeline Completed (Steps 1–6)",
                    "summary": "Ran Step 4 (1.0° & 1.5° checkerboards + Zelt R), Step 5 (640 active nodes inverted via CPS surf96), and Step 6 (7.5–65 km depth slices & cross-sections). Resolved core (R >= 0.7) spans 20°–28°N, 91°–98°E at 20–35 s.",
                    "next_action": "Extend TARGET_PERIODS in Step 3 up to 60–80 s and integrate the 76 events in New_Events_With_Magnitude."
                }
            ]
        }
        notes_json.write_text(json.dumps(default_notes, indent=2), encoding="utf-8")
        print(f"Created editable notes file -> {notes_json}")


if __name__ == "__main__":
    main()
