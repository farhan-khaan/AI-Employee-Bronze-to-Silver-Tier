---
name: Approve Action
description: Handle the Human-in-the-Loop approval workflow for sensitive AI actions
---

# Approve Action Skill

## Purpose
When Claude detects a sensitive action (payment > $500, sending emails to new
contacts, posting to social media, file deletion), it must NOT act directly.
Instead, it creates an approval request file and waits for human sign-off.

## Sensitive Action Triggers (from Company Handbook)
| Trigger | Threshold |
|---------|-----------|
| Payments | > $500, or any new payee |
| Email sends | To unknown/new contacts |
| LinkedIn posts | Before first publish |
| File deletion | Always |
| External API writes | Always |

## Creating an Approval Request

When a sensitive action is needed, create a file at:
`Pending_Approval/<ACTION_TYPE>_<description>_<YYYYMMDD>.md`

Use this exact structure:

```yaml
---
type: approval_request
action: <payment | send_email | linkedin_post | file_delete | api_write>
created: <ISO timestamp>
expires: <24 hours later>
status: pending
---
```

Then include these sections:

### ## Action Summary
Plain-English description: "Send an email to client@example.com with subject..."

### ## Parameters
| Field | Value |
|-------|-------|
| Action | send_email |
| To | client@example.com |
| Subject | January Invoice — $1,500 |
| Amount (if payment) | $1,500 |
| Recipient (if payment) | Client A — Bank XXXX1234 |

### ## Risk Assessment
- **Category**: Medium / High
- **Reversible**: Yes / No
- **Reason for flag**: New contact / Amount exceeds threshold / External post

### ## To APPROVE
Move this file into the `Approved/` folder.
The system will execute the action automatically.

### ## To REJECT
Move this file into the `Rejected/` folder.
No action will be taken.

### ## Expiry
If not acted on within 24 hours, this request expires.
Claude will create a new `ESCALATION_<name>.md` in `Needs_Action/`.

## After Creating the Approval Request

1. Update Dashboard.md under "Recent Activity":
   `[<timestamp>] ⚠️ Approval required: <action summary>`

2. Update the source Needs_Action file's frontmatter:
   `status: awaiting_approval`
   `approval_file: Pending_Approval/<filename>`

3. **Do not take further action on this item** until the approval file moves.
