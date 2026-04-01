# obsidian-project-navigator

[English →](README.md)

一個 GitHub Copilot agent skill，讓你在編輯器中直接查詢、建立、管理 [Obsidian](https://obsidian.md) vault 裡的文件。

---

## Agent 輔助安裝

> **你不需要自己看這份文件來安裝。**
> 只需把以下 prompt 交給你的 AI agent，agent 會引導你完成所有步驟。

**中文 prompt：**

```
請幫我安裝 obsidian-project-navigator skill。
Repo：https://github.com/chingleel17/obsidian-project-navigator
Agent 安裝指南：https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/INSTALL.agent.md
先讀 INSTALL.agent.md，然後一步一步帶我完成安裝。
```

**English prompt:**

```
Please install the obsidian-project-navigator skill for me.
Repo: https://github.com/chingleel17/obsidian-project-navigator
Installation guide for agents: https://raw.githubusercontent.com/chingleel17/obsidian-project-navigator/main/INSTALL.agent.md
Fetch INSTALL.agent.md, then guide me through the full setup.
```

Agent 會為你：

1. 確認 Python 3.9+ 已安裝
2. Clone / 下載 repo
3. 執行 `python scripts/install.py` — 互動式選單讓你勾選要連結的 AI 工具（Copilot、OpenCode、Claude、Gemini、Codex…）
4. 將 skill 原始碼複製到 `~/.agents/skills/obsidian-project-navigator/`，並在各工具的 skill 目錄建立指向該位置的 symlink / junction（原始碼只存一份）
5. 引導你建立每個專案的 `OBSIDIAN_CONFIG.local.md` 並執行驗證

偏好手動安裝？繼續往下閱讀。

---

## 概覽

`obsidian-project-navigator` 讓 GitHub Copilot（及其他支援的 agent）把你的本地 Obsidian vault 當成專案知識庫來操作。它連接 Obsidian CLI、支援 URI Scheme fallback、對每個專案強制執行 vault 白名單，並使用 private-config 模式，確保本機 vault 路徑永遠不會進入版本控制。

```
obsidian-project-navigator/
├── SKILL.md                                  ← 核心流程（入口點）
├── INSTALL.agent.md                          ← Agent 安裝指南
├── .gitignore                                ← 保護本機設定不進版控
├── scripts/
│   ├── install.py                            ← 互動式安裝程式
│   ├── validate_config.py                    ← 設定檔驗證工具
│   └── tests/
│       └── test_validate_config.py           ← pytest 測試套件（41 個測試）
├── references/obsidian-operations.md         ← 進階操作語法補充
└── assets/OBSIDIAN_CONFIG.template.md        ← 設定檔模板（可版控）
```

## 功能

- **Agent 一鍵安裝** — 把一段 prompt 交給 AI agent，自動完成 clone、複製、建立連結
- **原始碼只存一份** — skill 放在 `~/.agents/skills/`，各工具透過 symlink / junction（Windows）共用
- **完整 vault 操作** — 透過 Obsidian CLI 搜尋、讀取、建立、更新筆記
- **Vault 白名單** — 每個專案各別的存取控制；白名單外的 vault 一律阻擋
- **Private-config 模式** — 實際 vault 名稱與路徑放在 `OBSIDIAN_CONFIG.local.md`，永遠排除於版本控制之外
- **CLI + URI Scheme fallback** — CLI 無法使用時優雅降級
- **直接讀寫 fallback** — CLI 與 URI Scheme 都失敗時，直接操作 vault 檔案系統
- **設定檔驗證工具** — `scripts/validate_config.py` 在執行前捕捉遺漏或仍為佔位符的值
- **測試套件** — 41 個 pytest 測試涵蓋設定驗證器的所有分支

## 系統需求

| 工具                                     | 版本                                   |
| ---------------------------------------- | -------------------------------------- |
| [Obsidian](https://obsidian.md/download) | v1.12.4 或更新                         |
| Python                                   | 3.9+（執行 `validate_config.py` 需要） |
| GitHub Copilot                           | 最新版                                 |

## 手動安裝

> 想讓 AI agent 引導安裝？見上方的 [Agent 輔助安裝](#agent-輔助安裝)。

### 1. 將 skill 複製到你的專案

```
<你的專案>/
└── .agents/
    └── skills/
        └── obsidian-project-navigator/   ← clone / 複製到這裡
```

或存放在共用位置，並相應更新 agent 設定。

### 2. 建立本機設定檔

複製模板並填入你的實際值：

```bash
cp assets/OBSIDIAN_CONFIG.template.md \
   .agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md
```

編輯 `OBSIDIAN_CONFIG.local.md`：

```markdown
## 必要設定

- DEFAULT_VAULT: 你的實際VaultName
- VAULT_WHITELIST: 你的實際VaultName

## 選填設定

- PROJECT_FOLDER: MyProject/
- PROJECT_NAME: 我的專案
- VAULT_PATH: C:\Users\you\Documents\你的實際VaultName
```

### 3. 加入 `.gitignore`

skill 自帶的 `.gitignore` 已排除 skill 目錄內的 `OBSIDIAN_CONFIG.local.md`。若你把設定檔放在別處，請在專案的 `.gitignore` 加入：

```
.agents/skills/**/OBSIDIAN_CONFIG.local.md
```

### 4. 驗證設定

```bash
python scripts/validate_config.py \
  --config ".agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md"
```

成功時的預期輸出：

```
[OK] 設定檔驗證通過
  DEFAULT_VAULT   : 你的實際VaultName
  VAULT_WHITELIST : 你的實際VaultName
```

## 設定參考

### 必要欄位

| 鍵名              | 說明                                               |
| ----------------- | -------------------------------------------------- |
| `DEFAULT_VAULT`   | Vault 名稱，需與 Obsidian 內完全一致（區分大小寫） |
| `VAULT_WHITELIST` | 此 skill 可存取的 vault 清單（逗號分隔）           |

### 選填欄位

| 鍵名               | 說明                                                 |
| ------------------ | ---------------------------------------------------- |
| `PROJECT_FOLDER`   | 專案文件在 vault 中的資料夾路徑（例如 `MyProject/`） |
| `DEFAULT_TEMPLATE` | 建立新筆記時套用的預設模板名稱                       |
| `VAULT_PATH`       | Vault 的磁碟絕對路徑（直接讀寫時使用）               |
| `PROJECT_NAME`     | 顯示名稱（用於 log 輸出）                            |

## 使用方式

安裝完成且設定驗證通過後，Copilot 會在你說出以下類型的話時自動觸發此 skill：

> "查一下 Obsidian 裡有沒有這個功能的規格"
> "幫我在 vault 新增一個會議記錄"
> "搜尋 vault 裡跟 WebSocket 有關的筆記"
> "更新 Obsidian 的規格文件"

### Copilot 互動範例

| 請求                            | 執行的動作                                                  |
| ------------------------------- | ----------------------------------------------------------- |
| "搜尋 API 設計文件"             | 執行 `obsidian search query="API 設計文件" vault="{VAULT}"` |
| "新增一個叫做 Sprint-42 的文件" | 在 `PROJECT_FOLDER` 建立筆記                                |
| "列出 #規格 標籤的所有筆記"     | 執行 `obsidian tag tagname=規格 vault="{VAULT}"`            |
| "顯示 auth-spec 這個文件的內容" | 從 vault 讀取檔案                                           |

進階操作（frontmatter 編輯、反向連結、孤立筆記偵測、URI Scheme 範例）請見 [references/obsidian-operations.md](references/obsidian-operations.md)。

## 運作原理

```
使用者請求
    │
    ▼
讀取 OBSIDIAN_CONFIG.local.md
    │
    ▼
白名單檢查 ──── vault 不在白名單？──► 停止 + 回報
    │
    ▼ vault 在白名單
確認 Obsidian CLI
    │
    ├── CLI 可用 ──► 執行 CLI 指令
    │
    └── CLI 無法使用 ──► URI Scheme fallback
                              │
                              └── URI 也無法使用 ──► 直接讀寫（需設定 VAULT_PATH）
```

## 安全注意事項

- `OBSIDIAN_CONFIG.local.md` 包含本機 vault 路徑 — **絕對不要 commit 它**。
- 白名單檢查在每次操作前執行；無法透過 prompt 繞過。
- `obsidian delete --permanent` 被刻意阻擋；檔案會移入 vault 垃圾桶而非永久刪除。

## 測試

測試套件針對 `scripts/validate_config.py`，涵蓋：

| Class                             | 測試內容                                          |
| --------------------------------- | ------------------------------------------------- |
| `TestParseConfig`                 | Markdown 設定解析：所有鍵類型、邊界案例、值含冒號 |
| `TestIsPlaceholder`               | 佔位符 token 偵測（大小寫不敏感、所有 token）     |
| `TestValidateFileMissing`         | 設定檔不存在時優雅處理錯誤                        |
| `TestValidateMissingRequiredKeys` | 缺少或空白的必要欄位導致失敗                      |
| `TestValidatePlaceholders`        | 模板預設值被正確拒絕                              |
| `TestValidateWhitelistMismatch`   | DEFAULT_VAULT 必須出現在 VAULT_WHITELIST 中       |
| `TestValidateSuccess`             | 有效設定通過；輸出內容與警告邏輯正確              |

**執行測試：**

```bash
cd scripts
python -m pytest tests/ -v
```

需要 `pytest`（`pip install pytest`）。

## 貢獻

歡迎提交 Issue 和 Pull Request。請確保 `OBSIDIAN_CONFIG.local.md` 不包含在任何 patch 中。

## 授權

MIT — 詳見 [LICENSE](LICENSE)。
