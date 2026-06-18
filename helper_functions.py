"""
Core offline agents for TalentNavigator AI.

The project intentionally avoids external LLMs and paid APIs. Each agent uses
deterministic Python logic, a local skills database, and CSV-backed role data.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence

import pandas as pd
import pdfplumber
from PyPDF2 import PdfReader


SKILLS_DATABASE: Dict[str, List[str]] = {
    "Python": ["python", "py"],
    "SQL": ["sql", "structured query language"],
    "Excel": ["excel", "microsoft excel", "spreadsheet"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy", "num py"],
    "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "neural network", "neural networks"],
    "TensorFlow": ["tensorflow", "tensor flow"],
    "PyTorch": ["pytorch", "torch"],
    "NLP": ["nlp", "natural language processing"],
    "Data Cleaning": ["data cleaning", "data preprocessing", "data wrangling"],
    "Data Analysis": ["data analysis", "analytics", "analysis"],
    "Data Visualization": ["data visualization", "visualization", "matplotlib", "seaborn"],
    "Tableau": ["tableau"],
    "Power BI": ["power bi", "powerbi"],
    "Statistics": ["statistics", "statistical analysis", "probability"],
    "A/B Testing": ["a/b testing", "ab testing", "experimentation"],
    "Experimentation": ["experimentation", "hypothesis testing"],
    "Feature Engineering": ["feature engineering"],
    "Model Evaluation": ["model evaluation", "confusion matrix", "roc", "auc"],
    "Model Deployment": ["model deployment", "deployment"],
    "MLOps": ["mlops", "model monitoring"],
    "Docker": ["docker", "containerization"],
    "APIs": ["api", "apis", "rest api", "restful"],
    "Flask": ["flask"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js"],
    "Git": ["git", "github", "version control"],
    "Data Structures": ["data structures", "dsa"],
    "Algorithms": ["algorithms", "algorithm design"],
    "Testing": ["testing", "unit testing", "pytest"],
    "ETL": ["etl", "extract transform load", "data pipeline", "data pipelines"],
    "Apache Spark": ["spark", "apache spark", "pyspark"],
    "Data Warehousing": ["data warehouse", "data warehousing", "warehouse"],
    "Airflow": ["airflow", "apache airflow"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "Big Data": ["big data", "hadoop"],
    "Databases": ["database", "databases", "dbms"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "Performance Tuning": ["performance tuning", "query optimization"],
    "Backup and Recovery": ["backup", "recovery", "disaster recovery"],
    "Security": ["security", "access control"],
    "Linux": ["linux", "unix"],
    "Database Design": ["database design", "schema design"],
    "Requirements Gathering": ["requirements gathering", "business requirements"],
    "Stakeholder Management": ["stakeholder management", "stakeholders"],
    "Documentation": ["documentation", "brd", "frd"],
    "Communication": ["communication", "presentation", "presentations"],
    "Process Mapping": ["process mapping", "workflow mapping"],
    "Data Modeling": ["data modeling", "dimensional modeling"],
    "DAX": ["dax", "data analysis expressions"],
    "Business Intelligence": ["business intelligence", "bi"],
    "Product Metrics": ["product metrics", "kpi", "kpis", "funnel"],
    "User Research": ["user research", "user interviews"],
    "Vector Search": ["vector search", "embeddings"],
    "Prompt Engineering": ["prompt engineering", "prompts"],
}


@dataclass(frozen=True)
class RoleMatch:
    """Structured output from the role matching and skill gap agents."""

    role: str
    career_description: str
    required_skills: List[str]
    matching_skills: List[str]
    missing_skills: List[str]
    match_percentage: float


def extract_text_from_pdf(file_path: str) -> str:
    """Extract resume text from a PDF using pdfplumber, with PyPDF2 fallback."""

    try:
        with pdfplumber.open(file_path) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        text = "\n".join(pages).strip()
        if text:
            return text
    except Exception:
        # Fallback below handles PDFs that pdfplumber cannot parse.
        pass

    try:
        reader = PdfReader(file_path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    except Exception as exc:
        raise ValueError("Unable to read text from this PDF resume.") from exc


def summarize_text(text: str, max_words: int = 90) -> str:
    """Create a compact preview of the extracted resume text."""

    normalized = re.sub(r"\s+", " ", text).strip()
    words = normalized.split()
    if not words:
        return "No readable text was found in the uploaded resume."
    if len(words) <= max_words:
        return normalized
    return " ".join(words[:max_words]) + "..."


def _contains_skill(text: str, aliases: Iterable[str]) -> bool:
    for alias in aliases:
        escaped = re.escape(alias.lower())
        pattern = rf"(?<![a-z0-9+#.]){escaped}(?![a-z0-9+#.])"
        if re.search(pattern, text):
            return True
    return False


def skill_extraction_agent(resume_text: str) -> List[str]:
    """
    Agent 1: Skill Extraction Agent.

    Input: raw resume text.
    Output: normalized technical and business skills detected from a local
    predefined skills database.
    """

    normalized_text = resume_text.lower()
    detected = [
        skill
        for skill, aliases in SKILLS_DATABASE.items()
        if _contains_skill(normalized_text, aliases)
    ]
    return sorted(detected)


def load_roles(roles_csv_path: str) -> pd.DataFrame:
    """Load role definitions from roles.csv and validate required columns."""

    roles_df = pd.read_csv(roles_csv_path)
    required_columns = {"role", "career_description", "required_skills"}
    missing_columns = required_columns.difference(roles_df.columns)
    if missing_columns:
        joined = ", ".join(sorted(missing_columns))
        raise ValueError(f"roles.csv is missing required column(s): {joined}")
    return roles_df


def parse_required_skills(skills_value: str) -> List[str]:
    """Parse semicolon-separated role skills from the CSV."""

    return [skill.strip() for skill in str(skills_value).split(";") if skill.strip()]


def role_matching_agent(extracted_skills: Sequence[str], roles_df: pd.DataFrame) -> List[RoleMatch]:
    """
    Agent 2: Role Matching Agent.

    Input: extracted resume skills.
    Output: all roles ranked by skill-overlap match percentage.
    """

    extracted_set = {skill.lower() for skill in extracted_skills}
    ranked_roles: List[RoleMatch] = []

    for _, row in roles_df.iterrows():
        required_skills = parse_required_skills(row["required_skills"])
        required_set = {skill.lower() for skill in required_skills}
        overlap = extracted_set.intersection(required_set)

        matching_skills = [skill for skill in required_skills if skill.lower() in overlap]
        missing_skills = [skill for skill in required_skills if skill.lower() not in overlap]
        match_percentage = round((len(matching_skills) / len(required_skills)) * 100, 1)

        ranked_roles.append(
            RoleMatch(
                role=row["role"],
                career_description=row["career_description"],
                required_skills=required_skills,
                matching_skills=matching_skills,
                missing_skills=missing_skills,
                match_percentage=match_percentage,
            )
        )

    return sorted(ranked_roles, key=lambda item: item.match_percentage, reverse=True)


def skill_gap_agent(ranked_roles: Sequence[RoleMatch], top_n: int = 3) -> List[RoleMatch]:
    """
    Agent 3: Skill Gap Agent.

    Input: ranked roles.
    Output: top career roles with matching and missing skills already attached.
    """

    return list(ranked_roles[:top_n])


ROADMAP_LIBRARY: Dict[str, List[str]] = {
    "SQL": ["Practice SELECT, WHERE, GROUP BY, and JOIN queries.", "Analyze one dataset using aggregate SQL queries."],
    "Python": ["Review Python functions, loops, dictionaries, and file handling.", "Build a small data cleaning script."],
    "Pandas": ["Learn DataFrame filtering, grouping, merging, and missing-value handling.", "Create a mini notebook with exploratory analysis."],
    "Power BI": ["Build a KPI dashboard with cards, slicers, and charts.", "Practice importing CSV data and creating simple measures."],
    "Tableau": ["Create charts, filters, and dashboard actions.", "Rebuild a public dashboard from a sample dataset."],
    "Machine Learning": ["Study supervised learning, train-test split, and model metrics.", "Train a baseline classification or regression model."],
    "Statistics": ["Review descriptive statistics, probability, correlation, and hypothesis testing.", "Explain insights from a small dataset using statistical terms."],
    "ETL": ["Map extract, transform, and load steps for a sample pipeline.", "Build a CSV-to-database ETL script."],
    "Data Warehousing": ["Learn facts, dimensions, star schema, and slowly changing dimensions.", "Design a simple warehouse schema for sales data."],
    "APIs": ["Learn REST basics, request methods, status codes, and JSON.", "Create a small Flask API endpoint."],
    "Docker": ["Learn images, containers, Dockerfiles, and basic commands.", "Containerize a simple Python app."],
    "MLOps": ["Study model versioning, monitoring, and reproducible pipelines.", "Draft a deployment checklist for one model."],
    "Requirements Gathering": ["Practice writing business requirements and user stories.", "Create a requirements document for a dashboard feature."],
    "Stakeholder Management": ["Learn stakeholder mapping and meeting-note structure.", "Write a communication plan for an analytics project."],
    "DAX": ["Practice calculated columns, measures, CALCULATE, and time intelligence.", "Add three DAX measures to a sample Power BI model."],
    "Data Modeling": ["Study entities, relationships, normalization, and dimensional models.", "Draw an ER diagram for a reporting use case."],
}


def _default_learning_tasks(skill: str) -> List[str]:
    return [
        f"Study the fundamentals of {skill} using offline notes or free documentation.",
        f"Complete one hands-on exercise that demonstrates {skill}.",
    ]


def learning_roadmap_agent(best_role: RoleMatch) -> Dict[str, List[str]]:
    """
    Agent 4: Learning Roadmap Agent.

    Input: missing skills for the best matching role.
    Output: a personalized 30-day learning roadmap split into four weeks.
    """

    missing_skills = best_role.missing_skills or ["Portfolio Project"]
    weekly_plan: Dict[str, List[str]] = defaultdict(list)
    week_names = ["Week 1", "Week 2", "Week 3", "Week 4"]

    for index, skill in enumerate(missing_skills):
        week = week_names[index % 4]
        tasks = ROADMAP_LIBRARY.get(skill, _default_learning_tasks(skill))
        weekly_plan[week].append(f"{skill}: {tasks[0]}")
        weekly_plan[week].append(f"{skill}: {tasks[1]}")

    weekly_plan["Week 4"].append(
        f"Capstone: Build a small {best_role.role} portfolio project using the strongest resume skills plus the new missing skills."
    )
    weekly_plan["Week 4"].append(
        "Career readiness: Update resume bullets, write a project summary, and prepare interview talking points."
    )

    return {week: weekly_plan.get(week, ["Revise prior topics and complete practice exercises."]) for week in week_names}


def run_agent_pipeline(resume_text: str, roles_csv_path: str) -> Dict[str, object]:
    """Run all four agents and return dashboard-ready results."""

    extracted_skills = skill_extraction_agent(resume_text)
    roles_df = load_roles(roles_csv_path)
    ranked_roles = role_matching_agent(extracted_skills, roles_df)
    top_roles = skill_gap_agent(ranked_roles)
    best_role = top_roles[0] if top_roles else None
    roadmap = learning_roadmap_agent(best_role) if best_role else {}

    return {
        "extracted_skills": extracted_skills,
        "ranked_roles": ranked_roles,
        "top_roles": top_roles,
        "best_role": best_role,
        "roadmap": roadmap,
    }


def _join_or_none(values: Sequence[str]) -> str:
    return ", ".join(values) if values else "None"


def build_report_text(
    resume_summary: str,
    extracted_skills: Sequence[str],
    top_roles: Sequence[RoleMatch],
    ranked_roles: Sequence[RoleMatch],
    best_role: RoleMatch | None,
    roadmap: Dict[str, List[str]],
) -> str:
    """Create a downloadable plain-text career mobility report."""

    lines = [
        "TalentNavigator AI - Career Mobility & Skill Gap Report",
        "=" * 58,
        "",
        "Resume Text Summary",
        "-" * 19,
        resume_summary,
        "",
        "Resume Skills Found",
        "-" * 19,
        _join_or_none(extracted_skills),
        "",
        "Top 3 Recommended Roles",
        "-" * 23,
    ]

    for index, role in enumerate(top_roles, start=1):
        lines.extend(
            [
                f"{index}. {role.role} - {role.match_percentage}%",
                f"   Description: {role.career_description}",
                f"   Matching Skills: {_join_or_none(role.matching_skills)}",
                f"   Missing Skills: {_join_or_none(role.missing_skills)}",
                "",
            ]
        )

    lines.extend(["All Role Match Scores", "-" * 21])
    for index, role in enumerate(ranked_roles, start=1):
        lines.append(f"{index}. {role.role}: {role.match_percentage}%")

    lines.extend(["", "30-Day Learning Roadmap", "-" * 24])
    if best_role:
        lines.append(f"Target Role: {best_role.role}")
        lines.append("")

    for week, tasks in roadmap.items():
        lines.append(week)
        for task in tasks:
            lines.append(f"- {task}")
        lines.append("")

    lines.extend(
        [
            "Multi-Agent Flow",
            "-" * 16,
            "Agent 1: Skill Extraction Agent -> detected resume skills.",
            "Agent 2: Role Matching Agent -> ranked roles by skill overlap.",
            "Agent 3: Skill Gap Agent -> identified matching and missing skills.",
            "Agent 4: Learning Roadmap Agent -> generated the personalized 30-day plan.",
        ]
    )

    return "\n".join(lines)
