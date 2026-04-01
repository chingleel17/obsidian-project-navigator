# INSTALL.agent.md — Agent Installation Guide

> **This file is written for AI agents (GitHub Copilot, Claude Code, Gemini CLI, OpenCode, Codex CLI, etc.).**
> When a user asks you to install `obsidian-project-navigator`, read this file and follow the steps below.
> You do **not** need to ask the user to read the README themselves — guide them through the entire setup interactively.
>
> **Repository:** https://github.com/chingleel17/obsidian-project-navigator
>
> If you need to read any file in this repo without cloning, fetch the raw URL directly:
>
> - This file: `https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/INSTALL.agent.md`
> - README (English): `https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/README.md`
> - README (繁體中文): `https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/README.zh-TW.md`
> - Installer script: `https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/scripts/install.py`
> - Config template: `https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/assets/OBSIDIAN_CONFIG.template.md`

---

## Background

`obsidian-project-navigator` is an AI agent skill that lets any supported agent operate an [Obsidian](https://obsidian.md) vault as a project knowledge base.

**Design principle — single source, many links:**
The skill source lives in exactly one place (`~/.agents/skills/obsidian-project-navigator/`).
Each AI tool that wants to use the skill gets a **symlink / junction** pointing to that source directory.
This means updating the skill in one place instantly updates all tools, and no disk space is wasted.

---

## Your Task

Walk the user through the following steps in order. Do not skip ahead or assume the user knows what to do.

### Step 1 — Prerequisite check

Confirm the following are available:

```bash
python --version    # must be 3.9 or newer
git --version       # optional but recommended for cloning
```

If Python is missing, guide the user to https://www.python.org/downloads/.

### Step 2 — Get the skill source

**Option A — Clone** (recommended):

```bash
git clone https://github.com/chingleel17/obsidian-project-navigator.git
cd obsidian-project-navigator
```

**Option B — Download ZIP** (no git required):

```
https://github.com/chingleel17/obsidian-project-navigator/archive/refs/heads/main.zip
```

Download and extract the ZIP, then `cd` into the extracted folder.

**Option C — Fetch and run the installer directly** (minimal footprint, Unix / macOS / WSL):

```bash
# Download just the installer and run it from the repo root
mkdir -p /tmp/obsidian-pn && cd /tmp/obsidian-pn
curl -fsSL https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/scripts/install.py -o install.py
# install.py expects to be run from the repo root, so clone is still needed for the full flow.
# Use Option A or B instead for a complete install.
```

> For a full install, **Option A or B is required** — `install.py` copies the entire repo tree.

### Step 3 — Run the interactive installer

```bash
python scripts/install.py
```

The installer will ask:

1. **Install directory** — where to copy the skill source (default: `~/.agents/skills/obsidian-project-navigator/`). Accept the default unless the user has a specific preference.
2. **AI tools** — present a numbered multi-select menu. Ask the user which tools they use and toggle the corresponding numbers. Supported tools and their default link paths:

| #   | Tool           | Default link path                                       |
| --- | -------------- | ------------------------------------------------------- |
| 1   | GitHub Copilot | `~/.copilot/skills/obsidian-project-navigator/`         |
| 2   | OpenCode       | `~/.config/opencode/skills/obsidian-project-navigator/` |
| 3   | Claude Code    | `~/.claude/skills/obsidian-project-navigator/`          |
| 4   | Gemini CLI     | `~/.gemini/skills/obsidian-project-navigator/`          |
| 5   | Codex CLI      | `~/.codex/skills/obsidian-project-navigator/`           |

3. **Custom paths** — if the user's tool is not listed, offer to add a custom path.

After the installer finishes you should see a green **"Installation complete."** message and a list of created paths.

### Step 4 — Create a per-project config file

Each project that uses the skill needs its own private config file. This file is **never committed to version control**.

1. Copy the template into the project root:

   ```bash
   # Unix / macOS
   cp ~/.agents/skills/obsidian-project-navigator/assets/OBSIDIAN_CONFIG.template.md \
      .agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md

   # Windows (PowerShell)
   Copy-Item "$HOME\.agents\skills\obsidian-project-navigator\assets\OBSIDIAN_CONFIG.template.md" `
             ".agents\skills\obsidian-project-navigator\OBSIDIAN_CONFIG.local.md"
   ```

2. Ask the user for their vault name and open the file to fill in:

   ```markdown
   - DEFAULT_VAULT: <user's actual vault name>
   - VAULT_WHITELIST: <same vault name, or comma-separated list>
   ```

   Optional but useful:

   ```markdown
   - PROJECT_FOLDER: <folder inside vault where project docs live>
   - VAULT_PATH: <absolute disk path to vault, for direct file access>
   ```

3. Add `OBSIDIAN_CONFIG.local.md` to the project's `.gitignore`:

   ```
   .agents/skills/**/OBSIDIAN_CONFIG.local.md
   ```

### Step 5 — Validate the config

```bash
python ~/.agents/skills/obsidian-project-navigator/scripts/validate_config.py \
  --config .agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md
```

Expected success output:

```
[OK] 設定檔驗證通過
  DEFAULT_VAULT   : YourActualVaultName
  VAULT_WHITELIST : YourActualVaultName
```

If validation fails, read the error message and help the user fix the config.

### Step 6 — Confirm Obsidian is running

The skill uses the Obsidian CLI, which requires the Obsidian desktop app to be open. Ask the user to open Obsidian before testing.

### Step 7 — Test a quick search

Ask the user to try a simple request like:

> "搜尋 vault 裡的所有文件" or "Search all notes in my vault"

Confirm the skill triggers and returns results.

---

## Manual Installation (fallback if install.py fails)

If `install.py` cannot run for any reason, perform these steps manually:

### Create the source directory

```bash
# Unix / macOS
mkdir -p ~/.agents/skills/
cp -r /path/to/obsidian-project-navigator ~/.agents/skills/

# Windows (PowerShell)
New-Item -ItemType Directory -Force "$HOME\.agents\skills"
Copy-Item -Recurse "path\to\obsidian-project-navigator" "$HOME\.agents\skills\"
```

### Create links for each tool

**Windows — Junction point** (no admin required):

```cmd
mklink /J "%USERPROFILE%\.copilot\skills\obsidian-project-navigator" ^
          "%USERPROFILE%\.agents\skills\obsidian-project-navigator"
```

**macOS / Linux — Symlink**:

```bash
ln -s ~/.agents/skills/obsidian-project-navigator \
      ~/.copilot/skills/obsidian-project-navigator
```

Repeat for each tool the user wants to wire up.

---

## Tool Link Path Reference

| Tool           | Default skill directory                                 |
| -------------- | ------------------------------------------------------- |
| GitHub Copilot | `~/.copilot/skills/obsidian-project-navigator/`         |
| OpenCode       | `~/.config/opencode/skills/obsidian-project-navigator/` |
| Claude Code    | `~/.claude/skills/obsidian-project-navigator/`          |
| Gemini CLI     | `~/.gemini/skills/obsidian-project-navigator/`          |
| Codex CLI      | `~/.codex/skills/obsidian-project-navigator/`           |

---

## Troubleshooting

| Problem                            | Likely cause                                  | Fix                                                               |
| ---------------------------------- | --------------------------------------------- | ----------------------------------------------------------------- |
| Windows `mklink /J` fails          | Insufficient privileges                       | Run as Administrator, or enable Developer Mode in Settings        |
| Windows `os.symlink` fails         | Same as above                                 | Same fix, or use `mklink /J` instead                              |
| `obsidian` command not found       | Obsidian not installed or version < 1.12.4    | Install / update from https://obsidian.md/download                |
| CLI succeeds but no response       | Obsidian desktop app not open                 | Open the Obsidian app and retry                                   |
| Vault not found                    | Vault name mismatch (case-sensitive)          | Run `obsidian vaults` to list exact names                         |
| Validation fails with "模板預設值" | Config still uses template placeholder values | Replace `MyVault` / `YourVault` with the user's actual vault name |

---

## Updating the Skill

Because all tool links point to the single source copy in `~/.agents/skills/`, updating is simple:

```bash
cd ~/.agents/skills/obsidian-project-navigator
git pull
```

All linked tools pick up the update immediately — no need to re-run the installer.
