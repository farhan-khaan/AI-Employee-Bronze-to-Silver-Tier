# AI Employee Dashboard

## Quick Status
- 📥 Inbox Items: 0
- ⚡ Pending Actions: 0
- ✅ Completed: 0
- ⏳ Pending Approvals: 0
- 🤖 Filesystem Watcher: Active
- 📧 Gmail Watcher: 🔴 Needs credentials (see .env)
- 🔗 LinkedIn Watcher: 🔴 Needs credentials (see .env)
- 📮 Email MCP Server: 🔴 Not started
- 💰 Bank Balance: $0 *(placeholder — update via watcher later)*

## Recent Activity
- **Current Time** — 🔧 System in setup mode (DRY_RUN=true)
- **2026-02-25** — 🚨 Security update: Credentials removed from .env file
- **2026-02-23** — 🚀 Upgraded to Silver Tier
- **2026-02-18** — 🗂️ Vault initialized. Filesystem watcher deployed.

## Active Projects
| Project | Status | Priority | Due |
|---------|--------|----------|-----|
| *None yet* | — | — | — |

## Pending Approvals
| File | Action | Created |
|------|--------|---------|
| *None* | — | — |

## Upcoming Tasks
- [ ] Add Gmail credentials → `.secrets/gmail_credentials.json`
- [ ] Add LinkedIn token → `.env` → `LINKEDIN_ACCESS_TOKEN`
- [ ] Start Email MCP server: `cd mcp_servers/email_mcp && npm install && node index.js`
- [ ] Register Task Scheduler: Run `scheduling/register_tasks.ps1` as Administrator
- [ ] Start all watchers: `pm2 start ecosystem.config.js`

## System Health
| Component | Status | Last Check |
|-----------|--------|------------|
| Filesystem Watcher | 🟢 Online | — |
| Gmail Watcher | 🔴 Needs credentials | — |
| LinkedIn Watcher | 🔴 Needs credentials | — |
| Email MCP Server | 🔴 Not started | — |
| PM2 Process Manager | 🟢 Running | — |
| Task Scheduler | 🔴 Not registered | — |

## Rules Summary
> See [[Company_Handbook]] for full rules of engagement.
> **Key rules**: Flag any payment over $500 for human approval. All posts need approval.

## Quick Commands
- Process inbox: *"Read skills/ then process all items in Needs_Action/ following Company Handbook rules"*
- Create plan: *"Use the create_plan skill to generate a Plan.md for [item]"*
- Draft LinkedIn post: *"Use the post_linkedin skill to draft a post about [topic]"*
- Update dashboard: *"Scan vault folders and update Dashboard.md with current counts"*

*Last updated: 2026-02-23 01:15*
