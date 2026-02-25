@echo off
SET VAULT=E:\Hackathon-0\AI_Employee_Vault
SET LOG=%VAULT%\Logs\weekly_%date:~-4,4%-%date:~-10,2%-%date:~-7,2%.log
call E:\Hackathon-0\.venv\Scripts\activate.bat
claude --print "Read Business_Goals.md and Done/ folder. Generate a Monday Morning CEO Briefing in Briefings/. Update Dashboard.md." >> "%LOG%" 2>&1
