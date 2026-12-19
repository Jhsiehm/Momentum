"""Install or remove the per-login macOS wake-up for the opt-in local research ledger."""
import argparse
import os
from pathlib import Path
import plistlib
import subprocess
import sys

LABEL = "org.momentum.bill-freeze-v1"
ROOT = Path(__file__).resolve().parents[1]
AGENT = Path.home() / "Library/LaunchAgents" / (LABEL + ".plist")


def configuration():
    return {"Label": LABEL, "WorkingDirectory": str(ROOT),
            "ProgramArguments": ["/usr/bin/python3", "-B", "-m", "engine.bill_freeze", "due"],
            "RunAtLoad": True, "StartInterval": 300, "ProcessType": "Background",
            "StandardErrorPath": str(ROOT / "data/bill-freeze/launch-error.log")}


def manage(remove=False):
    if sys.platform != "darwin":
        raise SystemExit("The optional login worker requires macOS. The server also runs due scans.")
    domain = f"gui/{os.getuid()}"
    service = f"{domain}/{LABEL}"
    config = configuration()
    if AGENT.is_symlink() or (AGENT.exists() and plistlib.loads(AGENT.read_bytes()) != config):
        raise SystemExit("Different launch configuration at the same path. No changes made.")
    loaded = subprocess.run(["launchctl", "print", service], capture_output=True).returncode == 0
    if loaded and not AGENT.exists():
        raise SystemExit("Conflicting loaded service. No changes made.")
    if remove:
        if loaded:
            subprocess.run(["launchctl", "bootout", service], check=True)
        AGENT.unlink(missing_ok=True)
        return
    if not (ROOT / "data/bill-freeze/v1.sqlite").is_file():
        raise SystemExit("Enable the local ledger with python3 -m engine.bill_freeze enable first.")
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    if not AGENT.exists():
        with AGENT.open("xb") as stream:
            plistlib.dump(config, stream)
    if not loaded:
        subprocess.run(["launchctl", "bootstrap", domain, str(AGENT)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uninstall", action="store_true", help="Keep the ledger and server scheduling")
    manage(parser.parse_args().uninstall)
