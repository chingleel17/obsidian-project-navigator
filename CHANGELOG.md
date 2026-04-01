# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

### Added

- pytest test suite `scripts/tests/test_validate_config.py` — 41 tests covering all branches of the config validator (`parse_config`, `is_placeholder`, `validate`)
- Interactive installer `scripts/install.py` — copies skill source to `~/.agents/skills/` and creates symlinks / Windows junction points for selected AI tools (GitHub Copilot, OpenCode, Claude Code, Gemini CLI, Codex CLI); supports custom paths and no external dependencies
- `INSTALL.agent.md` — agent-readable installation guide; enables one-prompt setup via any supported AI agent
- `README.zh-TW.md` — Traditional Chinese translation of the full README
- Language switch links between `README.md` (English) and `README.zh-TW.md` (繁體中文)
- **Agent-Assisted Installation** section in `README.md` with copy-paste prompts (English + Chinese)

## [1.0.0] - 2026-04-01

### Added

- Initial release of `obsidian-project-navigator` skill
- Core workflow in `SKILL.md`: search, read, create, update Obsidian notes via CLI
- Vault whitelist enforcement — blocks access to vaults not in `VAULT_WHITELIST`
- Private-config pattern with `OBSIDIAN_CONFIG.local.md` (excluded from VCS)
- Config template `assets/OBSIDIAN_CONFIG.template.md`
- Config validator `scripts/validate_config.py` with required/optional key checks and placeholder detection
- URI Scheme fallback (Windows `start` / macOS `open`) when CLI is unavailable
- Direct file-system fallback using `VAULT_PATH` when both CLI and URI Scheme fail
- Advanced operation reference `references/obsidian-operations.md` covering frontmatter, tags, backlinks, orphans, and search syntax
- `.gitignore` to prevent accidental commit of `OBSIDIAN_CONFIG.local.md`
