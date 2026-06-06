@echo off
REM Start LinkedIn Auto-Poster (5th Terminal)

echo ============================================
echo LinkedIn Auto-Poster
echo ============================================
echo.
echo SAFE MODE: Dry-run is ON by default
echo No posts will publish until you change DRY_RUN=false
echo.
echo Press Ctrl+C to stop
echo.

cd /d "%~dp0"

REM Start auto-poster
python scripts\auto_linkedin.py

pause
