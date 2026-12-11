"""Create SYNTHETIC sample data so the pipeline can be developed and tested before a real dataset is chosen.

Writes:
    data/sample/jobs_sample.csv          (about 66 made-up job posts, 11 roles)
    data/sample/resumes/*.pdf            (3 made-up resumes)

This data is generated from templates, so a job post for a role always uses that role's skills. That makes it
good for testing the code and useless for judging model quality. Never report evaluation numbers from it.
Run again with:  python scripts/make_sample_data.py
"""
import random
import sys
from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.prepare import prepare_jobs  # noqa: E402

random.seed(7)

COMPANIES = ["Northwind Analytics", "Lumen Labs", "Orbit AI", "Harbor Retail", "Streamline Systems", "Brightside Media",
             "Cargo Link", "Meridian Capital", "Pixel Forge", "TestBench", "Campus AI Lab", "Bluepeak Software",
             "Redwood Health", "Kite Logistics", "Nova Payments", "Summit Energy", "Quartz Studio", "Atlas Telecom",
             "Fieldstone Bank", "Greenleaf Foods"]

SHOW = {"sql": "SQL", "nlp": "NLP", "aws": "AWS", "html": "HTML", "css": "CSS", "etl": "ETL", "gcp": "GCP",
        "ci/cd": "CI/CD", "rest apis": "REST APIs", "power bi": "Power BI", "scikit-learn": "scikit-learn",
        "tensorflow": "TensorFlow", "pytorch": "PyTorch", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
        "javascript": "JavaScript", "node.js": "Node.js", "github": "GitHub", "mlops": "MLOps", "llm": "LLM"}


def show(skill):
    return SHOW.get(skill, skill.capitalize() if " " not in skill else skill)


# role: (core skills, optional skills, responsibilities)
ROLES = {
    "Data Analyst": (
        ["sql", "excel", "data visualization", "statistics", "python"],
        ["tableau", "power bi", "pandas", "communication", "google analytics"],
        ["Turn raw business data into clear weekly and monthly reports.",
         "Build dashboards that managers use to track sales and customer trends.",
         "Clean and check data quality before every analysis."]),
    "Data Scientist": (
        ["python", "machine learning", "statistics", "pandas", "scikit-learn", "sql"],
        ["deep learning", "feature engineering", "data visualization", "a/b testing", "git"],
        ["Build and test predictive models for customer and product questions.",
         "Run experiments and explain the results to non-technical teams.",
         "Prepare datasets and engineer features for model training."]),
    "Machine Learning Engineer": (
        ["python", "machine learning", "pytorch", "docker", "git"],
        ["tensorflow", "mlops", "model deployment", "aws", "kubernetes", "deep learning"],
        ["Train models and move them into production services.",
         "Build pipelines that retrain and monitor models automatically.",
         "Work with data scientists to make experiments reproducible."]),
    "Data Engineer": (
        ["python", "sql", "etl", "spark", "airflow"],
        ["aws", "docker", "kafka", "data warehousing", "snowflake", "git"],
        ["Design and maintain pipelines that move data from many sources into the warehouse.",
         "Keep data fresh, documented and reliable for analysts.",
         "Monitor jobs and fix failed loads."]),
    "Business Intelligence Analyst": (
        ["sql", "power bi", "data visualization", "excel", "data modeling"],
        ["tableau", "statistics", "reporting", "stakeholder management", "communication"],
        ["Own the company dashboards and keep them accurate.",
         "Model data so that teams can answer their own questions.",
         "Meet stakeholders to turn questions into reports."]),
    "Backend Developer": (
        ["python", "flask", "sql", "rest apis", "git"],
        ["postgresql", "docker", "django", "redis", "unit testing", "aws"],
        ["Build and maintain the services behind our web and mobile apps.",
         "Design database tables and write fast queries.",
         "Write tests and review code from teammates."]),
    "Frontend Developer": (
        ["javascript", "html", "css", "react", "git"],
        ["typescript", "bootstrap", "responsive design", "rest apis", "jquery"],
        ["Build responsive pages that work on phones and laptops.",
         "Turn designs into clean, accessible interfaces.",
         "Connect the interface to our APIs."]),
    "Full Stack Developer": (
        ["javascript", "react", "node.js", "html", "css", "rest apis"],
        ["mongodb", "postgresql", "docker", "git", "typescript", "express.js"],
        ["Build features from the database to the screen.",
         "Design APIs and the pages that use them.",
         "Deploy and look after the applications you build."]),
    "DevOps Engineer": (
        ["docker", "kubernetes", "linux", "ci/cd", "git"],
        ["aws", "terraform", "ansible", "jenkins", "monitoring", "bash"],
        ["Automate builds, tests and releases.",
         "Run and monitor the cloud systems our products depend on.",
         "Help developers ship safely and quickly."]),
    "QA Engineer": (
        ["test automation", "selenium", "python", "unit testing", "jira"],
        ["postman", "git", "sql", "agile", "quality assurance"],
        ["Write automated tests for our web application.",
         "Report bugs clearly and track them to a fix.",
         "Check each release before it reaches customers."]),
    "Business Analyst": (
        ["requirements gathering", "excel", "sql", "communication", "stakeholder management"],
        ["power bi", "agile", "process improvement", "presentation skills", "jira"],
        ["Work with teams to understand what the business needs.",
         "Write clear requirements and check the finished work against them.",
         "Find ways to make processes faster and cheaper."]),
}
PREFIX = ["", "", "Junior ", "Senior "]


