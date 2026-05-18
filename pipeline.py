#!/usr/bin/env python3
"""
Education Cohort & College Admissions Data Pipeline
Loads data from public sources, validates, and computes metrics
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, List, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = "education_cohort.db"

@dataclass
class CohortData:
    """Typed cohort-level data"""
    cohort_year: int
    us_population_age_17_18: Optional[int] = None
    public_hs_enrollment: Optional[int] = None
    private_hs_enrollment: Optional[int] = None
    homeschool_enrollment: Optional[int] = None
    total_hs_graduates: Optional[int] = None
    pct_college_bound: Optional[float] = None
    notes: str = ""
    data_source: str = ""

@dataclass
class TestPerformanceData:
    """Typed test performance data"""
    cohort_year: int
    test_type: str  # 'SAT' or 'ACT'
    test_year: int
    n_test_takers: Optional[int] = None
    mean_score: Optional[float] = None
    median_score: Optional[float] = None
    pct_75th_percentile: Optional[float] = None
    pct_90th_percentile: Optional[float] = None
    pct_95th_percentile: Optional[float] = None
    pct_99th_percentile: Optional[float] = None
    score_distribution: Optional[Dict] = None
    notes: str = ""
    data_source: str = ""

@dataclass
class APData:
    """Typed AP performance data"""
    cohort_year: int
    total_ap_exams_taken: Optional[int] = None
    pct_students_taking_any_ap: Optional[float] = None
    mean_ap_exams_per_student: Optional[float] = None
    pct_scoring_3_plus: Optional[float] = None
    pct_scoring_4_plus: Optional[float] = None
    pct_scoring_5: Optional[float] = None
    top_subjects: Optional[Dict] = None
    notes: str = ""
    data_source: str = ""

@dataclass
class TargetCollege:
    """Target college for top-20 analysis"""
    college_name: str
    state: Optional[str] = None
    ceeb_code: Optional[str] = None
    control: str = "private"
    rank_2004: Optional[int] = None
    rank_2024: Optional[int] = None
    notes: str = ""

@dataclass
class CollegeAdmissionsData:
    """Admissions data for a specific college/cohort"""
    college_id: int
    cohort_year: int
    total_applications: Optional[int] = None
    total_admits: Optional[int] = None
    acceptance_rate: Optional[float] = None
    middle_50_sat_er_low: Optional[int] = None
    middle_50_sat_er_high: Optional[int] = None
    middle_50_act_low: Optional[int] = None
    middle_50_act_high: Optional[int] = None
    avg_gpa_admitted: Optional[float] = None
    pct_from_top_10pct_hs: Optional[float] = None
    pct_international: Optional[float] = None
    pct_first_generation: Optional[float] = None
    pct_legacy: Optional[float] = None
    pct_recruited_athletes: Optional[float] = None
    yield_rate: Optional[float] = None
    enrolled_students: Optional[int] = None
    notes: str = ""
    data_source: str = ""


class EducationDataManager:
    """Manages database operations for education cohort model"""
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self._init_db()
    
    def _init_db(self):
        """Initialize database connection and schema"""
        schema_path = Path(__file__).parent / "schema.sql"
        if not schema_path.exists():
            logger.error(f"Schema file not found at {schema_path}")
            raise FileNotFoundError(f"Schema file not found at {schema_path}")
        
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        with open(schema_path, 'r') as f:
            schema = f.read()
        
        self.cursor.executescript(schema)
        self.conn.commit()
        logger.info(f"Database initialized at {self.db_path}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    # Cohort operations
    def insert_cohort(self, data: CohortData):
        """Insert or update cohort data"""
        self.cursor.execute("""
            INSERT OR REPLACE INTO cohorts
            (cohort_year, us_population_age_17_18, public_hs_enrollment, 
             private_hs_enrollment, homeschool_enrollment, total_hs_graduates,
             pct_college_bound, notes, data_source, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.cohort_year,
            data.us_population_age_17_18,
            data.public_hs_enrollment,
            data.private_hs_enrollment,
            data.homeschool_enrollment,
            data.total_hs_graduates,
            data.pct_college_bound,
            data.notes,
            data.data_source,
            datetime.now().isoformat()
        ))
        self.conn.commit()
    
    # Test performance operations
    def insert_test_performance(self, data: TestPerformanceData):
        """Insert or update test performance data"""
        score_dist_json = json.dumps(data.score_distribution) if data.score_distribution else None
        
        self.cursor.execute("""
            INSERT OR REPLACE INTO test_performance
            (cohort_year, test_type, test_year, n_test_takers, mean_score, 
             median_score, pct_75th_percentile, pct_90th_percentile,
             pct_95th_percentile, pct_99th_percentile, score_distribution_json,
             notes, data_source, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.cohort_year,
            data.test_type,
            data.test_year,
            data.n_test_takers,
            data.mean_score,
            data.median_score,
            data.pct_75th_percentile,
            data.pct_90th_percentile,
            data.pct_95th_percentile,
            data.pct_99th_percentile,
            score_dist_json,
            data.notes,
            data.data_source,
            datetime.now().isoformat()
        ))
        self.conn.commit()
    
    # AP operations
    def insert_ap_data(self, data: APData):
        """Insert or update AP data"""
        top_subjects_json = json.dumps(data.top_subjects) if data.top_subjects else None
        
        self.cursor.execute("""
            INSERT OR REPLACE INTO advanced_placement
            (cohort_year, total_ap_exams_taken, pct_students_taking_any_ap,
             mean_ap_exams_per_student, pct_scoring_3_plus, pct_scoring_4_plus,
             pct_scoring_5, top_subjects_json, notes, data_source, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.cohort_year,
            data.total_ap_exams_taken,
            data.pct_students_taking_any_ap,
            data.mean_ap_exams_per_student,
            data.pct_scoring_3_plus,
            data.pct_scoring_4_plus,
            data.pct_scoring_5,
            top_subjects_json,
            data.notes,
            data.data_source,
            datetime.now().isoformat()
        ))
        self.conn.commit()
    
    # Target colleges operations
    def insert_target_college(self, data: TargetCollege) -> int:
        """Insert target college, return college_id"""
        self.cursor.execute("""
            INSERT OR IGNORE INTO target_colleges
            (college_name, state, ceeb_code, control, rank_2004, rank_2024, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data.college_name,
            data.state,
            data.ceeb_code,
            data.control,
            data.rank_2004,
            data.rank_2024,
            data.notes
        ))
        self.conn.commit()
        
        self.cursor.execute("SELECT college_id FROM target_colleges WHERE college_name = ?",
                          (data.college_name,))
        return self.cursor.fetchone()[0]
    
    # College admissions operations
    def insert_college_admissions(self, data: CollegeAdmissionsData):
        """Insert or update college admissions data"""
        self.cursor.execute("""
            INSERT OR REPLACE INTO college_admissions
            (college_id, cohort_year, total_applications, total_admits, acceptance_rate,
             middle_50_sat_er_low, middle_50_sat_er_high, middle_50_act_low, middle_50_act_high,
             avg_gpa_admitted, pct_from_top_10pct_hs, pct_international, pct_first_generation,
             pct_legacy, pct_recruited_athletes, yield_rate, enrolled_students, notes, data_source, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.college_id,
            data.cohort_year,
            data.total_applications,
            data.total_admits,
            data.acceptance_rate,
            data.middle_50_sat_er_low,
            data.middle_50_sat_er_high,
            data.middle_50_act_low,
            data.middle_50_act_high,
            data.avg_gpa_admitted,
            data.pct_from_top_10pct_hs,
            data.pct_international,
            data.pct_first_generation,
            data.pct_legacy,
            data.pct_recruited_athletes,
            data.yield_rate,
            data.enrolled_students,
            data.notes,
            data.data_source,
            datetime.now().isoformat()
        ))
        self.conn.commit()
    
    # Query operations
    def get_cohort(self, cohort_year: int) -> Optional[Dict]:
        """Fetch cohort data"""
        self.cursor.execute("SELECT * FROM cohorts WHERE cohort_year = ?", (cohort_year,))
        row = self.cursor.fetchone()
        if row:
            cols = [description[0] for description in self.cursor.description]
            return dict(zip(cols, row))
        return None
    
    def get_test_performance(self, cohort_year: int, test_type: str = None) -> List[Dict]:
        """Fetch test performance data"""
        if test_type:
            self.cursor.execute(
                "SELECT * FROM test_performance WHERE cohort_year = ? AND test_type = ?",
                (cohort_year, test_type)
            )
        else:
            self.cursor.execute(
                "SELECT * FROM test_performance WHERE cohort_year = ?",
                (cohort_year,)
            )
        
        rows = self.cursor.fetchall()
        cols = [description[0] for description in self.cursor.description]
        return [dict(zip(cols, row)) for row in rows]
    
    def get_college_admissions(self, college_id: int = None, cohort_year: int = None) -> List[Dict]:
        """Fetch college admissions data with optional filters"""
        query = "SELECT ca.*, tc.college_name FROM college_admissions ca JOIN target_colleges tc ON ca.college_id = tc.college_id WHERE 1=1"
        params = []
        
        if college_id:
            query += " AND ca.college_id = ?"
            params.append(college_id)
        if cohort_year:
            query += " AND ca.cohort_year = ?"
            params.append(cohort_year)
        
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        cols = [description[0] for description in self.cursor.description]
        return [dict(zip(cols, row)) for row in rows]
    
    def get_college_id(self, college_name: str) -> Optional[int]:
        """Get college_id by name"""
        self.cursor.execute("SELECT college_id FROM target_colleges WHERE college_name = ?", (college_name,))
        row = self.cursor.fetchone()
        return row[0] if row else None
    
    def cohort_years(self) -> List[int]:
        """Get all cohort years in database"""
        self.cursor.execute("SELECT DISTINCT cohort_year FROM cohorts ORDER BY cohort_year")
        return [row[0] for row in self.cursor.fetchall()]
    
    def colleges(self) -> List[Dict]:
        """Get all target colleges"""
        self.cursor.execute("SELECT * FROM target_colleges ORDER BY college_name")
        cols = [description[0] for description in self.cursor.description]
        return [dict(zip(cols, row)) for row in self.cursor.fetchall()]


