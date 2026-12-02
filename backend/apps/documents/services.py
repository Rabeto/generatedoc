"""Business logic for document templates: variable detection, rendering
and PDF generation."""
import re
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

# Matches "{{ variable_name }}" with optional whitespace inside the braces.
VARIABLE_PATTERN = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def extract_variables(content: str) -> list[str]:
    """Return the variable names found in a template, in order of first
    appearance and without duplicates."""
    if not content:
        return []
    return list(dict.fromkeys(VARIABLE_PATTERN.findall(content)))


def render_content(content: str, values: dict[str, str]) -> str:
    """Replace each {{ variable }} with its value.

    Plain regex substitution on purpose: user-written templates must never
    be evaluated by a template engine (Django/Jinja) to avoid template
    injection. Unknown variables are left untouched.
    """
    return VARIABLE_PATTERN.sub(
        lambda match: values.get(match.group(1), match.group(0)), content
    )


def _to_paragraph_markup(text: str) -> str:
    # ReportLab paragraphs parse a mini XML markup: escape user text so that
    # characters like "<" or "&" are printed as-is, then keep line breaks.
    return escape(text).replace("\n", "<br/>")


def build_pdf(title: str, body: str, generated_at: datetime) -> bytes:
    """Render a simple A4 PDF with a title, the generation date and the body.

    Blank lines in the body separate paragraphs; single line breaks are kept.
    """
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        title=title,
        author="DocGen",
    )
    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        "Body", parent=styles["BodyText"], fontSize=11, leading=16, spaceAfter=10
    )
    meta_style = ParagraphStyle(
        "Meta", parent=styles["BodyText"], fontSize=9, textColor=colors.grey
    )

    story = [
        Paragraph(_to_paragraph_markup(title), styles["Title"]),
        Paragraph(f"Généré le {generated_at:%d/%m/%Y à %H:%M}", meta_style),
        Spacer(1, 0.8 * cm),
    ]
    normalized = body.replace("\r\n", "\n").strip()
    for block in re.split(r"\n\s*\n", normalized):
        story.append(Paragraph(_to_paragraph_markup(block.strip()), body_style))

    def draw_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(A4[0] - 2.5 * cm, 1.5 * cm, f"Page {doc.page}")
        canvas.restoreState()

    document.build(story, onFirstPage=draw_page_number, onLaterPages=draw_page_number)
    return buffer.getvalue()
