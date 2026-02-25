@echo off
:: ── AI Employee — Daily Processing Batch File ────────────────────────
:: Triggered by Windows Task Scheduler each morning at 8:00 AM.
:: Processes all items in Needs_Action/ and updates Dashboard.md.

SET VAULT=E:\Hackathon-0\AI_Employee_Vault
SET VENV=E:\Hackathon-0\.venv\Scripts\activate.bat
SET LOG=%VAULT%\Logs\scheduler_%date:~-4,4%-%date:~-10,2%-%date:~-7,2%.log

:: Create Logs dir if missing
if not exist "%VAULT%\Logs" mkdir "%VAULT%\Logs"

echo [%date% %time%] Starting daily AI Employee run >> "%LOG%"

:: Activate virtual environment
call "%VENV%"

:: Run Claude Code to process inbox (non-interactive one-shot)
:: Adjust the claude command path if needed (where claude resolves to)
claude --print "Read all Agent Skills in skills/ directory. Then process all items in Needs_Action/ following Company_Handbook.md rules. Generate Plan.md files for complex items. Move completed items to Done/. Update Dashboard.md." >> "%LOG%" 2>&1

echo [%date% %time%] Daily run complete >> "%LOG%"
