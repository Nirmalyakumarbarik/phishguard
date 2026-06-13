import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Table, TableStyle, HRFlowable)
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from datetime import datetime

# ── Colour palette ──────────────────────────────────────────────────────────
DARK    = colors.HexColor("#0f172a")
ACCENT  = colors.HexColor("#f97316")
RED     = colors.HexColor("#ef4444")
YELLOW  = colors.HexColor("#f59e0b")
GREEN   = colors.HexColor("#10b981")
SURFACE = colors.HexColor("#1e293b")
MUTED   = colors.HexColor("#64748b")
WHITE   = colors.white

RISK_COLOR = {"Critical": RED, "High": YELLOW, "Medium": YELLOW, "Low": GREEN}

def create_pdf_report(cid, name, company, osint, events, tips):
    os.makedirs("reports", exist_ok=True)
    path = f"reports/report_{cid}.pdf"
    doc  = SimpleDocTemplate(path, pagesize=A4,
                              topMargin=1.5*cm, bottomMargin=1.5*cm,
                              leftMargin=2*cm,  rightMargin=2*cm)

    styles = getSampleStyleSheet()
    def S(name_, **kw):
        return ParagraphStyle(name_, **kw)

    title_s  = S("t",  fontName="Helvetica-Bold", fontSize=22, textColor=DARK,    leading=28)
    sub_s    = S("s",  fontName="Helvetica",      fontSize=12, textColor=MUTED,   leading=16)
    h2_s     = S("h2", fontName="Helvetica-Bold", fontSize=14, textColor=DARK,    leading=20, spaceBefore=14, spaceAfter=6)
    body_s   = S("b",  fontName="Helvetica",      fontSize=11, textColor=DARK,    leading=16)
    bullet_s = S("bl", fontName="Helvetica",      fontSize=11, textColor=DARK,    leading=16, leftIndent=14, bulletIndent=0)
    badge_s  = S("bd", fontName="Helvetica-Bold", fontSize=13, textColor=WHITE,   leading=18, alignment=TA_CENTER)

    clicked   = any(e[2] == "link_clicked"          for e in events)
    submitted = any(e[2] == "credentials_submitted" for e in events)
    risk      = tips.get("risk_level", "High")
    score     = tips.get("risk_score", 70)
    risk_col  = RISK_COLOR.get(risk, YELLOW)

    story = []

    # ── Header ──
    story.append(Paragraph("🛡 PhishGuard", S("pg", fontName="Helvetica-Bold", fontSize=11, textColor=ACCENT)))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Cybersecurity Awareness Report", title_s))
    story.append(Paragraph(f"Generated for <b>{name}</b> — {company}", sub_s))
    story.append(Paragraph(datetime.now().strftime("%d %B %Y"), sub_s))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")))
    story.append(Spacer(1, 12))

    # ── Risk badge ──
    badge_tbl = Table([[Paragraph(f"Risk Level: {risk}   |   Score: {score}/100", badge_s)]],
                      colWidths=[16*cm])
    badge_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), risk_col),
        ("ROUNDEDCORNERS", [8]),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
    ]))
    story.append(badge_tbl)
    story.append(Spacer(1, 16))

    # ── Summary ──
    story.append(Paragraph("Summary", h2_s))
    story.append(Paragraph(tips.get("summary", ""), body_s))
    story.append(Spacer(1, 8))

    # ── Simulation result ──
    story.append(Paragraph("Simulation Results", h2_s))
    results = [
        ["Action", "Result"],
        ["Phishing link clicked",       "✅ YES" if clicked   else "❌ NO"],
        ["Fake credentials submitted",  "✅ YES" if submitted else "❌ NO"],
        ["Attack type used",            tips.get("attack_type", "Spear Phishing")],
    ]
    t = Table(results, colWidths=[10*cm, 6*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  SURFACE),
        ("TEXTCOLOR",     (0,0), (-1,0),  WHITE),
        ("FONTNAME",      (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 11),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [colors.HexColor("#f8fafc"), WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ("TOPPADDING",    (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
    ]))
    story.append(t)
    story.append(Spacer(1, 14))

    # ── OSINT found ──
    story.append(Paragraph("Public Data Found About You (OSINT)", h2_s))
    story.append(Paragraph(
        "The following public information was used to personalise the attack:", body_s))
    story.append(Spacer(1, 6))
    osint_rows = [["Field", "Found"]]
    for k, v in [("Name", osint.get("name","")), ("Company", osint.get("company","")),
                 ("Likely Role", osint.get("possible_role","")),
                 ("Location Hint", osint.get("location_hint","")),
                 ("Interests", ", ".join(osint.get("interests",[])))]:
        if v:
            osint_rows.append([k, str(v)[:80]])
    ot = Table(osint_rows, colWidths=[5*cm, 11*cm])
    ot.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  colors.HexColor("#1e293b")),
        ("TEXTCOLOR",     (0,0), (-1,0),  WHITE),
        ("FONTNAME",      (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [colors.HexColor("#fef3c7"), WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
    ]))
    story.append(ot)
    story.append(Spacer(1, 14))

    # ── Red flags missed ──
    flags = tips.get("red_flags_missed", [])
    if flags:
        story.append(Paragraph("Red Flags You Missed", h2_s))
        for f in flags:
            story.append(Paragraph(f"• {f}", bullet_s))
        story.append(Spacer(1, 10))

    # ── How the attack works ──
    story.append(Paragraph("How This Attack Works", h2_s))
    story.append(Paragraph(tips.get("how_it_works", ""), body_s))
    story.append(Spacer(1, 10))

    # ── Top tips ──
    story.append(Paragraph("Your Personal Security Tips", h2_s))
    for i, tip in enumerate(tips.get("top_tips", []), 1):
        story.append(Paragraph(f"{i}. {tip}", bullet_s))
    story.append(Spacer(1, 10))

    # ── Future threats ──
    future = tips.get("future_attacks_to_watch", [])
    if future:
        story.append(Paragraph("Attacks to Watch Out For", h2_s))
        for a in future:
            story.append(Paragraph(f"⚠ {a}", bullet_s))
        story.append(Spacer(1, 10))

    # ── Footer ──
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "This report was generated by PhishGuard — a cybersecurity awareness simulation platform. "
        "All simulations are conducted with consent for educational purposes only.",
        S("ft", fontName="Helvetica", fontSize=9, textColor=MUTED, leading=13)))

    doc.build(story)
    return path
