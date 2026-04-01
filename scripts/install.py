#!/usr/bin/env python3
"""
install.py - obsidian-project-navigator interactive installer

Flow:
  1. Copy skill source to ~/.agents/skills/obsidian-project-navigator/ (single source of truth)
  2. Ask which AI tools the user wants to wire up
  3. Create symlinks / junctions from each tool's skill directory to the source copy

The source lives in one place; all tools share it via links - no wasted disk space.

Supported tools : GitHub Copilot, OpenCode, Claude Code, Gemini CLI, Codex CLI
Supported OS    : Windows (junction point), macOS / Linux (symlink)

Usage:
    python scripts/install.py
"""

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SKILL_NAME = "obsidian-project-navigator"
SOURCE_DIR = Path(__file__).resolve().parent.parent   # repo root
DEFAULT_INSTALL_BASE = Path.home() / ".agents" / "skills" / SKILL_NAME
IS_WINDOWS = platform.system() == "Windows"

TOOLS: list[dict] = [
    {
        "label": "GitHub Copilot",
        "key": "copilot",
        "link_target": Path.home() / ".copilot" / "skills" / SKILL_NAME,
        "hint": "~/.copilot/skills/",
    },
    {
        "label": "OpenCode",
        "key": "opencode",
        "link_target": Path.home() / ".config" / "opencode" / "skills" / SKILL_NAME,
        "hint": "~/.config/opencode/skills/",
    },
    {
        "label": "Claude Code",
        "key": "claude",
        "link_target": Path.home() / ".claude" / "skills" / SKILL_NAME,
        "hint": "~/.claude/skills/",
    },
    {
        "label": "Gemini CLI",
        "key": "gemini",
        "link_target": Path.home() / ".gemini" / "skills" / SKILL_NAME,
        "hint": "~/.gemini/skills/",
    },
    {
        "label": "Codex CLI",
        "key": "codex",
        "link_target": Path.home() / ".codex" / "skills" / SKILL_NAME,
        "hint": "~/.codex/skills/",
    },
]

# ---------------------------------------------------------------------------
# Terminal UI
# ---------------------------------------------------------------------------

CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def _supports_color() -> bool:
    if not sys.stdout.isatty():
        return False
    if IS_WINDOWS:
        return "ANSICON" in os.environ or "WT_SESSION" in os.environ
    return True


def c(text: str, code: str) -> str:
    """Apply ANSI colour code; fall back to plain text when unsupported."""
    return f"{code}{text}{RESET}" if _supports_color() else text


def print_header() -> None:
    print()
    print(c("╔══════════════════════════════════════════════════╗", CYAN))
    print(c("║   obsidian-project-navigator  Installer          ║", CYAN))
    print(c("╚══════════════════════════════════════════════════╝", CYAN))
    print()
    print(f"  Source : {c(str(SOURCE_DIR), CYAN)}")
    print()


def multiselect(options: list[dict]) -> list[int]:
    """
    Number-toggle multi-select menu (no external dependencies).
    Type space-separated numbers to toggle items, press Enter to confirm.
    """
    selected = [False] * len(options)

    while True:
        print(c("  Select AI tools to link  (type numbers to toggle, Enter to confirm)", BOLD))
        print()
        for i, opt in enumerate(options, 1):
            mark  = c("[x]", GREEN) if selected[i - 1] else "[ ]"
            label = f"{opt['label']:<22}"
            print(f"    {mark} {i}.  {label}  {c(opt['hint'], CYAN)}")
        print()

        raw = input("  Numbers (e.g. 1 3 5) or Enter to confirm: ").strip()
        if not raw:
            break

        for token in raw.split():
            if token.isdigit():
                idx = int(token) - 1
                if 0 <= idx < len(options):
                    selected[idx] = not selected[idx]
        print()

    return [i for i, s in enumerate(selected) if s]


def confirm(prompt: str, default: bool = True) -> bool:
    suffix = c(" [Y/n]: ", YELLOW) if default else c(" [y/N]: ", YELLOW)
    ans = input(prompt + suffix).strip().lower()
    if not ans:
        return default
    return ans in ("y", "yes")


# ---------------------------------------------------------------------------
# Installation logic
# ---------------------------------------------------------------------------

def copy_skill(source: Path, dest: Path) -> None:
    """Copy skill source tree to dest, replacing any existing content."""
    if dest.is_symlink():
        dest.unlink()
    elif dest.is_dir():
        shutil.rmtree(dest)
    elif dest.exists():
        dest.unlink()

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns(".git"))
    print(f"  {c('ok', GREEN)}  Copied skill source  ->  {c(str(dest), CYAN)}")


