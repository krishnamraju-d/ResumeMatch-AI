
import re

# ========================================
# SKILL DATABASE
# ========================================

SKILL_DATABASE = {

    "Programming Languages": [
        "Python", "SQL", "R", "Java", "Scala",
        "JavaScript", "C++", "C#", "SAS", "MATLAB"
    ],

    "Data Analysis": [
        "Pandas", "NumPy", "Excel",
        "Statistical Analysis", "Data Cleaning",
        "Data Visualization", "Data Mining",
        "Exploratory Data Analysis"
    ],

    "Machine Learning": [
        "Machine Learning", "Deep Learning",
        "Scikit-learn", "XGBoost", "TensorFlow",
        "PyTorch", "Regression", "Classification",
        "Feature Engineering", "NLP",
        "Model Evaluation", "Predictive Modeling"
    ],

    "Business Intelligence": [
        "Power BI", "Tableau", "DAX",
        "Looker", "Qlik", "Dashboard",
        "KPI", "Reporting"
    ],

    "Cloud Technologies": [
        "AWS", "Azure", "GCP",
        "Azure Data Factory", "Azure SQL",
        "Microsoft Fabric", "S3", "Glue",
        "Lambda", "Snowflake", "BigQuery"
    ],

    "Data Engineering": [
        "ETL", "ELT", "Spark", "PySpark",
        "Hadoop", "Kafka", "Databricks",
        "Airflow", "Data Pipeline",
        "Data Warehouse", "Data Modeling"
    ],

    "Databases": [
        "MySQL", "PostgreSQL", "SQL Server",
        "MongoDB", "SQLite", "Oracle",
        "Cassandra", "Redis"
    ],

    "Generative AI": [
        "Generative AI", "LLM", "RAG",
        "LangChain", "OpenAI", "Gemini",
        "FAISS", "Vector Database",
        "Prompt Engineering", "Embeddings",
        "Ollama"
    ],

    "Development Tools": [
        "Git", "GitHub", "Docker",
        "Kubernetes", "VS Code", "Jupyter",
        "Linux", "REST API", "CI/CD"
    ],

    "Professional Skills": [
        "Communication", "Leadership",
        "Problem Solving", "Teamwork",
        "Project Management", "Critical Thinking",
        "Time Management", "Collaboration"
    ],

    "Web Scraping and Automation": [
        "Selenium", "BeautifulSoup", "Requests",
        "Power Automate", "Web Scraping"
    ],

    "Microsoft 365": [
        "SharePoint", "Teams", "OneDrive",
        "Microsoft Office", "Microsoft Word", "PowerPoint", "Outlook"
    ],

    # ---- Non-tech fields, so any job description gets real keywords ----

    "Healthcare": [
        "Patient Care", "EHR", "EMR", "Epic", "Cerner", "HIPAA",
        "Medical Coding", "ICD-10", "CPT", "Medical Billing",
        "Revenue Cycle", "Claims Processing", "BLS", "ACLS",
        "Triage", "Vital Signs", "Medication Administration",
        "Care Coordination", "Clinical Documentation", "Phlebotomy",
        "Infection Control", "Patient Education"
    ],

    "Finance and Accounting": [
        "Financial Analysis", "Financial Modeling", "Forecasting",
        "Budgeting", "Accounts Payable", "Accounts Receivable",
        "General Ledger", "Reconciliation", "GAAP", "IFRS",
        "Auditing", "Tax Preparation", "QuickBooks", "SAP",
        "Oracle Financials", "Variance Analysis", "FP&A",
        "Risk Management", "Compliance", "Payroll", "Invoicing",
        "Bloomberg", "Valuation", "Underwriting"
    ],

    "Marketing and Sales": [
        "SEO", "SEM", "Google Analytics", "Google Ads",
        "Social Media Marketing", "Content Marketing",
        "Email Marketing", "Digital Marketing", "Campaign Management",
        "Market Research", "Brand Management", "Copywriting",
        "HubSpot", "Salesforce", "CRM", "Lead Generation",
        "Account Management", "Business Development",
        "Customer Acquisition", "A/B Testing", "Marketing Analytics",
        "Customer Success", "Negotiation", "Cold Calling"
    ],

    "Operations and Business": [
        "Supply Chain", "Inventory Management", "Logistics",
        "Procurement", "Vendor Management", "Process Improvement",
        "Lean", "Six Sigma", "Operations Management",
        "Stakeholder Management", "Requirements Gathering",
        "Business Analysis", "Agile", "Scrum", "Jira",
        "Change Management", "Quality Assurance", "SOP",
        "Customer Service", "Root Cause Analysis", "Documentation"
    ],

    "Human Resources": [
        "Recruiting", "Talent Acquisition", "Onboarding",
        "Employee Relations", "HRIS", "Workday",
        "Benefits Administration", "Performance Management",
        "Training and Development", "Compensation"
    ],

    "Education": [
        "Curriculum Development", "Lesson Planning",
        "Classroom Management", "Tutoring", "Instructional Design",
        "Student Assessment", "Mentoring", "Teaching"
    ],

    "Engineering": [
        "AutoCAD", "SolidWorks", "CAD", "PLC", "Revit",
        "Project Engineering", "Quality Control", "OSHA",
        "Preventive Maintenance", "Technical Drawings", "GD&T"
    ],

    "Statistics and Research": [
        "A/B Testing", "Hypothesis Testing", "Experimental Design",
        "Time Series", "Survey Design", "SPSS", "Stata",
        "Data Governance", "Data Quality", "Anomaly Detection"
    ]
}


