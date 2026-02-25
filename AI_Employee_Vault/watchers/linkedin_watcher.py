"""
LinkedIn Watcher — AI Employee Silver Tier
Polls LinkedIn API for new notifications/messages and creates action files.
Also watches the Approved/ folder and executes approved LinkedIn posts.

Setup:
  1. Create a LinkedIn Developer App at https://developer.linkedin.com/
  2. Get an OAuth2 access token with w_member_social scope
  3. Add LINKEDIN_ACCESS_TOKEN and LINKEDIN_PERSON_URN to .env

Required packages:
  requests python-dotenv
"""

import os
import json
from pathlib import Path

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

from base_watcher import BaseWatcher, VAULT_PATH


class LinkedInWatcher(BaseWatcher):
    """
    Polls LinkedIn API for new notifications and watches Approved/ for
    posts ready to publish.
    """

    NOTIFICATIONS_URL = "https://api.linkedin.com/v2/notifications?q=type&type=MENTION"

    def __init__(self):
        super().__init__(name="LinkedInWatcher", check_interval=300)
        self.access_token = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
        self.person_urn = os.getenv("LINKEDIN_PERSON_URN", "")
        self.approved_dir = VAULT_PATH / "Approved"
        self.done_dir = VAULT_PATH / "Done"
        self.processed_ids_file = VAULT_PATH / ".secrets" / "linkedin_processed_ids.json"
        self.processed_ids: set = self._load_processed_ids()

        if not REQUESTS_AVAILABLE:
            self.log.warning("⚠️  'requests' not installed. Run: pip install requests")

    def _load_processed_ids(self) -> set:
        if self.processed_ids_file.exists():
            return set(json.loads(self.processed_ids_file.read_text(encoding="utf-8")))
        return set()

    def _save_processed_ids(self):
        self.processed_ids_file.parent.mkdir(parents=True, exist_ok=True)
        self.processed_ids_file.write_text(
            json.dumps(list(self.processed_ids)), encoding="utf-8"
        )

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "X-Restli-Protocol-Version": "2.0.0",
            "Content-Type": "application/json",
        }

    def check_for_updates(self) -> list:
        """Check for new LinkedIn notifications and approved posts to publish."""
        # Always check Approved/ for posts to publish
        self._process_approved_posts()

        if self.dry_run:
            self.log.info("[DRY RUN] Would poll LinkedIn notifications API.")
            return []

        if not REQUESTS_AVAILABLE or not self.access_token:
            self.log.warning("⚠️  LinkedIn token not set. Set LINKEDIN_ACCESS_TOKEN in .env")
            return []

        try:
            resp = requests.get(self.NOTIFICATIONS_URL, headers=self._headers(), timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                notifications = data.get("elements", [])
                return [n for n in notifications if n.get("entityUrn") not in self.processed_ids]
            else:
                self.log.warning(f"⚠️  LinkedIn API {resp.status_code}: {resp.text[:200]}")
                return []
        except Exception as e:
            self.log.error(f"❌ LinkedIn API error: {e}")
            return []

    def create_action_file(self, notification: dict) -> Path:
        """Write LINKEDIN_<id>.md to Needs_Action/."""
        notif_id = notification.get("entityUrn", self.now().replace(" ", "_"))
        notif_type = notification.get("notificationType", "UNKNOWN")
        actor = notification.get("actor", {}).get("miniProfile", {}).get("firstName", "Unknown")

        content = (
            f"---\n"
            f"type: linkedin_notification\n"
            f"source: linkedin\n"
            f"notification_type: {notif_type}\n"
            f"from: \"{actor}\"\n"
            f"received: {self.now()}\n"
            f"status: pending\n"
            f"---\n\n"
            f"## LinkedIn Notification\n"
            f"- Type: {notif_type}\n"
            f"- From: {actor}\n\n"
            f"## Suggested Actions\n"
            f"- [ ] Review notification\n"
            f"- [ ] Respond if needed\n"
        )

        self.processed_ids.add(notif_id)
        self._save_processed_ids()
        return self.write_action_file(f"LINKEDIN_{notif_id[:30]}.md", content)

    # ── LinkedIn Post Publishing ──────────────────────────────────────

    def _process_approved_posts(self):
        """Watch Approved/ for LinkedIn post files and publish them."""
        self.approved_dir.mkdir(parents=True, exist_ok=True)
        for filepath in self.approved_dir.glob("LINKEDIN_POST_*.md"):
            self._publish_post(filepath)

    def _publish_post(self, filepath: Path):
        """Read an approved post file, publish to LinkedIn, move to Done/."""
        try:
            text = filepath.read_text(encoding="utf-8")
            # Extract post body (content after frontmatter)
            parts = text.split("---\n", 2)
            post_body = parts[2].strip() if len(parts) >= 3 else text.strip()

            if self.dry_run:
                self.log.info(f"[DRY RUN] Would post to LinkedIn:\n{post_body[:200]}")
            else:
                self._call_linkedin_share_api(post_body)

            # Move to Done/
            done_path = self.done_dir / filepath.name
            filepath.rename(done_path)
            self.log.info(f"✅ Post processed → Done/{filepath.name}")
        except Exception as e:
            self.log.error(f"❌ Failed to publish post {filepath.name}: {e}")

    def _call_linkedin_share_api(self, text: str):
        """Call LinkedIn UGC Posts API to publish a post."""
        if not REQUESTS_AVAILABLE or not self.access_token or not self.person_urn:
            self.log.error("❌ LinkedIn credentials missing. Set .env values.")
            return

        payload = {
            "author": self.person_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
        }

        resp = requests.post(
            "https://api.linkedin.com/v2/ugcPosts",
            headers=self._headers(),
            json=payload,
            timeout=15,
        )
        if resp.status_code in (200, 201):
            self.log.info("✅ LinkedIn post published successfully!")
        else:
            self.log.error(f"❌ LinkedIn post failed {resp.status_code}: {resp.text[:300]}")


if __name__ == "__main__":
    watcher = LinkedInWatcher()
    watcher.run()
