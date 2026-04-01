# obsidian-project-navigator

[繁體中文 →](README.zh-TW.md)

A GitHub Copilot agent skill for querying, creating, and managing documents in an [Obsidian](https://obsidian.md) vault directly from your editor.

---

## Agent-Assisted Installation

> **You don't need to read this README to install the skill.**
> Just copy the prompt below and give it to your AI agent — it will handle everything interactively.

**English prompt:**

```
Please install the obsidian-project-navigator skill for me.
Repo: https://github.com/chingleel17/obsidian-project-navigator
Installation guide for agents: https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/INSTALL.agent.md
Fetch INSTALL.agent.md, then guide me through the full setup.
```

**中文 prompt：**

```
請幫我安裝 obsidian-project-navigator skill。
Repo：https://github.com/chingleel17/obsidian-project-navigator
Agent 安裝指南：https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/INSTALL.agent.md
先讀 INSTALL.agent.md，然後一步一步帶我完成安裝。
```

The agent will:

1. Verify Python 3.9+ is available
2. Clone / download the repo
3. Run `python scripts/install.py` — an interactive menu where you pick which AI tools (Copilot, OpenCode, Claude, Gemini, Codex…) to link
4. Copy the skill source to `~/.agents/skills/obsidian-project-navigator/` and create symlinks / junctions from each tool's skill folder to that single copy
5. Guide you through creating a per-project `OBSIDIAN_CONFIG.local.md` and validate it

Prefer to install manually? Continue reading below.

---

## Overview

`obsidian-project-navigator` lets GitHub Copilot operate your local Obsidian vault as a project knowledge base. It connects Copilot to the Obsidian CLI, supports URI Scheme fallback, enforces per-project vault whitelisting, and uses a private-config pattern so your local vault paths never enter version control.

```
obsidian-project-navigator/
├── SKILL.md                                  ← Core workflow (entry point)
├── INSTALL.agent.md                          ← Agent installation guide
├── .gitignore                                ← Keeps local config out of VCS
├── scripts/
│   ├── install.py                            ← Interactive installer
│   ├── validate_config.py                    ← Config file validator
│   └── tests/
│       └── test_validate_config.py           ← pytest test suite (41 tests)
├── references/obsidian-operations.md         ← Advanced operation reference
└── assets/OBSIDIAN_CONFIG.template.md        ← Config template (safe to commit)
```

## Features

- **One-command agent installer** — hand a single prompt to any AI agent; it handles cloning, copying, and linking automatically
- **Single source, multiple links** — skill lives in `~/.agents/skills/`; each tool links to it via symlink / junction (Windows)
- **Full vault operations** — search, read, create, update notes via Obsidian CLI
- **Vault whitelist** — per-project access control; operations outside the whitelist are blocked
- **Private-config pattern** — actual vault names and paths live in `OBSIDIAN_CONFIG.local.md` which is always excluded from version control
- **CLI + URI Scheme fallback** — gracefully degrades when the CLI is unavailable
- **Direct file-system fallback** — reads/writes vault files directly when both CLI and URI Scheme fail
- **Config validator** — `scripts/validate_config.py` catches missing or placeholder values before runtime
- **Test suite** — 41 pytest tests cover all branches of the config validator

## Requirements

| Tool                                     | Version                         |
| ---------------------------------------- | ------------------------------- |
| [Obsidian](https://obsidian.md/download) | v1.12.4 or newer                |
| Python                                   | 3.9+ (for `validate_config.py`) |
| GitHub Copilot                           | Latest                          |

## Installation

> Prefer a guided setup? See [Agent-Assisted Installation](#agent-assisted-installation) above.

### 1. Copy the skill into your project

```
<your-project>/
└── .agents/
    └── skills/
        └── obsidian-project-navigator/   ← clone / copy here
```

Or reference it from a shared location and update your agent instructions accordingly.

### 2. Create a local config file

Copy the template and fill in your values:

```bash
cp assets/OBSIDIAN_CONFIG.template.md \
   .agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md
```

Edit `OBSIDIAN_CONFIG.local.md`:

```markdown
## 必要設定

- DEFAULT_VAULT: MyActualVault
- VAULT_WHITELIST: MyActualVault

## 選填設定

- PROJECT_FOLDER: MyProject/
- PROJECT_NAME: My Project
- VAULT_PATH: C:\Users\you\Documents\MyActualVault
```

### 3. Add to `.gitignore`

The skill's own `.gitignore` already excludes `OBSIDIAN_CONFIG.local.md` within the skill folder. If you place the config elsewhere, add this line to your project's `.gitignore`:

```
.agents/skills/**/OBSIDIAN_CONFIG.local.md
```

### 4. Validate the config

```bash
python scripts/validate_config.py \
  --config ".agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md"
```

Expected output on success:

```
[OK] 設定檔驗證通過
  DEFAULT_VAULT   : MyActualVault
  VAULT_WHITELIST : MyActualVault
```

## Configuration Reference

### Required keys

| Key               | Description                                                   |
| ----------------- | ------------------------------------------------------------- |
| `DEFAULT_VAULT`   | Vault name exactly as it appears in Obsidian (case-sensitive) |
| `VAULT_WHITELIST` | Comma-separated list of vaults this skill may access          |

### Optional keys

| Key                | Description                                                          |
| ------------------ | -------------------------------------------------------------------- |
| `PROJECT_FOLDER`   | Folder inside the vault where project docs live (e.g. `MyProject/`)  |
| `DEFAULT_TEMPLATE` | Template name applied when creating new notes                        |
| `VAULT_PATH`       | Absolute disk path to the vault (used for direct file-system access) |
| `PROJECT_NAME`     | Display name for log output                                          |

## Usage

Once the skill is installed and the config is valid, Copilot will automatically invoke it when you say things like:

> "查一下 Obsidian 裡有沒有這個功能的規格"
> "幫我在 vault 新增一個會議記錄"
> "搜尋 vault 裡跟 WebSocket 有關的筆記"
> "更新 Obsidian 的規格文件"

### Example Copilot interactions

| Request                         | What happens                                                |
| ------------------------------- | ----------------------------------------------------------- |
| "搜尋 API 設計文件"             | Runs `obsidian search query="API 設計文件" vault="{VAULT}"` |
| "新增一個叫做 Sprint-42 的文件" | Creates note in `PROJECT_FOLDER`                            |
| "列出 #規格 標籤的所有筆記"     | Runs `obsidian tag tagname=規格 vault="{VAULT}"`            |
| "顯示 auth-spec 這個文件的內容" | Reads file from vault                                       |

See [references/obsidian-operations.md](references/obsidian-operations.md) for the full operation reference including frontmatter editing, backlinks, orphan detection, and URI Scheme examples.

## How It Works

```
User request
    │
    ▼
Read OBSIDIAN_CONFIG.local.md
    │
    ▼
Whitelist check ──── vault not allowed? ──► Stop + report
    │
    ▼ vault allowed
Check Obsidian CLI
    │
    ├── CLI available ──► Execute CLI command
    │
    └── CLI unavailable ──► URI Scheme fallback
                                │
                                └── URI unavailable ──► Direct file-system (if VAULT_PATH set)
```

## Security Notes

- `OBSIDIAN_CONFIG.local.md` contains local vault paths — **never commit it**.
- The whitelist check happens before every operation; there is no way to bypass it through prompts.
- `obsidian delete --permanent` is intentionally blocked; files are moved to the vault trash instead.

## Testing

The test suite targets `scripts/validate_config.py` and covers:

| Class                             | What's tested                                                       |
| --------------------------------- | ------------------------------------------------------------------- |
| `TestParseConfig`                 | Markdown config parsing: all key types, edge cases, colon in values |
| `TestIsPlaceholder`               | Placeholder token detection (case-insensitive, all tokens)          |
| `TestValidateFileMissing`         | Graceful error when config file doesn't exist                       |
| `TestValidateMissingRequiredKeys` | Missing / empty required fields cause failure                       |
| `TestValidatePlaceholders`        | Template default values are rejected                                |
| `TestValidateWhitelistMismatch`   | DEFAULT_VAULT must appear in VAULT_WHITELIST                        |
| `TestValidateSuccess`             | Valid configs pass; output and warnings are correct                 |

**Run the tests:**

```bash
cd scripts
python -m pytest tests/ -v
```

Requires `pytest` (`pip install pytest`).

## Contributing

Issues and pull requests are welcome. Please keep `OBSIDIAN_CONFIG.local.md` out of any patches.

## License

MIT — see [LICENSE](LICENSE).
