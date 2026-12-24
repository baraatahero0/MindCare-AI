# MindCare — Smart Student Mental Wellness Assistant
## User Manual & Setup Guide

MindCare is a mental wellness assistant for students. It combines a **Safety Gate**
(crisis detection), a **BERT-LSTM emotion classifier**, a **RAG advice retriever**,
and **GPT** response generation, with a React web interface and local storage.

---

## 1. What's in the box

| Part | Technology | Port |
|------|------------|------|
| Backend API | Python, FastAPI, PyTorch (BERT-LSTM) | **8002** |
| Frontend    | React + Vite | **5173** |
| Database    | SQLite (`mindcare_demo.db`) | — |
| AI reply    | OpenAI GPT (`gpt-4.1-mini`) | — |

---

## 2. Quick start (the easy way) ⭐

> **Just double-click `START_MINDCARE.bat`** in the project folder.

That single file will:
1. Start the backend (FastAPI on port 8002)
2. Start the frontend (React on port 5173)
3. Open the app in your browser at **http://localhost:5173**

Two black windows will appear ("MindCare Backend" and "MindCare Frontend") — this is
normal. **Keep them open** while you use the app. To stop MindCare, simply close
those two windows.

> The first launch takes ~10–15 seconds because the BERT-LSTM model is loading.

---

## 3. First-time setup (only needed once, on a NEW computer)

If you are running on the **same machine where it was built, skip this section** —
everything is already installed. Do this only when moving to a fresh PC.

### 3.1 Requirements
- **Python 3.10+** — https://www.python.org/downloads/ (tick *"Add Python to PATH"*)
- **Node.js 18+** — https://nodejs.org/

### 3.2 Install backend dependencies
Open a terminal in the project folder and run:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3.3 Install frontend dependencies
```
cd frontend
npm install
cd ..
```

### 3.4 Add your OpenAI GPT key
GPT needs an API key. You have two options:

**Option A — .env file (recommended, portable):**
1. Inside the **`backend`** folder, copy `.env.example` and rename the copy to **`.env`**
2. Open `backend\.env` and paste your key after `OPENAI_API_KEY=`
3. Save. Done — the backend reads it automatically on every startup.

**Option B — Windows environment variable (already set on the build machine):**
```
setx OPENAI_API_KEY "sk-your-key-here"
```
Then restart the terminal. This persists permanently across reboots.

> **If no key is provided**, MindCare still runs — it just uses built-in fallback
> replies instead of GPT-generated ones. Crisis detection and the classifier still work.

---

## 4. Running manually (without the launcher)

If you prefer to start each part yourself, open **two** terminals.

**Terminal 1 — Backend:**
```
cd backend
..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8002
```

**Terminal 2 — Frontend:**
```
cd frontend
npm run dev
```

Then open **http://localhost:5173** in your browser.

---

## 5. Using the app

1. **Register** a new account (full name, email, password — min 8 characters).
2. **Log in** with your email and password.
3. **Chat** — talk to MindCare. It replies naturally, gives advice when you ask for
   it ("what should I do about…", "give me tips for…"), and activates crisis support
   if it detects you may be in danger.
4. **Daily Check-in** — write a short daily note; MindCare labels your mood and
   suggests one small action.
5. **Dashboard** — view your emotion trends and history over time.
6. **Profile** — update your details or change your password.
7. **Emergency** — quick-access safety information.

---

## 6. Useful URLs (while running)

| What | URL |
|------|-----|
| The app | http://localhost:5173 |
| API root | http://127.0.0.1:8002 |
| API health check | http://127.0.0.1:8002/health |
| Interactive API docs | http://127.0.0.1:8002/docs |

---

## 7. Troubleshooting

| Problem | Fix |
|---------|-----|
| Browser shows "can't connect" | Wait ~15s for servers to boot, then refresh. Make sure both black windows are still open. |
| GPT replies feel generic / scripted | No API key detected. Add one (see §3.4), then restart. |
| "port already in use" | An old copy is still running. Close all "MindCare" windows (or restart the PC) and relaunch. |
| Frontend window closes instantly | Run `npm install` inside the `frontend` folder (see §3.3). |
| Backend error about missing package | Run `pip install -r requirements.txt`. |
| Model file error | Ensure `best_bert_lstm_masked_mean_state.pt` is inside the `backend` folder. |

---

## 8. How your GPT key stays available

You do **not** need to enter the key every time. It is read automatically at startup
from either the `.env` file **or** the Windows `OPENAI_API_KEY` environment variable.
Once set (see §3.4), it persists across reboots — GPT is always ready without any
manual step before each run.