# ========================================
# SKILL ALIASES
# ========================================

SKILL_ALIASES = {

    "Spark": ["Apache Spark", "PySpark"],

    "Airflow": ["Apache Airflow"],

    "Kafka": ["Apache Kafka"],

    "AWS": ["Amazon Web Services"],

    "GCP": ["Google Cloud Platform"],

    "Power BI": ["PowerBI"],

    "Azure Data Factory": ["ADF"],

    "Machine Learning": ["Machine-Learning"],

    "NLP": ["Natural Language Processing"],

    "RAG": [
        "Retrieval-Augmented Generation",
        "Retrieval Augmented Generation"
    ],

    "LLM": [
        "Large Language Model",
        "Large Language Models",
        "LLMs"
    ],

    "CI/CD": [
        "Continuous Integration and Continuous Delivery",
        "Continuous Integration and Continuous Deployment"
    ],

    "Data Warehouse": [
        "Data Warehousing",
        "Data Warehouses"
    ],

    "ETL": [
        "Extract Transform Load",
        "Extract, Transform, Load"
    ],

    "KPI": [
        "KPIs",
        "Key Performance Indicators"
    ],

    "Problem Solving": ["Problem-Solving"],

    "PostgreSQL": ["Postgres"],

    "Data Modeling": ["Data Modelling"],

    "Scikit-learn": ["sklearn"],

    "Data Pipeline": ["Data Pipelines"],

    "Statistical Analysis": ["Statistics", "Statistical Modeling"],

    "EHR": ["Electronic Health Records", "Electronic Health Record"],

    "EMR": ["Electronic Medical Records", "Electronic Medical Record"],

    "CRM": ["Customer Relationship Management"],

    "SEO": ["Search Engine Optimization"],

    "SEM": ["Search Engine Marketing"],

    "Exploratory Data Analysis": ["EDA"],

    "Stakeholder Management": [
        "Stakeholder Communication",
        "Stakeholder Engagement"
    ],

    "Teamwork": ["Team Player"],

    "Collaboration": [
        "Cross-functional", "Cross-Functional Teams",
        "Collaborate", "Collaborated", "Collaborating",
        "Collaborative"
    ],

    "Communication": [
        "Communicate", "Communicated", "Communicating",
        "Communication Skills", "Presentation Skills"
    ],

    "Process Improvement": ["Continuous Improvement"],

    "SOP": ["Standard Operating Procedures"],

    "Six Sigma": ["Lean Six Sigma"],

    "Microsoft Office": ["MS Office", "Microsoft Office Suite"],

    "Generative AI": ["GenAI", "Gen AI"],

    "REST API": ["REST APIs", "RESTful API", "RESTful APIs"],

    "Dashboard": ["Dashboards", "Dashboarding"],

    "Reporting": ["Reports"],

    "Data Cleaning": ["Data Cleansing", "Data Wrangling"],

    "Model Evaluation": ["Model Validation"],

    "A/B Testing": ["A/B Tests", "A/B Test"]
}


# ========================================
# MATCHING HELPERS (work for any term, any field)
# ========================================

# Short or everyday words that only count as skills
# when written with the exact capitalization.
CASE_SENSITIVE_TERMS = {
    "R", "Teams", "Lean", "Epic", "SAP", "SOP", "Word",
    "Outlook", "Requests", "Glue", "Lambda", "Gemini",
    "Spark", "Looker", "Excel", "Dashboard", "Reporting",
    "Teaching", "Compliance", "Documentation"
}

