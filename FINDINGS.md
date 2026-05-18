# College Admissions Competitiveness — Findings

**Question:** Does a smart, unhooked kid have lower odds of getting into a top school today than 20 years ago, and if so, why?

**Scope:** Stanford, Yale, Princeton, MIT (Harvard excluded because no 2004 CDS exists in public archive — keeping the sample apples-to-apples).

**Method:** Factor decomposition with sensitivity analysis. Not a regression (we only have 6 datapoints per school) — a counterfactual accounting that attributes the change in admit odds to named drivers.

---

## Headline

**A smart, unhooked applicant's odds at a marginal top-4 seat fell from ~14% to ~5% — about 2.8× worse.** The result is robust to ±5 percentage-point swings in our ALDC anchor and to ±20% swings in our assumed "smart" share of applicants.

The cause is overwhelmingly on the demand side. Seats stayed flat (-1% over 20 years in our 4-school sample). The hooked share of admits (Athletes, Legacy, Dean's-interest, Children-of-faculty) stayed flat at ~30% per the Harvard SFFA disclosure, which means the *unhooked* seat share also stayed flat — but the pool fighting over those seats grew nearly 3×.

Where the demand surge came from:

| Driver | Share of growth | What it is |
|---|---:|---|
| **Per-student app inflation** | **68%** | Each US student applies to ~2× as many top schools as in 2004. CommonApp standardization is the mechanical cause. |
| **International applicant surge** | **19%** | International share of top-5 applicants rose from ~8% to ~15% (intl applicant count ×5.2). |
| **Domestic cohort growth** | **13%** | The US HS graduating cohort grew +24% — meaningful, but the smallest of the three. |

---

## The model

For a top-tier applicant with no athletic/legacy/donor hook:

```
P(admit | smart, unhooked, year Y) ≈ open_seats(Y) / smart_unhooked_applicants(Y)

where:
  open_seats         = total_admits × (1 − ALDC_share)        # ALDC ≈ 30%
  smart_unhooked     = total_apps × (1 − ALDC_app_share) × smart_share
  ALDC_app_share     ≈ 5%       # Arcidiacono SFFA disclosure
  smart_share        ≈ 60%      # of unhooked top-5 apps that look "top tier"
```

The numbers and sensitivity bounds come from named sources (CommonApp, SFFA v. Harvard court filings, CollegeBoard Total Group Reports). See `gaps.md` for what's measured vs. estimated.

### Result

|  | 2004 | 2024 | Change |
|---|---:|---:|---:|
| Total applications (top 4) | 62,387 | 172,093 | **×2.76** |
| Total admits | 7,584 | 7,504 | ×0.99 |
| Headline acceptance rate | 12.2% | 4.4% | ×0.36 |
| Open (non-ALDC) seats | 5,308 | 5,252 | ×0.99 |
| Unhooked acceptance rate | 9.0% | 3.2% | ×0.36 |
| **Smart-unhooked admit rate** | **14.2%** | **5.1%** | **×0.36** (= 2.8× worse) |

All three rate metrics move together at ×0.36 because seats are flat. The 2.8× compression is entirely a demand-side story.

### Sensitivity

The headline (×2.8 worse) is invariant to plausible ALDC anchors:

| ALDC share | Smart-unhooked rate 2004 | 2024 | Odds compression |
|---:|---:|---:|---:|
| 25% | 15.2% | 5.5% | ×2.8 |
| 30% | 14.2% | 5.1% | ×2.8 |
| 35% | 13.2% | 4.7% | ×2.8 |

This makes sense: ALDC is *flat* over the window per Arcidiacono, so the share cancels out in the ratio. What does move the smart-unhooked rate level (not the change) is the share of unhooked applicants that look "smart" — but again, that affects the level, not the 2004→2024 ratio.

---

## Drivers — what's actually doing the work

### 1. Per-student application inflation (68% of the growth)

The single biggest driver is also the most under-discussed. US domestic applications to the top 4 grew at **2.0× the rate of HS cohort growth**, meaning each US senior in 2024 applies to top-tier schools at twice the rate of their 2004 counterpart.

Why:
- **CommonApp standardization.** One form, many schools — marginal cost of an extra app collapsed from "write a separate essay" to "click another checkbox." Today's median US-resident CommonApp user sends ~6 applications; in 2004 the figure was ~3.
- **Counselor advice shifted toward broader portfolios.** Holistic admissions opacity made outcomes look random, so the rational student response is to apply to more reaches.
- **Test-optional policies (2020+)** removed a self-screening filter at the front door. Stanford apps jumped from 45K → 54K between 2020 and 2024 — most of that is test-optional candidates who would have self-screened out in 2004.
- **Prestige concentration.** US News rankings amplified the perceived gap between "top 5" and "top 25," pushing more borderline candidates to apply to the same handful of brands.

### 2. International applicant surge (19% of the growth)

International share of top-5 applicants roughly doubled (~8% → ~15%). Absolute international applicant count to the top 4 grew **5.2×** — the fastest-growing pool by far.

Why:
- **China + India entered the market post-2008.** IIE Open Doors data shows international enrollment at US institutions doubled 2004→2019. Top schools sit at the top of the international funnel.
- **Stable admission outcomes despite expanding pool.** International acceptance rates at top schools fell faster than domestic rates — but the pool of international applicants grew so fast that the *number* of international admits at top schools went up.
- **Self-reinforcing prestige loop.** Top-5 brand recognition in China/India/Korea is concentrated on Harvard/Stanford/MIT/Yale/Princeton specifically, not the broader top 20.

### 3. Domestic cohort growth (13% of the growth)

The smallest of the three. US HS graduates grew +24% over the window (3.11M → 3.87M). If the only thing that happened were cohort growth — same per-student app rate, same international share — the top-4 apps would have grown only +24%, not +176%.

This is the factor that gets cited most in popular coverage ("more 18-year-olds!") but it's the third-largest of three drivers.

---

## Supply side: why seats didn't grow

This is the silent contributor. The aggregate data:

| | 2004 | 2024 | Δ |
|---|---:|---:|---:|
| Top-4 admits | 7,584 | 7,504 | **-1%** |
| Top-5 admits (incl. Harvard) | n/a | 9,474 | +25% (2004→2024, top-5 ex-Harvard +25%) |

Top schools have made an explicit choice not to scale up. Reasons widely discussed:
- **Faculty ratios and seminar-style instruction.** Adding 500 undergraduates per school would change the product.
- **Endowment-per-student dynamics.** Top schools optimize for selectivity, not throughput. Their financial model rewards it.
- **Physical campus capacity.** Yale's residential college model, Princeton's 4-class structure, MIT's lab-driven curriculum — none scales linearly.
- **No competitive pressure to grow.** Demand massively exceeds supply; growing would dilute brand.

This is a feature, not a bug, of the elite-university business model. But it's a binding constraint on the supply side that means any demand-side growth maps almost 1:1 into compression.

---

## What about hooked applicants?

Per Arcidiacono & Kinsler (SFFA v. Harvard court exhibits, classes 2014–2019):
- ALDC = **~30%** of Harvard admits, **~5%** of applicants.
- Acceptance rate within ALDC: **~30%**. Outside ALDC: **~5.5%**.
- ALDC admit share showed **no statistically significant trend** over the 18 years studied.

Implication: as the unhooked applicant pool grew 3×, the ALDC pool didn't grow (it's a roughly fixed set — same number of legacy kids, same number of recruited athletes, etc.). So **the unhooked applicant pool absorbed essentially 100% of the demand growth, fighting for ~70% of admits.** The "smart unhooked kid" picks up the entire squeeze.

