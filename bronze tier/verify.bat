@echo off
REM Bronze Tier Verification Script (Windows)
REM Run this to verify all Bronze Tier requirements are met

echo.
echo ============================================
echo   AI Employee - Bronze Tier Verification
echo ============================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.13+ from https://www.python.org/downloads/
    exit /b 1
)

echo [OK] Python found
echo.

REM Run verification script
python scripts\verify.py

if errorlevel 1 (
    echo.
    echo ============================================
    echo   VERIFICATION FAILED
    echo ============================================
    echo.
    echo Please fix the failed checks above.
    echo.
    exit /b 1
) else (
    echo.
    echo ============================================
    echo   BRONZE TIER COMPLETE!
    echo ============================================
    echo.
    echo Next steps:
    echo 1. Set up Gmail API credentials
    echo 2. Copy .env.example to .env and configure
    echo 3. Install dependencies: pip install -r requirements.txt
    echo 4. Open AI_Employee_Vault in Obsidian
    echo 5. Start with: python scripts\orchestrator.py
    echo.
)