# Of those, the ones that should still match in lowercase
# when used as normal skill words (e.g. "reporting", "dashboards").
LOWERCASE_OK = {
    "Dashboard", "Reporting", "Teaching", "Compliance",
    "Documentation", "Excel"
}


def _alias_lookup():
    table = {}
    for canonical, aliases in SKILL_ALIASES.items():
        group = [canonical] + aliases
        for term in group:
            table.setdefault(term.casefold(), set()).update(group)
    return table


_ALIASES_BY_TERM = None


def term_variants(term):
    """The term plus every known alias / spelling for it."""

    global _ALIASES_BY_TERM

    if _ALIASES_BY_TERM is None:
        _ALIASES_BY_TERM = _alias_lookup()

    variants = {term}
    variants |= _ALIASES_BY_TERM.get(term.casefold(), set())
    return sorted(variants, key=len, reverse=True)


def _pattern(term):

    # Spaces and hyphens are interchangeable: "problem-solving" == "problem solving"
    parts = re.split(r"[\s\-]+", term.strip())
    escaped = r"[\s\-]*".join(re.escape(part) for part in parts)

    # Allow simple plurals: dashboard -> dashboards, process -> processes
    if re.search(r"[A-Za-z]$", term):
        escaped += r"(?:s|es)?"

    return r"(?<![\w])" + escaped + r"(?![\w])"


def term_in_text(text, term):
    """True when the term (or an alias / plural) appears in the text."""

    if not text or not term:
        return False

    for variant in term_variants(term):

        if variant in CASE_SENSITIVE_TERMS and variant not in LOWERCASE_OK:
            if re.search(_pattern(variant), text):
                return True
            continue

        if re.search(_pattern(variant), text, re.IGNORECASE):
            return True

    return False


# ========================================
# KEYWORD EXTRACTION
# ========================================

def extract_keywords(text):

    extracted_skills = {}

    for category, skills in SKILL_DATABASE.items():

        matched = [
            skill for skill in skills
            if term_in_text(text, skill)
        ]

        if matched:
            extracted_skills[category] = matched

    return extracted_skills


# ========================================
# FLATTEN KEYWORDS
# ========================================

def flatten_keywords(extracted_skills):

    return sorted({
        skill
        for skills in extracted_skills.values()
        for skill in skills
    })


# ========================================
# PHRASE FINGERPRINTS (to catch copied job-description claims)
# ========================================

PHRASE_STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with",
    "by", "from", "as", "at", "into", "across", "using", "use", "via",
    "such", "like", "our", "your", "their", "its", "this", "that", "these",
    "those", "is", "are", "was", "were", "be", "been", "will", "can", "non",
    "we", "you", "they", "it", "all", "any", "each", "other", "more", "new",
    "strong", "excellent", "ability", "able", "work", "working", "including",
    "etc", "e", "g", "per", "within", "through", "while", "who", "which"
}


def stem(word):

    word = word.lower()

    for suffix in ("ments", "ment", "ings", "ing", "ied", "ies", "ed",
                   "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            break

    return word.rstrip("e")


def content_tokens(text):
    return re.findall(r"[a-z][a-z0-9+#]*", text.lower())


# Rewording the verb ("track" -> "monitor") is normal tailoring, not a new claim.
ACTION_VERB_STEMS = {
    stem(word) for word in """
    build built develop developed maintain maintained monitor monitored track
    tracked ensure ensured analyze analyzed analyse write wrote written perform
    performed identify identified support supported communicate communicated
    manage managed create created design designed implement implemented
    deliver delivered drive drove lead led provide provided recommend
    recommended improve improved optimize optimized automate automated
    collaborate collaborated partner partnered present presented conduct
    conducted generate generated enable enabled integrate integrated
    streamline streamlined leverage leveraged utilize utilized apply applied
    translate translated evaluate evaluated measure measured run ran
    """.split()
}


def content_bigrams(text):
    """Pairs of neighbouring meaningful words, stemmed: 'denial rates' -> (denial, rat)."""

    pairs = set()

    # Never pair words across punctuation ("rates, claim" is not a phrase).
    for chunk in re.split(r"[,.;:()|/!?\n]+", text):

        tokens = content_tokens(chunk)

        for first, second in zip(tokens, tokens[1:]):
            if first in PHRASE_STOPWORDS or second in PHRASE_STOPWORDS:
                continue
            if stem(first) in ACTION_VERB_STEMS:
                continue
            pairs.add((stem(first), stem(second)))

    return pairs


def content_stems(text):
    return {
        stem(token) for token in content_tokens(text)
        if token not in PHRASE_STOPWORDS
    }
