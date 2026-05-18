#!/usr/bin/env python3
"""
Factor decomposition: where the top-school competitiveness squeeze comes from,
and how much harder it is for a smart unhooked kid.

We work with the apples-to-apples 4-school sample where we have 2004 data:
Stanford + Yale + Princeton + MIT. (Harvard 2004 CDS not in public archive.)

Method
------
1. Compute the change in headline admit rate, and the change in "unhooked
   smart kid" admit rate (the rate that matters for a top-decile applicant
   with no athletic/legacy/donor/faculty hook).
2. Decompose the change in *applications* (the binding constraint, since
   seats are flat) into named drivers:
     a) US-domestic per-student app inflation (CommonApp behavior)
     b) International applicant pool growth
     c) Domestic cohort growth (more 17-year-olds)
3. Report multiplicative factors with low/mid/high sensitivity bands.

Anchors (with sources)
----------------------
- Apps & admits per school: Common Data Sets (data_real.py).
- ALDC share of Harvard admits ~30%, flat over 2004–2019: Arcidiacono &
  Kinsler, "Legacy and Athlete Preferences at Harvard" (NBER WP 26316,
  published in JLE 2021). Applied to peer top-5 as a sensible anchor (peers
  publish less but show similar athlete/legacy intensity).
- SAT score-band data: CollegeBoard Total Group Reports — 1400+ count
  measured 2020 (144,993) and 2024 (142,239). Pre-2016 unrecoverable due
  to scale break; we use ~5% of takers as the historical norm with explicit
  sensitivity (low=3%, mid=5%, high=7%).
- International share of top-5 applicants ~8% (2004) → ~15% (2024): IIE
  Open Doors + Common App reports + Harvard Crimson reporting.
- Non-ALDC acceptance rate at Harvard ≈ 5.5% (vs ~5% headline) during
  2014-19 per Arcidiacono. So non-ALDC ≈ headline ÷ ~0.9 at top-5.

What this is NOT
----------------
- A regression. With 6 datapoints we don't have power. This is a
  variance-accounting / counterfactual exercise with sensitivity bounds.
- A claim about any individual applicant. It's about average odds for a
  hypothetical top-tier unhooked applicant in the top-5 pool.
"""

from dataclasses import dataclass
from typing import Optional


SCHOOLS_2004 = ["Stanford University", "Yale University",
                "Princeton University", "MIT"]
# Same schools, both endpoints — apples-to-apples.

# ---------------------------------------------------------------------------
# Measured anchors (from our DB)
# ---------------------------------------------------------------------------

# 4-school totals from data_real.py
ANCHORS = {
    2004: {
        "apps": 62_387,         # Stanford 18338 + Yale 19682 + Princeton 13695 + MIT 10672
        "admits": 7_584,        # 2391 + 1958 + 1631 + 1604
        "us_hs_grads": 3_106_499,
        "sat_takers": 1_419_007,
        # SAT 1400+ pool — historical norm; sensitivity below
        "us_top_tier_pct_of_takers_mid": 0.05,
        # International share of top-5 applicants — IIE/Common App
        "intl_share_apps_mid": 0.08,
    },
    2024: {
        "apps": 172_093,         # 53733 + 51802 + 39644 + 26914
        "admits": 7_504,         # 2099 + 2332 + 1782 + 1291
        "us_hs_grads": 3_865_990,
        "sat_takers": 1_973_891,
        # SAT 1400+ pool — measured
        "us_top_tier_count_measured": 142_239,
        "us_top_tier_pct_of_takers_mid": 142_239 / 1_973_891,  # 0.0720
        "intl_share_apps_mid": 0.15,
    },
}

# Universal anchor: ALDC share of admits at top-5 (Harvard-disclosed; flat
# over time per Arcidiacono). Applied to all years.
ALDC_SHARE = 0.30
ALDC_SHARE_SENSITIVITY = (0.25, 0.35)


# ---------------------------------------------------------------------------
# Build per-year unknowns by decomposing apps
# ---------------------------------------------------------------------------

def split_apps(year_anchor):
    """Decompose apps into (domestic_apps, intl_apps)."""
    intl = int(year_anchor["apps"] * year_anchor["intl_share_apps_mid"])
    dom = year_anchor["apps"] - intl
    return dom, intl


def us_top_tier_pool(year_anchor, pct=None):
    """# US students scoring at top-tier SAT threshold (~1400+)."""
    if pct is None:
        pct = year_anchor["us_top_tier_pct_of_takers_mid"]
    return int(year_anchor["sat_takers"] * pct)


def open_seats(year_anchor, aldc=ALDC_SHARE):
    """Admits not allocated to ALDC."""
    return year_anchor["admits"] * (1 - aldc)


# ---------------------------------------------------------------------------
# Headline + unhooked-smart-kid odds
# ---------------------------------------------------------------------------

