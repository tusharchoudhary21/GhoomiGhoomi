import io
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from src.domain.models import Itinerary
from src.logger import get_logger

logger = get_logger("pdf_generator")


def clean_pdf_text(text: str) -> str:
    """Sanitizes text for ReportLab PDF fonts (replaces Rupee symbol with INR to prevent black square glyphs)."""
    if not text:
        return ""
    return text.replace("₹", "INR ")


def generate_itinerary_pdf(itinerary: Itinerary) -> bytes:
    """
    Generates a beautifully formatted PDF document for the given Itinerary model.

    :param itinerary: Itinerary domain model
    :return: PDF document as bytes
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()

    # Custom color palette matching Ghoomi Ghoomi branding
    primary_coral = colors.HexColor("#FF6B6B")
    dark_slate = colors.HexColor("#1E222D")
    text_dark = colors.HexColor("#2C3E50")
    secondary_text = colors.HexColor("#5A6B7C")
    card_bg = colors.HexColor("#F8F9FA")

    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=primary_coral,
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=secondary_text,
        spaceAfter=12,
    )

    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=dark_slate,
        spaceBefore=12,
        spaceAfter=8,
    )

    body_style = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        textColor=text_dark,
        spaceAfter=6,
    )

    activity_title_style = ParagraphStyle(
        "ActivityTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=dark_slate,
    )

    activity_desc_style = ParagraphStyle(
        "ActivityDesc",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12.5,
        textColor=text_dark,
    )

    story = []

    # Title & Metadata
    story.append(Paragraph(clean_pdf_text(itinerary.trip_title), title_style))
    total_cost_clean = clean_pdf_text(itinerary.total_estimated_cost)
    meta_text = f"<b>Destination:</b> {itinerary.destination} | <b>Duration:</b> {itinerary.duration} Days | <b>Est. Total Budget:</b> {total_cost_clean}"
    story.append(Paragraph(meta_text, subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=primary_coral, spaceAfter=10))

    # Overview Summary
    story.append(Paragraph("<b>Trip Overview</b>", section_heading))
    story.append(Paragraph(clean_pdf_text(itinerary.summary), body_style))
    story.append(Spacer(1, 10))

    # Day-by-Day Itinerary
    story.append(Paragraph("<b>Day-by-Day Itinerary</b>", section_heading))

    for day in itinerary.days:
        day_title = clean_pdf_text(f"Day {day.day_number}: {day.theme}")
        story.append(Paragraph(f"<b>{day_title}</b>", ParagraphStyle(
            "DayHeading", parent=section_heading, fontSize=11.5, leading=15, textColor=primary_coral, spaceBefore=8, spaceAfter=4
        )))

        # Activities Table
        table_data = []
        for act in day.activities:
            time_loc = clean_pdf_text(f"<b>{act.time}</b><br/><font color='#5A6B7C' size='7.5'>{act.location}</font>")
            act_name = clean_pdf_text(act.name)
            act_desc = clean_pdf_text(act.description)
            act_cost = clean_pdf_text(act.estimated_cost)
            desc_cost = f"<b>{act_name}</b><br/>{act_desc}<br/><font color='#FF6B6B' size='8'>Cost: {act_cost}</font>"
            table_data.append([
                Paragraph(time_loc, activity_title_style),
                Paragraph(desc_cost, activity_desc_style)
            ])

        if table_data:
            act_table = Table(table_data, colWidths=[120, 410])
            act_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), card_bg),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('PADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ]))
            story.append(act_table)
            story.append(Spacer(1, 6))

        # Meals & Accommodation Tips
        meals_clean = clean_pdf_text(', '.join(day.meals))
        stay_clean = clean_pdf_text(day.accommodation_tip)
        meals_text = f"<b>Meals:</b> {meals_clean} | <b>Stay Tip:</b> {stay_clean}"
        story.append(Paragraph(meals_text, ParagraphStyle("MealTip", parent=body_style, fontSize=8.5, textColor=secondary_text)))
        story.append(Spacer(1, 8))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CBD5E1"), spaceAfter=10))

    # Practical Tips
    story.append(Paragraph("<b>Practical Local Travel Tips</b>", section_heading))
    for tip in itinerary.practical_tips:
        story.append(Paragraph(f"• {clean_pdf_text(tip)}", body_style))

    # Build Document
    try:
        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        logger.info("PDF generated successfully", extra={"destination": itinerary.destination})
        return pdf_bytes
    except Exception as e:
        logger.error("Failed to generate PDF document", extra={"error": str(e)})
        raise e
