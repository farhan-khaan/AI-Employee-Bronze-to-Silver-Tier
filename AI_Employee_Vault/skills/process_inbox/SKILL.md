---
name: Process Inbox
description: Process pending items in Needs_Action/ following Company Handbook rules
---

# Process Inbox Skill

## Instructions

1. **Scan** the `Needs_Action/` directory for all pending files.
2. **Read metadata**: For each `.md` file, parse the YAML frontmatter to get:
   - `type` — the kind of item (e.g., `file_drop`)
   - `status` — should be `pending`
   - `original_name` — the original filename
   - `size` — file size in bytes
   - `received` — timestamp when the file was received
3. **Apply Company Handbook rules**:
   - If the file mentions a payment > $500 → create `HUMAN_REVIEW_<filename>.md` in `Needs_Action/` and **do not process**.
   - If the file contains "URGENT" or "ASAP" → prioritize it.
   - Never delete files — only move or copy.
4. **Process each item**:
   - Read the content of the associated file (e.g., `FILE_example.txt`).
   - Summarize its content.
   - Update the metadata `.md` file: change `status: pending` → `status: done`.
   - Add a processing summary to the metadata file.
5. **Move to Done/**:
   - Move both the original file and its updated metadata to the `Done/` directory.
6. **Update Dashboard.md**:
   - Add a log entry under "Recent Activity" with timestamp and summary.
   - Update the counts (Inbox Items, Pending Actions, Completed).
7. **Report**: List all items processed, any flagged for review, and any errors.
