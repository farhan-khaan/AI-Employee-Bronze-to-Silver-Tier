"""
Approval Watcher — AI Employee Silver Tier
Completes the Human-in-the-Loop (HITL) flow:

  Pending_Approval/*  →  Human moves to Approved/
                     →  This script detects the file
                     →  Reads action type from frontmatter
                     →  Dispatches to the right executor
                     →  Moves to Done/ with result

Dispatchers:
  - send_email      → Gmail SMTP
  - linkedin_post   → LinkedIn UGC Posts API
  - (extensible for more action types)

Usage:
  Run standalone: python watchers/approval_watcher.py
  Or manage via PM2: add entry to ecosystem.config.js
"""

import os
import sys
import time
import logging
import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from datetime import datetime

# ── Allow running from vault root or watchers/ dir ───────────────────
WATCHERS_DIR = Path(__file__).resolve().parent
VAULT_PATH = WATCHERS_DIR.parent

try:
    from dotenv import load_dotenv
    load_dotenv(VAULT_PATH / ".env")
except ImportError:
    pass  # python-dotenv not installed yet

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# ── Logging ──────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] ApprovalWatcher — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("ApprovalWatcher")

# ── Paths ────────────────────────────────────────────────────────────
APPROVED_DIR   = VAULT_PATH / "Approved"
REJECTED_DIR   = VAULT_PATH / "Rejected"
DONE_DIR       = VAULT_PATH / "Done"
LOGS_DIR       = VAULT_PATH / "Logs"
NEEDS_ACTION   = VAULT_PATH / "Needs_Action"

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"
POLL_INTERVAL = 15  # seconds


def ensure_dirs():
    for d in [APPROVED_DIR, REJECTED_DIR, DONE_DIR, LOGS_DIR, NEEDS_ACTION]:
        d.mkdir(parents=True, exist_ok=True)


# ── Frontmatter parser ───────────────────────────────────────────────
def parse_frontmatter(text: str) -> dict:
    """Extract YAML frontmatter as a simple key:value dict."""
    meta = {}
    if not text.startswith("---"):
        return meta
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return meta
    for line in parts[1].splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip().strip('"')
    return meta


def get_body(text: str) -> str:
    """Return content after the frontmatter block."""
    parts = text.split("---\n", 2)
    return parts[2].strip() if len(parts) >= 3 else text.strip()


# ── Action Logger ────────────────────────────────────────────────────
def log_action(entry: dict):
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = LOGS_DIR / f"{today}.json"
    existing = json.loads(log_file.read_text(encoding="utf-8")) if log_file.exists() else []
    existing.append({"timestamp": datetime.now().isoformat(), **entry})
    log_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")



# ── Dispatchers ──────────────────────────────────────────────────────
def dispatch_send_email(meta: dict, body: str, filename: str) -> str:
    """Send an email via Gmail SMTP."""
    to      = meta.get("to", "")
    subject = meta.get("subject", "(no subject)")

    log_action({"action_type": "email_send", "to": to, "subject": subject, "dry_run": DRY_RUN})

    if DRY_RUN:
        log.info(f"[DRY RUN] Would send email → {to} | Subject: {subject}")
        return "DRY_RUN: email not sent"

    smtp_user = os.getenv("GMAIL_SMTP_USER", "")
    smtp_pass = os.getenv("GMAIL_SMTP_APP_PASSWORD", "")

    if not smtp_user or not smtp_pass:
        msg = "❌ GMAIL_SMTP_USER or GMAIL_SMTP_APP_PASSWORD not set in .env"
        log.error(msg)
        return msg

    try:
        msg = MIMEMultipart()
        msg["From"]    = smtp_user
        msg["To"]      = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, to, msg.as_string())

        log.info(f"✅ Email sent to {to}")
        log_action({"action_type": "email_sent", "to": to, "subject": subject, "result": "success"})
        return f"✅ Email sent to {to}"
    except Exception as e:
        log.error(f"❌ Email send failed: {e}")
        log_action({"action_type": "email_send_error", "to": to, "error": str(e)})
        return f"❌ Failed: {e}"


def dispatch_linkedin_post(meta: dict, body: str, filename: str) -> str:
    """Post to LinkedIn via UGC Posts API."""
    token      = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
    person_urn = os.getenv("LINKEDIN_PERSON_URN", "")

    log_action({"action_type": "linkedin_post", "dry_run": DRY_RUN})

    if DRY_RUN:
        log.info(f"[DRY RUN] Would post to LinkedIn:\n{body[:200]}")
        return "DRY_RUN: post not published"

    if not REQUESTS_AVAILABLE:
        return "❌ 'requests' package not installed"

    if not token or not person_urn:
        return "❌ LINKEDIN_ACCESS_TOKEN or LINKEDIN_PERSON_URN not set in .env"

    payload = {
        "author": person_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": body},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post("https://api.linkedin.com/v2/ugcPosts", headers=headers, json=payload, timeout=15)
        if resp.status_code in (200, 201):
            log.info("✅ LinkedIn post published!")
            log_action({"action_type": "linkedin_post_success"})
            return "✅ LinkedIn post published"
        else:
            msg = f"❌ LinkedIn API {resp.status_code}: {resp.text[:200]}"
            log.error(msg)
            return msg
    except Exception as e:
        log.error(f"❌ LinkedIn post error: {e}")
        return f"❌ Failed: {e}"


# ── Dispatcher map ───────────────────────────────────────────────────
DISPATCHERS = {
    "send_email":     dispatch_send_email,
    "linkedin_post":  dispatch_linkedin_post,
}


# ── Process a single approved file ───────────────────────────────────
def process_approved_file(filepath: Path):
    text    = filepath.read_text(encoding="utf-8")
    meta    = parse_frontmatter(text)
    body    = get_body(text)
    action  = meta.get("action", "unknown")

    log.info(f"🔔 Processing approved: {filepath.name} (action={action})")

    dispatcher = DISPATCHERS.get(action)
    if dispatcher is None:
        result = f"⚠️ No dispatcher for action type '{action}'"
        log.warning(result)
    else:
        result = dispatcher(meta, body, filepath.name)

    # Append result to file and move to Done/
    updated = text.rstrip() + f"\n\n## Execution Result\n{result}\n\nExecuted: {datetime.now().isoformat()}\n"
    done_path = DONE_DIR / filepath.name
    done_path.write_text(updated, encoding="utf-8")
    filepath.unlink()
    log.info(f"✅ Moved to Done/: {filepath.name}")


# ── Main polling loop ─────────────────────────────────────────────────
def run():
    ensure_dirs()
    mode = "[DRY RUN] " if DRY_RUN else ""
    log.info(f"🚀 {mode}Approval Watcher started (polling every {POLL_INTERVAL}s)")

    while True:
        try:
            approved_files = list(APPROVED_DIR.glob("*.md"))
            if approved_files:
                log.info(f"📋 Found {len(approved_files)} approved item(s)")
                for filepath in approved_files:
                    process_approved_file(filepath)
            else:
                log.debug("No approved items.")
        except Exception as e:
            log.error(f"❌ Error in approval loop: {e}", exc_info=True)
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    run()
