import io
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def generate_pdf_report(profile, recommendation) -> io.BytesIO:
    """
    Generates a high-quality PDF report using ReportLab containing the complete
    financial analysis, asset allocation, actionable recommendations, and explainability trail.
    All formatted in Indian Rupees (₹) and aligned with Indian financial regulations.
    """
    buffer = io.BytesIO()
    
    # Establish document setup
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter,
        rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom color palette (modern slate / indigo fintech theme)
    PRIMARY_COLOR = colors.HexColor("#312e81")    # Deep Indigo
    SECONDARY_COLOR = colors.HexColor("#4f46e5")  # Electric Indigo
    TEXT_COLOR = colors.HexColor("#1f2937")       # Dark Gray
    LIGHT_BG = colors.HexColor("#f9fafb")         # Light Off-White
    BORDER_COLOR = colors.HexColor("#e5e7eb")     # Light gray
    ACCENT_GREEN = colors.HexColor("#059669")     # Forest Green
    
    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=PRIMARY_COLOR,
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'HeadingSection',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=PRIMARY_COLOR,
        spaceBefore=15,
        spaceAfter=10
    )
    
    h2_style = ParagraphStyle(
        'HeadingSub',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=SECONDARY_COLOR,
        spaceBefore=8,
        spaceAfter=5
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=TEXT_COLOR,
        spaceAfter=8
    )
    
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    story = []
    
    # ------------------ HEADER SECTION ------------------
    story.append(Paragraph("FinAI Advisory Portfolio (India)", title_style))
    story.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y')} | RBI & SEBI Compliant Model", body_style))
    story.append(Spacer(1, 15))
    
    # ------------------ PROFILE SUMMARY ------------------
    story.append(Paragraph("1. Client Financial Snapshot (India)", h1_style))
    
    profile_data = [
        [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Value</b>", body_style), Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Value</b>", body_style)],
        [Paragraph("Age", body_style), Paragraph(f"{profile.age} years", body_style), Paragraph("Risk Appetite", body_style), Paragraph(f"{profile.risk_appetite}", body_style)],
        [Paragraph("Monthly Income", body_style), Paragraph(f"Rs. {profile.monthly_income:,.2f}", body_style), Paragraph("Monthly Expenses", body_style), Paragraph(f"Rs. {profile.monthly_expenses:,.2f}", body_style)],
        [Paragraph("Monthly Savings", body_style), Paragraph(f"Rs. {profile.monthly_savings:,.2f}", body_style), Paragraph("Total Liquid Savings", body_style), Paragraph(f"Rs. {profile.total_savings:,.2f}", body_style)],
        [Paragraph("Outstanding Debt", body_style), Paragraph(f"Rs. {profile.debt:,.2f}", body_style), Paragraph("Investment Horizon", body_style), Paragraph(f"{profile.investment_horizon} years", body_style)]
    ]
    
    t_profile = Table(profile_data, colWidths=[1.5*inch, 1.7*inch, 1.5*inch, 1.7*inch])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    
    story.append(t_profile)
    story.append(Spacer(1, 20))
    
    # ------------------ HEALTH INDEX & SCORE ------------------
    story.append(Paragraph("2. Financial Health Assessment", h1_style))
    score = recommendation.financial_health_score
    
    if score >= 80:
        health_status = "Excellent"
        status_color = ACCENT_GREEN
    elif score >= 50:
        health_status = "Moderate"
        status_color = colors.HexColor("#d97706") # Amber
    else:
        health_status = "Critical"
        status_color = colors.HexColor("#dc2626") # Red
        
    score_desc = f"Your Financial Health Score is <b>{score}/100</b>, classifying your profile as <b>{health_status}</b> in the Indian market. " \
                 f"This index dynamically scores your emergency buffer (DICGC insured limits), debt pressure, savings rate, and portfolio diversification relative to your financial goals."
                 
    story.append(Paragraph(score_desc, body_style))
    story.append(Spacer(1, 10))
    
    # ------------------ ASSET ALLOCATION ------------------
    story.append(Paragraph("3. Blended Asset Allocation Strategy", h1_style))
    story.append(Paragraph("Based on forward-chaining rules and conflict resolution logic, the expert engine recommends the following diversified Indian asset structure:", body_style))
    
    alloc_headers = [Paragraph("<b>Asset Class</b>", body_style), Paragraph("<b>Target Allocation (%)</b>", body_style), Paragraph("<b>Target Amount (Rs.)</b>", body_style)]
    alloc_rows = []
    
    # Parse allocations
    allocations = recommendation.asset_allocation
    monthly_investable = max(0.0, profile.monthly_savings)
    
    for asset, percent in allocations.items():
        target_amount = monthly_investable * (percent / 100.0)
        alloc_rows.append([
            Paragraph(asset, body_style), 
            Paragraph(f"{percent}%", body_style), 
            Paragraph(f"Rs. {target_amount:,.2f} / mo", body_style)
        ])
        
    alloc_table_data = [alloc_headers] + alloc_rows
    t_alloc = Table(alloc_table_data, colWidths=[2.5*inch, 1.8*inch, 2.1*inch])
    t_alloc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_alloc)
    story.append(Spacer(1, 20))
    
    # ------------------ ACTIONABLE STRATEGIES ------------------
    story.append(Paragraph("4. Actionable Financial Advice", h1_style))
    recs = recommendation.specific_recommendations
    
    if recs:
        for r in recs:
            story.append(Paragraph(f"• {r}", bullet_style))
    else:
        story.append(Paragraph("Your portfolio is currently optimized based on your financial goals. Continue current SIP habits in active SEBI mutual funds.", body_style))
        
    story.append(Spacer(1, 20))
    
    # ------------------ EXPLANATORY AUDIT TRAIL ------------------
    story.append(PageBreak())
    story.append(Paragraph("5. AI Explainability Timeline & Audit Trail (Indian Regulations)", h1_style))
    story.append(Paragraph("Transparency in decision-making is core to the FinAI System. The following timeline tracks the logical chain of rules matched in our database to formulate your customized portfolio:", body_style))
    story.append(Spacer(1, 10))
    
    trail = recommendation.explanation_trail
    for idx, rule in enumerate(trail):
        story.append(Paragraph(f"<b>Pass {rule['pass']} - Rule Fired: {rule['rule_name']}</b> (Priority: {rule['priority']})", h2_style))
        story.append(Paragraph(f"<i>Category: {rule['category']} | {rule['description']}</i>", body_style))
        
        cond_text = "<b>Conditions Met:</b> " + ", ".join(rule["triggered_conditions"])
        story.append(Paragraph(cond_text, body_style))
        
        for exp in rule["explanations"]:
            story.append(Paragraph(f"- {exp}", bullet_style))
            
        story.append(Spacer(1, 10))
        
    # Build Document
    doc.build(story)
    buffer.seek(0)
    return buffer
