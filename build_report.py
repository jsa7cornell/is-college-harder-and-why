#!/usr/bin/env python3
"""Build shareable PDF report v2 — analytical, with factor decomposition."""

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image,
    Table, TableStyle, KeepTogether,
)

OUT = "College-Admissions-Findings.pdf"

styles = getSampleStyleSheet()

H1 = ParagraphStyle("H1", parent=styles["Heading1"],
    fontSize=20, leading=24, spaceAfter=10, textColor=colors.HexColor("#1a1a1a"),
    fontName="Helvetica-Bold")
H2 = ParagraphStyle("H2", parent=styles["Heading2"],
    fontSize=14, leading=18, spaceBefore=12, spaceAfter=6,
    textColor=colors.HexColor("#333333"), fontName="Helvetica-Bold")
H3 = ParagraphStyle("H3", parent=styles["Heading3"],
    fontSize=11.5, leading=15, spaceBefore=10, spaceAfter=4,
    textColor=colors.HexColor("#444444"), fontName="Helvetica-Bold")
BODY = ParagraphStyle("BODY", parent=styles["BodyText"],
    fontSize=10.5, leading=15, spaceAfter=8, textColor=colors.HexColor("#222222"))
SMALL = ParagraphStyle("SMALL", parent=BODY, fontSize=9, leading=12,
    textColor=colors.HexColor("#555555"))
TITLE = ParagraphStyle("TITLE", parent=styles["Title"],
    fontSize=26, leading=32, alignment=TA_CENTER,
    textColor=colors.HexColor("#1a1a1a"), spaceAfter=10)
SUBTITLE = ParagraphStyle("SUBTITLE", parent=styles["Normal"],
    fontSize=13, leading=17, alignment=TA_CENTER,
    textColor=colors.HexColor("#555555"), spaceAfter=4)
CALLOUT = ParagraphStyle("CALLOUT", parent=BODY,
    fontSize=12, leading=17, leftIndent=14, rightIndent=14, spaceAfter=10,
    textColor=colors.HexColor("#1a1a1a"),
    backColor=colors.HexColor("#fff4e0"),
    borderColor=colors.HexColor("#f0a040"), borderWidth=0,
    borderPadding=8, fontName="Helvetica-Bold")
CODE = ParagraphStyle("CODE", parent=styles["Code"],
    fontSize=9.5, leading=12, textColor=colors.HexColor("#333333"),
    leftIndent=14, fontName="Courier", spaceAfter=8)


def img(path, width=6.5 * inch):
    i = Image(path)
    ar = i.imageHeight / i.imageWidth
    i.drawWidth = width
    i.drawHeight = width * ar
    i.hAlign = "CENTER"
    return i


def kv_table(rows, col_widths=(3.2 * inch, 1.5 * inch, 1.5 * inch, 0.8 * inch)):
    t = Table(rows, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a1a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f4f4f4")]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cccccc")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#888888"))
    canvas.drawString(0.75 * inch, 0.5 * inch,
                      "College Admissions Competitiveness  ·  Decomposition, 2004–2024")
    canvas.drawRightString(LETTER[0] - 0.75 * inch, 0.5 * inch,
                           f"Page {doc.page}")
    canvas.restoreState()


