#!/usr/bin/env python3
"""Charts for the factor decomposition."""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from decompose import (
    ANCHORS, ALDC_SHARE, odds_table,
    apps_decomposition, contribution_to_apps_growth, sensitivity,
)

OUT = "charts"
os.makedirs(OUT, exist_ok=True)


def chart_apps_waterfall():
    """Where the 110K extra applications came from."""
    contrib = contribution_to_apps_growth()
    apps04 = ANCHORS[2004]["apps"]
    apps24 = ANCHORS[2024]["apps"]

    labels = ["2004 apps", "+ cohort\ngrowth", "+ per-student\ninflation\n(CommonApp)",
              "+ intl.\nsurge", "2024 apps"]
    values = [apps04, contrib["cohort_contribution"],
              contrib["per_student_contribution"],
              contrib["international_contribution"], apps24]
    colors = ["#888888", "#5b9bd5", "#d63d3d", "#f4a64f", "#222222"]

    fig, ax = plt.subplots(figsize=(11, 6))
    running = 0
    bar_positions = []
    for i, (label, val, color) in enumerate(zip(labels, values, colors)):
        if i == 0 or i == len(labels) - 1:
            ax.bar(i, val, color=color, edgecolor="black", linewidth=0.5)
            ax.text(i, val + 3000, f"{val:,}", ha="center", fontsize=10, fontweight="bold")
            running = val
        else:
            ax.bar(i, val, bottom=running, color=color, edgecolor="black", linewidth=0.5)
            mid = running + val / 2
            pct = val / contrib["growth_total"]
            ax.text(i, running + val + 3000,
                    f"+{val:,}\n({pct:.0%} of growth)",
                    ha="center", fontsize=9)
            running += val
        bar_positions.append(i)

    ax.set_xticks(bar_positions)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel("Applications to top 4 (Stanford/Yale/Princeton/MIT)")
    ax.set_title("Where the application explosion came from, 2004 → 2024",
                 fontsize=14, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    ax.set_ylim(0, apps24 * 1.18)
    fig.tight_layout()
    path = f"{OUT}/06_apps_waterfall.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    print(f"✓ {path}")


def chart_smart_unhooked_odds():
    """The headline finding: smart unhooked kid odds 2004 vs 2024."""
    rows = odds_table()
    headline = [r["headline_rate"] for r in rows]
    unhooked = [r["unhooked_rate"] for r in rows]
    smart_unhooked = [r["smart_unhooked_rate"] for r in rows]

    fig, ax = plt.subplots(figsize=(10, 6))
    years = ["2004", "2024"]
    x = range(2)
    w = 0.25

    bars1 = ax.bar([i - w for i in x], [h*100 for h in headline], w,
                   label="Headline acceptance rate", color="#666666")
    bars2 = ax.bar(x, [u*100 for u in unhooked], w,
                   label="Unhooked acceptance rate", color="#3a7bbf")
    bars3 = ax.bar([i + w for i in x], [s*100 for s in smart_unhooked], w,
                   label="Smart-unhooked admit rate", color="#c0392b")

    for bars in (bars1, bars2, bars3):
        for b in bars:
            ax.text(b.get_x() + b.get_width()/2, b.get_height() + 0.2,
                    f"{b.get_height():.1f}%", ha="center", fontsize=10)

    ax.set_xticks(x)
    ax.set_xticklabels(years, fontsize=12)
    ax.set_ylabel("Admit rate (%)")
    ax.set_title("Smart unhooked applicants' odds got 2.8× worse, 2004 → 2024",
                 fontsize=14, fontweight="bold")
    ax.legend(loc="upper right")
    ax.grid(axis="y", alpha=0.3)
    ax.set_ylim(0, 18)

    # Annotate
    ax.annotate("", xy=(1+w, smart_unhooked[1]*100), xytext=(0+w, smart_unhooked[0]*100),
                arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2))
    ax.text(0.5+w/2, (smart_unhooked[0]+smart_unhooked[1])*50,
            f"  ×{smart_unhooked[0]/smart_unhooked[1]:.1f} harder",
            color="#c0392b", fontsize=12, fontweight="bold")

    fig.tight_layout()
    path = f"{OUT}/07_smart_unhooked_odds.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    print(f"✓ {path}")


def chart_factor_breakdown():
    """Pie of growth attribution."""
    contrib = contribution_to_apps_growth()
    labels = ["Per-student app inflation\n(CommonApp behavior)",
              "International applicant surge",
              "Domestic cohort growth"]
    sizes = [contrib["per_student_share"],
             contrib["international_share"],
             contrib["cohort_share"]]
    colors = ["#d63d3d", "#f4a64f", "#5b9bd5"]

    fig, ax = plt.subplots(figsize=(9, 6))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, colors=colors, autopct="%1.0f%%",
        startangle=90, textprops={"fontsize": 11},
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )
    for at in autotexts:
        at.set_color("white"); at.set_fontweight("bold"); at.set_fontsize(13)
    ax.set_title("What's driving the apps explosion?\n"
                 "Breakdown of the +110K applications added 2004 → 2024",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    path = f"{OUT}/08_drivers_pie.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    print(f"✓ {path}")


def chart_supply_vs_demand():
    """Indexed lines: apps vs seats vs cohort vs intl applicants."""
    a04 = ANCHORS[2004]
    a24 = ANCHORS[2024]
    decomp = apps_decomposition()

    fig, ax = plt.subplots(figsize=(10, 6))
    categories = ["Open seats\n(admits × 0.7)",
                  "US HS cohort",
                  "Domestic apps",
                  "International apps"]
    values_04 = [100, 100, 100, 100]
    values_24 = [
        100 * 0.99,                            # seats ×0.99
        100 * decomp["cohort_factor"],         # cohort ×1.24
        100 * (decomp["dom_apps_2024"] /
               decomp["dom_apps_2004"]),       # domestic apps
        100 * decomp["intl_apps_factor"],      # intl apps ×5.2
    ]

    x = range(len(categories))
    w = 0.38
    b1 = ax.bar([i - w/2 for i in x], values_04, w, label="2004 (= 100)", color="#888888")
    b2 = ax.bar([i + w/2 for i in x], values_24, w, label="2024", color="#c0392b")

    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width()/2, b.get_height() + 5,
                    f"{b.get_height():.0f}", ha="center", fontsize=10)

    ax.set_xticks(list(x))
    ax.set_xticklabels(categories, fontsize=10)
    ax.set_ylabel("Index (2004 = 100)")
    ax.set_title("Supply vs. demand: seats are flat; demand grew on three axes",
                 fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    path = f"{OUT}/09_supply_vs_demand.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    print(f"✓ {path}")


def main():
    chart_apps_waterfall()
    chart_smart_unhooked_odds()
    chart_factor_breakdown()
    chart_supply_vs_demand()
    print(f"\nNew charts in {OUT}/")


if __name__ == "__main__":
    main()
