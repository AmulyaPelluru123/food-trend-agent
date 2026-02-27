@echo off
echo 🍽️  Starting TRENDFORK — Food Trend Agent
echo ==========================================

echo Starting FastAPI backend on port 8000...
cd backend
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt -q
start "Backend" cmd /k "venv\Scripts\activate && uvicorn main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo Starting React frontend on port 5173...
cd ..\frontend
call npm install -q
start "Frontend" cmd /k "npm run dev"

echo.
echo ✅ App running!
echo    Frontend → http://localhost:5173
echo    API Docs → http://localhost:8000/docs
echo.
pause