class ComputedMetrics:
    """Compute derived metrics from raw data"""
    
    def __init__(self, db_manager: EducationDataManager):
        self.db = db_manager
    
    def compute_all_metrics(self):
        """Compute all metrics for all colleges/cohorts"""
        for college in self.db.colleges():
            college_id = college['college_id']
            admissions = self.db.get_college_admissions(college_id=college_id)
            
            for current in admissions:
                cohort_year = current['cohort_year']
                
                # Get prior year for comparison
                prior_query = self.db.get_college_admissions(
                    college_id=college_id,
                )
                prior = next((a for a in prior_query if a['cohort_year'] == cohort_year - 1), None)
                
                metrics = {}
                
                if current['acceptance_rate'] and prior and prior['acceptance_rate']:
                    metrics['acceptance_rate_change_pct'] = (
                        (prior['acceptance_rate'] - current['acceptance_rate']) / prior['acceptance_rate'] * 100
                    )
                
                if current['total_applications'] and prior and prior['total_applications']:
                    metrics['application_volume_growth_pct'] = (
                        (current['total_applications'] - prior['total_applications']) / prior['total_applications'] * 100
                    )
                
                if current['middle_50_sat_er_high'] and prior and prior['middle_50_sat_er_high']:
                    metrics['sat_score_increase'] = (
                        current['middle_50_sat_er_high'] - prior['middle_50_sat_er_high']
                    )
                
                if current['total_applications'] and current['total_admits']:
                    metrics['applicants_per_admit'] = (
                        current['total_applications'] / current['total_admits']
                    )
                
                for metric_name, metric_value in metrics.items():
                    self._insert_computed_metric(college_id, cohort_year, metric_name, metric_value)
    
    def _insert_computed_metric(self, college_id: int, cohort_year: int, metric_name: str, metric_value: float):
        """Insert computed metric"""
        self.db.cursor.execute("""
            INSERT OR REPLACE INTO computed_metrics
            (college_id, cohort_year, metric_name, metric_value, last_updated)
            VALUES (?, ?, ?, ?, ?)
        """, (college_id, cohort_year, metric_name, metric_value, datetime.now().isoformat()))
        self.db.conn.commit()


if __name__ == "__main__":
    # Example usage
    db = EducationDataManager()
    print(f"✓ Database initialized at {db.db_path}")
    db.close()