def make_jobs(per_role=6):
    rows = []
    for role, (core, optional, resp) in ROLES.items():
        for _ in range(per_role):
            company = random.choice(COMPANIES)
            title = random.choice(PREFIX) + role
            skills = core[:] + random.sample(optional, k=random.randint(1, 3))
            random.shuffle(skills)
            text = ("%s is hiring a %s. %s Requirements: hands-on experience with %s. "
                    "You work well in a team and explain your work clearly." %
                    (company, title, " ".join(resp), ", ".join(show(s) for s in skills)))
            rows.append({"title": title, "company": company, "description": text})
    random.shuffle(rows)
    return pd.DataFrame(rows)


RESUMES = {
    "sample_resume_data_analyst.pdf": {
        "name": "Sample Candidate A",
        "summary": "Recent graduate in statistics looking for a data analyst role.",
        "skills": "Python, SQL, Excel, pandas, Matplotlib, Statistics, Data Visualization, Git",
        "experience": ["Analyst intern: used SQL and Excel to build weekly sales reports for a retail team.",
                       "Cleaned messy survey data with Python and pandas and presented the findings in charts.",
                       "Final year project: statistical analysis of customer purchases with clear data visualization."],
        "education": "BSc Statistics, 2022 - 2026",
    },
    "sample_resume_ml_student.pdf": {
        "name": "Sample Candidate B",
        "summary": "Computer science student interested in machine learning and language models.",
        "skills": "Python, NumPy, pandas, scikit-learn, TensorFlow, Machine Learning, Deep Learning, NLP, Jupyter, Git",
        "experience": ["Built a sentiment classifier with scikit-learn and later a neural network in TensorFlow.",
                       "Research assistant: prepared text datasets and ran NLP experiments with deep learning models.",
                       "Wrote Python code to clean data and engineer features for machine learning projects."],
        "education": "BS Computer Science, 2022 - 2026",
    },
    "sample_resume_web_developer.pdf": {
        "name": "Sample Candidate C",
        "summary": "Web developer who builds responsive sites and small web apps.",
        "skills": "JavaScript, React, HTML, CSS, Node.js, REST APIs, MongoDB, Bootstrap, Git, Responsive Design",
        "experience": ["Built a responsive store front with React, Bootstrap and a Node.js REST API.",
                       "Freelance: designed and developed HTML and CSS sites for small businesses.",
                       "Stored orders in MongoDB and used Git for every project."],
        "education": "BS Software Engineering, 2021 - 2025",
    },
}


def make_resume_pdf(path, data):
    styles = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=styles["BodyText"], fontSize=10.5, leading=14)
    head = ParagraphStyle("h", parent=styles["Heading3"], spaceBefore=10, spaceAfter=3)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                            title="Sample resume (synthetic)")
    s = [Paragraph(data["name"], styles["Title"]),
         Paragraph("candidate@example.com | +92 300 1234567 | www.example.com/candidate", body),
         Paragraph("Summary", head), Paragraph(data["summary"], body),
         Paragraph("Skills", head), Paragraph(data["skills"], body),
         Paragraph("Experience and projects", head)]
    s += [Paragraph("- " + line, body) for line in data["experience"]]
    s += [Paragraph("Education", head), Paragraph(data["education"], body), Spacer(1, 6),
          Paragraph("<i>This is a made-up resume used to test software.</i>", body)]
    doc.build(s)


def main():
    out = ROOT / "data" / "sample"
    (out / "resumes").mkdir(parents=True, exist_ok=True)
    jobs = prepare_jobs(make_jobs())
    jobs.to_csv(out / "jobs_sample.csv", index=False)
    print("Wrote %d synthetic jobs -> %s" % (len(jobs), out / "jobs_sample.csv"))
    for name, data in RESUMES.items():
        make_resume_pdf(out / "resumes" / name, data)
        print("Wrote", out / "resumes" / name)


if __name__ == "__main__":
    main()
