<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<h1 align="center">🧠 MemCore</h1>

<p align="center">
  <strong>輕量級AI Agent持久化記憶引擎</strong>
</p>

<p align="center">
  <a href="README.md">简体中文</a> •
  <a href="README_zh-TW.md">繁體中文</a> •
  <a href="README_EN.md">English</a>
</p>

---

## 🎉 專案介紹

**MemCore** 是一個專為AI編碼代理設計的輕量級持久化記憶引擎。它能夠幫助AI助手「記住」使用者偏好、設計決策、程式碼模式等重要資訊，無需每次會話重新解釋。

### 💡 解決的痛點

- 🔁 **重複解釋**：每次新會話都要重新說明專案架構和偏好
- 📝 **上下文遺失**：內建記憶（如CLAUDE.md）容量有限且容易過時
- 🎯 **決策遺忘**：重要的設計決策無法跨會話保留
- 🐛 **錯誤重現**：已解決的錯誤方案無法被記住

### ✨ 自研差異化亮點

| 特性 | MemCore | 其他方案 |
|------|---------|----------|
| 依賴 | ✅ 零依賴，純Python | ❌ 需要向量資料庫等 |
| 儲存 | ✅ SQLite/JSON/Memory | ❌ 僅支援特定後端 |
| 搜尋 | ✅ TF-IDF + BM25混合 | ❌ 僅關鍵字匹配 |
| TUI | ✅ 內建互動介面 | ❌ 無 |
| 匯出 | ✅ JSON匯入匯出 | ❌ 無 |

---

## ✨ 核心特性

### 📦 零依賴
- 純Python 3.8+實現，無需安裝任何外部依賴
- 開箱即用，無需配置向量資料庫或嵌入模型

### 🗄️ 多儲存後端
- **SQLite**：預設持久化儲存，支援全文搜尋
- **JSON**：簡單便攜，適合小型專案
- **Memory**：記憶體模式，適合測試和臨時會話

### 🔍 混合搜尋引擎
- **TF-IDF**：適合稀有詞和長文件
- **BM25**：更好的詞頻歸一化
- **混合評分**：結合兩者優勢，提供最佳搜尋結果

### 🎯 會話管理
- 基於會話的記憶組織
- 自動關聯記憶與會話
- 支援多專案獨立記憶

### 🏷️ 分類與標籤
- 7種記憶類型：事實、偏好、上下文、決策、模式、錯誤、洞察
- 靈活的標籤系統
- 信心度評分

### 📊 分析與洞察
- 記憶統計資訊
- 存取頻率追蹤
- 上下文摘要生成

### 🖥️ TUI互動介面
- 終端互動式儀表板
- 快速瀏覽和搜尋
- 鍵盤快捷鍵操作

---

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- 無需額外依賴

### 安裝

```bash
# 從PyPI安裝（推薦）
pip install memcore

# 或從原始碼安裝
git clone https://github.com/gitstq/MemCore.git
cd MemCore
pip install -e .
```

### 基本使用

```python
from memcore import MemoryEngine

# 初始化引擎
engine = MemoryEngine()

# 儲存記憶
engine.remember(
    "使用者偏好深色主題",
    memory_type="preference",
    tags=["ui", "theme"]
)

# 搜尋記憶
results = engine.recall("深色主題")
for result in results:
    print(f"[{result.score:.2f}] {result.memory.content}")
```

### 命令列使用

```bash
# 儲存記憶
memcore remember "使用者偏好深色主題" --type preference --tags ui,theme

# 搜尋記憶
memcore recall "深色主題"

# 列出所有記憶
memcore list

# 查看統計
memcore stats

# 啟動TUI介面
memcore tui
```

---

## 📖 詳細使用指南

### 記憶類型

| 類型 | 說明 | 使用場景 |
|------|------|----------|
| 📌 fact | 事實資訊 | 專案配置、技術堆疊資訊 |
| ⭐ preference | 使用者偏好 | UI主題、編碼風格 |
| 📍 context | 上下文資訊 | 當前任務背景 |
| 🎯 decision | 設計決策 | 架構選擇、技術選型 |
| 🔄 pattern | 程式碼模式 | 常用程式碼片段、設計模式 |
| ❗ error | 錯誤解決方案 | 已修復的bug及解決方案 |
| 💡 insight | 洞察與學習 | 最佳實踐、經驗總結 |

### 便捷方法

```python
# 儲存偏好
engine.remember_preference("使用空格縮排，4個空格")

# 儲存決策
engine.remember_decision("選擇SQLite作為本地儲存")

# 儲存程式碼模式
engine.remember_pattern("使用Repository模式處理資料存取")

# 儲存錯誤解決方案
engine.remember_error_solution("ImportError: 加入__init__.py使目錄成為套件")

# 儲存洞察
engine.remember_insight("TF-IDF在短文字搜尋中表現更好")
```

### 會話管理

```python
# 開始會話
session = engine.start_session(project_path="/my/project")

# 儲存記憶（自動關聯到當前會話）
engine.remember("這是會話相關的記憶")

# 結束會話
engine.end_session()
```

### 匯入匯出

```python
# 匯出記憶
engine.export_memories("memories_backup.json")

# 匯入記憶
engine.import_memories("memories_backup.json")
```

### 上下文注入

```python
# 取得格式化的上下文摘要（用於注入到AI提示詞）
context = engine.get_context_summary(max_memories=20)
print(context)
```

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴優先**：確保在任何Python環境中都能執行
2. **簡單至上**：API設計簡潔直觀，學習成本低
3. **可擴展性**：儲存後端可插拔，易於擴展

### 技術選型

- **SQLite**：成熟穩定，支援全文搜尋，無需額外服務
- **TF-IDF + BM25**：經典的文字搜尋演算法，無需嵌入模型
- **Dataclass**：Python原生資料結構，型別安全

### 後續迭代計畫

- [ ] 支援向量嵌入（可選）
- [ ] 支援Redis儲存後端
- [ ] MCP伺服器整合
- [ ] Web Dashboard
- [ ] 記憶去重優化
- [ ] 記憶過期策略

---

## 📦 打包與部署指南

### 本地打包

```bash
# 安裝構建工具
pip install build

# 構建套件
python -m build

# 生成的套件在 dist/ 目錄
```

### 發布到PyPI

```bash
# 安裝twine
pip install twine

# 上傳到PyPI
twine upload dist/*
```

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

### 提交PR

1. Fork本儲存庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: 加入某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 建立Pull Request

### 提交規範

遵循Angular提交規範：
- `feat:` 新功能
- `fix:` 修復問題
- `docs:` 文檔更新
- `refactor:` 程式碼重構
- `test:` 測試相關

---

## 📄 開源協議

本專案採用 **MIT License** 開源協議。

```
MIT License

Copyright (c) 2024 MemCore Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by MemCore Team
</p>