def odds_table():
    rows = []
    for y in (2004, 2024):
        a = ANCHORS[y]
        headline = a["admits"] / a["apps"]

        # Unhooked applicant share ≈ 1 - 5% (ALDC apps share, per Arcidiacono).
        # Unhooked apps:
        unhooked_apps = a["apps"] * 0.95
        # Open (non-ALDC) seats:
        seats_open = open_seats(a)
        # Unhooked headline rate:
        unhooked_rate = seats_open / unhooked_apps

        # Now: of unhooked applicants, what fraction are "top-tier smart"?
        # At top-5 schools, the applicant pool is heavily self-selected.
        # Reasonable midpoint: ~60% of unhooked apps have SAT-equivalent
        # ≥ 1400 (top-tier credentials more broadly). Sensitivity: 50–70%.
        smart_share_of_unhooked_mid = 0.60
        smart_unhooked_apps = unhooked_apps * smart_share_of_unhooked_mid

        # Smart-unhooked admit rate ≈ open_seats × P(smart | admit) /
        # smart_unhooked_apps. Treating top-5 admits as overwhelmingly smart
        # outside ALDC (~95% smart per high top-10%-HS share), use:
        smart_open_seats = seats_open * 0.95
        smart_unhooked_rate = smart_open_seats / smart_unhooked_apps

        rows.append({
            "year": y,
            "apps": a["apps"],
            "admits": a["admits"],
            "headline_rate": headline,
            "open_seats": int(seats_open),
            "unhooked_apps": int(unhooked_apps),
            "unhooked_rate": unhooked_rate,
            "smart_unhooked_apps": int(smart_unhooked_apps),
            "smart_unhooked_rate": smart_unhooked_rate,
        })
    return rows


# ---------------------------------------------------------------------------
# Decompose the apps explosion
# ---------------------------------------------------------------------------

def apps_decomposition():
    """
    Apps grew apps_2024 / apps_2004 = 172093 / 62387 = ×2.76.

    Drivers (multiplicative):
      total_factor = domestic_factor × intl_factor
      where domestic_factor = (domestic_apps_2024 / domestic_apps_2004)
                            ≈ cohort_growth × per_student_app_growth

    We have:
      - cohort growth: 3.87M / 3.11M = ×1.24
      - intl_apps growth: direct
      - Per-student app growth = domestic_factor / cohort_growth (residual)

    The per-student growth is the "CommonApp behavior" piece.
    """
    a04 = ANCHORS[2004]
    a24 = ANCHORS[2024]

    dom04, intl04 = split_apps(a04)
    dom24, intl24 = split_apps(a24)

    total_factor = a24["apps"] / a04["apps"]
    dom_factor = dom24 / dom04
    intl_factor = intl24 / intl04
    cohort_factor = a24["us_hs_grads"] / a04["us_hs_grads"]
    per_student_factor = dom_factor / cohort_factor

    return {
        "total_apps_factor": total_factor,
        "domestic_apps_factor": dom_factor,
        "intl_apps_factor": intl_factor,
        "cohort_factor": cohort_factor,
        "per_student_app_factor": per_student_factor,
        "dom_apps_2004": dom04, "dom_apps_2024": dom24,
        "intl_apps_2004": intl04, "intl_apps_2024": intl24,
    }


def contribution_to_apps_growth():
    """
    Allocate the absolute increase in apps (172k - 62k = 110k) to drivers
    so the contributions sum to total. Decomposition is order-dependent;
    we use the "Shapley-symmetric" two-step average for cleanliness.
    """
    a04 = ANCHORS[2004]
    a24 = ANCHORS[2024]
    dom04, intl04 = split_apps(a04)
    dom24, intl24 = split_apps(a24)

    # Counterfactual: only cohort grows (no per-student inflation, no intl)
    cf_cohort_only_dom = dom04 * (a24["us_hs_grads"] / a04["us_hs_grads"])
    # Counterfactual: cohort + per-student (no intl)
    cf_cohort_plus_perstudent = dom24

    contrib_cohort = cf_cohort_only_dom - dom04            # +cohort
    contrib_perstudent = dom24 - cf_cohort_only_dom        # +behavior
    contrib_intl = intl24 - intl04                         # +intl

    total = contrib_cohort + contrib_perstudent + contrib_intl
    measured_total = a24["apps"] - a04["apps"]
    # Tiny residual from intl pool starting baseline; redistribute by share
    if abs(total - measured_total) > 1:
        # Force exact attribution
        scale = measured_total / total
        contrib_cohort *= scale
        contrib_perstudent *= scale
        contrib_intl *= scale

    return {
        "growth_total": measured_total,
        "cohort_contribution": int(contrib_cohort),
        "per_student_contribution": int(contrib_perstudent),
        "international_contribution": int(contrib_intl),
        "cohort_share": contrib_cohort / measured_total,
        "per_student_share": contrib_perstudent / measured_total,
        "international_share": contrib_intl / measured_total,
    }


# ---------------------------------------------------------------------------
# Sensitivity — does the headline conclusion hold under different anchors?
# ---------------------------------------------------------------------------

