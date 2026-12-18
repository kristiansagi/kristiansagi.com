"""Builds static/kristian-sagi-resume.pdf.

Edit the content below, then run (needs reportlab):
    python resume/build_resume.py
Keep facts in sync with content/work/_index.md and content/story/_index.md.

Look: Apple-style — Inter (the site's font, static TTFs in resume/fonts/, SIL OFL),
Apple greys, blue links without underlines, sentence-case headings, hairline rules,
dates right-aligned.
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, KeepTogether, ListFlowable, ListItem, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "static" / "kristian-sagi-resume.pdf"

# ---- Fonts: Inter (same family as the website) ------------------------------
FONTS = ROOT / "fonts"
for name, file in [
    ("Inter", "Inter-Regular.ttf"),
    ("Inter-Medium", "Inter-Medium.ttf"),
    ("Inter-SemiBold", "Inter-SemiBold.ttf"),
    ("Inter-Italic", "Inter-Italic.ttf"),
    ("InterDisplay-SemiBold", "InterDisplay-SemiBold.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
# <b> → SemiBold, <i> → Italic inside paragraphs
pdfmetrics.registerFontFamily("Inter", normal="Inter", bold="Inter-SemiBold",
                              italic="Inter-Italic", boldItalic="Inter-SemiBold")

# ---- Apple palette ------------------------------------------------------------
INK = colors.HexColor("#1D1D1F")
MUTED = colors.HexColor("#6E6E73")
RULE = colors.HexColor("#D2D2D7")
FILL = colors.HexColor("#F5F5F7")
BLUE = "#0066CC"

PAGE_W = A4[0] - 2 * 20 * mm - 12   # usable width (page margins + 6pt frame padding each side)

S = {
    "name": ParagraphStyle("name", fontName="InterDisplay-SemiBold", fontSize=30, leading=34, textColor=INK),
    "tag": ParagraphStyle("tag", fontName="Inter", fontSize=12.5, leading=17, textColor=INK, spaceBefore=4),
    "contact": ParagraphStyle("contact", fontName="Inter", fontSize=8.8, leading=12, textColor=MUTED, spaceBefore=6),
    "h": ParagraphStyle("h", fontName="InterDisplay-SemiBold", fontSize=14, leading=18, textColor=INK,
                        spaceBefore=16, spaceAfter=6),
    "body": ParagraphStyle("body", fontName="Inter", fontSize=9.2, leading=13.8, textColor=INK, alignment=TA_LEFT),
    "org": ParagraphStyle("org", fontName="Inter-SemiBold", fontSize=10.2, leading=14, textColor=INK, spaceBefore=9),
    "role": ParagraphStyle("role", fontName="Inter-Medium", fontSize=9.2, leading=13, textColor=INK),
    "period": ParagraphStyle("period", fontName="Inter", fontSize=8.6, leading=13, textColor=MUTED, alignment=2),
    "bullet": ParagraphStyle("bullet", fontName="Inter", fontSize=9.0, leading=13.2, textColor=INK),
    "cell": ParagraphStyle("cell", fontName="Inter", fontSize=8.8, leading=13, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Inter-SemiBold", fontSize=8.4, leading=12, textColor=MUTED),
}

LINK = '<link href="{0}" color="' + BLUE + '">{1}</link>'


def h(text):
    return Paragraph(text, S["h"])


def rule(space_before=10, space_after=0):
    return HRFlowable(width="100%", thickness=0.5, color=RULE, spaceBefore=space_before, spaceAfter=space_after)


def bullets(items, before=2, after=2):
    return ListFlowable(
        [ListItem(Paragraph(t, S["bullet"]), leftIndent=11, value="•", bulletFontName="Inter",
                  bulletColor=MUTED, bulletFontSize=6.5) for t in items],
        bulletType="bullet", start="•", bulletFontName="Inter", bulletFontSize=6.5,
        bulletColor=MUTED, leftIndent=11, bulletOffsetY=-1.2, spaceBefore=before, spaceAfter=after,
    )


def role_line(title, period):
    """Role on the left, dates right-aligned in grey."""
    t = Table([[Paragraph(title, S["role"]), Paragraph(period, S["period"])]],
              colWidths=[PAGE_W - 38 * mm, 38 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def job(org, roles):
    """roles: list of (title, period, [bullets])"""
    flow = []
    for i, (title, period, items) in enumerate(roles):
        block = [role_line(title, period)]
        if items:
            block.append(bullets(items[:1], after=0 if len(items) > 1 else 2))  # heading stays with its first bullet; the rest may break to the next page
        if i == 0:
            block.insert(0, Paragraph(org, S["org"]))  # keep the company name with its first role
        flow.append(KeepTogether(block))
        if len(items) > 1:
            flow.append(bullets(items[1:], before=0))
    return flow


story = [
    Paragraph("Kristian Sägi", S["name"]),
    Paragraph("Technology Leader", S["tag"]),
    Paragraph(
        "Tallinn, Estonia (open to relocation)  ·  "
        + LINK.format("mailto:kristian@kristiansagi.com", "kristian@kristiansagi.com") + "  ·  "
        + LINK.format("https://kristiansagi.com", "kristiansagi.com") + "  ·  "
        + LINK.format("https://www.linkedin.com/in/kristiansagi/", "linkedin.com/in/kristiansagi"),
        S["contact"],
    ),
    rule(12, 0),

    h("Professional summary"),
    Paragraph(
        "Technology leader with 30 years in software, from writing code to founding and running companies "
        "and building large engineering teams. Most recently CEO of Entringo. Co-founded "
        "Playtech Mobile and scaled it from inception to $120M in annual revenue, co-founded the globally used "
        "mobile CI/CD platform Codemagic, and led and grew Dynatrace’s Tallinn engineering hub.",
        S["body"]),
    Spacer(1, 4),
    Paragraph(
        "Has worked as founder, CTO, site lead and CEO, in startups and in public companies, with responsibility "
        "for product strategy, P&amp;L and engineering teams spread across several countries.",
        S["body"]),

    rule(14, 0),
    h("Professional experience"),
    *job("Entringo  ·  Tallinn, Estonia", [
        ("Chief Executive Officer", "Apr–Nov 2026", [
            "Led a Hansab Group company that designs and produces parking and truck-yard systems, hardware and "
            "software, live in 12 countries. Owned the full P&amp;L across sales, delivery, service and finance, "
            "with a team of around ten.",
            "Introduced a weekly operating rhythm and clear leadership responsibilities. Rebuilt after-sales "
            "service with new service contracts, automatic prioritisation and a review cycle.",
            "Delivered three launches in one autumn: ticketless passenger parking at Tallinn Airport, app-free "
            "WebPayment and the EVO barrier gate series.",
        ]),
    ]),
    *job("Dynatrace Inc  ·  Tallinn, Estonia", [
        ("Director of Engineering / Head of Tallinn Lab", "2022–2025", [
            "Led and grew Dynatrace’s Tallinn engineering hub from 10 to 30+ people, establishing culture, "
            "processes and a new office from the ground up.",
            "Took over the lab after Dynatrace acquired SpectX; opened a 3,000 m² lab in a historic building in March 2024.",
            "Delivered the next generation of the Dynatrace platform and application security with teams across multiple countries.",
            "Partnered with global leadership on portfolio strategy and long-term scaling plans.",
        ]),
    ]),
    *job("Nevercode Ltd / Codemagic  ·  London and Tallinn", [
        ("Advisory Board Member", "2019–2022", [
            "Advised leadership on scaling, product strategy, market positioning and investor relations.",
        ]),
        ("Co-Founder &amp; CTO", "2017–2019", [
            "Co-founded Nevercode from its predecessor GreenhouseCI and created Codemagic, the first CI/CD "
            "service for Flutter apps, launched with Google at Flutter Live in London (December 2018).",
            "Raised $1.5M from London-based Venrex; Seedcamp alumnus. Became a contracted Google partner for Flutter.",
            "Led engineering and product teams through early-stage growth. Codemagic is now trusted by 150,000+ developers.",
        ]),
    ]),
    *job("Playtech Mobile (Playtech plc)  ·  Estonia", [
        ("Co-Founder &amp; CTO, Mobile Division", "2005–2015", [
            "Built and scaled Playtech Mobile from inception to $120M in annual revenue, in regulated "
            "international markets with certification requirements.",
            "Built and led an organization of 100+ people across engineering, QA, design and product.",
            "Owned the full stack: apps for ~200 device models (J2ME, BlackBerry, HTML5, later iOS and Android), "
            "backend, infrastructure, scalability and observability, plus deployment, DevOps and support.",
            "Delivered product strategy and architecture for 100+ clients; moved releases from quarterly to monthly.",
        ]),
        ("Product Manager, Bingo Network", "2004–2005", [
            "Managed 24/7 global operations across multiple regulated markets; directed product enhancements "
            "and customer integrations.",
        ]),
    ]),
    *job("Assert AS / Fujitsu Estonia  ·  Tallinn, Estonia", [
        ("Software Engineer, later Product Manager, Persona", "1996–2004", [
            "Part of the original team that built the first version of Persona, the HR and payroll software still in "
            "daily use three decades later; later led the team responsible for Persona V2.",
        ]),
    ]),
    Paragraph("Other roles", S["org"]),
    Paragraph(
        "GreenhouseCI, Head of Business Development (2016–2017)  ·  Simplify OÜ, Design Thinking Coach (2016)",
        S["body"]),

    rule(14, 0),
    h("Board, advisory &amp; mentorship"),
    bullets([
        "<b>Advisor</b> to technology companies on scaling engineering organizations, product strategy and leadership (Present)",
        "<b>Key Mentor</b>, Ajujaht Startup Accelerator (2022–Present)",
        "<b>Coach</b>, ESA Business Incubation Centre Estonia (2018–Present)",
        "Member, Estonian Business Angels Network, EstBAN (2015–2018); Estonian Startup Leaders Club (2017–2018)",
    ]),

    rule(14, 0),
    h("Talks &amp; media"),
    bullets([
        "Keynote: <i>To Build Fast, You Need to Be Slow</i>, sTARTUp Day 2022",
        "Featured in " + LINK.format("https://www.youtube.com/watch?v=vI9hbJPjkdA", "<i>The Story of Codemagic</i>") + ", a documentary about the Google Flutter partnership",
        "Podcasts and interviews: The Pursuit of Scrappiness (2023), TalentHub (2022), Äripäev, Postimees. Full list: "
        + LINK.format("https://kristiansagi.com/media/", "kristiansagi.com/media"),
    ]),

    rule(14, 0),
    h("Education"),
    Paragraph("<b>University of Tartu</b>  <font color='#6E6E73'>B.Sc., Engineering Physics (Applied Physics)</font>", S["body"]),
]

skills = [
    ["Engineering Leadership", "Product &amp; Technology", "Business &amp; Scale"],
    ["Organization Design &amp; Scaling", "Hardware–Software Systems", "P&amp;L &amp; Business Ownership"],
    ["Leading Leaders &amp; Hiring", "Product Strategy &amp; Architecture", "Regulated Markets &amp; Certification"],
    ["Global &amp; Distributed Teams", "Mobile Platforms (iOS, Android)", "Google &amp; Client Partnerships"],
    ["Mentoring &amp; Executive Coaching", "DevTools, CI/CD &amp; Delivery", "Company Building"],
]
table = Table(
    [[Paragraph(c, S["cellh" if r == 0 else "cell"]) for c in row] for r, row in enumerate(skills)],
    colWidths=[PAGE_W / 3] * 3,
    hAlign="LEFT",
    cornerRadii=[8, 8, 8, 8],
)
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), FILL),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 1.5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
    ("TOPPADDING", (0, 0), (-1, 0), 9),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
    ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
    ("LEFTPADDING", (0, 0), (-1, -1), 10),
]))
story += [
    KeepTogether([rule(14, 0), h("Skills"), table]),
    rule(14, 0),
    h("Languages"),
    Paragraph("Estonian <font color='#6E6E73'>Native</font>   ·   English <font color='#6E6E73'>Full professional</font>"
              "   ·   Russian <font color='#6E6E73'>Limited working</font>   ·   German <font color='#6E6E73'>Elementary</font>",
              S["body"]),
]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Inter", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawCentredString(A4[0] / 2, 10 * mm, f"Kristian Sägi  ·  Résumé  ·  {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
    title="Kristian Sägi, Résumé", author="Kristian Sägi",
    subject="Technology Leader", creator="kristiansagi.com",
    keywords="Kristian Sägi, CEO, Technology Leadership, Engineering Leadership",
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Wrote {OUT}")
