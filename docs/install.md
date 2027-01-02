# Install, update and troubleshoot

## Choose a starting point

| Goal | What you need |
| --- | --- |
| Explain supplied text | A compatible agent that can read the skill |
| Interpret screenshots or watch an attachment | A host that can inspect the relevant image, audio or video formats |
| Inspect a public video link | A permitted native media integration, interactive player or matched transcript. A text reader alone often falls short. |
| Classify links and run diagnostics | Python 3.9+ with its standard library |
| Extract frames from trusted local video | Python plus [FFmpeg and FFprobe](https://ffmpeg.org/download.html) on PATH |
| Transcribe locally | The local video tools, optional Python packages and a local model directory |

Use a supported Python release for new installations. Python 3.12 is a good starting point for optional packages. The Python examples below use a POSIX shell unless labeled Windows. On Windows use PowerShell and substitute `py -3` for `python3`, or use `python` if that is how Python is installed. Check [actual platform coverage](testing.md) before relying on portability.

## Install the skill

Use the [one-command installers or Codex prompt](../README.md#quick-start) for personal installation. These are the expected paths.

| System | Personal Codex skill path |
| --- | --- |
| macOS or Linux | `$HOME/.agents/skills/unskim` |
| Windows | `%USERPROFILE%\.agents\skills\unskim` (PowerShell uses `$HOME`) |

A compatible host must be able to discover a local skill in that location. The installers create the skill folder only. They use no administrator permission and do not install Python, FFmpeg, models, or other software. Browser-only chat sessions may lack local skill discovery. WSL has its own Linux home directory. The Windows installer runs natively and requires no WSL.

### Review or install manually

On the [release page](https://github.com/fk-dev-engineer/unskim/releases/tag/v2.0.1), you can review the installers and download the ZIP and its checksum. The checksum helps detect a changed or incomplete download. Use the official GitHub repository as the trusted source. A checksum from the same source is not a publisher signature. If your organization blocks script execution, leave the policy in place and use the manual file copy below.

Verify the ZIP with `shasum -a 256 -c Unskim-2.0.1.zip.sha256` on macOS (or `sha256sum -c Unskim-2.0.1.zip.sha256` on Linux). On Windows run `Get-FileHash .\Unskim-2.0.1.zip -Algorithm SHA256` and compare the hash with the value in the downloaded checksum file.

Extract the release and open a terminal in the folder containing `SKILL.md`. For a personal Codex installation, run the following once. The final `mkdir` deliberately stops the copy if the destination exists. These commands copy the runtime files only. Keep the release folder for tests and examples.

```sh
skill_dir="$HOME/.agents/skills/unskim"
mkdir -p "$HOME/.agents/skills" &&
  mkdir "$skill_dir" &&
  cp -R SKILL.md agents scripts references VERSION LICENSE requirements*.txt "$skill_dir/"
```

On Windows, extract the verified ZIP. In the extracted folder containing `SKILL.md`, run the following in PowerShell, or copy the same files using File Explorer.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $skill = Join-Path $HOME '.agents/skills/unskim'
    if (Get-Item -Force -LiteralPath $skill -ErrorAction SilentlyContinue) { throw 'Unskim is already installed.' }
    $null = New-Item -ItemType Directory -Force -Path (Split-Path -Parent $skill)
    $null = New-Item -ItemType Directory -Path $skill
    Copy-Item -Recurse -Path SKILL.md,agents,scripts,references,VERSION,LICENSE,requirements.txt,requirements-transcription.txt -Destination $skill
}
```

For a project-scoped installation, create `.agents/skills/unskim` under the desired project and place the same files inside it. A file manager works too. Check that `unskim/SKILL.md` sits directly under the new folder. Install one copy per scope to avoid duplicate matches. See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).

Start a new session. In Codex CLI, use the skill picker or type `$unskim`. If it is missing, restart the client. Ask the captions question in the [quick start](../README.md). The expected correction is 25%, with an explicit limit on what the captions prove.

## Test the current source checkout

The fixed v2.0.1 release predates the acquisition adapters on main. Until a newer release is published, testers can download the source ZIP using GitHub's **Code → Download ZIP** on the repository's main branch, or clone the public repository using Git. Verify the repository owner and branch before extracting. Use the manual runtime-file copy above; first back up any existing installed skill outside skill search paths, and start a fresh session. Never overwrite custom files or credentials. Unlike a release package, a source checkout is a development snapshot and may change.

Try a public educational link in a fresh session with a compatible interactive browser. Ask the host to identify which capabilities are enabled and actually attempt the public player or visible transcript. If the checker reports skill-ready but the host has only a file-video connector, the installation can be healthy while link access is still unavailable. The development `link-check` command reports candidate routes without making any network requests.

## Check the installed skill

Run `python3 ~/.agents/skills/unskim/scripts/check_install.py` on macOS or Linux, or `py -3 "$HOME/.agents/skills/unskim/scripts/check_install.py"` on Windows. A healthy copy reports `skill_ready: true`. An invalid skill returns a nonzero exit with missing files or inconsistent metadata. Optional tools can be absent. Use `--model <folder>` to check for local Whisper model files.

The checker reports executable and Python module discovery and checks file presence. It does not start Codex, decode a video, run a speech model, or test platform access. If you do not have Python, confirm the installer succeeded and try the captions example in a fresh Codex session.

## Check the Python utilities

From the installed directory, try two commands that need no network connection or API key.

```sh
cd "$HOME/.agents/skills/unskim"
python3 scripts/watch.py doctor
python3 scripts/watch.py route 'https://www.instagram.com/reel/Example123/'
```

A false speech module flag is normal in a basic installation. The second command uses a synthetic identifier. Expect Instagram and `classified_only`, with no check for whether the Reel exists. Try the [six-second demo](../examples/README.md) from the extracted release directory. Run the remaining commands here from the installed directory.

For your own trusted MP4, MOV, MKV or WebM file, choose a private parent directory outside version control and a new output name. Replace the sample paths below with actual locations. These commands assume at least four seconds of video. Read the manifest and inspect the images before reaching conclusions.

```sh
python3 scripts/watch.py local '/path/to/demo.mp4' --no-audio \
  --out '/path/to/private/demo-01'
python3 scripts/watch.py detail '/path/to/demo.mp4' --start 2 --end 4 \
  --interval 0.25 --out '/path/to/private/detail-01'
```

## Optional local transcription

For speech recognition, create a fresh environment in the installed folder. Package installation uses the configured package index. Review the relevant requirements first. Skip this step for frame-only use.

```sh
python3.12 -m venv .venv
# For local speech recognition
.venv/bin/python -m pip install -r requirements-transcription.txt
.venv/bin/python -m pip check
.venv/bin/python scripts/watch.py doctor
```

On Windows, create the environment with `py -3 -m venv .venv` and use `.\.venv\Scripts\python.exe` in place of `.venv/bin/python`. The speech stack depends on compatible packages and a local model for your system.

Tell the host which interpreter to use. Supply an existing compatible [Faster Whisper](https://github.com/SYSTRAN/faster-whisper) model folder including `model.bin` and `tokenizer.json`. V2 uses a directory path in place of a model nickname. When offline operation matters, also check the agent host's data handling before letting it inspect the outputs.

```sh
.venv/bin/python scripts/watch.py local '/path/to/demo.mp4' \
  --whisper-model '/path/to/local/model-directory' --out '/path/to/private/speech-01'
```

## Moving from Framewise

Unskim is the public name of the Framewise 2.0.0 candidate. Install it separately and invoke `$unskim` in a fresh session. Keep the older installation outside active skill search paths if you only want Unskim offered. Existing evidence directories remain readable.

## Moving from YouTube Tutor

Keep the existing `youtube-tutor` folder and its environment intact for rollback. Install `unskim` separately. Use `$unskim` explicitly when both are discoverable. The original name invokes the original skill only if that skill is still installed. No history, keys or notes are migrated.

The `doctor`, `local` and `detail` commands carry over. The legacy `youtube` command is now an offline URL classifier only. Old submission flags are rejected. Review the [changelog](../CHANGELOG.md) before reusing automation. In particular, explicitly select a local model to transcribe and check your expected frame counts.

## Update or remove

1. Check the new release's `VERSION` and `CHANGELOG.md`. Test the extracted copy before switching.
2. Move your current `unskim` folder to a fresh private backup location **outside** all skill search paths. Keep customizations and environments out of public archives.
3. Repeat the install and quick start. Recreate optional environments at the final path. Compare any local changes before applying them to the new version.
4. To undo an update, move the new install aside and restore the saved folder at its exact former path. To uninstall, move the skill out of discovery paths. Restart the client if necessary. Evidence kept elsewhere has its own retention policy.

## Troubleshooting

| Symptom | Next check |
| --- | --- |
| `$unskim` missing or wrong skill selected | Check the folder depth, spelling, duplicate installations and host support. Try explicit selection in a fresh session. |
| Tool present in terminal, absent in agent | Compare `doctor` using the same interpreter in both contexts. A desktop app may inherit a different PATH or Python environment. Avoid dumping environment variables. |
| File rejected or no frames | Use an authorized, self-contained, supported video file. Check FFprobe and FFmpeg, the requested interval, and the manifest. Pick a fresh output path after any partial run. |
| Speech missing | Check for an audio track, a valid local model folder, the correct Python environment and manifest warnings. Detail extraction is visual only. |
| Text flashes too quickly | Run `detail` over a shorter window with a smaller interval. Report unreadable information as such. |
| Reader returned metadata only | Try the permitted public player in a compatible browser. Check the selected item and what was actually visible. |
| Login wall, access denial or unavailable footage | Unskim respects the barrier and works from material already shared. Keep cookies, private links and credentials private. |
