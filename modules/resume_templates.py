
RESUME_TEMPLATES = {

    "Compact": {
        "font": "Calibri",
        "pdf_font": "Helvetica",
        "body_size": 9.5,
        "name_size": 17,
        "heading_size": 10.5,
        "margin_top": 0.40,
        "margin_bottom": 0.40,
        "margin_left": 0.50,
        "margin_right": 0.50,
        "line_spacing": 1.0,
        "paragraph_spacing": 1,
        "heading_spacing": 5,
        "color": "#000000"
    },

    "Professional": {
        "font": "Calibri",
        "pdf_font": "Helvetica",
        "body_size": 10.5,
        "name_size": 20,
        "heading_size": 11.5,
        "margin_top": 0.55,
        "margin_bottom": 0.55,
        "margin_left": 0.65,
        "margin_right": 0.65,
        "line_spacing": 1.0,
        "paragraph_spacing": 3,
        "heading_spacing": 8,
        "color": "#1F2937"
    },

    "Classic": {
        "font": "Times New Roman",
        "pdf_font": "Times-Roman",
        "body_size": 11,
        "name_size": 20,
        "heading_size": 12,
        "margin_top": 0.65,
        "margin_bottom": 0.65,
        "margin_left": 0.75,
        "margin_right": 0.75,
        "line_spacing": 1.05,
        "paragraph_spacing": 3,
        "heading_spacing": 8,
        "color": "#000000"
    }
}


def get_template(template_name="Professional"):

    if template_name not in RESUME_TEMPLATES:
        raise ValueError(
            f"Unknown template: {template_name}"
        )

    return RESUME_TEMPLATES[template_name].copy()


def list_templates():

    return list(RESUME_TEMPLATES.keys())
