"""
Base Watcher — AI Employee Silver Tier
Abstract base class for all watcher scripts.
Provides the common run loop, logging, and folder setup.
"""

import time
import logging
import os
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# ── Logging ──────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

VAULT_PATH = Path(__file__).resolve().parents[1]


class BaseWatcher(ABC):
    """Abstract base class for all AI Employee watchers."""

    def __init__(self, name: str, check_interval: int = 120):
        self.name = name
        self.check_interval = check_interval
        self.vault_path = VAULT_PATH
        self.needs_action = VAULT_PATH / "Needs_Action"
        self.done = VAULT_PATH / "Done"
        self.dry_run = os.getenv("DRY_RUN", "true").lower() == "true"
        self.log = logging.getLogger(name)
        self._ensure_dirs()

    def _ensure_dirs(self):
        for folder in [self.needs_action, self.done]:
            folder.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def check_for_updates(self) -> list:
        """Return list of new items to process."""
        pass

    @abstractmethod
    def create_action_file(self, item: dict) -> Path:
        """Create a .md file in Needs_Action/ for the given item."""
        pass

    def write_action_file(self, filename: str, content: str) -> Path:
        """Helper to write a file to Needs_Action/."""
        filepath = self.needs_action / filename
        filepath.write_text(content, encoding="utf-8")
        self.log.info(f"📋 Created action file: {filename}")
        return filepath

    def now(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def run(self):
        mode = "[DRY RUN] " if self.dry_run else ""
        self.log.info(f"🚀 {mode}Starting {self.name} (interval: {self.check_interval}s)")
        while True:
            try:
                items = self.check_for_updates()
                if items:
                    self.log.info(f"🔔 Found {len(items)} new item(s)")
                    for item in items:
                        self.create_action_file(item)
                else:
                    self.log.debug("No new items.")
            except Exception as e:
                self.log.error(f"❌ Error in check loop: {e}", exc_info=True)
            time.sleep(self.check_interval)
