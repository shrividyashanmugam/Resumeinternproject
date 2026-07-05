# HireMind AI

AI-Powered Recruitment and Career Development Platform — full-stack with Flask backend, MySQL/SQLite database, YAML-driven AI configuration, and modern glassmorphism frontend.

## Why edits weren't saving before

The original frontend was **static HTML/JavaScript only**. Forms redirected between pages but **nothing was stored** — no database, no file server, no APIs. You were correct: profile edits, photo uploads, and job posts could not persist without a backend.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, Bootstrap 5, JavaScript |
| Backend | Flask (Python) |
| Database | MySQL (production) or SQLite (local dev) |
| Auth | JWT (Flask-JWT-Extended) |
| Config | YAML (`config.yaml`, skills dataset, learning resources) |
| AI | Resume parsing (PDF/DOCX), ATS scoring, skill gap analysis |

## Quick Start

### 1. Install Python dependencies

```bash
cd c:\ResumeInternProject
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the server

```bash
python run.py
```

Open **http://localhost:5000** in your browser.

The server serves both the **frontend** and **API** from one place — this fixes CORS and file upload issues.

### 3. Demo accounts (auto-seeded)

| Role | Email | Password |
|------|-------|----------|
| Recruiter | recruiter@hiremind.ai | password123 |
| Job Seeker | seeker@hiremind.ai | password123 |

## MySQL Setup (Production)

1. Edit `config.yaml`:

```yaml
database:
  type: mysql
  mysql:
    host: localhost
    port: 3306
    user: root
    password: your_password
    database: hiremind_ai
```

2. Create the database:

```bash
mysql -u root -p < database/schema.sql
```

3. Restart the server.

## Project Structure

```
ResumeInternProject/
├── config.yaml              # Main app configuration (YAML)
├── run.py                   # Start Flask server
├── requirements.txt
├── index.html               # Welcome page
├── pages/                   # All frontend pages
├── css/                     # Styles
├── js/
│   ├── api.js               # API client (connects frontend → backend)
│   └── main.js              # UI logic + API handlers
├── backend/
│   ├── data/
│   │   ├── skills.yaml      # AI skill dataset & aliases
│   │   ├── learning_resources.yaml
│   │   └── stopwords.yaml
│   └── hiremind/
│       ├── models.py        # Database models
│       ├── routes/          # REST API endpoints
│       └── services/        # AI engines (ATS, parser, skill gap)
├── database/schema.sql      # MySQL schema
└── uploads/                 # Resume & profile photo storage
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Login (returns JWT) |
| GET | `/api/auth/me` | Current user |
| GET/PUT | `/api/profile` | Get/update profile |
| POST | `/api/profile/photo` | Upload profile picture |
| GET | `/api/jobs` | List job postings |
| POST | `/api/jobs` | Post job (recruiter) |
| POST | `/api/resumes/upload` | Upload resume |
| POST | `/api/applications` | Apply to job |
| GET | `/api/applications/recruiter/review` | Ranked candidates |
| POST | `/api/ats/analyze` | ATS score analysis |
| POST | `/api/skills/gap` | Skill gap + learning suggestions |
| GET/POST | `/api/blog` | Blog posts |

## YAML AI Configuration

Edit `backend/data/skills.yaml` to expand the skill dataset used for:
- Resume skill extraction
- ATS keyword matching
- Skill gap detection

Edit `config.yaml` → `ai.ats` section to tune scoring weights.

## Full User Flow (Now Working)

1. **Welcome** → Role select → Sign up / Login
2. **Recruiter**: Post Job → appears on Job Posters → Review ranked resumes
3. **Job Seeker**: Browse jobs → Apply → Upload resume → ATS analysis → Skill gap
4. **Both**: Edit profile (saves to DB), upload photo (stored on server), read/write blog

## Next Steps for ML Training

The current AI uses **YAML-driven rule-based NLP** (keyword matching, skill dictionaries). To train custom models:

1. Collect resume + job description dataset
2. Label ATS scores and skill matches
3. Train classifiers (scikit-learn / transformers) in `backend/hiremind/services/`
4. Load model paths from `config.yaml`

The architecture is ready — swap `ATSEngine` internals with your trained model when ready.
