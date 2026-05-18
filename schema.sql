-- Education Cohort & College Admissions Dynamics Data Model
-- SQLite schema

CREATE TABLE IF NOT EXISTS cohorts (
    cohort_year INTEGER PRIMARY KEY,
    us_population_age_17_18 INTEGER,
    public_hs_enrollment INTEGER,
    private_hs_enrollment INTEGER,
    homeschool_enrollment INTEGER,
    total_hs_graduates INTEGER,
    pct_college_bound REAL,
    notes TEXT,
    data_source TEXT,
    last_updated TEXT
);

CREATE TABLE IF NOT EXISTS test_performance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cohort_year INTEGER NOT NULL,
    test_type TEXT NOT NULL, -- 'SAT' or 'ACT'
    test_year INTEGER NOT NULL,
    n_test_takers INTEGER,
    mean_score REAL,
    median_score REAL,
    pct_75th_percentile REAL,
    pct_90th_percentile REAL,
    pct_95th_percentile REAL,
    pct_99th_percentile REAL,
    score_distribution_json TEXT, -- JSON: deciles
    notes TEXT,
    data_source TEXT,
    last_updated TEXT,
    FOREIGN KEY (cohort_year) REFERENCES cohorts(cohort_year),
    UNIQUE(cohort_year, test_type, test_year)
);

CREATE TABLE IF NOT EXISTS advanced_placement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cohort_year INTEGER NOT NULL,
    total_ap_exams_taken INTEGER,
    pct_students_taking_any_ap REAL,
    mean_ap_exams_per_student REAL,
    pct_scoring_3_plus REAL,
    pct_scoring_4_plus REAL,
    pct_scoring_5 REAL,
    top_subjects_json TEXT, -- JSON: by enrollment
    notes TEXT,
    data_source TEXT,
    last_updated TEXT,
    FOREIGN KEY (cohort_year) REFERENCES cohorts(cohort_year),
    UNIQUE(cohort_year)
);

CREATE TABLE IF NOT EXISTS college_applicant_pool (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cohort_year INTEGER NOT NULL,
    applicant_type TEXT, -- 'first_gen', 'legacy', 'domestic', 'international', 'recruited_athlete', 'overall'
    total_applications INTEGER,
    total_unique_applicants INTEGER,
    pct_applying_common_app REAL,
    common_app_avg_applications_per_student REAL,
    notes TEXT,
    data_source TEXT,
    last_updated TEXT,
    FOREIGN KEY (cohort_year) REFERENCES cohorts(cohort_year),
    UNIQUE(cohort_year, applicant_type)
);

CREATE TABLE IF NOT EXISTS target_colleges (
    college_id INTEGER PRIMARY KEY AUTOINCREMENT,
    college_name TEXT NOT NULL UNIQUE,
    state TEXT,
    ceeb_code TEXT,
    control TEXT, -- 'private', 'public'
    rank_2004 INTEGER,
    rank_2024 INTEGER,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS college_admissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    college_id INTEGER NOT NULL,
    cohort_year INTEGER NOT NULL,
    total_applications INTEGER,
    total_admits INTEGER,
    acceptance_rate REAL,
    middle_50_sat_er_low INTEGER,
    middle_50_sat_er_high INTEGER,
    middle_50_act_low INTEGER,
    middle_50_act_high INTEGER,
    avg_gpa_admitted REAL,
    pct_from_top_10pct_hs REAL,
    pct_international REAL,
    pct_first_generation REAL,
    pct_legacy REAL,
    pct_recruited_athletes REAL,
    yield_rate REAL,
    enrolled_students INTEGER,
    notes TEXT,
    data_source TEXT,
    last_updated TEXT,
    FOREIGN KEY (college_id) REFERENCES target_colleges(college_id),
    FOREIGN KEY (cohort_year) REFERENCES cohorts(cohort_year),
    UNIQUE(college_id, cohort_year)
);

CREATE TABLE IF NOT EXISTS sat_act_concordance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cohort_year INTEGER NOT NULL,
    sat_score INTEGER,
    act_equivalent INTEGER,
    pct_sat_vs_act_for_score REAL,
    notes TEXT,
    FOREIGN KEY (cohort_year) REFERENCES cohorts(cohort_year)
);

-- Computed metrics table (materialized views for analysis)
CREATE TABLE IF NOT EXISTS computed_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    college_id INTEGER,
    cohort_year INTEGER,
    metric_name TEXT,
    metric_value REAL,
    calculation_notes TEXT,
    last_updated TEXT,
    FOREIGN KEY (college_id) REFERENCES target_colleges(college_id),
    FOREIGN KEY (cohort_year) REFERENCES cohorts(cohort_year)
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_test_performance_cohort ON test_performance(cohort_year);
CREATE INDEX IF NOT EXISTS idx_test_performance_type ON test_performance(test_type);
CREATE INDEX IF NOT EXISTS idx_college_admissions_college ON college_admissions(college_id);
CREATE INDEX IF NOT EXISTS idx_college_admissions_cohort ON college_admissions(cohort_year);
CREATE INDEX IF NOT EXISTS idx_ap_cohort ON advanced_placement(cohort_year);
CREATE INDEX IF NOT EXISTS idx_pool_cohort ON college_applicant_pool(cohort_year);
