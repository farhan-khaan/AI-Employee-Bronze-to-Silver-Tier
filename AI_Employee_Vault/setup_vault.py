"""
Setup Vault — AI Employee Silver Tier
Creates the required folder structure and validates the vault.
Run once to initialize, or anytime to verify structure integrity.

Usage:
    python setup_vault.py
"""

from pathlib import Path
import sys
from datetime import datetime


def setup_vault(vault_path: Path) -> None:
    """Create the required vault folder structure."""

    directories = [
        # Bronze
        vault_path / "Inbox",
        vault_path / "Needs_Action",
        vault_path / "Done",
        vault_path / "skills" / "process_inbox",
        vault_path / "skills" / "update_dashboard",
        # Silver
        vault_path / "skills" / "create_plan",
        vault_path / "skills" / "post_linkedin",
        vault_path / "skills" / "approve_action",
        vault_path / "Pending_Approval",
        vault_path / "Approved",
        vault_path / "Rejected",
        vault_path / "Plans",
        vault_path / "Briefings",
        vault_path / "Logs",
        vault_path / "watchers",
        vault_path / "mcp_servers" / "email_mcp",
        vault_path / "scheduling",
        vault_path / ".secrets",
    ]

    print(f"🗂️  Vault path: {vault_path}")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 55)

    created = 0
    for folder in directories:
        if not folder.exists():
            folder.mkdir(parents=True, exist_ok=True)
            print(f"  ✅ Created: {folder.relative_to(vault_path)}")
            created += 1
        else:
            print(f"  ✔️  Exists:  {folder.relative_to(vault_path)}")

    # Required files
    required_files = {
        "Dashboard.md": "# AI Employee Dashboard\n\n*Run the AI Employee to populate this file.*\n",
        "Company_Handbook.md": "# Company Handbook\n\n*Add your rules of engagement here.*\n",
        ".env.example": "DRY_RUN=true\nGMAIL_SMTP_USER=\nGMAIL_SMTP_APP_PASSWORD=\nLINKEDIN_ACCESS_TOKEN=\nLINKEDIN_PERSON_URN=\n",
    }

    for filename, default_content in required_files.items():
        filepath = vault_path / filename
        if not filepath.exists():
            filepath.write_text(default_content, encoding="utf-8")
            print(f"  ✅ Created: {filename}")
            created += 1
        else:
            print(f"  ✔️  Exists:  {filename} ({filepath.stat().st_size} bytes)")

    print("-" * 55)
    if created == 0:
        print("✅ Vault structure is complete. No changes needed.")
    else:
        print(f"✅ Created {created} new item(s). Vault is ready.")

    # Summary
    print("\n📊 Vault Summary:")
    for folder in ["Inbox", "Needs_Action", "Done", "Pending_Approval", "Approved", "Plans", "Logs"]:
        folder_path = vault_path / folder
        count = len(list(folder_path.iterdir())) if folder_path.exists() else 0
        print(f"   {folder}/: {count} file(s)")


if __name__ == "__main__":
    vault = Path(__file__).resolve().parent
    setup_vault(vault)
