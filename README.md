 <div align="center">

# 🌟 AI JOB MATCHING SYSTEM
# 💼 CAREER HUB

### Your Career. Your Skills. Your Next Opportunity.

**An Intelligent AI-Powered Career & Job Recommendation Platform**

Combining Machine Learning, Natural Language Processing, and modern web technologies to transform how candidates discover opportunities and manage their careers.

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" />
<img src="https://img.shields.io/badge/Machine%20Learning-8A2BE2?style=for-the-badge" />
<img src="https://img.shields.io/badge/NLP-FF6F61?style=for-the-badge" />
<img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
</p>

<p>
<img src="https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-orange?style=flat-square" />
<img src="https://img.shields.io/badge/Status-Active%20Development-success?style=flat-square" />
<img src="https://img.shields.io/badge/Platform-Web%20Application-blue?style=flat-square" />
</p>

**MACHINE LEARNING • NATURAL LANGUAGE PROCESSING • CAREER INTELLIGENCE**

</div>

---

## 📌 Table of Contents

- [🌟 About Career Hub](#-about-career-hub)
- [✨ Platform Features](#-platform-features)
- [🧠 AI & Machine Learning Engine](#-ai--machine-learning-engine)
- [🌍 Live Job Discovery](#-live-job-discovery)
- [💼 Career Management Workspace](#-career-management-workspace)
- [🛠️ Technology Stack](#️-technology-stack)
- [🏗️ System Architecture](#️-system-architecture)
- [⚡ Installation & Setup](#-installation--setup)
- [🧪 Testing & Evaluation](#-testing--evaluation)
- [🔐 Privacy & Limitations](#-privacy--limitations)
- [🚀 Future Development](#-future-development)
- [👨‍💻 Developer](#-developer)

---

## 🌟 About Career Hub

**AI Job Matching System – Career Hub** is an intelligent career assistance platform designed to simplify and improve the job-search experience.

Finding the right job is more than searching for vacancies. Candidates need to understand their professional strengths, compare their skills with job requirements, identify missing qualifications, and organize their applications.

Career Hub brings these activities together in one unified platform.

Users can upload their PDF resumes, discover relevant job opportunities, analyze skill compatibility, explore live job listings, and manage their career progress.

### 🎯 Our Mission

To make career exploration smarter, more accessible, and more organized through practical applications of Artificial Intelligence and Machine Learning.

### 💡 What Makes Career Hub Different?

| Traditional Job Search | Career Hub |
|---|---|
| Manually compare job descriptions | Automated resume-to-job comparison |
| Guess which skills are missing | Skill-gap identification |
| Search different job websites | Integrated live job discovery |
| Track applications manually | Personal application tracker |
| Struggle with resume improvements | Resume readiness checklist |
| Manage career activities separately | Unified career workspace |

---

## ✨ Platform Features

Career Hub combines six major functional modules.

### 📄 01. Resume Intelligence

Transform an uploaded resume into structured information.

- PDF resume uploading.
- Text extraction using PyMuPDF.
- Text cleaning and preprocessing.
- Technical and professional skill identification.
- Resume content analysis.
- Candidate profile preparation.

### 🎯 02. Intelligent Job Matching

Discover opportunities according to your professional profile.

- TF-IDF-based text similarity.
- Skill-based comparison.
- Hybrid matching algorithm.
- Ranked job recommendations.
- Matched skill identification.
- Missing skill identification.
- Alternative job-role suggestions.

### 🌍 03. Live Job Discovery

Explore opportunities from external job providers.

- Live job listing retrieval.
- Keyword-based searching.
- Country and region filtering.
- City and location filtering.
- Remote and on-site opportunity exploration.
- Original job listing access.

### 📊 04. Career Dashboard

Keep important career information organized.

- Personal career overview.
- Saved job statistics.
- Application tracking.
- Interview progress.
- Selection and rejection status.
- Career activity overview.

### 📝 05. Resume & Application Assistance

Prepare better application materials.

- ATS-style resume readiness checklist.
- Resume improvement guidance.
- Editable cover-letter starter.
- Role-based cover-letter suggestions.

### 🚀 06. Career Growth Toolkit

Understand your professional development needs.

- Skill-gap analysis.
- Missing skill identification.
- Learning roadmap.
- Saved search criteria.
- Preferred keyword and region management.
- Personal career workspace.

---

## 🧠 AI & Machine Learning Engine

The intelligence of Career Hub comes from combining textual similarity with skill coverage.

Rather than relying on a single matching technique, the system considers two important dimensions.

### 1. TF-IDF Text Similarity

TF-IDF (Term Frequency–Inverse Document Frequency) converts resume and job-description text into numerical representations.

It helps identify how closely the content of a resume relates to the requirements of a job.

### 2. Skill Coverage Analysis

The skill extraction module identifies relevant skills from resume content and compares them against the skills required for a particular job.

It helps candidates understand:

- Which required skills they already possess.
- Which skills are missing.
- How their professional profile compares with a target position.

### 3. Hybrid Matching Algorithm

The platform combines both signals using a weighted formula:

```python
match_score = (
    0.9 * scaled_text_similarity
    + 0.1 * skill_coverage
)
```

The weights represent the current baseline configuration and can be evaluated and adjusted through further experimentation.

**Important:** The matching score represents relative compatibility within this system. It is not a hiring probability, model accuracy percentage, or guarantee of employment.

### 🔬 Machine Learning Workflow

```mermaid
flowchart TD
    A["📄 Upload PDF Resume"] --> B["Resume Text Extraction"]
    B --> C["Text Cleaning & Preprocessing"]
    C --> D["Skill Extraction"]
    C --> E["TF-IDF Vectorization"]
    D --> F["Skill Coverage Analysis"]
    E --> G["Text Similarity Calculation"]
    F --> H["Hybrid Matching Engine"]
    G --> H
    H --> I["Rank Job Opportunities"]
    I --> J["Matched & Missing Skills"]
    J --> K["Career Recommendations"]
    K --> L["💼 Career Hub Dashboard"]

    style A fill:#2563eb,color:#fff,stroke:#1d4ed8
    style H fill:#7c3aed,color:#fff,stroke:#6d28d9
    style I fill:#059669,color:#fff,stroke:#047857
    style L fill:#db2777,color:#fff,stroke:#be185d
```

---

## 🌍 Live Job Discovery

Career Hub integrates external job providers to expand opportunities beyond its sample job dataset.

| Provider | Description |
|---|---|
| [Arbeitnow](https://www.arbeitnow.com/) | Public job listings |
| [Remotive](https://remotive.com/) | Remote job listings |

### Search Capabilities

- Search by job title or keyword.
- Filter by country or region.
- Search by city or location.
- Explore remote and on-site opportunities.
- Rank retrieved opportunities using the matching engine.

**Application process:** Career Hub provides access to original external job listings. Candidates complete their applications on the respective employer or job-provider websites. Automatic job applications are not performed.

---

## 💼 Career Management Workspace

Career Hub goes beyond job recommendations by offering tools to organize the complete application journey.

| Module | Functionality |
|---|---|
| 📊 Career Dashboard | Overview of saved jobs and application progress |
| ⭐ Job Tracker | Save jobs and manage application statuses |
| 📋 ATS Checklist | Heuristic resume-readiness assessment |
| ✉️ Cover Letter Starter | Editable role-based cover-letter drafts |
| 🧩 Skill Gap Roadmap | Identify skills missing from target roles |
| 🔔 Saved Search Criteria | Store preferred keywords and regions |

### 📌 Application Tracking

The application tracker supports the following statuses:

`Saved` → `Applied` → `Interview` → `Selected`

It also supports:

`Rejected`

### 🗄️ Data Management

Career Hub uses SQLite for local storage of:

- Saved job information.
- Application records.
- Saved search criteria.

The database is created locally on the computer running the Flask application.

Uploaded resume PDFs are processed in memory by the matching workflow rather than being stored as Career Hub resume files.

Saved search criteria are available for manual reuse and do not trigger automatic background, email, or push notifications.

> **Note:** The ATS checklist is an educational, project-level heuristic tool. It is not a certified score from a commercial ATS platform.

---

## 🛠️ Technology Stack

The platform combines backend development, machine learning, text processing, frontend technologies, and database management.

| Category | Technologies |
|---|---|
| 🐍 Programming Language | Python |
| ⚙️ Backend Framework | Flask |
| 🧠 Machine Learning | Scikit-learn |
| 📝 NLP & Text Processing | TF-IDF, Text Preprocessing |
| 📄 Resume Extraction | PyMuPDF |
| 🎨 Frontend | HTML5, CSS3, JavaScript |
| 🧩 UI Framework | Bootstrap |
| 📈 Data Visualization | Plotly.js |
| 🗄️ Database | SQLite |
| 🧪 Testing | Pytest |

---

## 🏗️ System Architecture

The project follows a modular structure to separate application logic, machine-learning components, frontend resources, datasets, and testing.

```text
AI-JOB-MATCHING-SYSTEM/
│
├── backend/
│   ├── app.py
│   └── live_jobs.py
│
├── frontend/
│   ├── index.html
│   ├── assets/
│   ├── css/
│   └── js/
│
├── data/
│   ├── sample/
│   ├── raw/
│   └── processed/
│
├── docs/
├── models/
├── notebooks/
├── reports/
├── scripts/
│
├── src/
│   ├── data/
│   ├── evaluation/
│   ├── matching/
│   ├── models/
│   ├── preprocessing/
│   ├── resume_parser/
│   └── utils/
│
├── tests/
│
├── README.md
├── requirements.txt
├── requirements-optional.txt
├── pytest.ini
├── run_prototype.py
├── run_windows.bat
├── LIVE_JOB_SEARCH_GUIDE.md
└── UPGRADE_NOTES.md
```

---

## ⚡ Installation & Setup

Follow these instructions to run Career Hub on a Windows computer.

### 💻 Prerequisites

- Windows 10 or Windows 11.
- Python installed and accessible through the terminal.
- Git (for cloning the repository).
- Internet connection for installing dependencies and retrieving live job listings.

### Option 1 — Quick Start

1. Download or clone the project.
2. Open the project directory.
3. Double-click the following file:

```text
run_windows.bat
```

The launcher creates a virtual environment, installs required dependencies, and starts the Flask application.

### Option 2 — Manual Installation

**Step 1: Clone the repository**

```bash
git clone https://github.com/muhammadzohaibarif/Machine-Learning-Semester-Project.git
```

**Step 2: Navigate to the project**

```bash
cd Machine-Learning-Semester-Project
```

**Step 3: Create a virtual environment**

```bash
python -m venv venv
```

**Step 4: Install dependencies**

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Step 5: Run Career Hub**

```powershell
.\venv\Scripts\python.exe -m backend.app
```

**Step 6: Open the application**

Navigate to:

```text
http://127.0.0.1:5000/
```

### 🧪 Run Automated Tests

```powershell
.\venv\Scripts\python.exe -m pytest
```

### 🧑‍💻 Run the Command-Line Prototype

Run the demonstration:

```bash
python run_prototype.py
```

Analyze a resume against a target job:

```bash
python run_prototype.py path/to/resume.pdf --top 5 --target "Data Scientist"
```

---

## 🧪 Testing & Evaluation

Career Hub includes an evaluation module to support experimentation with different job-matching approaches.

Available evaluation metrics include:

| Metric | Purpose |
|---|---|
| Precision@K | Measures relevant results among top recommendations |
| Recall@K | Measures how many relevant results are retrieved |
| F1-score | Balances precision and recall |
| Confusion Matrix | Helps inspect classification outcomes |

Further experiments can investigate:

- Hybrid matching weights.
- Skill dictionary improvements.
- Different preprocessing techniques.
- Alternative similarity approaches.
- Recommendation quality across different job categories.

---

## 🔐 Privacy, Transparency & Limitations

Transparency is an important part of responsible AI development.

| Area | Current System Behavior |
|---|---|
| Resume Processing | Uploaded PDF text is processed in memory |
| Local Database | Career information is stored in SQLite |
| Skill Recognition | Uses a predefined skill vocabulary |
| Scanned PDFs | Image-only scanned documents are not supported by the current text-extraction workflow |
| Matching Score | Represents similarity, not hiring probability |
| Live Job Listings | Depend on external provider availability and freshness |
| Sample Dataset | Intended for demonstration and testing |

### ⚠️ Important Limitations

- Skills outside the predefined vocabulary may not be detected.
- Resume formatting and text quality can affect extraction.
- Matching results depend on the available job descriptions and skill information.
- External job listings may become unavailable or outdated.
- Recommendations should support, not replace, human career decisions.

---

## 🚀 Future Development

Career Hub provides a foundation for further development and research.

Potential improvements include:

- 📚 Expanding the skill dictionary and job datasets.
- 🧪 Building a labeled evaluation dataset.
- ⚖️ Evaluating and tuning matching weights.
- 🧠 Experimenting with sentence embeddings.
- 🔍 Exploring semantic search and FAISS.
- 💡 Improving recommendation explanations.
- 📈 Extending personalized career-planning tools.

These are proposed development directions rather than claims of existing functionality.

---

## 👨‍💻 Project Developers

<div align="center">

### **M. Zohaib Arif**
### **M. Saad Ahmad**
### **Ahmad Dar**
### **M. Sharjeel Waris**


**Computer Science Student | AI & Machine Learning Enthusiast**

Focused on developing practical applications involving:

`Artificial Intelligence` · `Machine Learning` · `Natural Language Processing` · `Python`



