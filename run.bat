@echo off
title SRMIST Kattankulathur Admissions Chatbot
echo ==============================================================
echo     SRMIST Kattankulathur Admissions & Counseling Chatbot
echo ==============================================================
echo Campus: Kattankulathur (KTR) Main Campus, Chennai
echo Currency: Indian Rupees (INR)
echo Exams: SRMJEEE (Phase 1, 2, 3) and JEE Main direct route
echo.
echo Starting Web Server at http://localhost:8000 ...
echo Press Ctrl+C in this window to stop the server.
echo ==============================================================
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
pause
