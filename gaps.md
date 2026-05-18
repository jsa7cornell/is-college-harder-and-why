# Known Data Gaps

Where data is missing in `data_real.py`. Honest accounting of what we couldn't get from the 6-agent crawl.

## High-value gaps (would meaningfully sharpen findings)

| Gap | Why it matters | How to fill |
|---|---|---|
| **Harvard 2004 / 2008 / 2012 admissions** | Without these we can't show Harvard's 20-year arc; have to settle for 2016→2024. Agent located the OIRA PDFs for 2008-09 and 2012-13 but didn't process them. | Manually open `https://oira.harvard.edu/files/2023/02/harvard_cds_2008-2009.pdf` and `harvard_cds_2012-13.pdf`, extract Section C. Harvard 2003-04 CDS not in OIRA archive — would need Wayback Machine. |
| **Yale 2008** | Only school year missing for Yale; would complete a clean 6-year arc. | CDS 2007-08 likely on archive.org/oir.yale.edu. |
| **SAT percentile splits (75/90/95/99)** | We have national means only. The "are top students smarter" question really hinges on 90th/95th-percentile trends, which CollegeBoard reports but not in headline PDFs. | Pull supplementary tables from each year's "Total Group Report" appendix (CollegeBoard publishes percentile-to-score tables). |
| **AP participation & pass rates pre-2016** | The "AP boom" narrative needs 2004/2008 baselines. We have exam volume but not pass rates or % students. | College Board publishes "AP Annual Report to the Nation" annually 2005+. Direct PDF extraction. |
| **Stanford 2004 / 2008 / 2012 SAT bands** | Without test-score bands at the early endpoint, can't measure score-band drift. | Stanford IRDS CDS PDFs were 403-blocked for the crawler; may load in a browser, or use Wayback Machine snapshots. |

## Lower-priority gaps

| Gap | Note |
|---|---|
| `pct_international` for Harvard (all years) | CDS reports it in section B/J; agent did not extract. |
| `pct_from_top_10pct_hs` for Princeton (all years) | Princeton de-emphasizes class rank in CDS reporting. |
| US `population_age_17_18`, public/private/homeschool HS enrollment | Available in NCES Digest but not extracted; we have `total_hs_graduates` which is the more useful figure. |
| CommonApp itself | We don't have actual CommonApp annual reports (`avg apps per CommonApp user`). Would directly confirm the per-student app inflation we inferred. CommonApp publishes annual summaries at commonapp.org/data. |

## Things to be cautious about

- **SAT scale changes (2006, 2016)** — National mean numbers in `data_real.py` are reported as 1600-equivalents but are not literally comparable across the scale transitions. We use them for directional read only.
- **Test-optional era (2020–)** — Schools' reported middle-50 SAT/ACT bands during this period suppress the bottom and inflate the top because lower scorers don't submit. Treat 2020/2024 SAT bands at colleges as biased upward.
- **MIT SAT pre-2016** — Reported as sum of CR + M subscore percentiles, which is an approximation of the composite middle-50 band, not the true composite distribution. Slight overstatement.
- **Princeton CDS 2019-20 SAT band 1470–1560** — Sourced from a secondary aggregator; would prefer direct CDS PDF confirmation.

## What we *don't* have but probably can't get easily

- Per-school yield by domestic vs international
- ED/EA vs RD acceptance rate splits (some schools publish this in CDS, some don't)
- Admitted-student SAT distributions (we only have the middle 50% band)
- Admit-rate by legacy / first-gen / recruited athlete (schools generally don't break this out in CDS)

---

*If any of the high-value gaps would change the conclusion, the answer is "probably not." The 5-school competitiveness story and the CommonApp math story are both robust to anything we'd recover here. The Q1 ("smarter?") story would sharpen with real SAT percentile data — that's the gap most worth closing if extending.*
