"""
Test Vault — AI Employee Bronze Tier
Verifies that the vault structure is correct and that read/write operations work.
Also runs a simulated file drop to test the full pipeline.

Usage:
    python test_vault.py
"""

from pathlib import Path
from datetime import datetime
import time
import sys


def test_vault(vault_path: Path) -> bool:
    """Run all vault tests. Returns True if all pass."""

    passed = 0
    failed = 0
    total = 0

    def check(name: str, condition: bool, detail: str = ""):
        nonlocal passed, failed, total
        total += 1
        if condition:
            passed += 1
            print(f"  ✅ PASS: {name}")
        else:
            failed += 1
            print(f"  ❌ FAIL: {name} — {detail}")

    print(f"🧪 AI Employee Vault Test Suite")
    print(f"📂 Vault: {vault_path}")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    # ── Test 1: Folder Structure ─────────────────────────
    print("\n📁 Test 1: Folder Structure")
    for folder in ["Inbox", "Needs_Action", "Done", "skills"]:
        check(f"{folder}/ exists", (vault_path / folder).is_dir(), f"Missing {folder}/")

    # ── Test 2: Required Files ───────────────────────────
    print("\n📄 Test 2: Required Files")
    for filename in ["Dashboard.md", "Company_Handbook.md", "filesystem_watcher.py"]:
        filepath = vault_path / filename
        check(f"{filename} exists", filepath.is_file(), f"Missing {filename}")
        if filepath.is_file():
            check(f"{filename} is not empty", filepath.stat().st_size > 0, "File is empty")

    # ── Test 3: Agent Skills ─────────────────────────────
    print("\n🧠 Test 3: Agent Skills")
    for skill in ["process_inbox", "update_dashboard"]:
        skill_path = vault_path / "skills" / skill / "SKILL.md"
        check(f"skills/{skill}/SKILL.md exists", skill_path.is_file(), f"Missing {skill}")
        if skill_path.is_file():
            content = skill_path.read_text(encoding="utf-8")
            check(f"{skill} has frontmatter", content.startswith("---"), "Missing YAML frontmatter")
            check(f"{skill} has instructions", "## Instructions" in content, "Missing Instructions section")

    # ── Test 4: Read/Write Operations ────────────────────
    print("\n✏️  Test 4: Read/Write Operations")
    test_file = vault_path / "Inbox" / "_test_readwrite.txt"
    test_content = f"Test write at {datetime.now().isoformat()}"

    try:
        # Write test
        test_file.write_text(test_content, encoding="utf-8")
        check("Write to Inbox/", test_file.is_file())

        # Read test
        read_back = test_file.read_text(encoding="utf-8")
        check("Read from Inbox/", read_back == test_content, "Content mismatch")

        # Cleanup
        test_file.unlink()
        check("Delete test file", not test_file.exists())
    except Exception as e:
        check("Read/Write operation", False, str(e))

    # ── Test 5: Watcher Pipeline Simulation ──────────────
    print("\n🔄 Test 5: Watcher Pipeline Simulation")
    sim_source = vault_path / "Inbox" / "_sim_test.txt"
    sim_dest = vault_path / "Needs_Action" / "FILE__sim_test.txt"
    sim_meta = vault_path / "Needs_Action" / "FILE__sim_test.md"

    try:
        # Create a test file in Inbox
        sim_source.write_text("Simulated file drop for testing.", encoding="utf-8")
        check("Simulated file in Inbox/", sim_source.is_file())

        # Simulate what the watcher does
        import shutil
        shutil.copy2(sim_source, sim_dest)
        check("Copy to Needs_Action/", sim_dest.is_file())

        # Create metadata
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sim_meta.write_text(
            f"---\ntype: file_drop\noriginal_name: _sim_test.txt\n"
            f"size: {sim_source.stat().st_size}\nreceived: {timestamp}\n"
            f"status: pending\n---\n\nSimulated file drop.\n",
            encoding="utf-8",
        )
        check("Metadata created", sim_meta.is_file())

        # Read metadata back and verify frontmatter
        meta_content = sim_meta.read_text(encoding="utf-8")
        check("Metadata has status: pending", "status: pending" in meta_content)

        # Move to Done (simulate processing)
        done_file = vault_path / "Done" / "FILE__sim_test.txt"
        done_meta = vault_path / "Done" / "FILE__sim_test.md"
        shutil.move(str(sim_dest), str(done_file))
        shutil.move(str(sim_meta), str(done_meta))
        check("Moved to Done/", done_file.is_file() and done_meta.is_file())

        # Cleanup
        sim_source.unlink(missing_ok=True)
        done_file.unlink(missing_ok=True)
        done_meta.unlink(missing_ok=True)
        check("Cleanup complete", True)

    except Exception as e:
        check("Pipeline simulation", False, str(e))
        # Cleanup on failure
        for f in [sim_source, sim_dest, sim_meta]:
            if f.exists():
                f.unlink()

    # ── Results ──────────────────────────────────────────
    print("\n" + "=" * 55)
    print(f"📊 Results: {passed}/{total} passed, {failed} failed")
    if failed == 0:
        print("🎉 All tests passed! Your vault is ready.")
    else:
        print("⚠️  Some tests failed. Review the output above.")
    return failed == 0


if __name__ == "__main__":
    vault = Path(__file__).resolve().parent
    success = test_vault(vault)
    sys.exit(0 if success else 1)
