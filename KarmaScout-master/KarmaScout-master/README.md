<div align="center">

# 🔭 KarmaScout

**Community Intelligence & Engagement Platform**

*AI-powered Reddit monitoring that finds high-intent leads,
drafts human-like replies, and lets you pull the trigger.*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=next.js&logoColor=white)](https://nextjs.org)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3FCF8E?logo=supabase&logoColor=white)](https://supabase.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## What is KarmaScout?

KarmaScout is a **"Human-in-the-Loop"** marketing agent for indie hackers and growth marketers. It continuously scans Reddit (and Hacker News) for posts expressing pain points — like *"I hate Jira"* or *"Looking for a CRM alternative"* — then uses AI to score their opportunity value and draft contextual, human-like replies.

> **🎯 Core Philosophy:** *"The AI loads the gun; the Human pulls the trigger."*

KarmaScout **never auto-posts** to Reddit. It deep-links you to the thread so you can review, tweak, and post yourself — keeping your account safe and your engagement authentic.

---

## ✨ Features

| Feature | Description |
|---|---|
| **🔍 Smart Monitoring** | Polls Reddit RSS feeds & API for mentions of your keywords, competitors, and target subreddits |
| **🧠 AI Opportunity Scoring** | Assigns 0–10 scores based on intent, recency, and sentiment using Ollama (local) or Groq (cloud) |
| **✍️ Draft Generation** | Creates 3 reply variations per lead: Casual, Helpful, and Empathetic |
| **🎴 Tinder-Style Feed** | Swipeable card UI — dismiss low-quality leads, tap to view & edit drafts |
| **🔗 Deep Linking** | One-click open to the Reddit thread — no automated posting |
| **📊 Admin Dashboard** | Monitor active subreddits, lead volume, and engagement metrics |
| **🛡️ Rate Limiting** | Respects Reddit's API limits and `robots.txt` |
| **🌐 Multi-Platform** | Extensible to Hacker News and Lobsters (Reddit is primary) |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────┐
│                   Frontend (Next.js)             │
│  ┌────────────┐ ┌──────────┐ ┌───────────────┐  │
│  │ Lead Cards │ │ Onboard  │ │ Admin Dash    │  │
│  │ (Swipeable)│ │ Wizard   │ │ (Monitors)    │  │
│  └──────┬─────┘ └────┬─────┘ └───────┬───────┘  │
│         └────────────┬────────────────┘          │
│                      │ REST API                  │
├──────────────────────┼───────────────────────────┤
│                   Backend (FastAPI)              │
│  ┌────────────┐ ┌────────────┐ ┌─────────────┐  │
│  │ Reddit API │ │ AI Service │ │ Lead Router  │  │
│  │ + RSS Poll │ │ (Ollama/   │ │ + Auth       │  │
│  │            │ │  Groq)     │ │              │  │
│  └──────┬─────┘ └──────┬─────┘ └──────┬──────┘  │
│         └──────────────┬───────────────┘         │
│                        │                         │
│              ┌─────────▼──────────┐              │
│              │   Supabase (PG)    │              │
│              │   + pgvector       │              │
│              └────────────────────┘              │
└──────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Next.js 16, React 19, Tailwind CSS 4, Radix UI, Shadcn/UI |
| **Backend** | Python 3.11+, FastAPI, APScheduler, SQLAlchemy, Alembic |
| **Database** | Supabase (PostgreSQL + pgvector) |
| **AI** | Ollama (local, free) · Groq Llama 3 70B (cloud, free tier) |
| **Data Sources** | Reddit API + RSS · Hacker News Firebase API |
| **Auth** | Supabase Auth (no password storage) |

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** 20+ and **pnpm**
- **Python** 3.11+
- A **Supabase** project (free tier works)
- One of: **Ollama** installed locally, or a **Groq** API key

### 1. Clone & Install

```bash
git clone https://github.com/<your-username>/KarmaScout.git
cd KarmaScout

# Install frontend dependencies
pnpm install

# Install backend dependencies
cd backend
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cd ..
```

### 2. Configure Environment

```bash
# Root (for Docker / shared config)
cp .env.example .env

# Backend
cp backend/.env.example backend/.env

# Frontend
cp frontend/.env.example frontend/.env.local
```

Edit each `.env` file with your actual credentials. See [Environment Variables](#-environment-variables) below.

### 3. Run

```bash
# Start both frontend & backend concurrently
pnpm dev

# Or start individually:
pnpm dev:frontend   # → http://localhost:3000
pnpm dev:backend    # → http://localhost:8000
```

### Docker (Alternative)

```bash
cp .env.example .env
# Fill in your values in .env
docker compose up -d
```

---

## 🔑 Environment Variables

### Backend (`backend/.env`)

| Variable | Required | Description |
|---|:---:|---|
| `DATABASE_URL` | ✅ | PostgreSQL connection string |
| `SUPABASE_URL` | ✅ | Your Supabase project URL |
| `SUPABASE_KEY` | ✅ | Supabase service role key |
| `GROQ_API_KEY` | ❌ | Groq API key (if using cloud AI) |
| `REDDIT_CLIENT_ID` | ❌ | Reddit app client ID |
| `REDDIT_CLIENT_SECRET` | ❌ | Reddit app client secret |

### Frontend (`frontend/.env.local`)

| Variable | Required | Description |
|---|:---:|---|
| `NEXT_PUBLIC_SUPABASE_URL` | ✅ | Supabase project URL |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | ✅ | Supabase anonymous key |
| `NEXT_PUBLIC_API_URL` | ✅ | Backend API URL (default: `http://localhost:8000`) |

> **💡 Tip:** To use Ollama (100% free, local AI), just install it and run `ollama pull llama3.2`. No API key needed.

---

## 📁 Project Structure

```
KarmaScout/
├── frontend/                  # Next.js 16 App
│   ├── src/
│   │   ├── app/               # Pages (App Router)
│   │   ├── components/        # React components
│   │   │   ├── ui/            # Shadcn/UI primitives
│   │   │   ├── Header.tsx
│   │   │   ├── LeadCard.tsx
│   │   │   ├── LeadCardStack.tsx
│   │   │   ├── LeadDetailModal.tsx
│   │   │   ├── OnboardingWizard.tsx
│   │   │   └── AdminDashboard.tsx
│   │   └── lib/               # Utilities & Supabase client
│   └── Dockerfile
├── backend/                   # Python FastAPI Service
│   ├── main.py                # Entry point + scheduler
│   ├── app/
│   │   ├── config.py          # Pydantic settings
│   │   ├── database.py        # SQLAlchemy async engine
│   │   ├── models/            # Database models
│   │   ├── routers/           # API endpoints (auth, leads, monitors)
│   │   ├── services/          # Business logic
│   │   │   ├── ai_service.py
│   │   │   ├── reddit_api_service.py
│   │   │   ├── reddit_poller.py
│   │   │   ├── hackernews_service.py
│   │   │   └── rss_service.py
│   │   └── utils/
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml         # Frontend + Backend + PostgreSQL
├── .env.example               # Environment template
└── package.json               # Monorepo root (pnpm)
```

---

## 📖 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `GET` | `/health` | Detailed health status |
| `POST` | `/api/auth/register` | User registration |
| `POST` | `/api/auth/login` | User login |
| `GET` | `/api/leads` | List discovered leads |
| `GET` | `/api/monitors` | List active monitors |
| `POST` | `/api/monitors` | Create a new subreddit monitor |

Full API docs available at `http://localhost:8000/docs` (Swagger UI) when running the backend.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ for indie hackers who'd rather build than spam.**

</div>
