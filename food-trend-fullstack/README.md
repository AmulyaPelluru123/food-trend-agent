# 🍽️ TRENDFORK — Hyper-Local Food Trend Agent
### Full-Stack Web App (FastAPI + React)

---

## 🗂️ Project Structure

```
food-trend-fullstack/
├── backend/                  ← FastAPI Python API
│   ├── main.py               ← API routes & job orchestration
│   ├── requirements.txt
│   ├── .env.example          ← Copy to .env and add keys
│   └── src/
│       ├── scraper.py        ← Reddit scraper (PRAW)
│       ├── analyzer.py       ← NLP trend extraction
│       ├── recommender.py    ← Groq AI dish generator
│       └── reporter.py       ← Report builder
├── frontend/                 ← React + Vite UI
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/       ← Header, DishCards, TrendPanel, etc.
│   │   ├── pages/            ← HomePage, ReportsPage
│   │   ├── hooks/            ← useAnalysis (polling)
│   │   └── api/              ← client.js (fetch wrappers)
│   ├── package.json
│   └── vite.config.js
├── start.sh                  ← One-command startup (Mac/Linux)
├── start.bat                 ← One-command startup (Windows)
└── README.md
```

---

## 🚀 Setup (5 Minutes)

### Step 1 — Prerequisites
- Python 3.10+
- Node.js 18+

### Step 2 — Backend Setup

```bash
cd backend
python -m venv venv

# Mac/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

pip install -r requirements.txt
```

### Step 3 — Get Free API Keys

Copy the env template:
```bash
cp .env.example .env
```
Edit `.env` with your keys:

#### Reddit API (Free — 2 min setup)
1. Go to https://www.reddit.com/prefs/apps
2. Scroll down → **"create another app"**
3. Name: anything | Type: **script** | Redirect URI: `http://localhost`
4. Copy the **Client ID** (under your app name) and **Client Secret**

#### Groq AI (Free — 1 min setup)
1. Go to https://console.groq.com → Sign up free
2. Dashboard → API Keys → **Create API Key**
3. Free tier: **14,400 requests/day** using LLaMA 3 70B

> 💡 No keys? The app still runs in **demo mode** with sample data!

### Step 4 — Frontend Setup

```bash
cd frontend
npm install
```

---

## ▶️ Running the App

### Option A: One Command (Recommended)

**Mac/Linux:**
```bash
chmod +x start.sh && ./start.sh
```

**Windows:**
```bat
start.bat
```

### Option B: Manual (Two Terminals)

**Terminal 1 — Backend:**
```bash
cd backend
source venv/bin/activate   # or venv\Scripts\activate on Windows
uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Then open: **http://localhost:5173**

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analyze` | Start a new trend analysis job |
| `GET` | `/api/job/{job_id}` | Poll job status & results |
| `GET` | `/api/reports` | List all saved reports |
| `GET` | `/api/reports/{filename}` | Get a specific report |
| `GET` | `/docs` | Interactive API docs (Swagger) |

---

## 🚀 Deployment Options (Later)

### Free Hosting
| Service | What to deploy | Free tier |
|---------|---------------|-----------|
| [Railway](https://railway.app) | Backend (FastAPI) | 500 hrs/month |
| [Render](https://render.com) | Backend (FastAPI) | Always-on free |
| [Vercel](https://vercel.com) | Frontend (React) | Unlimited |
| [Netlify](https://netlify.com) | Frontend (React) | Unlimited |

### Quick Deploy Steps
1. Deploy backend to Railway/Render → get your API URL
2. Set `VITE_API_URL=https://your-api.railway.app` in frontend env
3. Update `vite.config.js` proxy → change to your API URL
4. Deploy frontend to Vercel/Netlify

---

## 🆓 Free APIs Used

| API | Purpose | Free Limit |
|-----|---------|------------|
| Reddit (PRAW) | Social media scraping | 100 req/min |
| Groq (LLaMA 3 70B) | AI dish recommendations | 14,400 req/day |

No paid APIs. No credit card required. ✅
