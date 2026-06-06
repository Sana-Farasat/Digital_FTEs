@echo off
REM setup_scheduler.bat - Set up Windows Task Scheduler for AI Employee
REM 
REM This script creates scheduled tasks for:
REM - Gmail Watcher (runs continuously)
REM - WhatsApp Watcher (runs continuously)
REM - Orchestrator (runs continuously)
REM - Approval Handler (runs continuously)
REM - LinkedIn Daily Post (runs at 9 AM Mon/Wed/Fri)
REM - Weekly Briefing (runs Monday 7 AM)
REM
REM Run as Administrator for best results.

echo ============================================
echo AI Employee - Task Scheduler Setup
echo ============================================
echo.

REM Get the current directory
set SCRIPT_DIR=%~dp0
set VAULT_DIR=%SCRIPT_DIR%AI_Employee_Vault

echo Script Directory: %SCRIPT_DIR%
echo Vault Directory: %VAULT_DIR%
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running as Administrator...
) else (
    echo WARNING: Not running as Administrator. Some features may not work.
    echo Consider right-clicking and selecting "Run as administrator".
    echo.
)

echo ============================================
echo Creating Scheduled Tasks...
echo ============================================
echo.

REM 1. Gmail Watcher - Runs every 5 minutes
echo [1/6] Creating Gmail Watcher task...
schtasks /Create /TN "AI Employee\Gmail Watcher" /TR "python \"%SCRIPT_DIR%gmail_watcher.py\"" /SC ONCE /ST 00:00 /RU SYSTEM /RL HIGHEST /F >nul 2>&1
if %errorLevel% == 0 (
    echo   ✓ Gmail Watcher task created
) else (
    echo   ⚠ Gmail Watcher task creation failed
)

REM 2. WhatsApp Watcher - Runs every 2 minutes
echo [2/6] Creating WhatsApp Watcher task...
schtasks /Create /TN "AI Employee\WhatsApp Watcher" /TR "python \"%SCRIPT_DIR%whatsapp_watcher.py\"" /SC ONCE /ST 00:00 /RU SYSTEM /RL HIGHEST /F >nul 2>&1
if %errorLevel% == 0 (
    echo   ✓ WhatsApp Watcher task created
) else (
    echo   ⚠ WhatsApp Watcher task creation failed
)

REM 3. Orchestrator - Runs every 2 minutes
echo [3/6] Creating Orchestrator task...
schtasks /Create /TN "AI Employee\Orchestrator" /TR "python \"%SCRIPT_DIR%orchestrator.py\"" /SC ONCE /ST 00:00 /RU SYSTEM /RL HIGHEST /F >nul 2>&1
if %errorLevel% == 0 (
    echo   ✓ Orchestrator task created
) else (
    echo   ⚠ Orchestrator task creation failed
)

REM 4. Approval Handler - Runs every 5 minutes
echo [4/6] Creating Approval Handler task...
schtasks /Create /TN "AI Employee\Approval Handler" /TR "python \"%SCRIPT_DIR%approval_handler.py\"" /SC ONCE /ST 00:00 /RU SYSTEM /RL HIGHEST /F >nul 2>&1
if %errorLevel% == 0 (
    echo   ✓ Approval Handler task created
) else (
    echo   ⚠ Approval Handler task creation failed
)

REM 5. LinkedIn Daily Post - Runs at 9 AM on Mon/Wed/Fri
echo [5/6] Creating LinkedIn Daily Post task...
schtasks /Create /TN "AI Employee\LinkedIn Daily Post" /TR "python \"%SCRIPT_DIR%linkedin_automation.py\" engage --likes 5 --comments 2" /SC WEEKLY /D MON,WED,FRI /ST 09:00 /RU SYSTEM /RL HIGHEST /F >nul 2>&1
if %errorLevel% == 0 (
    echo   ✓ LinkedIn Daily Post task created
) else (
    echo   ⚠ LinkedIn Daily Post task creation failed
)

REM 6. Weekly Briefing - Runs Monday 7 AM
echo [6/6] Creating Weekly Briefing task...
schtasks /Create /TN "AI Employee\Weekly Briefing" /TR "cmd /c \"cd /d \"%VAULT_DIR%\" && claude -p \"Generate weekly CEO briefing for Business_Goals.md\"\"" /SC WEEKLY /D MON /ST 07:00 /RU SYSTEM /RL HIGHEST /F >nul 2>&1
if %errorLevel% == 0 (
    echo   ✓ Weekly Briefing task created
) else (
    echo   ⚠ Weekly Briefing task creation failed
)

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo Next Steps:
echo 1. Open Task Scheduler (taskschd.msc)
echo 2. Navigate to: Task Scheduler Library ^> AI Employee
echo 3. For each task:
echo    - Right-click ^> Properties
echo    - Set "Start in" directory to: %SCRIPT_DIR%
echo    - Configure triggers for continuous operation
echo    - Check "Run with highest privileges"
echo.
echo Alternative: Run manually from command prompt:
echo   cd "%SCRIPT_DIR%"
echo   python gmail_watcher.py
echo   python whatsapp_watcher.py
echo   python orchestrator.py
echo   python approval_handler.py
echo.

pause
