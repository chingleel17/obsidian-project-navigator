# OBSIDIAN_CONFIG.template.md

> 本檔為模板，可提交到版本控制。
> 請將實際值填入專案目錄下的 `.agents/skills/obsidian-project-navigator/OBSIDIAN_CONFIG.local.md`。

## 必要設定

- DEFAULT_VAULT: MyVault
- VAULT_WHITELIST: MyVault

## 選填設定

- PROJECT_FOLDER: MyProject/
- PROJECT_NAME: 我的專案
- DEFAULT_TEMPLATE:
- VAULT_PATH: C:\Users\username\Documents\MyVault

## 說明

- DEFAULT_VAULT：此專案預設操作的 vault 名稱（需與 Obsidian 內完全一致，區分大小寫）
- VAULT_WHITELIST：允許此 skill 存取的 vault 清單（逗號分隔），不在此清單的 vault 一律拒絕存取
- PROJECT_FOLDER：專案文件在 vault 中的資料夾路徑（如 `MyProject/`），新建文件時預設放在此處；留空則使用 vault 根目錄
- PROJECT_NAME：專案顯示名稱，僅用於 log 輸出，留空亦可
- DEFAULT_TEMPLATE：新建筆記時若未指定模板，使用此值（留空則不套用模板）
- VAULT_PATH：vault 的磁碟絕對路徑（CLI 不可用時直接讀寫檔案使用，選填）
