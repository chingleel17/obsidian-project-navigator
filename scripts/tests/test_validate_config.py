"""
tests/test_validate_config.py
pytest 測試套件：涵蓋 validate_config.py 的所有邏輯分支。

執行方式：
    cd scripts
    pytest -v
"""

import sys
from pathlib import Path

import pytest

# 讓 pytest 可以直接 import scripts/validate_config.py
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate_config import is_placeholder, parse_config, validate

# ---------------------------------------------------------------------------
# 測試輔助
# ---------------------------------------------------------------------------

def write_config(tmp_path: Path, content: str) -> Path:
    """將 content 寫入 tmp_path/OBSIDIAN_CONFIG.local.md 並回傳路徑。"""
    config_file = tmp_path / "OBSIDIAN_CONFIG.local.md"
    config_file.write_text(content, encoding="utf-8")
    return config_file


MINIMAL_VALID = """\
## 必要設定

- DEFAULT_VAULT: WorkVault
- VAULT_WHITELIST: WorkVault
"""

FULL_VALID = """\
## 必要設定

- DEFAULT_VAULT: WorkVault
- VAULT_WHITELIST: WorkVault, PersonalVault

## 選填設定

- PROJECT_FOLDER: MyProject/
- PROJECT_NAME: 我的專案
- DEFAULT_TEMPLATE: default-template
- VAULT_PATH: C:\\Users\\user\\Documents\\WorkVault
"""


# ---------------------------------------------------------------------------
# parse_config
# ---------------------------------------------------------------------------


class TestParseConfig:
    def test_parses_required_keys(self, tmp_path):
        path = write_config(tmp_path, MINIMAL_VALID)
        config = parse_config(path)
        assert config["DEFAULT_VAULT"] == "WorkVault"
        assert config["VAULT_WHITELIST"] == "WorkVault"

    def test_parses_all_optional_keys(self, tmp_path):
        path = write_config(tmp_path, FULL_VALID)
        config = parse_config(path)
        assert config["PROJECT_FOLDER"] == "MyProject/"
        assert config["PROJECT_NAME"] == "我的專案"
        assert config["DEFAULT_TEMPLATE"] == "default-template"
        assert "VAULT_PATH" in config

    def test_ignores_unknown_keys(self, tmp_path):
        content = "- UNKNOWN_KEY: some_value\n- DEFAULT_VAULT: V\n- VAULT_WHITELIST: V\n"
        path = write_config(tmp_path, content)
        config = parse_config(path)
        assert "UNKNOWN_KEY" not in config

    def test_handles_empty_file(self, tmp_path):
        path = write_config(tmp_path, "")
        config = parse_config(path)
        assert config == {}

    def test_handles_comment_lines(self, tmp_path):
        content = "# 這是註解\n> 這是引用\n- DEFAULT_VAULT: V\n- VAULT_WHITELIST: V\n"
        path = write_config(tmp_path, content)
        config = parse_config(path)
        assert config["DEFAULT_VAULT"] == "V"

    def test_trims_whitespace_from_values(self, tmp_path):
        content = "- DEFAULT_VAULT:   SpacedVault   \n- VAULT_WHITELIST:   SpacedVault   \n"
        path = write_config(tmp_path, content)
        config = parse_config(path)
        assert config["DEFAULT_VAULT"] == "SpacedVault"

    def test_parses_line_without_leading_dash(self, tmp_path):
        content = "DEFAULT_VAULT: NoDash\nVAULT_WHITELIST: NoDash\n"
        path = write_config(tmp_path, content)
        config = parse_config(path)
        assert config["DEFAULT_VAULT"] == "NoDash"

    def test_value_may_contain_colon(self, tmp_path):
        content = "- VAULT_PATH: C:\\Users\\me\\vault\n- DEFAULT_VAULT: V\n- VAULT_WHITELIST: V\n"
        path = write_config(tmp_path, content)
        config = parse_config(path)
        # 只取第一個冒號後的全部內容
        assert config["VAULT_PATH"].startswith("C:")


# ---------------------------------------------------------------------------
# is_placeholder
# ---------------------------------------------------------------------------


class TestIsPlaceholder:
    @pytest.mark.parametrize("value", [
        "username",
        "yourvault",
        "your-vault",
        "myvault",
        "MyVault",            # 大小寫不敏感，仍命中 "myvault"
        "C:\\Users\\username\\vault",
    ])
    def test_known_placeholder_tokens(self, value):
        assert is_placeholder(value) is True

    @pytest.mark.parametrize("value", [
        "WorkVault",
        "開發相關資料",
        "ProjectVault2026",
        "CompanyKnowledge",
    ])
    def test_real_values_are_not_placeholders(self, value):
        assert is_placeholder(value) is False

    @pytest.mark.parametrize("value,expected", [
        ("MyVault", True),            # 含 "myvault"（case-insensitive）
        ("MYVAULT", True),            # 全大寫仍命中
        ("YourVault", True),          # 含 "yourvault"
        ("your-vault", True),
        ("C:\\Users\\username\\vault", True),
        ("WorkVault", False),         # 與任何 token 都不符合
        ("PersonalNotes", False),
    ])
    def test_case_insensitive_detection(self, value, expected):
        assert is_placeholder(value) is expected


