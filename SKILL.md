---
name: obsidian-project-navigator
description: >
  查詢、建立、更新、瀏覽 Obsidian vault 中的專案文件。當用戶提到「查 Obsidian」、
  「在 vault 找文件」、「建立規格文件」、「更新 Obsidian 筆記」、「查專案文件」、
  「記錄到 Obsidian」、「在 Obsidian 新增」、「搜尋 vault」或任何涉及 Obsidian
  文件管理的操作，務必使用此 skill。即使用戶只說「幫我找一下這個功能的規格」，
  只要語境是在查詢本地知識庫或專案文件，都應優先觸發此 skill。
  本 skill 與專案任務管理工具（如 notion-navigator）並行運作：
  任務追蹤工具管待辦與進度，Obsidian 管規格文件與知識庫。
---

Base directory for this skill: (由使用此 skill 的 agent 的 skill 路徑決定)

## 目標

透過 Obsidian CLI（原生指令）操作指定 vault，協助查詢、建立、更新、瀏覽專案文件。
每個專案有自己的本機設定，skill 本體通用於多個專案。

---

## 目錄結構

```
obsidian-project-navigator/
├── SKILL.md                               ← 核心流程（本檔）
├── .gitignore                             ← 確保 local config 不被版控
├── scripts/validate_config.py            ← 設定檔驗證
├── references/obsidian-operations.md     ← 進階操作語法補充
└── assets/OBSIDIAN_CONFIG.template.md    ← 設定檔模板（可版控）
```

---

## 初始化：確認 Obsidian CLI 可用性

**每次啟動前**，依下列順序確認操作方式是否可用：

### 步驟 1：偵測 CLI

```bash
obsidian version
```

- **成功**（有版本號輸出）→ 使用 CLI，繼續步驟 2
- **失敗** → 偵測 URI Scheme 是否可用（見步驟 1b）

> CLI 需要 Obsidian 桌面 app 保持開啟。若指令成功但後續操作無回應，
> 提醒用戶：「請確認 Obsidian 桌面應用程式已開啟。」

### 步驟 1b：URI Scheme fallback

若 CLI 不可用，改用 URI Scheme（Windows 用 `start`，macOS 用 `open`）：

```bash
# Windows
start obsidian://open?vault=VaultName

# macOS
open obsidian://open?vault=VaultName
```

若 URI Scheme 也失敗，詢問用戶：

> Obsidian CLI 與 URI Scheme 都無法正常運作。可能原因：
> 1. Obsidian 尚未安裝 → 是否需要協助安裝？（https://obsidian.md/download）
> 2. 版本過舊（需 v1.12.4+）→ 請更新安裝程式後重試
> 3. 環境 PATH 問題 → 是否需要協助設定？

### 步驟 2：驗證 vault 可存取

CLI 可用後：

```bash
obsidian vaults
```

確認輸出中包含設定檔指定的 `DEFAULT_VAULT`。若不在清單中，告知用戶 vault 名稱可能有誤。

---

## 設定方式（Private Config Pattern）

每個專案有自己的本機設定，skill 本體通用。

### 設定檔讀取順序

1. `<專案根目錄>/.agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md`（優先）
2. `<專案根目錄>/.github/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md`
3. `assets/OBSIDIAN_CONFIG.template.md`（僅作欄位參考，不含實際值）

> **重要**：設定檔依照「當前工作目錄」解析路徑，不同專案就有不同的設定。
> 若不確定當前專案，先詢問用戶確認。

### 首次初始化

找不到 local 設定檔時：

1. **詢問用戶**：
   - `DEFAULT_VAULT`：這個專案主要使用哪個 vault？
   - `PROJECT_FOLDER`：專案文件存放在 vault 中的哪個資料夾？（例如：`MyProject/` 或留空使用根目錄）
   - `VAULT_WHITELIST`：允許此 skill 存取哪些 vault？（通常與 DEFAULT_VAULT 相同）

2. **建立設定檔**：
   ```
   <專案根目錄>/.agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md
   ```

3. **確保 .gitignore 生效**，防止設定被版控（見下方規範）

4. **執行驗證**：
   ```bash
   python "scripts/validate_config.py" --config ".agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md"
   ```

### .gitignore 保護設定

設定檔包含本機路徑與 vault 名稱，不應進入版本控制。執行以下任一方式：

**方式 A**：在專案 `.gitignore` 加入：
```
.agents/skills/**/OBSIDIAN_CONFIG.local.md
```

**方式 B**：將本 skill 目錄下的 `.gitignore` 複製到專案的 `.agents/skills/obsidian-project-navigator/` 下：
```
# skill 目錄下的 .gitignore 內容
OBSIDIAN_CONFIG.local.md
```

### 必要設定鍵

| 鍵名               | 說明                                     |
| ------------------ | ---------------------------------------- |
| `DEFAULT_VAULT`    | 預設 vault 名稱（需與 Obsidian 內完全一致）|
| `VAULT_WHITELIST`  | 允許存取的 vault 清單（逗號分隔）         |

