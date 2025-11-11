@echo off
REM Insurance AI Platform - Windows Launcher

echo ================================================================================
echo INSURANCE AI PLATFORM - LAUNCHER
echo ================================================================================
echo.
echo Starting DevUI with all workflows...
echo.
echo Available workflows:
echo   - Frontier Insurance - New Business (Quote to Policy)
echo   - Frontier Insurance - Claims Processing (FNOL to Settlement)
echo   - Underwriting Workflow (Risk Classification)
echo   - Claims Processing (Single Claim)
echo   - Batch Claims Processing (Multiple Claims)
echo.
echo DevUI will open at: http://localhost:8080
echo.
echo ================================================================================
echo.

cd /d "%~dp0"
python run.py

pause
