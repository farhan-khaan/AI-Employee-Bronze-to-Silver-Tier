# ── AI Employee — Windows Task Scheduler Registration ────────────────
# Run this script ONCE as Administrator to register scheduled tasks.
# Usage: Right-click PowerShell → "Run as Administrator"
#        Then run: E:\Hackathon-0\AI_Employee_Vault\scheduling\register_tasks.ps1

$VaultPath = "E:\Hackathon-0\AI_Employee_Vault"
$BatchFile = "$VaultPath\scheduling\daily_process.bat"
$LogsDir = "$VaultPath\Logs"

if (-not (Test-Path $LogsDir)) { New-Item -ItemType Directory -Path $LogsDir | Out-Null }

# ── Task 1: Daily Processing (8:00 AM every day) ─────────────────────
$action1 = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$BatchFile`""
$trigger1 = New-ScheduledTaskTrigger -Daily -At "08:00AM"
$settings1 = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -RunOnlyIfNetworkAvailable $false -StartWhenAvailable $true

Register-ScheduledTask -TaskName "AI_Employee_DailyProcess" -Description "AI Employee: process Needs_Action/ and update Dashboard.md" -Action $action1 -Trigger $trigger1 -Settings $settings1 -RunLevel "Limited" -Force

Write-Host "Registered: AI_Employee_DailyProcess (daily at 08:00 AM)" -ForegroundColor Green

# Task 2: Weekly Audit (Sunday 9:00 PM)
$weeklyBatch = "$VaultPath\scheduling\weekly_audit.bat"

# Create the weekly audit batch if it doesn't exist yet
if (-not (Test-Path $weeklyBatch)) {
    $weeklyContent = @"
@echo off
SET VAULT=E:\Hackathon-0\AI_Employee_Vault
SET LOG=%VAULT%\Logs\weekly_%date:~-4,4%-%date:~-10,2%-%date:~-7,2%.log
call E:\Hackathon-0\.venv\Scripts\activate.bat
claude --print "Read Business_Goals.md and Done/ folder. Generate a Monday Morning CEO Briefing in Briefings/. Update Dashboard.md." >> "%LOG%" 2>&1
"@
    Set-Content -Path $weeklyBatch -Value $weeklyContent -Encoding ASCII
}


$action2 = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$weeklyBatch`""
$trigger2 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At "09:00PM"
$settings2 = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 1) -StartWhenAvailable $true

Register-ScheduledTask -TaskName "AI_Employee_WeeklyAudit" -Description "AI Employee: weekly CEO briefing and business audit" -Action $action2 -Trigger $trigger2 -Settings $settings2 -RunLevel "Limited" -Force

Write-Host "Registered: AI_Employee_WeeklyAudit (Sundays at 09:00 PM)" -ForegroundColor Green

Write-Host ""
Write-Host "To verify tasks:" -ForegroundColor Cyan
Write-Host "   Get-ScheduledTask -TaskName 'AI_Employee_*'"
Write-Host ""
Write-Host "To remove tasks:" -ForegroundColor Yellow
Write-Host "   Unregister-ScheduledTask -TaskName 'AI_Employee_DailyProcess' -Confirm:`$false"
Write-Host "   Unregister-ScheduledTask -TaskName 'AI_Employee_WeeklyAudit' -Confirm:`$false"
