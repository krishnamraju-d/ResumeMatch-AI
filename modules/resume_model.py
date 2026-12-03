"""
Turns plain resume text into sections and entries (and back again),
so each part can be tailored on its own.

Works with any resume layout: headings are detected by common names
(EXPERIENCE, CLINICAL ROTATIONS, VOLUNTEER WORK, LICENSES ...) or by
being a short ALL-CAPS line.
"""

import re


BULLET_PREFIXES = ("•", "- ", "* ", "● ", "▪ ", "◦ ", "– ")

KNOWN_HEADINGS = {
    "PROFESSIONAL SUMMARY", "SUMMARY", "PROFILE", "CAREER SUMMARY",
    "OBJECTIVE", "CAREER OBJECTIVE", "ABOUT ME",
    "EXPERIENCE", "WORK EXPERIENCE", "PROFESSIONAL EXPERIENCE",
    "RELEVANT EXPERIENCE", "EMPLOYMENT HISTORY", "WORK HISTORY",
    "INTERNSHIPS", "INTERNSHIP EXPERIENCE", "CLINICAL EXPERIENCE",
    "CLINICAL ROTATIONS", "VOLUNTEER EXPERIENCE", "LEADERSHIP EXPERIENCE",
    "PROJECTS", "ACADEMIC PROJECTS", "PERSONAL PROJECTS", "KEY PROJECTS",
    "SKILLS", "SKILLS SUMMARY", "TECHNICAL SKILLS", "CORE COMPETENCIES",
    "KEY SKILLS", "AREAS OF EXPERTISE", "TOOLS", "TECHNOLOGIES",
    "EDUCATION", "CERTIFICATIONS", "LICENSES AND CERTIFICATIONS",
    "LICENSES & CERTIFICATIONS", "CERTIFICATES", "AWARDS", "HONORS",
    "PUBLICATIONS", "ACTIVITIES", "LANGUAGES", "COURSEWORK",
    "RELEVANT COURSEWORK", "TRAINING", "ACHIEVEMENTS", "INTERESTS"
}

KIND_RULES = [
    ("skills", r"skill|competenc|technolog|tools|expertise|proficienc"),
    ("summary", r"summary|profile|objective|about"),
    ("projects", r"project"),
    ("education", r"education|academic background"),
    ("certifications", r"certif|licen|training|course"),
    ("experience", r"experience|employment|work history|internship|"
                   r"clinical|rotation|volunteer|leadership"),
]


def is_bullet(line):
    return line.strip().startswith(BULLET_PREFIXES)


def strip_bullet(line):
    return re.sub(r"^\s*(?:[•●▪◦*–]|-)\s*", "", line).strip()


def is_section_heading(line):

    text = line.strip().rstrip(":").strip()

    if not text or is_bullet(text):
        return False

    if text.upper() in KNOWN_HEADINGS:
        return True

    # Title-case headings such as "Retail Experience" or "Relevant Skills"
    if (
        len(text.split()) <= 4
        and not re.search(r"\d|@|\||,|-|–", text)
        and re.search(
            r"(experience|projects?|skills|education|certifications?|"
            r"licen[sc]es|summary|profile|objective|rotations|"
            r"volunteering|awards|publications|activities|coursework)$",
            text, re.IGNORECASE
        )
        and all(w[0].isupper() or w.lower() in {"and", "of", "&"}
                for w in text.split())
    ):
        return True

    letters = [c for c in text if c.isalpha()]

    return (
        len(text) <= 40
        and len(text.split()) <= 5
        and len(letters) >= 4
        and all(c.isupper() for c in letters)
        and not re.search(r"\d|@|\||http", text)
    )


def section_kind(heading):

    heading = heading.lower()

    for kind, pattern in KIND_RULES:
        if re.search(pattern, heading):
            return kind

    return "other"


def parse_resume(text):
    """
    Returns:
    {
      "header": [name, contact, ...],
      "sections": [
        {"heading": "EXPERIENCE", "kind": "experience",
         "entries": [{"title_lines": [...], "bullets": [...]}],
         "lines": [...raw non-empty lines...]}
      ]
    }
    """

    header = []
    sections = []
    current = None

    for raw in text.splitlines():

        line = raw.strip()

        if not line:
            continue

        # The very first line is the person's name, even in ALL CAPS.
        first_line = not header and current is None

        if is_section_heading(line) and not (
            first_line and line.rstrip(":").upper() not in KNOWN_HEADINGS
        ):
            heading = line.rstrip(":").strip().upper()
            current = {
                "heading": heading,
                "kind": section_kind(heading),
                "entries": [],
                "lines": []
            }
            sections.append(current)
            continue

        if current is None:
            header.append(line)
            continue

        current["lines"].append(line)

        entries = current["entries"]

        if is_bullet(line):
            if not entries:
                entries.append({"title_lines": [], "bullets": []})
            entries[-1]["bullets"].append(strip_bullet(line))
        else:
            if not entries or entries[-1]["bullets"]:
                entries.append({"title_lines": [line], "bullets": []})
            else:
                entries[-1]["title_lines"].append(line)

    return {"header": header, "sections": sections}


def render_section(section):

    output = [section["heading"], ""]

    if section.get("render_lines") is not None:
        output.extend(section["render_lines"])
        return output

    if section["kind"] in {"experience", "projects"} or any(
        entry["bullets"] for entry in section["entries"]
    ):
        for entry in section["entries"]:
            output.extend(entry["title_lines"])
            output.extend("• " + bullet for bullet in entry["bullets"])
        return output

    output.extend(section["lines"])
    return output


def render_resume(doc):

    lines = list(doc["header"])

    for section in doc["sections"]:
        lines.append("")
        lines.extend(render_section(section))

    return "\n".join(lines).strip() + "\n"


def all_bullets(doc):
    return [
        bullet
        for section in doc["sections"]
        for entry in section["entries"]
        for bullet in entry["bullets"]
    ]
