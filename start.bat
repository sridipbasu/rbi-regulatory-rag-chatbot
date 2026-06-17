@echo off
title RBI KYC Chatbot Launcher
echo ===================================================
echo   Starting RBI Regulatory KYC RAG Chatbot...
echo ===================================================

:: Activate virtual environment
if not exist "myenv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment 'myenv' not found. Please create it first.
    pause
    exit /b
)
call myenv\Scripts\activate.bat

:: Run ingestion if database does not exist or user wishes to refresh
echo Checking vector database...
if not exist "chroma_vectorstore" (
    echo [INFO] No database detected. Running ingestion pipeline first...
    python ingest.py
) else (
    echo [INFO] Database found.
    set /p refresh="Do you want to re-run ingestion and refresh the database? (y/n): "
    if /i "%refresh%"=="y" (
        echo [INFO] Running ingestion pipeline...
        python ingest.py
    )
)

:: Run Streamlit App
echo [INFO] Launching Streamlit Web App...
streamlit run app.py

pause
