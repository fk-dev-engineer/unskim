"""Run the platform-native installer against a local copy of the release ZIP."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def run(*args, env=None, cwd=None):
    return subprocess.run(args, env=env, cwd=cwd, text=True, encoding="utf-8", errors="replace",
                          capture_output=True, timeout=90)


def require_ok(result):
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows-shell", default="powershell.exe")
    parser.add_argument("--public", action="store_true", help="Run the README command against the published release")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="unskim smoke ") as tmp:
        scratch = Path(tmp)
        env = dict(os.environ, UNSKIM_INSTALL_HOME=str(scratch / "clean user home"))
        install = Path(env["UNSKIM_INSTALL_HOME"]) / ".agents" / "skills" / "unskim"
        if args.public:
            windows = os.name == "nt"
            language = "powershell" if windows else "sh"
            readme = (ROOT / "README.md").read_text(encoding="utf-8")
            command = re.search(rf"```{language}\n(.*?)\n```", readme, re.DOTALL)[1]
            native = (args.windows_shell, "-NoProfile", "-NonInteractive", "-Command") if windows else ("sh", "-c")
            require_ok(run(*native, command, env=env))
            report = json.loads(require_ok(run(sys.executable, "-B", install / "scripts" / "check_install.py")))
            assert report["skill_ready"] and report["version"] == (ROOT / "VERSION").read_text().strip()
            print("Published README command installed a healthy skill in a fresh user path.")
            return

        archive = scratch / "release.zip"
        checksum = scratch / "release.sha256"
        # Exercise the current working files, including edits since HEAD.
        sys.path.insert(0, str(ROOT))
        from scripts.check_install import REQUIRED
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for name in REQUIRED:
                source = ROOT / name
                assert source.is_file() and not source.is_symlink(), name
                bundle.write(source, "unskim/" + name)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()

        if os.name == "nt":
            command = (args.windows_shell, "-NoProfile", "-NonInteractive", "-File",
                       ROOT / "install.ps1", "-Zip", archive, "-Checksum", checksum)
        else:
            command = ("sh", ROOT / "install.sh", archive, checksum)

        checksum.write_text("0" * 64 + "\n", encoding="ascii")
        result = run(*command, env=env)
        assert result.returncode and "checksum does not match" in (result.stdout + result.stderr), (
            result.stdout + result.stderr
        )
        assert not install.exists(), "Checksum failure wrote into the test installation"

        checksum.write_text(digest + "  release.zip\n", encoding="ascii")
        require_ok(run(*command, env=env))
        checker = install / "scripts" / "check_install.py"
        report = json.loads(require_ok(run(sys.executable, "-B", checker)))
        assert report["skill_ready"] and report["version"] == (ROOT / "VERSION").read_text().strip()
        for name in REQUIRED:
            assert (install / name).read_bytes() == (ROOT / name).read_bytes(), name
        plan = require_ok(run(sys.executable, "-B", install / "scripts" / "watch.py",
                              "plan", "--observed", "metadata", "--available", "player"))
        assert json.loads(plan)["action"] == "player"
        marker = install / "keep-user-file.txt"
        marker.write_text("preserve", encoding="utf-8")
        result = run(*command, env=env)
        assert result.returncode and "already exists" in (result.stdout + result.stderr), (
            result.stdout + result.stderr
        )
        assert marker.read_text(encoding="utf-8") == "preserve"
        (install / "references" / "teaching.md").unlink()
        result = run(sys.executable, "-B", checker)
        assert result.returncode == 1
        assert "references/teaching.md" in json.loads(result.stdout)["missing_or_empty_files"]

    print("Fresh install, platform path, checker, checksum rejection and no-overwrite passed.")


if __name__ == "__main__":
    main()
