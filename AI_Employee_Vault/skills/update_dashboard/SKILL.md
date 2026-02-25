---
name: Update Dashboard
description: Refresh vault status by scanning folders and updating Dashboard.md
---

# Update Dashboard Skill

## Instructions

1. **Scan folders**: Count files in each directory:
   - `Inbox/` — number of incoming items
   - `Needs_Action/` — number of pending items (count only non-metadata files, i.e., those not ending in `.md` OR count pairs)
   - `Done/` — number of completed items
2. **Update Quick Status** section in `Dashboard.md`:
   - `📥 Inbox Items: <count>`
   - `⚡ Pending Actions: <count>`
   - `✅ Completed: <count>`
3. **Update Recent Activity**: Add a timestamped entry for the dashboard refresh.
4. **Update System Health**: Check component statuses:
   - Filesystem Watcher: 🟢 Online / 🔴 Offline
   - PM2 Process Manager: 🟢 Running / 🔴 Stopped
5. **Update timestamp**: Set `*Last updated: <timestamp>*` at the bottom of the file.
