from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


def create_quiz_report(name, topic, score, total, percentage, feedback):

    filename = "Quiz_Performance_Report.pdf"

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph("LearnMate AI - Quiz Performance Report", styles["Title"])
    )

    content.append(Spacer(1, 20))

    content.append(Paragraph(f"<b>Student:</b> {name}", styles["Normal"]))
    content.append(Paragraph(f"<b>Topic:</b> {topic}", styles["Normal"]))
    content.append(Paragraph(f"<b>Score:</b> {score}/{total}", styles["Normal"]))
    content.append(Paragraph(f"<b>Percentage:</b> {percentage}%", styles["Normal"]))

    content.append(Spacer(1, 20))

    content.append(Paragraph("Answer Analysis", styles["Heading2"]))

    data = [
        ["Question", "Your Answer", "Correct Answer", "Result"]
    ]

    for item in feedback:
        data.append([
            item["Question"],
            item["Your Answer"],
            item["Correct Answer"],
            item["Result"]
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    content.append(table)

    content.append(Spacer(1, 15))

    content.append(Paragraph("Explanations", styles["Heading2"]))

    for i, item in enumerate(feedback, 1):
        content.append(
            Paragraph(
                f"<b>Q{i}:</b> {item['Explanation']}",
                styles["Normal"]
            )
        )
        content.append(Spacer(1, 8))

    doc.build(content)

    return filename
