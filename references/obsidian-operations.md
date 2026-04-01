# Obsidian Project Navigator 進階操作補充

> 本檔補充 SKILL.md 未列出的進階語法與使用情境。
> 範例中以 `{VAULT}` 代表 DEFAULT_VAULT、`{FOLDER}` 代表 PROJECT_FOLDER，執行時替換為實際值。
> 基本 CLI 語法請直接查閱 [obsidian CLI 內建說明](https://help.obsidian.md/cli)。

---

## 目錄

1. [frontmatter 屬性操作](#frontmatter-屬性操作)
2. [標籤與連結管理](#標籤與連結管理)
3. [搜尋進階語法](#搜尋進階語法)
4. [直接讀寫 vault 檔案（非 CLI）](#直接讀寫-vault-檔案非-cli)
5. [URI Scheme fallback](#uri-scheme-fallback)

---

## frontmatter 屬性操作

```bash
# 讀取文件的所有屬性
obsidian properties file="文件名稱" vault="{VAULT}"

# 設定文字屬性
obsidian properties:set file="文件名稱" status=完成 vault="{VAULT}"

# 設定日期屬性
obsidian properties:set file="文件名稱" updated=2026-04-01 type=date vault="{VAULT}"

# 設定標籤陣列
obsidian properties:set file="文件名稱" tags="規格,後端,API" type=tags vault="{VAULT}"

# 移除屬性
obsidian properties:remove file="文件名稱" key=draft vault="{VAULT}"
```

---

## 標籤與連結管理

```bash
# 列出 vault 所有標籤（按使用頻率）
obsidian tags sort=count vault="{VAULT}"

# 找出所有含特定標籤的文件
obsidian tag tagname=規格 vault="{VAULT}"

# 查看文件的對外連結
obsidian links file="文件名稱" vault="{VAULT}"

# 查看指向某文件的反向連結
obsidian backlinks file="文件名稱" vault="{VAULT}"

# 找出失效的 [[連結]]
obsidian unresolved vault="{VAULT}"

# 找出孤立筆記（沒有任何連結）
obsidian orphans vault="{VAULT}"
```

---

## 搜尋進階語法

```bash
# 數值比較
obsidian search query="[priority:>3]" vault="{VAULT}"

# 多標籤篩選
obsidian search query="[tag:規格] [tag:API]" vault="{VAULT}"

# 帶上下文的搜尋（顯示匹配段落前後文字）
obsidian search:context query="WebSocket" vault="{VAULT}"
```

**搜尋輸出格式**：`json`、`csv`、`md`、`paths`、`yaml`、`tree`、`tsv`

---

## 直接讀寫 vault 檔案（非 CLI）

當 CLI 不可用，且設定了 `VAULT_PATH` 時，可直接操作檔案系統：

```python
import os
from pathlib import Path

# 從設定讀取
vault_path = Path("VAULT_PATH 的值")
project_folder = "PROJECT_FOLDER 的值"

# 搜尋所有 .md 檔案
for md_file in (vault_path / project_folder).rglob("*.md"):
    print(md_file.relative_to(vault_path))

# 讀取特定文件
content = (vault_path / project_folder / "文件名稱.md").read_text(encoding="utf-8")

# 新建文件
new_file = vault_path / project_folder / "新文件.md"
new_file.write_text("# 新文件\n\n內容", encoding="utf-8")
```

> 注意：直接讀寫不會觸發 Obsidian 的索引更新；若需要 Obsidian 識別新文件，
> 仍建議使用 CLI 或重開 Obsidian。

---

## URI Scheme fallback

CLI 完全不可用時的最後手段：

```bash
# Windows - 開啟 vault
start obsidian://open?vault=%E9%96%8B%E7%99%BC%E7%9B%B8%E9%97%9C%E8%B3%87%E6%96%99

# Windows - 開啟特定文件
start "obsidian://open?vault=%E9%96%8B%E7%99%BC%E7%9B%B8%E9%97%9C%E8%B3%87%E6%96%99&file=%E5%AE%A2%E6%9C%8D%E7%B3%BB%E7%B5%B1%2F%E8%A6%8F%E6%A0%BC%E6%96%87%E4%BB%B6"

# Windows - 建立新文件
start "obsidian://new?vault=VaultName&file=NewNote&content=Hello"
```

URI Scheme 中文字需 URL encode，可用 Python 協助：

```python
from urllib.parse import quote
vault = quote("{VAULT}")
file_path = quote("{FOLDER}/新文件名稱")
print(f"obsidian://open?vault={vault}&file={file_path}")
```

---

## 常見問題排查

| 問題                           | 可能原因                                  | 解法                                      |
| ------------------------------ | ----------------------------------------- | ----------------------------------------- |
| `obsidian` 指令找不到          | CLI 未安裝或版本過舊                      | 重新安裝 Obsidian（需 v1.12.4+）          |
| CLI 成功但操作無回應           | Obsidian 桌面 app 未開啟                  | 開啟 Obsidian 後重試                      |
| 搜尋沒有結果                   | vault 名稱不符、資料夾路徑錯誤            | 執行 `obsidian vaults` 確認名稱           |
| `delete --permanent` 被拒絕    | skill 安全限制                            | 使用 `obsidian delete file="..."` 移入垃圾桶 |
