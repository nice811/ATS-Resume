# ATS Resume Builder

An AI-powered, ATS-friendly resume generator built with Flask + Vanilla JavaScript.

## ✨ Features

### Stage 1: Core ATS-Resume Engine
- 📋 Structured resume data model (dataclass + JSON Schema)
- 🎨 5 ATS-friendly templates: Classic / Modern / Simple / Professional / Minimalist
- 🌐 Bilingual UI (English primary, Chinese secondary)
- 📄 Export to TXT / HTML / PDF (with Chinese font support)
- ⚡ Live preview with iframe rendering

### Stage 2: AI Content Enhancement
- ✨ **AI Content Polishing** — Smart rewriting of job descriptions and achievements
- 💡 **Guided Q&A** — AI asks targeted questions to enrich sparse experiences
- 📝 **AI Summary Generator** — Auto-generate professional summaries by target position
- 📊 **JD Skill Match Analysis** — Match score + missing skills + optimization suggestions
- 🔌 Pluggable AI backends (Mock / OpenAI / Claude)

### Stage 3: Smart Form & Version Management
- 🔍 **Smart Form Guidance** — Position autocomplete, common responsibilities & achievements templates
- 📑 **Version Management** — Create / List / Restore / Delete / Diff resume versions
- 🔗 **Resume Sharing** — Public share links with expiration & view count tracking
- 📊 **Analytics Dashboard** — ATS scoring (A/B/C/D grades), content completeness, skill distribution, achievement quality

### Stage 4: Interview Prep & Portfolio
- 🎯 **Interview Preparation** — Behavioral / Technical / Situational question generation
- ⭐ **STAR Response Helper** — Auto-generate STAR-structured answer templates from resume
- 🎬 **Mock Interview Session** — Practice with AI-powered response evaluation
- 📈 **Response Evaluation** — Score on structure, quantification, depth, and action focus
- 💼 **Portfolio Management** — AI-generated portfolio descriptions & attachment validation

## 🏗 Tech Stack
- **Backend**: Python 3.10+, Flask, Flask-CORS
- **AI**: Pluggable architecture (Mock default, OpenAI/Claude ready)
- **PDF**: fpdf2 (with Windows Chinese font support)
- **Frontend**: Pure HTML/CSS/JS (no build step)
- **Tests**: unittest

## 📁 Project Structure
```
backend/
├── app.py                 # Flask app & REST API (all 4 stages)
├── models.py              # Resume data models & JSON Schema
├── template_engine.py     # 5 ATS-friendly template renderers
├── exporter.py            # TXT / HTML / PDF exporters
├── ai_module.py           # Pluggable AI backends
├── ai_features.py         # ContentPolisher / SummaryGenerator / SkillMatcher
├── resume_analyzer.py     # ResumeAnalyzer / JobSuggestionEngine (Stage 3)
├── version_manager.py     # VersionManager / ShareManager (Stage 3)
├── interview_prep.py      # InterviewPreparer / PortfolioManager (Stage 4)
├── static/index.html      # Single-page frontend (all features)
└── data/                  # Resume / version / share storage (JSON)
tests/
├── test_core.py           # Core unit tests
├── test_ai.py             # AI unit tests
├── test_stage3.py         # Stage 3 unit tests (analyzer, versions, sharing)
└── test_stage4.py         # Stage 4 unit tests (interview, portfolio)
```

## 🚀 Quick Start

```bash
# Create virtual environment
python -m venv backend/venv

# Install dependencies
backend\venv\Scripts\pip install -r backend/requirements.txt

# Run server
backend\venv\Scripts\python backend/app.py
```

Open http://127.0.0.1:5000

## 🧪 Run Tests

```bash
# All tests
backend\venv\Scripts\python tests/test_core.py
backend\venv\Scripts\python tests/test_ai.py
backend\venv\Scripts\python tests/test_stage3.py
backend\venv\Scripts\python tests/test_stage4.py
```

**All tests pass** across 4 stages.

## 🔌 AI Backend Configuration

By default uses `MockAIBackend` for demo. To use real AI:

```python
# In ai_module.py
from ai_module import OpenAIBackend
backend = OpenAIBackend(api_key="sk-...")
service.set_backend(backend)
```

## 📜 License
MIT
