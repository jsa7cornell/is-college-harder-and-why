# Is college harder, and why?

A factor decomposition of US top-tier college admissions competitiveness, 2004–2024.

**Question:** Does a smart, unhooked applicant have lower odds of getting into a top school today than in 2004 — and if so, what's actually doing the work?

**Answer:** Yes. About **2.8× worse**. And the cause is overwhelmingly demand-side, not student-quality.

📄 **[Read the full report (PDF)](College-Admissions-Findings.pdf)**

---

## Headline

A smart, unhooked applicant's odds at a marginal seat across Stanford / Yale / Princeton / MIT fell from **~14% in 2004 to ~5% in 2024**.

The cause is overwhelmingly on the demand side. Open seats are flat (-1% over 20 years in this sample). The hooked share of admits — athletes, legacy, dean's interest, faculty children, collectively "ALDC" — is also flat at ~30% per the Harvard SFFA disclosure. What grew is the pool fighting over those fixed seats: it nearly tripled.

**Where the +110K extra applications came from:**

| Driver | Share of growth | What it is |
|---|---:|---|
| Per-student app inflation | **68%** | Each US student now applies to ~2× as many top schools as in 2004 |
| International applicant surge | **19%** | Intl share rose ~8% → ~15%; intl applicant count grew ×5.2 |
| Domestic cohort growth | **13%** | US HS graduating cohort +24% (the most-cited driver is actually the smallest) |

**Are kids smarter?** No. National SAT mean is flat (1026 → 1024), test-taker pool grew 40%, and top-decile-of-HS-class share among admits drifted up only modestly. The marginal admitted student in 2024 looks substantively the same as in 2004 — they're just one of many more lookalikes.

---

## "Unhooked"

An applicant with no admissions tip-factor that bypasses the normal academic competition. The standard hooks at top schools are athletic recruitment, legacy status, dean's interest list / development cases, and faculty children. Per the Harvard SFFA disclosure, these "ALDC" applicants are ~5% of the applicant pool but receive ~30% of admits.

Everyone else is "unhooked" — the garden-variety strong student from a normal family. The analysis is about their odds specifically.

---

## What's in this repo

```
├── README.md                          this file
├── FINDINGS.md                        full analytical writeup
├── College-Admissions-Findings.pdf    shareable 10-page report
├── gaps.md                            honest accounting of data gaps
│
├── pipeline.py                        SQLite data model + DAOs
├── schema.sql                         table definitions
├── colleges.py                        top-20 college list
│
├── data_real.py                       real source data, with citations,
│                                      null where genuinely unknown
├── load_real.py                       loads data_real → SQLite + coverage report
│
├── findings.py                        Q1/Q2/Q3 stdout analysis
├── decompose.py                       factor decomposition + sensitivity
│
├── visualize.py                       trend charts (5)
├── visualize_decomp.py                decomposition charts (4)
├── build_report.py                    generates the PDF
│
└── charts/                            generated PNG charts
```

---

## Reproducing the analysis

Requires Python 3.10+, `matplotlib`, `reportlab`.

```bash
pip install matplotlib reportlab

# 1. Load real data into SQLite
python3 load_real.py

# 2. Print Q1/Q2/Q3 findings
python3 findings.py

# 3. Run the decomposition (the analytical core)
python3 decompose.py

# 4. Generate charts
python3 visualize.py
python3 visualize_decomp.py

# 5. Build the PDF
python3 build_report.py
```

---

## Sources

All numbers in `data_real.py` are sourced; `null` indicates genuinely unknown rather than guessed.

| Source | What it provides |
|---|---|
| **Common Data Sets** (Stanford IRDS, Yale OIR, Princeton IR, MIT IR) | Per-school applications, admits, acceptance rate, SAT/ACT bands, yield, demographics. Annual. |
| **CollegeBoard SAT Suite Annual Reports** | National SAT means, test-taker counts, score-band distributions |
| **NCES Digest of Education Statistics Table 219.10** | US high-school graduate counts, college enrollment rates |
| **IIE Open Doors annual reports** | International student trends at US institutions |
| **Common App End-of-Season annual reports** | Per-student application counts (used to corroborate the per-student-inflation finding) |
| **Arcidiacono & Kinsler, "Legacy and Athlete Preferences at Harvard"** ([NBER WP 26316](https://www.nber.org/papers/w26316), published *Journal of Labor Economics* 2021) | Court-disclosed ALDC share = 30% of admits, non-ALDC acceptance rate ≈ 5.5%, ALDC time trend = flat over 18 years |

---

## What this isn't

- **Not a regression.** With 6 datapoints per school across 20 years, we don't have power. This is variance-accounting and counterfactual decomposition with explicit sensitivity bounds.
- **Not all 20 colleges.** Headline numbers use a 4-school sample (Stanford, Yale, Princeton, MIT) for an apples-to-apples 2004→2024 comparison. Harvard's 2004 CDS isn't in any public archive. Adding Harvard later in the window doesn't change the conclusion, just the level.
- **Not a claim about individual applicants.** It's about average odds for a hypothetical top-tier unhooked applicant in the top-5 pool.

---

## Caveats

See `gaps.md` and the final page of the PDF for the full list. Most important:

- ALDC anchor at 30% is Harvard-specific. Peers publish less. Sensitivity tested at 25–35% — conclusion doesn't move.
- Pre-2016 SAT score-band data is unrecoverable due to the 2016 scale break. The top-tier US pool growth estimate (~2×) is approximate but not load-bearing for the headline.
- Test-optional 2020+ likely inflates the "per-student inflation" attribution; some of those extra apps are students who'd have self-screened out under test-required regimes.

---

## License

[MIT](LICENSE). Use, modify, fork, share — attribution appreciated.

---

*Compiled May 2026 by John Anderson. Data collection done via parallel automated crawl over Common Data Sets, CollegeBoard reports, NCES tables, and academic literature. Methodology and limitations are documented in `FINDINGS.md` and the PDF's final two pages.*
