
from io import BytesIO
from xml.sax.saxutils import escape

import pymupdf

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    HRFlowable
)

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER

from modules.resume_templates import get_template


from modules.resume_model import is_section_heading


def is_heading(line):

    return is_section_heading(line)


def is_bullet(line):

    return line.startswith(
        ("•", "- ", "* ")
    )


def clean_bullet(line):

    return line.lstrip("•-* ").strip()


def get_lines(resume_text):

    if not resume_text.strip():
        raise ValueError("Resume cannot be empty.")

    return [
        line.strip()
        for line in resume_text.splitlines()
        if line.strip()
    ]


def generate_docx(
    resume_text,
    template_name="Professional"
):

    config = get_template(template_name)

    document = Document()

    section = document.sections[0]

    section.page_width = Inches(8.5)
    section.page_height = Inches(11)

    section.top_margin = Inches(config["margin_top"])
    section.bottom_margin = Inches(config["margin_bottom"])
    section.left_margin = Inches(config["margin_left"])
    section.right_margin = Inches(config["margin_right"])

    normal = document.styles["Normal"]

    normal.font.name = config["font"]
    normal.font.size = Pt(config["body_size"])

    normal.paragraph_format.space_after = Pt(
        config["paragraph_spacing"]
    )

    normal.paragraph_format.line_spacing = (
        config["line_spacing"]
    )

    bullet_style = document.styles["List Bullet"]

    bullet_style.font.name = config["font"]
    bullet_style.font.size = Pt(config["body_size"])

    heading_color = RGBColor.from_string(
        config["color"].lstrip("#")
    )

    lines = get_lines(resume_text)

    for index, line in enumerate(lines):

        if index == 0:

            paragraph = document.add_paragraph()

            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
            )

            run = paragraph.add_run(line)

            run.bold = True
            run.font.size = Pt(config["name_size"])

        elif index == 1 and not is_heading(line):

            paragraph = document.add_paragraph(line)

            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
            )

            for run in paragraph.runs:
                run.font.size = Pt(9)

        elif is_heading(line):

            paragraph = document.add_paragraph(
                line.upper(),
                style="Heading 1"
            )

            paragraph.paragraph_format.space_before = Pt(
                config["heading_spacing"]
            )

            paragraph.paragraph_format.space_after = Pt(3)

            paragraph.paragraph_format.keep_with_next = True

            for run in paragraph.runs:

                run.bold = True
                run.font.name = config["font"]

                run.font.size = Pt(
                    config["heading_size"]
                )

                run.font.color.rgb = heading_color

        elif is_bullet(line):

            paragraph = document.add_paragraph(
                clean_bullet(line),
                style="List Bullet"
            )

            paragraph.paragraph_format.space_after = Pt(
                config["paragraph_spacing"]
            )

        else:

            paragraph = document.add_paragraph()
            label, sep, rest = line.partition(": ")

            if sep and 0 < len(label) <= 45 and rest:
                paragraph.add_run(label + ":").bold = True
                paragraph.add_run(" " + rest)
            else:
                paragraph.add_run(line)

    buffer = BytesIO()

    document.save(buffer)

    return buffer.getvalue()


def generate_pdf(
    resume_text,
    template_name="Professional"
):

    config = get_template(template_name)

    lines = get_lines(resume_text)

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        topMargin=config["margin_top"] * 72,
        bottomMargin=config["margin_bottom"] * 72,
        leftMargin=config["margin_left"] * 72,
        rightMargin=config["margin_right"] * 72
    )

    regular_font = config["pdf_font"]

    bold_font = (
        "Times-Bold"
        if regular_font == "Times-Roman"
        else "Helvetica-Bold"
    )

    name_style = ParagraphStyle(
        name="ResumeName",
        fontName=bold_font,
        fontSize=config["name_size"],
        leading=config["name_size"] + 3,
        alignment=TA_CENTER,
        spaceAfter=4
    )

    contact_style = ParagraphStyle(
        name="Contact",
        fontName=regular_font,
        fontSize=9,
        leading=11,
        alignment=TA_CENTER,
        spaceAfter=5
    )

    heading_style = ParagraphStyle(
        name="SectionHeading",
        fontName=bold_font,
        fontSize=config["heading_size"],
        leading=config["heading_size"] + 2,
        textColor=HexColor(config["color"]),
        spaceBefore=config["heading_spacing"],
        spaceAfter=2,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        name="Body",
        fontName=regular_font,
        fontSize=config["body_size"],
        leading=(
            config["body_size"] + 1.5
        ) * config["line_spacing"],
        spaceAfter=config["paragraph_spacing"]
    )

    bullet_style = ParagraphStyle(
        name="Bullet",
        parent=body_style,
        leftIndent=10,
        firstLineIndent=0,
        bulletIndent=0
    )

    story = []

    for index, line in enumerate(lines):

        if index == 0:

            story.append(
                Paragraph(escape(line), name_style)
            )

        elif index == 1 and not is_heading(line):

            story.append(
                Paragraph(escape(line), contact_style)
            )

        elif is_heading(line):

            story.append(
                Paragraph(
                    escape(line.upper()),
                    heading_style
                )
            )

            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.5,
                    color=HexColor(config["color"]),
                    spaceAfter=3
                )
            )

        elif is_bullet(line):

            story.append(
                Paragraph(
                    escape(clean_bullet(line)),
                    bullet_style,
                    bulletText="\u2022"
                )
            )

        else:

            label, sep, rest = line.partition(": ")

            if sep and 0 < len(label) <= 45 and rest:
                markup = (
                    f"<font name='{bold_font}'>{escape(label)}:</font> "
                    + escape(rest)
                )
            else:
                markup = escape(line)

            story.append(
                Paragraph(
                    markup,
                    body_style
                )
            )

    document.build(story)

    return buffer.getvalue()


def get_pdf_page_count(pdf_data):

    with pymupdf.open(
        stream=pdf_data,
        filetype="pdf"
    ) as document:

        return len(document)


def generate_best_fit_pdf(
    resume_text,
    target_pages=1
):

    if target_pages < 1:
        raise ValueError("Target pages must be positive.")

    candidates = []

    for template in [
        "Professional",
        "Compact",
        "Classic"
    ]:

        pdf_data = generate_pdf(
            resume_text,
            template
        )

        page_count = get_pdf_page_count(pdf_data)

        result = {
            "pdf_data": pdf_data,
            "template": template,
            "pages": page_count,
            "target_met": page_count <= target_pages
        }

        candidates.append(result)

        if page_count <= target_pages:

            return result

    return min(
        candidates,
        key=lambda item: item["pages"]
    )
