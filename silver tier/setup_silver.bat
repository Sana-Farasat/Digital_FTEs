@echo off
REM setup_silver.bat - Quick setup for AI Employee Silver Tier
REM 
REM This script installs all dependencies and sets up the Silver Tier.
REM 
REM Run as Administrator for best results.

echo ============================================
echo AI Employee - Silver Tier Setup
echo ============================================
echo.

REM Get the current directory
set SCRIPT_DIR=%~dp0

echo Script Directory: %SCRIPT_DIR%
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running as Administrator...
) else (
    echo WARNING: Not running as Administrator. Some features may not work.
    echo.
)

echo ============================================
echo Step 1: Installing Python Dependencies
echo ============================================
echo.

pip install -r "%SCRIPT_DIR%requirements.txt"
if %errorLevel% == 0 (
    echo   ✓ Python dependencies installed
) else (
    echo   ✗ Python dependencies installation failed
    pause
    exit /b 1
)

echo.
echo Installing Playwright browsers...
echo.

playwright install
if %errorLevel% == 0 (
    echo   ✓ Playwright browsers installed
) else (
    echo   ⚠ Playwright browsers installation failed
    echo   You can install them manually later: playwright install
)

echo.
echo ============================================
echo Step 2: Installing Email MCP Dependencies
echo ============================================
echo.

cd "%SCRIPT_DIR%scripts\email-mcp"

if exist "package.json" (
    npm install
    if %errorLevel% == 0 (
        echo   ✓ Email MCP dependencies installed
    ) else (
        echo   ⚠ Email MCP dependencies installation failed
        echo   You can install them manually: npm install
    )
) else (
    echo   ⚠ package.json not found
)

cd "%SCRIPT_DIR%"

echo.
echo ============================================
echo Step 3: Setting Up Environment
echo ============================================
echo.

if not exist ".env" (
    if exist ".env.example" (
        copy .env.example .env
        echo   ✓ .env file created from template
        echo   Please edit .env with your credentials
    ) else (
        echo   ⚠ .env.example not found
    )
) else (
    echo   ✓ .env file already exists
)

echo.
echo ============================================
echo Step 4: Creating Required Folders
echo ============================================
echo.

if not exist "AI_Employee_Vault" (
    mkdir AI_Employee_Vault
    echo   ✓ Created AI_Employee_Vault folder
) else (
    echo   ✓ AI_Employee_Vault folder already exists
)

REM Create subfolders
for %%F in (Inbox Needs_Action Plans Pending_Approval Approved Rejected Done Logs Accounting Briefings Invoices) do (
    if not exist "AI_Employee_Vault\%%F" (
        mkdir "AI_Employee_Vault\%%F"
        echo   ✓ Created %%F folder
    )
)

echo.
echo ============================================
echo Step 5: Verifying Installation
echo ============================================
echo.

python verify.py

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo Next Steps:
echo.
echo 1. Set up Gmail API credentials:
echo    - Go to https://console.cloud.google.com/
echo    - Create a project and enable Gmail API
echo    - Create OAuth 2.0 credentials (Desktop app)
echo    - Download credentials.json to scripts\ folder
echo.
echo 2. Authenticate Email MCP:
echo    cd scripts\email-mcp
echo    node authenticate.js
echo.
echo 3. Start the AI Employee:
echo    python scripts\gmail_watcher.py
echo    python scripts\whatsapp_watcher.py
echo    python scripts\orchestrator.py
echo    python scripts\approval_handler.py
echo.
echo 4. Or set up scheduled tasks:
echo    setup_scheduler.bat
echo.
echo 5. Open Obsidian vault:
echo    Open Obsidian and select AI_Employee_Vault folder
echo.
echo For more information, see README_SILVER.md
echo.

pause