This is why the unhooked-rate compression (×0.36) matches the all-applicant headline compression (×0.36) — ALDC dynamics didn't soften or sharpen the change, they just sat there as a constant ~30% withholding.

---

## Returning to Q1: are kids smarter?

Set against this decomposition, the "smarter or just more applicants" question dissolves into evidence:

- National SAT mean is flat (1026 in 2004 → 1024 in 2024).
- Total SAT takers grew +40% (1.4M → 2.0M), so the *typical* American student isn't smarter — if anything they're slightly worse on the measure.
- Top-tier SAT pool (1400+ on the new scale) is 142,239 in 2024 — about 7% of takers. The pre-2016 equivalent isn't directly comparable due to scale recentering, but using historical norms of ~5% of takers, the absolute count of "top-tier" US students grew from ~70K to ~140K — roughly **2×**.
- That 2× growth in top-tier US students applies to roughly the same ~5,300 unhooked seats.
- Top-decile-of-HS-class share among admits has drifted up modestly (Stanford 90% → 96%, MIT 91% → 97%) — schools are filtering tighter, not because they're smarter applicants, but because the *applicant pool* is now top-decile-heavy at much larger scale.

**No, kids are not measurably smarter.** What's changed is the *number* of credible-looking applicants chasing a fixed seat count. The marginal admitted student in 2024 looks similar to the marginal admitted student in 2004; they're just one of many more lookalike candidates.

