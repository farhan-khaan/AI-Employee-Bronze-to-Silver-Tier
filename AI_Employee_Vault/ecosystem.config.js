// PM2 Ecosystem Configuration — AI Employee Silver Tier
// Usage: pm2 start ecosystem.config.js
// Save:  pm2 save
// Auto-start on boot: pm2 startup

module.exports = {
    apps: [
        {
            name: "filesystem_watcher",
            script: "filesystem_watcher.py",
            interpreter: "E:\\Hackathon-0\\.venv\\Scripts\\python.exe",
            cwd: "E:\\Hackathon-0\\AI_Employee_Vault",
            watch: false,
            autorestart: true,
            max_restarts: 5,
            restart_delay: 5000,
            env: {
                PYTHONUNBUFFERED: "1",
            },
        },
        {
            name: "gmail_watcher",
            script: "watchers/gmail_watcher.py",
            interpreter: "E:\\Hackathon-0\\.venv\\Scripts\\python.exe",
            cwd: "E:\\Hackathon-0\\AI_Employee_Vault",
            watch: false,
            autorestart: true,
            max_restarts: 5,
            restart_delay: 10000,
            env: { PYTHONUNBUFFERED: "1" },
        },
        {
            name: "linkedin_watcher",
            script: "watchers/linkedin_watcher.py",
            interpreter: "E:\\Hackathon-0\\.venv\\Scripts\\python.exe",
            cwd: "E:\\Hackathon-0\\AI_Employee_Vault",
            watch: false,
            autorestart: true,
            max_restarts: 5,
            restart_delay: 10000,
            env: { PYTHONUNBUFFERED: "1" },
        },
        {
            name: "approval_watcher",
            script: "watchers/approval_watcher.py",
            interpreter: "E:\\Hackathon-0\\.venv\\Scripts\\python.exe",
            cwd: "E:\\Hackathon-0\\AI_Employee_Vault",
            watch: false,
            autorestart: true,
            max_restarts: 10,
            restart_delay: 5000,
            env: { PYTHONUNBUFFERED: "1" },
        },
    ],
};