def _windows_junction(target: Path, link: Path) -> bool:
    """Create a Windows junction point (no admin / Developer Mode required)."""
    result = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def create_link(target: Path, link: Path) -> bool:
    """
    Create link -> target directory link.
    Windows : junction point first, symlink as fallback.
    Unix    : symlink.
    Returns True on success.
    """
    if link.is_symlink() or link.exists():
        if link.is_dir() and not link.is_symlink():
            shutil.rmtree(link)
        else:
            link.unlink()

    link.parent.mkdir(parents=True, exist_ok=True)

    try:
        if IS_WINDOWS:
            if not _windows_junction(target, link):
                # Fallback: symlink requires Developer Mode or admin
                os.symlink(target, link, target_is_directory=True)
        else:
            os.symlink(target, link)
        return True
    except OSError as exc:
        print(f"  {c('ERR', RED)}  Failed to create link: {exc}")
        if IS_WINDOWS:
            print("       Tip: re-run as Administrator, or enable Developer Mode")
            print("            (Settings -> For developers -> Developer Mode).")
        return False


def print_config_reminder(install_base: Path) -> None:
    template     = install_base / "assets" / "OBSIDIAN_CONFIG.template.md"
    local_config = f".agents/skills/{SKILL_NAME}/OBSIDIAN_CONFIG.local.md"

    print()
    print(c("  " + "─" * 52, CYAN))
    print(c("  Next: create OBSIDIAN_CONFIG.local.md per project", BOLD))
    print(c("  " + "─" * 52, CYAN))
    print()
    print("  1. Copy the template into your project root:")
    print()
    if IS_WINDOWS:
        print(f'       copy "{template}"')
        print(f'            "{local_config}"')
    else:
        print(f'       cp "{template}" \\')
        print(f'          "{local_config}"')
    print()
    print("  2. Fill in at least the required keys:")
    print(c("       - DEFAULT_VAULT:   YourActualVaultName", CYAN))
    print(c("       - VAULT_WHITELIST: YourActualVaultName", CYAN))
    print()
    print("  3. Validate:")
    print(f'       python "{install_base / "scripts" / "validate_config.py"}"')
    print()
    print("  Full reference: README.md -> Configuration Reference")


def verify_installation(paths: list[Path]) -> None:
    print()
    print(c("  Verifying installation:", BOLD))
    print()
    all_ok = True
    for p in paths:
        if p.exists() or p.is_symlink():
            tag = c("(link)", CYAN) if p.is_symlink() else c("(copy)", GREEN)
            print(f"  {c('ok', GREEN)}  {p}  {tag}")
            if p.is_symlink():
                try:
                    print(f"       -> {p.resolve()}")
                except OSError:
                    pass
        else:
            print(f"  {c('--', RED)}  {p}  <- missing!")
            all_ok = False

    print()
    if all_ok:
        print(c("  Installation complete.", GREEN + BOLD))
    else:
        print(c("  Some items failed. Check the errors above and retry.", YELLOW))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    print_header()

    # Step 1: confirm install base
    print(f"  Skill source will be installed to:")
    print(f"  {c(str(DEFAULT_INSTALL_BASE), CYAN)}")
    print()

    install_base = DEFAULT_INSTALL_BASE
    if confirm("  Change install directory?", default=False):
        raw = input("  New path: ").strip()
        if raw:
            install_base = Path(raw).expanduser().resolve()
        print()

    # Step 2: select tools
    print()
    selected_indices = multiselect(TOOLS)

    # Optional: custom paths
    custom_links: list[Path] = []
    if confirm("  Add a custom tool path?", default=False):
        while True:
            raw = input("  Skill directory path (empty to finish): ").strip()
            if not raw:
                break
            custom_path = Path(raw).expanduser().resolve() / SKILL_NAME
            custom_links.append(custom_path)
            print(f"  {c('ok', GREEN)}  Added: {custom_path}")
        print()

    if not selected_indices and not custom_links:
        print()
        print(c("  No tools selected - only the source copy will be installed.", YELLOW))
        if not confirm("  Continue?", default=True):
            print("  Cancelled.")
            sys.exit(0)

    # Step 3: copy source
    print()
    print(c("  Installing skill source...", BOLD))
    copy_skill(SOURCE_DIR, install_base)

    # Step 4: create links
    installed_paths: list[Path] = [install_base]
    all_tool_links = [TOOLS[i] for i in selected_indices]

    if all_tool_links or custom_links:
        print()
        print(c("  Creating links...", BOLD))

    for tool in all_tool_links:
        link_path = tool["link_target"]
        ok = create_link(install_base, link_path)
        if ok:
            print(f"  {c('ok', GREEN)}  {tool['label']:<22}  ->  {c(str(link_path), CYAN)}")
            installed_paths.append(link_path)

    for link_path in custom_links:
        ok = create_link(install_base, link_path)
        if ok:
            print(f"  {c('ok', GREEN)}  custom path            ->  {c(str(link_path), CYAN)}")
            installed_paths.append(link_path)

    # Step 5: config reminder + verify
    print_config_reminder(install_base)
    verify_installation(installed_paths)


if __name__ == "__main__":
    main()
