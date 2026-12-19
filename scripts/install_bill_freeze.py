"""Install or remove the per-login macOS wake-up for the opt-in local research ledger."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import plistlib
import subprocess
import sys

LABEL = "org.momentum.bill-freeze-v1"
ROOT = Path(__file__).resolve().parents[1]
INSTANCE = sha256(os.fsencode(ROOT)).hexdigest()[:12]
HOME = Path.home() / "Library/Application Support/Momentum" / f"bill-freeze-v1-{INSTANCE}"
AGENT = Path.home() / "Library/LaunchAgents" / (LABEL + ".plist")


def configuration():
    return {"Label": LABEL, "WorkingDirectory": str(HOME),
            "ProgramArguments": ["/usr/bin/python3", "-B", "-m", "engine.bill_freeze", "due"],
            "RunAtLoad": True, "StartInterval": 300, "ProcessType": "Background",
            "StandardErrorPath": str(HOME / "data/bill-freeze/launch-error.log")}


def stage_runtime(root, home):
    """One pinned stdlib runtime and one ledger. No checkout access from launchd."""
    import fcntl
    from engine import bill_freeze as freeze
    from engine.forecast_ledger import require

    local = root / "data/bill-freeze"
    shared = home / "data/bill-freeze"
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    files = [*freeze.implementation(), "engine/__init__.py",
             str(freeze.BASE.relative_to(freeze.ROOT)), str(freeze.MODEL.relative_to(freeze.ROOT))]
    for name in files:
        target = home / name
        expected = (root / name).read_bytes()
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(expected)
        require(target.read_bytes() == expected, "Conflicting installed runtime. No overwrite.")
    require(local.is_dir(), "Missing local ledger")
    with (local / "v1.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = freeze.inspect(local / "v1.sqlite", deep=True)
        require(state["integrity"] == "verified", "Invalid ledger")
        if local.is_symlink():
            require(local.resolve() == shared.resolve(), "Unrecognized ledger location")
            return
        require(not shared.exists() and not shared.is_symlink(), "Existing runtime ledger")
        require({f.name for f in local.iterdir()} <= {"v1.sqlite", "v1.lock", "launch-error.log"},
                "Unexpected files in research ledger directory")
        shared.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # A same-volume rename preserves the DB inode. Restore the directory on link failure.
        local.rename(shared)
        try:
            local.symlink_to(shared, target_is_directory=True)
            require(freeze.inspect(local / "v1.sqlite", deep=True) == state, "Ledger changed")
        except BaseException:
            if local.is_symlink():
                local.unlink()
            shared.rename(local)
            raise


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
    stage_runtime(ROOT, HOME)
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
