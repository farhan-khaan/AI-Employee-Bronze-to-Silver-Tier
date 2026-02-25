---
name: Create Plan
description: Analyze a complex item in Needs_Action/ and generate a structured Plan.md in Plans/
---

# Create Plan Skill

## Purpose
When a task in `Needs_Action/` is too complex to handle in one step, create a
detailed `Plan.md` in `Plans/` that breaks it into a numbered checklist with
clear ownership of each step and any required approvals.

## Instructions

1. **Identify items needing a plan**: Look for Needs_Action files where:
   - The metadata `type` is `email`, `linkedin_notification`, or `file_drop` with
     significant complexity.
   - The content implies multi-step work (e.g., "invoice", "proposal", "contract").
   - Any step would require external action (email, payment, social post).

2. **Create the plan file** at `Plans/PLAN_<item_name>_<YYYYMMDD>.md`:

```yaml
---
created: <ISO timestamp>
source_file: <original Needs_Action filename>
status: in_progress
requires_approval: <true|false>
---
```

Then write the following sections:

### ## Objective
One sentence describing what needs to be accomplished.

### ## Context
Key facts extracted from the source file (sender, amounts, deadlines, etc.)

### ## Steps
A numbered checklist:
- `[ ]` steps Claude can complete autonomously (reading, summarizing, drafting)
- `[ ] ⚠️ APPROVAL REQUIRED` prefix for any step that sends an email, posts to
  social media, or processes a payment.

### ## Approval Requirements
If any steps need approval, list them here with the specific action and parameters.

3. **Do not execute the plan yet** — only create it. The `process_inbox` skill
   will execute safe steps; sensitive steps wait for the approve_action skill.

4. **Update Dashboard.md** — add a line under "Active Projects":
   `| PLAN_<name> | In Progress | High | <due date or TBD> |`

5. **Link back**: Update the source metadata file in Needs_Action/ to add:
   `plan: Plans/PLAN_<name>.md` in the frontmatter.
