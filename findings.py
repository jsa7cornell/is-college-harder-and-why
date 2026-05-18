#!/usr/bin/env python3
"""
Run findings on REAL data. Handles nulls gracefully; reports endpoint
comparisons (earliest available vs. 2024) per college and aggregate
national trends.
"""

import sqlite3
from contextlib import closing


DB = "education_cohort.db"


def fetch(sql, params=()):
    with closing(sqlite3.connect(DB)) as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute(sql, params).fetchall()]


def fmt_pct(x):
    return f"{x*100:.2f}%" if x is not None else "—"


def fmt_int(x):
    return f"{x:,}" if x is not None else "—"


def fmt_num(x, d=0):
    if x is None: return "—"
    return f"{x:,.{d}f}"


# ----------------------------------------------------------------------
# Q2 — Is college more competitive? (the cleanest story given our data)
# ----------------------------------------------------------------------

def q2_competitiveness():
    print("=" * 78)
    print("Q2 — Is college more competitive?")
    print("=" * 78)

    schools = ["Harvard University", "Stanford University", "MIT",
               "Yale University", "Princeton University"]
    print(f"\n{'College':<22}{'Year':>6}{'Apps':>10}{'Admits':>9}{'Accept%':>10}{'Apps/Admit':>13}")
    print("-" * 78)

    summary = {}
    for school in schools:
        rows = fetch("""
            SELECT cohort_year, total_applications, total_admits, acceptance_rate
            FROM college_admissions ca
            JOIN target_colleges tc ON ca.college_id = tc.college_id
            WHERE tc.college_name = ?
            ORDER BY cohort_year
        """, (school,))
        if not rows:
            continue
        for r in rows:
            apr = r["total_applications"] / r["total_admits"] if r["total_applications"] and r["total_admits"] else None
            print(f"  {school[:20]:<20}{r['cohort_year']:>6}"
                  f"{fmt_int(r['total_applications']):>10}"
                  f"{fmt_int(r['total_admits']):>9}"
                  f"{fmt_pct(r['acceptance_rate']):>10}"
                  f"{fmt_num(apr, 1):>13}")
        # Endpoint comparison
        first = rows[0]
        last = rows[-1]
        summary[school] = (first, last)
        print()

    print("\n--- Endpoint deltas ---")
    print(f"{'College':<22}{'Years':>14}{'Apps Δ':>14}{'Accept% Δ':>16}")
    for school, (a, b) in summary.items():
        years = f"{a['cohort_year']}→{b['cohort_year']}"
        apps_delta = (b['total_applications']/a['total_applications'] - 1) if a['total_applications'] and b['total_applications'] else None
        accept_delta = b['acceptance_rate'] - a['acceptance_rate'] if a['acceptance_rate'] and b['acceptance_rate'] else None
        print(f"  {school[:20]:<20}{years:>14}"
              f"{fmt_pct(apps_delta) if apps_delta is not None else '—':>14}"
              f"{(f'{accept_delta*100:+.2f}pp' if accept_delta is not None else '—'):>16}")


# ----------------------------------------------------------------------
# Q3 — Does the CommonApp math check out?
# ----------------------------------------------------------------------