# ---------------------------------------------------------------------------
# validate — 檔案不存在
# ---------------------------------------------------------------------------


class TestValidateFileMissing:
    def test_returns_false_when_file_missing(self, tmp_path, capsys):
        result = validate(str(tmp_path / "nonexistent.md"))
        assert result is False

    def test_prints_error_when_file_missing(self, tmp_path, capsys):
        validate(str(tmp_path / "nonexistent.md"))
        out = capsys.readouterr().out
        assert "[ERROR]" in out


# ---------------------------------------------------------------------------
# validate — 必要欄位缺失
# ---------------------------------------------------------------------------


class TestValidateMissingRequiredKeys:
    def test_fails_when_default_vault_missing(self, tmp_path, capsys):
        path = write_config(tmp_path, "- VAULT_WHITELIST: V\n")
        result = validate(str(path))
        assert result is False
        out = capsys.readouterr().out
        assert "DEFAULT_VAULT" in out

    def test_fails_when_vault_whitelist_missing(self, tmp_path, capsys):
        path = write_config(tmp_path, "- DEFAULT_VAULT: V\n")
        result = validate(str(path))
        assert result is False
        out = capsys.readouterr().out
        assert "VAULT_WHITELIST" in out

    def test_fails_when_both_required_keys_missing(self, tmp_path, capsys):
        path = write_config(tmp_path, "- PROJECT_NAME: TestProject\n")
        result = validate(str(path))
        assert result is False

    def test_fails_when_default_vault_empty(self, tmp_path, capsys):
        path = write_config(tmp_path, "- DEFAULT_VAULT:\n- VAULT_WHITELIST: V\n")
        result = validate(str(path))
        assert result is False


# ---------------------------------------------------------------------------
# validate — 佔位符值
# ---------------------------------------------------------------------------


class TestValidatePlaceholders:
    def test_fails_when_default_vault_is_placeholder(self, tmp_path, capsys):
        path = write_config(tmp_path, "- DEFAULT_VAULT: MyVault\n- VAULT_WHITELIST: MyVault\n")
        result = validate(str(path))
        assert result is False
        out = capsys.readouterr().out
        assert "模板預設值" in out

    def test_fails_when_vault_whitelist_is_placeholder(self, tmp_path, capsys):
        path = write_config(tmp_path, "- DEFAULT_VAULT: RealVault\n- VAULT_WHITELIST: YourVault\n")
        result = validate(str(path))
        assert result is False


# ---------------------------------------------------------------------------
# validate — 白名單衝突
# ---------------------------------------------------------------------------


class TestValidateWhitelistMismatch:
    def test_fails_when_default_vault_not_in_whitelist(self, tmp_path, capsys):
        content = "- DEFAULT_VAULT: VaultA\n- VAULT_WHITELIST: VaultB\n"
        path = write_config(tmp_path, content)
        result = validate(str(path))
        assert result is False
        out = capsys.readouterr().out
        assert "VAULT_WHITELIST" in out

    def test_passes_when_default_vault_is_one_of_multiple(self, tmp_path, capsys):
        content = "- DEFAULT_VAULT: VaultA\n- VAULT_WHITELIST: VaultA, VaultB\n"
        path = write_config(tmp_path, content)
        result = validate(str(path))
        assert result is True

    def test_passes_with_chinese_comma_in_whitelist(self, tmp_path, capsys):
        content = "- DEFAULT_VAULT: VaultA\n- VAULT_WHITELIST: VaultA，VaultB\n"
        path = write_config(tmp_path, content)
        result = validate(str(path))
        assert result is True


# ---------------------------------------------------------------------------
# validate — 通過案例
# ---------------------------------------------------------------------------


class TestValidateSuccess:
    def test_minimal_valid_config(self, tmp_path, capsys):
        path = write_config(tmp_path, MINIMAL_VALID)
        result = validate(str(path))
        assert result is True
        out = capsys.readouterr().out
        assert "[OK]" in out

    def test_full_valid_config(self, tmp_path, capsys):
        path = write_config(tmp_path, FULL_VALID)
        result = validate(str(path))
        assert result is True

    def test_prints_vault_name_on_success(self, tmp_path, capsys):
        path = write_config(tmp_path, MINIMAL_VALID)
        validate(str(path))
        out = capsys.readouterr().out
        assert "WorkVault" in out

    def test_warnings_emitted_for_missing_optional_keys(self, tmp_path, capsys):
        path = write_config(tmp_path, MINIMAL_VALID)
        validate(str(path))
        out = capsys.readouterr().out
        assert "[WARN]" in out

    def test_no_warnings_when_all_optional_keys_set(self, tmp_path, capsys):
        path = write_config(tmp_path, FULL_VALID)
        validate(str(path))
        out = capsys.readouterr().out
        assert "[WARN]" not in out
