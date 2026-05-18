#!/usr/bin/env python3
"""
Load REAL data (not illustrative) into the DB.
Rebuilds education_cohort.db from scratch each run for idempotence.
"""

import os
from pipeline import (
    EducationDataManager, ComputedMetrics,
    CohortData, TestPerformanceData, APData, TargetCollege, CollegeAdmissionsData,
)
from data_real import (
    ALL_COLLEGE_DATA, SAT_REAL, AP_REAL, COHORT_REAL,
)
from colleges import TOP_20_COLLEGES

DB_PATH = "education_cohort.db"


def reset_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)


def load_cohorts(db):
    for year, d in COHORT_REAL.items():
        db.insert_cohort(CohortData(
            cohort_year=year,
            us_population_age_17_18=d["us_population_age_17_18"],
            public_hs_enrollment=d["public_hs_enrollment"],
            private_hs_enrollment=d["private_hs_enrollment"],
            homeschool_enrollment=d["homeschool_enrollment"],
            total_hs_graduates=d["total_hs_graduates"],
            pct_college_bound=d["pct_college_bound"],
            data_source=d["data_source"],
            notes=d.get("notes") or "",
        ))
    print(f"✓ Cohorts: {len(COHORT_REAL)} years")


def load_sat(db):
    for year, d in SAT_REAL.items():
        db.insert_test_performance(TestPerformanceData(
            cohort_year=year,
            test_type="SAT",
            test_year=d["test_year"],
            n_test_takers=d["n_test_takers"],
            mean_score=d["mean_score"],
            median_score=d["median_score"],
            pct_75th_percentile=d["pct_75th_percentile"],
            pct_90th_percentile=d["pct_90th_percentile"],
            pct_95th_percentile=d["pct_95th_percentile"],
            pct_99th_percentile=d["pct_99th_percentile"],
            data_source=d["data_source"],
            notes=d.get("notes") or "",
        ))
    print(f"✓ SAT: {len(SAT_REAL)} years")


def load_ap(db):
    for year, d in AP_REAL.items():
        db.insert_ap_data(APData(
            cohort_year=year,
            total_ap_exams_taken=d["total_ap_exams_taken"],
            pct_students_taking_any_ap=d["pct_students_taking_any_ap"],
            mean_ap_exams_per_student=d["mean_ap_exams_per_student"],
            pct_scoring_3_plus=d["pct_scoring_3_plus"],
            pct_scoring_4_plus=d["pct_scoring_4_plus"],
            pct_scoring_5=d["pct_scoring_5"],
            data_source=d["data_source"],
            notes=d.get("notes") or "",
        ))
    print(f"✓ AP: {len(AP_REAL)} years")


def load_colleges(db):
    for c in TOP_20_COLLEGES:
        db.insert_target_college(c)
    print(f"✓ Colleges registered: {len(TOP_20_COLLEGES)}")

    rows = 0
    for college_name, year_map in ALL_COLLEGE_DATA.items():
        cid = db.get_college_id(college_name)
        for year, d in year_map.items():
            if d is None:
                continue
            db.insert_college_admissions(CollegeAdmissionsData(
                college_id=cid,
                cohort_year=year,
                total_applications=d["total_applications"],
                total_admits=d["total_admits"],
                acceptance_rate=d["acceptance_rate"],
                middle_50_sat_er_low=d["middle_50_sat_er_low"],
                middle_50_sat_er_high=d["middle_50_sat_er_high"],
                middle_50_act_low=d["middle_50_act_low"],
                middle_50_act_high=d["middle_50_act_high"],
                pct_from_top_10pct_hs=d["pct_from_top_10pct_hs"],
                pct_international=d["pct_international"],
                yield_rate=d["yield_rate"],
                enrolled_students=d["enrolled_students"],
                data_source=d["data_source"],
                notes=d.get("notes") or "",
            ))
            rows += 1
    print(f"✓ College-admissions rows: {rows}")


def coverage_report(db):
    """Print a quick null-coverage summary so gaps are explicit."""
    fields = [
        "total_applications", "total_admits", "acceptance_rate",
        "middle_50_sat_er_low", "middle_50_act_low",
        "pct_from_top_10pct_hs", "yield_rate", "enrolled_students",
    ]
    print("\n=== Coverage by college (non-null cells / 6 years) ===")
    for college in db.colleges():
        cid = college["college_id"]
        if college["college_name"] not in ALL_COLLEGE_DATA:
            continue
        rows = db.get_college_admissions(college_id=cid)
        if not rows:
            print(f"  {college['college_name']:30s}  no rows")
            continue
        counts = {f: sum(1 for r in rows if r[f] is not None) for f in fields}
        summary = " ".join(f"{f.split('_')[0][:4]}:{c}" for f, c in counts.items())
        print(f"  {college['college_name']:30s} rows={len(rows)}  {summary}")


def main():
    reset_db()
    db = EducationDataManager(DB_PATH)
    print("\n=== Loading REAL data ===\n")
    load_cohorts(db)
    load_sat(db)
    load_ap(db)
    load_colleges(db)
    print("\n=== Computing metrics ===\n")
    ComputedMetrics(db).compute_all_metrics()
    print("✓ Computed")
    coverage_report(db)
    db.close()
    print("\n=== Done ===")


if __name__ == "__main__":
    main()
