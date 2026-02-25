"""
Filesystem Watcher — AI Employee Bronze Tier
Monitors the Inbox/ folder for new files and copies them to Needs_Action/
with metadata. Designed to run persistently under PM2.
"""

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil
import time
import logging
from datetime import datetime

# ── Logging ──────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("filesystem_watcher")

# ── Resolve vault path from script location ──────────────────────────
# This ensures PM2 (or any launcher) finds the right directories
# regardless of the working directory it starts from.
VAULT_PATH = Path(__file__).resolve().parent


class DropFolderHandler(FileSystemEventHandler):
    """Watches for new files and copies them to Needs_Action/ with metadata."""

    def __init__(self, vault_path: Path):
        self.needs_action = vault_path / "Needs_Action"

    def on_created(self, event):
        if event.is_directory:
            return
        source = Path(event.src_path)
        # Skip hidden/temp files
        if source.name.startswith(".") or source.name.startswith("~"):
            return
        dest = self.needs_action / f"FILE_{source.name}"
        try:
            shutil.copy2(source, dest)
            self.create_metadata(source, dest)
            log.info(f"✅ Processed: {source.name} → Needs_Action/")
        except Exception as e:
            log.error(f"❌ Failed to process {source.name}: {e}")

    def create_metadata(self, source: Path, dest: Path):
        meta_path = dest.with_suffix(".md")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        meta_path.write_text(
            f"---\n"
            f"type: file_drop\n"
            f"original_name: {source.name}\n"
            f"size: {source.stat().st_size}\n"
            f"received: {timestamp}\n"
            f"status: pending\n"
            f"---\n\n"
            f"New file dropped for processing.\n"
        )


if __name__ == "__main__":
    drop_path = VAULT_PATH / "Inbox"
    needs_action_path = VAULT_PATH / "Needs_Action"
    done_path = VAULT_PATH / "Done"

    # Ensure all required directories exist
    for folder in [drop_path, needs_action_path, done_path]:
        folder.mkdir(parents=True, exist_ok=True)

    log.info(f"🗂️  Vault path  : {VAULT_PATH}")
    log.info(f"📥 Monitoring  : {drop_path}")
    log.info(f"⚡ Action queue: {needs_action_path}")
    log.info(f"✅ Done folder : {done_path}")
    log.info("Filesystem watcher is running. Press Ctrl+C to stop.")

    event_handler = DropFolderHandler(VAULT_PATH)
    observer = Observer()
    observer.schedule(event_handler, str(drop_path), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Shutting down watcher...")
        observer.stop()
    observer.join()
    log.info("Watcher stopped.")