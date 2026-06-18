# TalentNavigator AI - Career Mobility & Skill Gap Agent

TalentNavigator AI is an offline, rule-based multi-agent Flask application that helps users discover suitable career roles from a PDF resume. It extracts resume text, detects skills, ranks career roles from a local CSV file, identifies skill gaps, and generates a personalized 30-day learning roadmap.

No OpenAI API, Gemini API, paid API, or external LLM is required.

## Features

- PDF resume upload and parsing with `pdfplumber`, with `PyPDF2` fallback.
- Skill Extraction Agent using a predefined local skills database.
- Role Matching Agent using `roles.csv` and pandas.
- Skill Gap Agent showing matching and missing skills for the top 3 roles.
- Learning Roadmap Agent that creates a 30-day plan for the best matching role.
- Bootstrap dashboard with match scores, role recommendations, skill gaps, and roadmap.

## Project Structure

```text
TalentNavigatorAI/
├── app.py
├── roles.csv
├── requirements.txt
├── helper_functions.py
├── templates/
│   ├── index.html
│   └── result.html
├── static/
│   └── style.css
└── uploads/
```

## Setup Instructions

1. Open a terminal inside the `TalentNavigatorAI` folder.

2. Create and activate a virtual environment.

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Run the Flask app.

```bash
python app.py
```

5. Open the local app in your browser.

```text
http://127.0.0.1:5000
```

## How The Multi-Agent Pipeline Works

1. Skill Extraction Agent receives resume text and returns detected skills.
2. Role Matching Agent receives extracted skills and ranks roles by skill overlap.
3. Skill Gap Agent receives ranked roles and identifies missing skills for the top roles.
4. Learning Roadmap Agent receives missing skills for the best role and generates a 30-day roadmap.

The agents are logical, modular components with independent inputs and outputs. They cooperate through a pipeline in `run_agent_pipeline()` inside `helper_functions.py`.

## Resume Bullet Points

- Built an offline multi-agent Flask application that analyzes PDF resumes, extracts skills, recommends career roles, identifies skill gaps, and generates personalized learning roadmaps.
- Implemented four modular rule-based agents for skill extraction, role matching, gap analysis, and 30-day roadmap generation without relying on external LLM APIs or paid services.
- Designed a pandas-powered role matching engine using local CSV data and skill-overlap scoring across 10 career paths in analytics, data, AI, and software engineering.
- Developed a professional Bootstrap dashboard to present detected skills, ranked role recommendations, match percentages, missing skills, and personalized development plans.

## LinkedIn Project Description

I built TalentNavigator AI, an offline Career Mobility & Skill Gap Agent using Python, Flask, pandas, Bootstrap, and PDF resume parsing. The system uses a multi-agent architecture where each agent performs a specialized task: extracting skills from resumes, matching users to career roles, analyzing missing skills, and generating a 30-day learning roadmap. The project avoids external LLM APIs and paid services, making it fully reproducible with local Python logic and CSV-based talent intelligence data.

## Why This Qualifies As Multi-Agent AI Without External LLM APIs

TalentNavigator AI qualifies as a multi-agent AI system because it is organized into multiple specialized decision-making agents with clear responsibilities, inputs, and outputs. The system does not need an LLM to be agentic. Each agent performs an autonomous reasoning step using deterministic AI-style logic:

- The Skill Extraction Agent interprets unstructured resume text and maps it to a skills database.
- The Role Matching Agent evaluates career fit using overlap scoring.
- The Skill Gap Agent reasons about missing capabilities for target roles.
- The Learning Roadmap Agent generates a personalized development plan from the gap analysis.

Together, these agents form a coordinated career intelligence workflow that turns raw resume data into recommendations and an action plan.