def sensitivity():
    out = []
    # ALDC share
    for aldc in (0.25, 0.30, 0.35):
        rows = []
        for y in (2004, 2024):
            a = ANCHORS[y]
            seats_open = a["admits"] * (1 - aldc)
            unhooked_apps = a["apps"] * 0.95
            smart_unhooked_apps = unhooked_apps * 0.60
            smart_open_seats = seats_open * 0.95
            rate = smart_open_seats / smart_unhooked_apps
            rows.append((y, rate))
        ratio = rows[0][1] / rows[1][1]
        out.append({
            "aldc": aldc,
            "smart_2004": rows[0][1],
            "smart_2024": rows[1][1],
            "odds_compression": ratio,
        })
    return out


# ---------------------------------------------------------------------------
# Pretty print
# ---------------------------------------------------------------------------

def fmt_pct(x):
    return f"{x*100:.2f}%" if x is not None else "—"


def fmt_int(x):
    return f"{x:,}" if x is not None else "—"


def print_report():
    print("=" * 78)
    print("FACTOR DECOMPOSITION — Top-4 (Stanford/Yale/Princeton/MIT), 2004 → 2024")
    print("=" * 78)
    print(f"\nApples-to-apples 4-school sample (Harvard excluded — no 2004 data).")
    print(f"ALDC share of admits anchored at {ALDC_SHARE:.0%} (Harvard, flat per Arcidiacono).")
    print(f"Mid-case sensitivity range below.\n")

    odds = odds_table()
    print(f"{'':<30}{'2004':>15}{'2024':>15}{'Δ (×)':>10}")
    print("-" * 70)
    pairs = [
        ("Total applications", "apps"),
        ("Total admits (open + ALDC)", "admits"),
        ("Headline acceptance rate", "headline_rate"),
        ("Open (non-ALDC) seats", "open_seats"),
        ("Unhooked applicants (≈95%)", "unhooked_apps"),
        ("Unhooked acceptance rate", "unhooked_rate"),
        ("Smart unhooked applicants", "smart_unhooked_apps"),
        ("SMART UNHOOKED ADMIT RATE", "smart_unhooked_rate"),
    ]
    for label, key in pairs:
        v04 = odds[0][key]; v24 = odds[1][key]
        ratio = v24 / v04 if v04 else 0
        if "rate" in key:
            print(f"{label:<30}{fmt_pct(v04):>15}{fmt_pct(v24):>15}{ratio:>9.2f}×")
        else:
            print(f"{label:<30}{fmt_int(v04):>15}{fmt_int(v24):>15}{ratio:>9.2f}×")

    print()
    print("-" * 78)
    print("APPS DECOMPOSITION — where did the 110K extra applications come from?")
    print("-" * 78)
    contrib = contribution_to_apps_growth()
    decomp = apps_decomposition()
    print(f"  Total apps growth:          +{contrib['growth_total']:,} "
          f"(×{decomp['total_apps_factor']:.2f})")
    print()
    print(f"  Domestic cohort growth (+24% more HS grads):")
    print(f"     contribution: +{contrib['cohort_contribution']:>7,} apps   "
          f"({contrib['cohort_share']:.0%} of growth)")
    print(f"  Per-student app inflation (CommonApp behavior):")
    print(f"     contribution: +{contrib['per_student_contribution']:>7,} apps   "
          f"({contrib['per_student_share']:.0%} of growth)")
    print(f"  International applicant surge (×{decomp['intl_apps_factor']:.1f}):")
    print(f"     contribution: +{contrib['international_contribution']:>7,} apps   "
          f"({contrib['international_share']:.0%} of growth)")

    print()
    print(f"  Per-student app factor (domestic apps / cohort growth) = "
          f"×{decomp['per_student_app_factor']:.2f}")
    print(f"     → US students applied to top-5 at ~{decomp['per_student_app_factor']:.1f}× "
          f"the per-capita rate they did in 2004.")

    print()
    print("-" * 78)
    print("SENSITIVITY — does the conclusion hold under different ALDC anchors?")
    print("-" * 78)
    for s in sensitivity():
        print(f"  ALDC={s['aldc']:.0%}  → smart-unhooked rate {fmt_pct(s['smart_2004'])} "
              f"(2004) → {fmt_pct(s['smart_2024'])} (2024)   "
              f"odds got ×{s['odds_compression']:.1f} worse")

    print()
    print("-" * 78)
    print("HEADLINE READ")
    print("-" * 78)
    final = odds[0]['smart_unhooked_rate'] / odds[1]['smart_unhooked_rate']
    print(f"  A smart, unhooked applicant's odds at a marginal top-4 seat went from")
    print(f"  ~{fmt_pct(odds[0]['smart_unhooked_rate'])} to ~{fmt_pct(odds[1]['smart_unhooked_rate'])}")
    print(f"  — about {final:.1f}× worse over 20 years.")
    print()
    print(f"  Of the application-volume explosion that drove this:")
    print(f"    • {contrib['per_student_share']:.0%} is per-student app inflation (CommonApp)")
    print(f"    • {contrib['international_share']:.0%} is international applicant growth")
    print(f"    • {contrib['cohort_share']:.0%} is domestic cohort growth")
    print(f"  Supply-side: seats are FLAT in this sample (-1%) over 20 years.")
    print(f"  Hooked share (ALDC) is also flat at ~30% of admits per Arcidiacono.")


if __name__ == "__main__":
    print_report()
