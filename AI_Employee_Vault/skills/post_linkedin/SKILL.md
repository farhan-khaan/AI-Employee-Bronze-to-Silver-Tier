---
name: Post LinkedIn
description: Draft a professional LinkedIn post and route it through the HITL approval workflow before publishing
---

# Post LinkedIn Skill

## Purpose
Generate a compelling LinkedIn post that promotes the business based on context
from `Business_Goals.md` or a provided draft, then route it for human approval
before the LinkedIn Watcher publishes it.

## Instructions

1. **Gather context** by reading:
   - `Business_Goals.md` — current goals, metrics, and active projects
   - Any input file or Plan referencing a LinkedIn post request

2. **Draft the LinkedIn post** following these rules:
   - **Tone**: Professional, insightful, and value-driven (not salesy)
   - **Length**: 150–300 words (optimal LinkedIn engagement range)
   - **Structure**:
     - Hook line (first line — must stop the scroll)
     - 2–3 short paragraphs of value/insight
     - Call-to-action (e.g., "What do you think? Drop a comment below.")
     - 3–5 relevant hashtags on the last line
   - **Do NOT** include: personal opinions on politics, confidential financials,
     client names without permission, or pricing details.

3. **Create an approval request file** at:
   `Pending_Approval/LINKEDIN_POST_<topic>_<YYYYMMDD>.md`

```yaml
---
type: approval_request
action: linkedin_post
created: <ISO timestamp>
expires: <24 hours from creation>
status: pending
---
```

Then write:

### ## Proposed Post Content

<the full post text>

### ## Reasoning
Why this post is relevant right now (ties to business goals).

### ## To Approve
Move this file to `Approved/` folder.

### ## To Reject
Move this file to `Rejected/` folder.

4. **Update Dashboard.md** — add to Recent Activity:
   `[<timestamp>] 🔗 LinkedIn post drafted → Pending_Approval/`

5. **Do NOT post directly** — only the LinkedIn Watcher (after finding the file
   in `Approved/`) calls the LinkedIn API.
