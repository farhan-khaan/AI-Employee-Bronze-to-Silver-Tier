"""
Gmail Watcher — AI Employee Silver Tier
Polls Gmail API for unread important emails and creates action files.

Setup:
  1. Enable Gmail API in Google Cloud Console
  2. Download OAuth2 credentials.json → .secrets/gmail_credentials.json
  3. Run this script once to complete OAuth flow (token saved automatically)
  4. After first auth, script runs headlessly via PM2.

Required packages (add to requirements.txt):
  google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client python-dotenv
"""

import json
import sys
from pathlib import Path
from datetime import datetime

from base_watcher import BaseWatcher, VAULT_PATH

# ── Google Auth imports (graceful fallback if not installed) ──────────
try:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GOOGLE_LIBS_AVAILABLE = True
except ImportError:
    GOOGLE_LIBS_AVAILABLE = False

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


class GmailWatcher(BaseWatcher):
    """Polls Gmail for unread important emails and writes action files."""

    def __init__(self):
        super().__init__(name="GmailWatcher", check_interval=120)
        self.credentials_path = VAULT_PATH / ".secrets" / "gmail_credentials.json"
        self.token_path = VAULT_PATH / ".secrets" / "gmail_token.json"
        self.processed_ids_file = VAULT_PATH / ".secrets" / "gmail_processed_ids.json"
        self.processed_ids: set = self._load_processed_ids()
        self.service = None

        if not GOOGLE_LIBS_AVAILABLE:
            self.log.warning(
                "⚠️  Google API libraries not installed. "
                "Run: pip install google-auth google-auth-oauthlib google-api-python-client"
            )

    def _load_processed_ids(self) -> set:
        if self.processed_ids_file.exists():
            return set(json.loads(self.processed_ids_file.read_text(encoding="utf-8")))
        return set()

    def _save_processed_ids(self):
        self.processed_ids_file.parent.mkdir(parents=True, exist_ok=True)
        self.processed_ids_file.write_text(
            json.dumps(list(self.processed_ids)), encoding="utf-8"
        )

    def _authenticate(self):
        """OAuth2 flow — runs interactively on first launch, then uses cached token."""
        if not GOOGLE_LIBS_AVAILABLE:
            return None
        if not self.credentials_path.exists():
            self.log.error(
                f"❌ Gmail credentials not found at: {self.credentials_path}\n"
                "   Download from Google Cloud Console and place there."
            )
            return None

        creds = None
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES
                )
                creds = flow.run_local_server(port=0)
            self.token_path.parent.mkdir(parents=True, exist_ok=True)
            self.token_path.write_text(creds.to_json(), encoding="utf-8")

        return build("gmail", "v1", credentials=creds)

    def check_for_updates(self) -> list:
        if self.dry_run:
            self.log.info("[DRY RUN] Would poll Gmail for unread important emails.")
            return []

        if not GOOGLE_LIBS_AVAILABLE:
            return []

        if self.service is None:
            self.service = self._authenticate()
        if self.service is None:
            return []

        try:
            results = self.service.users().messages().list(
                userId="me", q="is:unread is:important"
            ).execute()
            messages = results.get("messages", [])
            return [m for m in messages if m["id"] not in self.processed_ids]
        except Exception as e:
            self.log.error(f"❌ Gmail API error: {e}")
            return []

    def create_action_file(self, message: dict) -> Path:
        """Fetch message details and write EMAIL_<id>.md to Needs_Action/."""
        msg_id = message["id"]

        try:
            msg = self.service.users().messages().get(
                userId="me", id=msg_id
            ).execute()
            headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
        except Exception as e:
            self.log.error(f"❌ Could not fetch message {msg_id}: {e}")
            return None

        sender = headers.get("From", "Unknown")
        subject = headers.get("Subject", "No Subject")
        snippet = msg.get("snippet", "")

        content = (
            f"---\n"
            f"type: email\n"
            f"source: gmail\n"
            f"from: \"{sender}\"\n"
            f"subject: \"{subject}\"\n"
            f"received: {self.now()}\n"
            f"priority: high\n"
            f"status: pending\n"
            f"---\n\n"
            f"## Email Preview\n{snippet}\n\n"
            f"## Suggested Actions\n"
            f"- [ ] Read full email\n"
            f"- [ ] Draft a reply\n"
            f"- [ ] Archive after processing\n"
        )

        self.processed_ids.add(msg_id)
        self._save_processed_ids()
        return self.write_action_file(f"EMAIL_{msg_id}.md", content)


if __name__ == "__main__":
    watcher = GmailWatcher()
    watcher.run()