def build():
    doc = SimpleDocTemplate(
        OUT, pagesize=LETTER,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.85 * inch, bottomMargin=0.85 * inch,
        title="College Admissions Competitiveness — Decomposition 2004–2024",
        author="Internal research",
    )
    story = []

    # ===== Title page =====
    story.append(Spacer(1, 1.7 * inch))
    story.append(Paragraph("Does a smart kid<br/>have worse odds today?", TITLE))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("A factor decomposition of top-school competitiveness, 2004–2024",
                           SUBTITLE))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("Stanford · Yale · Princeton · MIT", SUBTITLE))
    story.append(Spacer(1, 2.4 * inch))
    story.append(Paragraph("May 2026", SUBTITLE))
    story.append(PageBreak())

    # ===== Headline =====
    story.append(Paragraph("Headline", H1))
    story.append(Paragraph(
        "A smart, unhooked applicant's odds at a marginal top-4 seat fell from "
        "<b>~14% in 2004 to ~5% in 2024</b> — about <b>2.8× worse</b>. The result "
        "is robust to ±5pp swings in our ALDC anchor and ±20% swings in our "
        "assumed share of \"smart\" applicants.", CALLOUT))

    story.append(Paragraph(
        "The cause is overwhelmingly on the demand side. Open seats are flat "
        "(-1% over 20 years in our 4-school sample). The hooked share of admits "
        "(Athletes, Legacy, Dean's-interest, Children-of-faculty, or \"ALDC\") "
        "is also flat at ~30% per the Harvard SFFA disclosure — which means the "
        "unhooked seat share didn't shift either. What changed is the pool "
        "fighting over those fixed seats: it grew nearly 3×.", BODY))

    story.append(Paragraph("Where the demand surge came from:", BODY))
    story.append(kv_table([
        ["Driver", "Share of growth", "What it is", ""],
        ["Per-student app inflation", "68%",
         "Each US student applies to ~2× as many top schools", ""],
        ["International applicant surge", "19%",
         "Intl share of top-5 apps rose ~8% → ~15%", ""],
        ["Domestic cohort growth", "13%",
         "US HS graduating cohort +24%", ""],
    ]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img("charts/08_drivers_pie.png", width=5.2 * inch))
    story.append(PageBreak())

    # ===== Method =====
    story.append(Paragraph("Method", H1))
    story.append(Paragraph(
        "For a top-tier applicant with no athletic / legacy / donor hook:", BODY))
    story.append(Paragraph(
        "P(admit | smart, unhooked, year Y)  =  open_seats(Y) / smart_unhooked_applicants(Y)",
        CODE))
    story.append(Paragraph(
        "where:", BODY))
    story.append(Paragraph(
        "&nbsp;&nbsp;open_seats &nbsp;= total_admits × (1 − ALDC_share)<br/>"
        "&nbsp;&nbsp;smart_unhooked = total_apps × (1 − ALDC_app_share) × smart_share<br/>"
        "&nbsp;&nbsp;ALDC_share &nbsp;≈ 30% &nbsp;&nbsp;(Arcidiacono &amp; Kinsler, SFFA v. Harvard)<br/>"
        "&nbsp;&nbsp;ALDC_app_share ≈ 5% &nbsp;&nbsp;(same source)<br/>"
        "&nbsp;&nbsp;smart_share &nbsp;≈ 60% &nbsp;(of unhooked top-5 applicants)", CODE))

    story.append(Paragraph("Sample &amp; sources", H3))
    story.append(Paragraph(
        "Apples-to-apples 4-school sample: <b>Stanford, Yale, Princeton, MIT</b>. "
        "Harvard excluded because its 2003–04 CDS is not in public archive. Numbers "
        "from Common Data Sets (institutional research offices), CollegeBoard SAT "
        "Suite Annual Reports, NCES Digest, IIE Open Doors, and the SFFA v. Harvard "
        "court exhibits (Arcidiacono &amp; Kinsler, JLE 2021).", BODY))
    story.append(Paragraph(
        "This is <b>not a regression</b>. With six datapoints per school we lack power. "
        "It's a counterfactual / variance-accounting exercise with explicit sensitivity "
        "bounds.", BODY))
    story.append(PageBreak())

    # ===== Result =====
    story.append(Paragraph("Result", H1))
    story.append(kv_table([
        ["Metric", "2004", "2024", "× change"],
        ["Total applications (top 4)", "62,387", "172,093", "×2.76"],
        ["Total admits", "7,584", "7,504", "×0.99"],
        ["Headline acceptance rate", "12.2%", "4.4%", "×0.36"],
        ["Open (non-ALDC) seats", "5,308", "5,252", "×0.99"],
        ["Unhooked acceptance rate", "9.0%", "3.2%", "×0.36"],
        ["Smart-unhooked admit rate", "14.2%", "5.1%", "×0.36"],
    ]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img("charts/07_smart_unhooked_odds.png", width=6.2 * inch))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "All three rate metrics move together at ×0.36 because <b>seats are flat</b>. "
        "The 2.8× compression is entirely demand-driven.", BODY))

    story.append(Paragraph("Sensitivity", H3))
    story.append(kv_table([
        ["ALDC anchor", "Smart-unhooked 2004", "Smart-unhooked 2024", "× change"],
        ["25%", "15.2%", "5.5%", "×2.8"],
        ["30% (used)", "14.2%", "5.1%", "×2.8"],
        ["35%", "13.2%", "4.7%", "×2.8"],
    ]))
    story.append(Paragraph(
        "Compression invariant to ALDC because ALDC is flat over the window "
        "(Arcidiacono, 18-year span). The level shifts; the ratio doesn't.", BODY))
    story.append(PageBreak())

    # ===== Demand decomposition =====
    story.append(Paragraph("Where the application explosion came from", H1))
    story.append(img("charts/06_apps_waterfall.png", width=6.5 * inch))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "The +110K extra applications break down as: ~75K from per-student app "
        "inflation, ~21K from international growth, ~14K from US cohort growth.", BODY))

    story.append(Paragraph("Driver 1 — Per-student app inflation (68% of growth)", H3))
    story.append(Paragraph(
        "US domestic apps to the top 4 grew at <b>2.0× the rate of HS cohort "
        "growth</b>. Each US senior in 2024 applies to top-tier schools at twice "
        "the per-capita rate of 2004.", BODY))
    story.append(Paragraph(
        "Why: (1) CommonApp standardization — one form, many schools, marginal "
        "cost of an extra app collapsed. (2) Counselor advice shifted to broader "
        "portfolios as outcomes felt random. (3) Test-optional (2020+) removed a "
        "self-screening filter — Stanford apps jumped 45K→54K, most of that test-"
        "optional candidates who would have self-screened out under test-required "
        "rules. (4) US News rankings amplified the perceived gap between \"top 5\" "
        "and \"top 25\".", BODY))

    story.append(Paragraph("Driver 2 — International surge (19% of growth)", H3))
    story.append(Paragraph(
        "International share of top-5 applicants doubled (~8% → ~15%). Absolute "
        "intl applicant count to the top 4 grew <b>×5.2</b>. China and India "
        "entered the US-college market in earnest post-2008; IIE Open Doors "
        "shows international enrollment at US institutions doubling 2004–2019. "
        "Top-5 brands sit at the apex of that funnel.", BODY))

    story.append(Paragraph("Driver 3 — Domestic cohort growth (13% of growth)", H3))
    story.append(Paragraph(
        "US HS graduates grew +24% (3.11M → 3.87M). If only this had happened "
        "— same per-student rate, same international share — top-4 apps would "
        "have grown only 24%, not 176%. The most-cited factor in popular "
        "coverage is the smallest of the three.", BODY))

    story.append(PageBreak())

    # ===== Supply side =====
    story.append(Paragraph("Supply side: why seats didn't grow", H1))
    story.append(img("charts/09_supply_vs_demand.png", width=6.5 * inch))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Top-4 admit count was 7,584 in 2004 and 7,504 in 2024 — a <b>1% "
        "decline</b>. Top schools have made an explicit choice not to scale up:",
        BODY))
    bullets = [
        "<b>Faculty ratios and seminar-style instruction.</b> Adding ~500 "
        "undergraduates per school would change the product.",
        "<b>Endowment-per-student dynamics.</b> Top schools optimize for "
        "selectivity, not throughput. The financial model rewards it.",
        "<b>Physical campus capacity.</b> Yale's residential colleges, Princeton's "
        "4-class structure, MIT's lab-driven curriculum — none scales linearly.",
        "<b>No competitive pressure to grow.</b> Demand massively exceeds supply. "
        "Growing dilutes brand without economic benefit.",
    ]
    for b in bullets:
        story.append(Paragraph("•&nbsp;&nbsp;" + b, BODY))
    story.append(Paragraph(
        "This is a feature, not a bug, of the elite-university business model. "
        "But it's a binding constraint that means any demand-side growth maps "
        "almost 1:1 into compression.", BODY))

    story.append(Paragraph("What about hooked applicants?", H3))
    story.append(Paragraph(
        "Per Arcidiacono &amp; Kinsler (Harvard, classes 2014–2019): ALDC = "
        "<b>~30% of admits, ~5% of applicants</b>. Acceptance rate within ALDC "
        "~30%; outside ALDC ~5.5%. ALDC share showed <b>no statistically "
        "significant time trend</b> over 18 years. As the unhooked pool grew 3×, "
        "the ALDC pool didn't — so the unhooked applicants absorbed essentially "
        "<b>100% of the demand growth</b> fighting for ~70% of admits. The smart "
        "unhooked kid picks up the entire squeeze.", BODY))
    story.append(PageBreak())

    # ===== Returning to Q1 =====
    story.append(Paragraph("Are kids smarter? (Q1, revisited)", H1))
    story.append(Paragraph(
        "Set against this decomposition, the \"smarter or just more applicants\" "
        "question dissolves into evidence:", BODY))
    bullets_q1 = [
        "National SAT mean is essentially flat (1026 in 2004 → 1024 in 2024).",
        "Total SAT takers grew +40% (1.4M → 2.0M), so the typical American "
        "student isn't smarter — if anything they're slightly worse on the measure.",
        "Top-tier SAT pool (1400+ on the new scale) is 142,239 in 2024 — about "
        "7% of takers. Using ~5% historical norm for pre-2016, the top-tier US "
        "count grew from ~70K to ~140K — roughly <b>×2</b>.",
        "That 2× growth in top-tier US students applies to roughly the same "
        "~5,300 unhooked seats.",
        "Top-decile-of-HS-class share among admits drifted up modestly (Stanford "
        "90%→96%, MIT 91%→97%). Schools filter tighter not because applicants "
        "are smarter, but because the applicant pool is now top-decile-heavy at "
        "much larger scale.",
    ]
    for b in bullets_q1:
        story.append(Paragraph("•&nbsp;&nbsp;" + b, BODY))
    story.append(Paragraph(
        "<b>No, kids are not measurably smarter.</b> What's changed is the number "
        "of credible-looking applicants chasing a fixed seat count. The marginal "
        "admitted student in 2024 looks similar to the marginal admitted student "
        "in 2004; they're just one of many more lookalikes.", BODY))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img("charts/05_sat_national.png", width=6.5 * inch))
    story.append(PageBreak())

    # ===== Implications =====
    story.append(Paragraph("Implications", H1))
    impls = [
        "<b>A 2024 senior with the same profile as a 2004 senior gets into "
        "roughly 1/3 as many top-5 schools.</b> Same kid, same credentials, "
        "~36% the odds at any given school.",
        "<b>The conventional \"more competitive because students are stronger\" "
        "narrative is wrong in direction, not just magnitude.</b> The marginal "
        "admit is roughly the same student; the school is choosing among more "
        "lookalikes.",
        "<b>If you wanted to fix it, the fix is supply.</b> Demand-side fixes "
        "(capping CommonApp submissions, test-required policies) would shift the "
        "burden around but not raise odds. Only adding seats or removing the "
        "prestige gradient would.",
        "<b>For an individual student, the strategy is unromantic.</b> Apply "
        "broadly (everyone else is). Find schools where you have a hook. Stop "
        "reading admission rate as a signal of student quality.",
        "<b>For institutional research:</b> the \"smarter kids\" narrative is "
        "evidence-free. Make peace with the fact that competitiveness is "
        "applicant behavior, not applicant quality.",
    ]
    for i in impls:
        story.append(Paragraph("•&nbsp;&nbsp;" + i, BODY))
    story.append(PageBreak())

    # ===== Caveats / gaps =====
    story.append(Paragraph("Caveats &amp; data gaps", H1))
    caveats = [
        "<b>Harvard 2004 CDS isn't in public archive,</b> so the headline 4-school "
        "sample excludes them. Including Harvard's 2016→2024 arc gives a milder "
        "picture (later starting point), not a different conclusion.",
        "<b>ALDC anchor at 30% is Harvard-specific.</b> Peer schools publish less. "
        "Sensitivity (25-35%) doesn't change the conclusion. Stanford likely lower "
        "(smaller athletic program), Yale slightly higher.",
        "<b>The 5% non-ALDC rate is per-school, not P(at least one top-5 admit).</b> "
        "A strong unhooked candidate applying to all 5 has realized odds of any "
        "top-5 admit somewhat higher than 5% — but still meaningfully worse than "
        "2004.",
        "<b>Pre-2016 SAT score-band data is unrecoverable</b> due to the 2016 "
        "scale break. We use historical ~5% norm with explicit sensitivity. The "
        "top-tier US pool estimate is the weakest piece — but it's not load-bearing; "
        "the apps math runs without it.",
        "<b>Test-optional (2020+) likely inflates the per-student-inflation "
        "attribution.</b> Some \"extra apps per student\" are students who'd not "
        "have applied at all under test-required regimes. Treating those as a "
        "separate driver would shift ~5-15pp from \"per-student\" to \"test-"
        "optional.\"",
        "<b>Decomposition is multiplicative-ratio, not regression.</b> Six "
        "datapoints per school doesn't give power for proper regression. "
        "Directional conclusions are robust; magnitudes are central estimates "
        "with named uncertainty.",
    ]
    for c in caveats:
        story.append(Paragraph("•&nbsp;&nbsp;" + c, SMALL))

    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(
        "<b>Sources.</b> Common Data Sets (Stanford IRDS, Yale OIR, Princeton "
        "IR, MIT IR). CollegeBoard SAT Suite Annual Reports 2004–2024. NCES "
        "Digest Table 219.10. IIE Open Doors. Common App annual data releases. "
        "Arcidiacono &amp; Kinsler, \"Legacy and Athlete Preferences at "
        "Harvard,\" NBER WP 26316 / JLE 2021. Compiled May 2026.", SMALL))

    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=footer)
    print(f"✓ {OUT}")


if __name__ == "__main__":
    build()