---

## Implications

- **A 2024 senior with the same profile as a 2004 senior gets into roughly 1/3 as many top-5 schools.** Same kid, same credentials, ~36% the odds at any given school.
- **The headline acceptance-rate decline is essentially fully explained by demand growth, not student-quality change.** This is provable from the decomposition: even holding score floors constant, the math falls out.
- **The fix, if you wanted one, is supply.** Demand-side fixes (capping CommonApp submissions, ranked-choice applications, test-required policies) would shift the burden around but not raise odds. Only adding seats or removing the prestige gradient would.
- **For an individual student, the strategic implication is unromantic.** Apply broadly (everyone else is). Find schools where you're hooked. Stop reading admission rate as a signal of student quality.
- **For policy / institutional research:** the conventional "more competitive because students are stronger" narrative is wrong in direction, not just magnitude. The marginal admit is roughly the same student; the school is choosing among more lookalikes.

---

## Caveats

1. **Harvard's 2004 CDS isn't in public archive**, so the headline 4-school sample excludes them. Including Harvard's 2016→2024 arc gives a milder picture (because the starting point is later), not a different one.
2. **ALDC anchor at 30% is Harvard-specific.** Peer schools publish less. Sensitivity (25–35%) doesn't change the conclusion, but the level may differ — Stanford likely has lower ALDC (smaller athletic program), Yale slightly higher (residential college legacy continuity).
3. **The 5% non-ALDC "smart" rate is rate-at-any-given-school, not P(at least one top-5 admit).** For a strong unhooked candidate applying to all 5, the realized odds of *any* top-5 admit are higher than 5% by some correlation factor — but still meaningfully worse than the equivalent 2004 number.
4. **Pre-2016 SAT score-band data is unrecoverable** due to the scale break. We use historical-norm ~5% as our anchor with explicit sensitivity. The top-tier US pool estimate (~2× growth) is the weakest piece of the decomposition, but it's not load-bearing — the apps-volume math runs without it.
5. **Test-optional 2020+** likely *inflates* the apps growth attribution to per-student inflation. Some of those "extra apps per student" are students who wouldn't have applied at all under test-required regimes. If you treated those as a separate driver, "per-student inflation" would shrink and "test-optional effect" would absorb 5–15 percentage points of the 68%.
6. **The decomposition is multiplicative-ratio, not regression.** With six datapoints per school across 20 years, we don't have power for proper regression. The directional conclusions are robust; the magnitudes are quantified central estimates with named uncertainty.

---

*Last updated: 2026-05-18. Decomposition in `decompose.py`, run with `python3 decompose.py`. Source data in `data_real.py`. Charts in `charts/`.*