def q3_commonapp_math():
    print("\n" + "=" * 78)
    print("Q3 — Does the CommonApp math check out?")
    print("=" * 78)

    # Aggregate apps across our 5 schools (where we have data) per year
    rows = fetch("""
        SELECT cohort_year,
               SUM(total_applications) AS apps,
               SUM(total_admits)       AS admits,
               COUNT(*)                AS n_schools
        FROM college_admissions ca
        JOIN target_colleges tc ON ca.college_id = tc.college_id
        WHERE tc.college_name IN ('Harvard University','Stanford University',
                                  'MIT','Yale University','Princeton University')
          AND total_applications IS NOT NULL
        GROUP BY cohort_year
        ORDER BY cohort_year
    """)
    grads = {r["cohort_year"]: r["total_hs_graduates"]
             for r in fetch("SELECT cohort_year, total_hs_graduates FROM cohorts")}

    print(f"\nApps to top-5 (Harvard/Stanford/MIT/Yale/Princeton), by year:")
    print(f"{'Year':<6}{'Schools':>9}{'Total Apps':>14}{'Total Admits':>16}{'HS Grads':>12}{'Apps/Grad':>12}")
    for r in rows:
        g = grads.get(r['cohort_year'])
        apps_per_grad = r['apps'] / g if g else None
        print(f"  {r['cohort_year']:<4}{r['n_schools']:>9}"
              f"{fmt_int(r['apps']):>14}"
              f"{fmt_int(r['admits']):>16}"
              f"{fmt_int(g):>12}"
              f"{fmt_num(apps_per_grad, 4) if apps_per_grad else '—':>12}")

    # The CommonApp angle: apps grew dramatically without proportional growth
    # in HS grads. Show ratio.
    if len(rows) >= 2:
        first, last = rows[0], rows[-1]
        apps_growth = last['apps'] / first['apps'] - 1
        seats_growth = last['admits'] / first['admits'] - 1
        g_first = grads.get(first['cohort_year'])
        g_last = grads.get(last['cohort_year'])
        cohort_growth = (g_last / g_first - 1) if g_first and g_last else None

        print(f"\n  {first['cohort_year']}→{last['cohort_year']} (top-5 aggregate):")
        print(f"    Applications grew:   {fmt_pct(apps_growth)}")
        print(f"    Admit seats grew:    {fmt_pct(seats_growth)}")
        if cohort_growth is not None:
            print(f"    HS grad cohort grew: {fmt_pct(cohort_growth)}")
        if cohort_growth is not None:
            ratio = (1 + apps_growth) / (1 + cohort_growth)
            print(f"    Apps per HS grad multiplier: ×{ratio:.2f}")
            print(f"    → Each student is now sending more apps than they were "
                  f"in {first['cohort_year']}.")


# ----------------------------------------------------------------------
# Q1 — Are kids smarter?
# ----------------------------------------------------------------------

def q1_smarter():
    print("\n" + "=" * 78)
    print("Q1 — Are kids smarter or better educated?")
    print("=" * 78)

    # National SAT mean
    sats = fetch("""
        SELECT cohort_year, mean_score, n_test_takers, notes
        FROM test_performance WHERE test_type='SAT'
        ORDER BY cohort_year
    """)
    print("\nNational SAT mean (1600-equiv, V+M or EBRW+M):")
    print(f"{'Year':<6}{'Mean':>8}{'N test takers':>16}{'Scale notes':>40}")
    for s in sats:
        print(f"  {s['cohort_year']:<4}{fmt_int(s['mean_score']):>8}"
              f"{fmt_int(s['n_test_takers']):>16}  {s['notes'][:38] if s['notes'] else '':<38}")

    # AP
    aps = fetch("""
        SELECT cohort_year, total_ap_exams_taken, pct_students_taking_any_ap,
               pct_scoring_3_plus
        FROM advanced_placement ORDER BY cohort_year
    """)
    print("\nNational AP participation & pass:")
    print(f"{'Year':<6}{'AP exams':>12}{'%students any AP':>20}{'%HSgrads score 3+ on ≥1':>26}")
    for a in aps:
        print(f"  {a['cohort_year']:<4}{fmt_int(a['total_ap_exams_taken']):>12}"
              f"{fmt_pct(a['pct_students_taking_any_ap']):>20}"
              f"{fmt_pct(a['pct_scoring_3_plus']):>26}")

    # Top-school admit profile (where we have it)
    print("\nAdmitted-student profile (top 10% of HS class, where reported):")
    rows = fetch("""
        SELECT tc.college_name, cohort_year, pct_from_top_10pct_hs
        FROM college_admissions ca
        JOIN target_colleges tc ON ca.college_id = tc.college_id
        WHERE pct_from_top_10pct_hs IS NOT NULL
        ORDER BY tc.college_name, cohort_year
    """)
    for r in rows:
        print(f"  {r['college_name']:<22}{r['cohort_year']:<6}{fmt_pct(r['pct_from_top_10pct_hs'])}")


def main():
    q2_competitiveness()
    q3_commonapp_math()
    q1_smarter()
    print("\n" + "=" * 78)
    print("Done. See FINDINGS.md for narrative writeup; gaps.md for known gaps.")
    print("=" * 78)


if __name__ == "__main__":
    main()
