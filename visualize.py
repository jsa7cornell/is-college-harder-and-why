#!/usr/bin/env python3
"""
Generate charts from real data. Writes PNGs to charts/.
"""

import os
import sqlite3
from contextlib import closing

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DB = "education_cohort.db"
OUT = "charts"
os.makedirs(OUT, exist_ok=True)

SCHOOLS = ["Harvard University", "Stanford University", "MIT",
           "Yale University", "Princeton University"]
COLORS = {"Harvard University": "#A41034", "Stanford University": "#8C1515",
          "MIT": "#750014", "Yale University": "#00356B",
          "Princeton University": "#E77500"}
SHORT = {"Harvard University": "Harvard", "Stanford University": "Stanford",
         "MIT": "MIT", "Yale University": "Yale",
         "Princeton University": "Princeton"}


def fetch(sql, params=()):
    with closing(sqlite3.connect(DB)) as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute(sql, params).fetchall()]


def chart_acceptance_rates():
    fig, ax = plt.subplots(figsize=(10, 6))
    for s in SCHOOLS:
        rows = fetch("""
            SELECT cohort_year, acceptance_rate FROM college_admissions ca
            JOIN target_colleges tc ON ca.college_id = tc.college_id
            WHERE tc.college_name=? AND acceptance_rate IS NOT NULL
            ORDER BY cohort_year
        """, (s,))
        if not rows:
            continue
        ax.plot([r["cohort_year"] for r in rows],
                [r["acceptance_rate"] * 100 for r in rows],
                marker="o", label=SHORT[s], color=COLORS[s], linewidth=2)
    ax.set_title("Acceptance rates collapsed, 2004–2024", fontsize=14, fontweight="bold")
    ax.set_xlabel("Cohort year (entering class)")
    ax.set_ylabel("Acceptance rate (%)")
    ax.legend(loc="upper right")
    ax.grid(alpha=0.3)
    ax.set_ylim(0, 18)
    fig.tight_layout()
    path = f"{OUT}/01_acceptance_rates.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    print(f"✓ {path}")


def chart_application_volume():
    fig, ax = plt.subplots(figsize=(10, 6))
    for s in SCHOOLS:
        rows = fetch("""
            SELECT cohort_year, total_applications FROM college_admissions ca
            JOIN target_colleges tc ON ca.college_id = tc.college_id
            WHERE tc.college_name=? AND total_applications IS NOT NULL
            ORDER BY cohort_year
        """, (s,))
        if not rows: continue
        ax.plot([r["cohort_year"] for r in rows],
                [r["total_applications"] for r in rows],
                marker="o", label=SHORT[s], color=COLORS[s], linewidth=2)
    ax.set_title("Applications more than doubled, 2004–2024", fontsize=14, fontweight="bold")
    ax.set_xlabel("Cohort year")
    ax.set_ylabel("Total applications")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = f"{OUT}/02_applications.png"
    fig.savefig(path, dpi=140); plt.close(fig)
    print(f"✓ {path}")


def chart_apps_per_admit():
    """The crunch — apps per available seat."""
    fig, ax = plt.subplots(figsize=(10, 6))
    for s in SCHOOLS:
        rows = fetch("""
            SELECT cohort_year, total_applications, total_admits
            FROM college_admissions ca
            JOIN target_colleges tc ON ca.college_id = tc.college_id
            WHERE tc.college_name=? AND total_applications IS NOT NULL
              AND total_admits IS NOT NULL
            ORDER BY cohort_year
        """, (s,))
        if not rows: continue
        ax.plot([r["cohort_year"] for r in rows],
                [r["total_applications"]/r["total_admits"] for r in rows],
                marker="o", label=SHORT[s], color=COLORS[s], linewidth=2)
    ax.set_title("The crunch: applicants per admitted seat", fontsize=14, fontweight="bold")
    ax.set_xlabel("Cohort year")
    ax.set_ylabel("Applications per admit")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = f"{OUT}/03_apps_per_admit.png"
    fig.savefig(path, dpi=140); plt.close(fig)
    print(f"✓ {path}")


def chart_commonapp_decomposition():
    """The CommonApp math — apps grew much faster than HS grads or seats."""
    rows = fetch("""
        SELECT cohort_year,
               SUM(total_applications) AS apps,
               SUM(total_admits)       AS admits
        FROM college_admissions ca
        JOIN target_colleges tc ON ca.college_id = tc.college_id
        WHERE tc.college_name IN ('Harvard University','Stanford University',
                                  'MIT','Yale University','Princeton University')
          AND total_applications IS NOT NULL
        GROUP BY cohort_year ORDER BY cohort_year
    """)
    grads_map = {r["cohort_year"]: r["total_hs_graduates"]
                 for r in fetch("SELECT cohort_year, total_hs_graduates FROM cohorts")}

    years = [r["cohort_year"] for r in rows]
    apps = [r["apps"] for r in rows]
    seats = [r["admits"] for r in rows]
    grads = [grads_map.get(y) for y in years]

    # Index to year 2004 (or earliest year in data)
    base_idx = 0
    base_apps = apps[base_idx]
    base_seats = seats[base_idx]
    base_grads = grads[base_idx]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(years, [a/base_apps*100 for a in apps], marker="o",
            label="Applications (top 5)", color="#d62728", linewidth=2.5)
    ax.plot(years, [s/base_seats*100 for s in seats], marker="o",
            label="Admit seats (top 5)", color="#2ca02c", linewidth=2.5)
    if all(g is not None for g in grads):
        ax.plot(years, [g/base_grads*100 for g in grads], marker="o",
                label="US HS graduates", color="#1f77b4", linewidth=2.5)
    ax.axhline(100, color="gray", linestyle=":", alpha=0.5)
    ax.set_title(f"CommonApp math: apps exploded; seats & cohort barely budged\n"
                 f"(indexed to {years[base_idx]} = 100)",
                 fontsize=14, fontweight="bold")
    ax.set_xlabel("Cohort year")
    ax.set_ylabel(f"Index (year {years[base_idx]} = 100)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = f"{OUT}/04_commonapp_math.png"
    fig.savefig(path, dpi=140); plt.close(fig)
    print(f"✓ {path}")


def chart_sat_national():
    rows = fetch("""
        SELECT cohort_year, mean_score, n_test_takers
        FROM test_performance WHERE test_type='SAT'
        ORDER BY cohort_year
    """)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    years = [r["cohort_year"] for r in rows]
    ax1.plot(years, [r["mean_score"] for r in rows], marker="o", color="#444", linewidth=2)
    ax1.set_title("National SAT mean (1600-equiv)", fontweight="bold")
    ax1.set_xlabel("Cohort year"); ax1.set_ylabel("Mean composite")
    ax1.grid(alpha=0.3); ax1.set_ylim(950, 1100)

    ax2.plot(years, [r["n_test_takers"]/1e6 for r in rows], marker="o", color="#777", linewidth=2)
    ax2.set_title("SAT test-takers (millions)", fontweight="bold")
    ax2.set_xlabel("Cohort year"); ax2.set_ylabel("Test-takers (M)")
    ax2.grid(alpha=0.3)

    fig.suptitle("Are kids smarter? National SAT means are flat-to-down.",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    path = f"{OUT}/05_sat_national.png"
    fig.savefig(path, dpi=140); plt.close(fig)
    print(f"✓ {path}")


def main():
    chart_acceptance_rates()
    chart_application_volume()
    chart_apps_per_admit()
    chart_commonapp_decomposition()
    chart_sat_national()
    print(f"\nCharts written to {OUT}/")


if __name__ == "__main__":
    main()