### 選填設定鍵

| 鍵名                | 說明                                           |
| ------------------- | ---------------------------------------------- |
| `PROJECT_FOLDER`    | 專案文件在 vault 中的資料夾路徑                |
| `DEFAULT_TEMPLATE`  | 新建文件時套用的預設模板名稱                   |
| `VAULT_PATH`        | vault 的磁碟路徑（方便直接讀寫時使用）         |
| `PROJECT_NAME`      | 專案顯示名稱（用於 log 輸出）                  |

---

## 存取控制規範（核心）

每次操作前必須：

1. 讀取設定檔，取得 `VAULT_WHITELIST`
2. 確認目標 vault 在白名單內；若不在，立即停止
3. 未指定 vault 時，使用 `DEFAULT_VAULT`
4. 若 `PROJECT_FOLDER` 有設定，操作時預設限縮在該資料夾下

```
白名單檢查：
請求 vault → 在 VAULT_WHITELIST？→ 是 → 執行
                                 ↓ 否
                         停止 + 告知可用的 vault 清單
```

---

## 操作流程

### 每次操作的標準步驟

```
1. 讀取設定檔（確認 DEFAULT_VAULT、VAULT_WHITELIST、PROJECT_FOLDER）
2. 白名單檢查
3. 確認 Obsidian CLI 可用（如尚未確認）
4. 執行對應操作
5. 回報結果
```

---

## 常用操作範例

以下範例以 `{VAULT}` 代表 `DEFAULT_VAULT`、`{FOLDER}` 代表 `PROJECT_FOLDER`，
執行時替換為設定檔中的實際值。

### 搜尋文件

```bash
# 全文搜尋
obsidian search query="關鍵字" vault="{VAULT}"

# 標籤搜尋
obsidian search query="[tag:規格]" vault="{VAULT}"

# 限制數量、JSON 格式
obsidian search query="API 文件" limit=10 format=json vault="{VAULT}"
```

### 讀取文件

```bash
# 用名稱讀取（wikilink 解析）
obsidian read file="文件名稱" vault="{VAULT}"

# 用路徑讀取
obsidian read path="{FOLDER}/子目錄/文件.md" vault="{VAULT}"
```

### 建立新文件

```bash
# 建立在專案資料夾下
obsidian create name="新功能規格" path="{FOLDER}/" vault="{VAULT}"

# 帶初始內容
obsidian create name="會議記錄 2026-04-01" path="{FOLDER}/會議/" content="# 會議記錄\n\n## 出席人員\n\n## 討論事項" vault="{VAULT}"

# 套用模板（DEFAULT_TEMPLATE 或指定名稱）
obsidian create name="Sprint 計畫" path="{FOLDER}/Sprint/" template="{DEFAULT_TEMPLATE}" vault="{VAULT}"
```

### 更新既有文件

```bash
# 在文件末尾附加
obsidian append file="文件名稱" content="\n## 新增章節\n\n內容" vault="{VAULT}"

# 在文件開頭插入
obsidian prepend file="Inbox" content="## 待處理項目\n\n" vault="{VAULT}"

# 更新 frontmatter 屬性
obsidian properties:set file="文件名稱" status=完成 vault="{VAULT}"
```

### 瀏覽結構

```bash
# 查看 vault 資料夾樹狀結構
obsidian folders format=tree vault="{VAULT}"

# 列出專案資料夾下的文件
obsidian files folder="{FOLDER}/" vault="{VAULT}"

# 列出所有已知 vault
obsidian vaults
```

---

## 與其他工具的分工建議

本 skill 專注於文件與知識庫管理。若專案同時使用任務管理工具（如 notion-navigator
或其他 issue tracker），建議分工如下：

| 類型     | 建議工具                    | 內容範例                           |
| -------- | --------------------------- | ---------------------------------- |
| 任務追蹤 | notion-navigator 或 issue tracker | 需求、Sprint、任務狀態、優先度 |
| 知識文件 | obsidian-project-navigator  | 規格、設計決策、會議記錄、研究筆記 |

若用戶一次請求涉及兩者（如「記下這個需求，也建立對應規格文件」），
先執行任務管理工具的操作，再執行 Obsidian 文件建立。

具體分工視各專案設定而定，不強制依賴任何特定工具。

---

## 安全限制

| 限制項目                  | 原因                                                   |
| ------------------------- | ------------------------------------------------------ |
| 禁用 `obsidian eval`      | 可執行任意 JavaScript，具高風險                        |
| 禁用 `delete --permanent` | 不可逆，可能導致資料遺失；需刪除請用一般 `delete`      |
| 白名單以外的 vault        | 防止誤操作或資料洩漏                                   |

---

## 補充文件

- 需要查詢完整 CLI 指令語法時，讀 `references/obsidian-operations.md`
- 設定檔格式參考 `assets/OBSIDIAN_CONFIG.template.md`
