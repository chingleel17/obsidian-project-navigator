#!/usr/bin/env python3
"""
validate_config.py
驗證 obsidian-project-navigator 的 OBSIDIAN_CONFIG.local.md 設定檔。
"""

import argparse
import re
import sys
from pathlib import Path

REQUIRED_KEYS = ["DEFAULT_VAULT", "VAULT_WHITELIST"]
OPTIONAL_KEYS = ["PROJECT_FOLDER", "PROJECT_NAME", "DEFAULT_TEMPLATE", "VAULT_PATH"]
PLACEHOLDER_TOKENS = ["username", "yourvault", "your-vault", "myvault"]


def parse_config(config_path: Path) -> dict[str, str]:
    """解析 Markdown 格式的設定檔，回傳 key-value 字典。"""
    config = {}
    content = config_path.read_text(encoding="utf-8")

    for line in content.splitlines():
        line = line.strip()
        # 只處理 "- KEY: VALUE" 格式的行
        match = re.match(r"^-?\s*([A-Z][A-Z0-9_]+)\s*:\s*(.*)$", line)
        if match:
            key, value = match.group(1).strip(), match.group(2).strip()
            if key in REQUIRED_KEYS or key in OPTIONAL_KEYS:
                config[key] = value

    return config


def is_placeholder(value: str) -> bool:
    lowered = value.lower()
    return any(token in lowered for token in PLACEHOLDER_TOKENS)


def validate(config_path: str) -> bool:
    path = Path(config_path)

    if not path.exists():
        print(f"[ERROR] 找不到設定檔：{config_path}")
        print()
        print("請建立設定檔，可參考模板：")
        print("  assets/OBSIDIAN_CONFIG.template.md")
        print()
        print("設定檔應放在：")
        print(
            "  <專案根目錄>/.agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md"
        )
        return False

    config = parse_config(path)
    errors = []
    warnings = []

    # 驗證必要欄位
    for key in REQUIRED_KEYS:
        if key not in config or not config[key].strip():
            errors.append(f"缺少必要設定：{key}")
        elif is_placeholder(config[key]):
            errors.append(f"{key} 仍使用模板預設值，請填入實際值：{config[key]}")

    # VAULT_WHITELIST 格式檢查
    if "VAULT_WHITELIST" in config and config["VAULT_WHITELIST"]:
        vaults = [
            v.strip()
            for v in re.split(r"[,，]+", config["VAULT_WHITELIST"])
            if v.strip()
        ]
        if not vaults:
            errors.append("VAULT_WHITELIST 不可為空，請至少設定一個允許的 vault")
        elif "DEFAULT_VAULT" in config and config["DEFAULT_VAULT"]:
            default = config["DEFAULT_VAULT"].strip()
            if default and default not in vaults:
                errors.append(
                    f"DEFAULT_VAULT '{default}' 不在 VAULT_WHITELIST 中。"
                    f"請將它加入白名單或修改 DEFAULT_VAULT。"
                )

    # 選填欄位缺少只給提示
    for key in OPTIONAL_KEYS:
        if key not in config or not config[key].strip():
            warnings.append(f"選填設定未配置：{key}（可略過）")

    # 輸出結果
    if errors:
        print("[FAIL] 設定檔驗證失敗：")
        for err in errors:
            print(f"  × {err}")
        if warnings:
            print()
            print("[WARN] 選填設定提示：")
            for warn in warnings:
                print(f"  ! {warn}")
        return False

    print("[OK] 設定檔驗證通過")
    print(f"  DEFAULT_VAULT   : {config.get('DEFAULT_VAULT', '（未設定）')}")
    vaults = [
        v.strip()
        for v in re.split(r"[,，]+", config.get("VAULT_WHITELIST", ""))
        if v.strip()
    ]
    print(f"  VAULT_WHITELIST : {', '.join(vaults)}")
    if config.get("PROJECT_FOLDER"):
        print(f"  PROJECT_FOLDER  : {config['PROJECT_FOLDER']}")
    if config.get("PROJECT_NAME"):
        print(f"  PROJECT_NAME    : {config['PROJECT_NAME']}")

    if warnings:
        print()
        print("[WARN] 選填設定提示：")
        for warn in warnings:
            print(f"  ! {warn}")

    return True


def main():
    parser = argparse.ArgumentParser(
        description="驗證 obsidian-project-navigator 的 OBSIDIAN_CONFIG.local.md"
    )
    parser.add_argument(
        "--config",
        default=".agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md",
        help="設定檔路徑（預設：.agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md）",
    )
    args = parser.parse_args()

    success = validate(args.config)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
