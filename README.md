<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<h1 align="center">🧠 MemCore</h1>

<p align="center">
  <strong>Lightweight AI Agent Persistent Memory Engine</strong><br>
  <sub>轻量级AI Agent持久化记忆引擎</sub>
</p>

<p align="center">
  <a href="README.md">简体中文</a> •
  <a href="README_zh-TW.md">繁體中文</a> •
  <a href="README_EN.md">English</a>
</p>

---

## 🎉 项目介绍

**MemCore** 是一个专为AI编码代理设计的轻量级持久化记忆引擎。它能够帮助AI助手"记住"用户偏好、设计决策、代码模式等重要信息，无需每次会话重新解释。

### 💡 解决的痛点

- 🔁 **重复解释**：每次新会话都要重新说明项目架构和偏好
- 📝 **上下文丢失**：内置记忆（如CLAUDE.md）容量有限且容易过时
- 🎯 **决策遗忘**：重要的设计决策无法跨会话保留
- 🐛 **错误重现**：已解决的错误方案无法被记住

### ✨ 自研差异化亮点

| 特性 | MemCore | 其他方案 |
|------|---------|----------|
| 依赖 | ✅ 零依赖，纯Python | ❌ 需要向量数据库等 |
| 存储 | ✅ SQLite/JSON/Memory | ❌ 仅支持特定后端 |
| 搜索 | ✅ TF-IDF + BM25混合 | ❌ 仅关键词匹配 |
| TUI | ✅ 内置交互界面 | ❌ 无 |
| 导出 | ✅ JSON导入导出 | ❌ 无 |

---

## ✨ 核心特性

### 📦 零依赖
- 纯Python 3.8+实现，无需安装任何外部依赖
- 开箱即用，无需配置向量数据库或嵌入模型

### 🗄️ 多存储后端
- **SQLite**：默认持久化存储，支持全文搜索
- **JSON**：简单便携，适合小型项目
- **Memory**：内存模式，适合测试和临时会话

### 🔍 混合搜索引擎
- **TF-IDF**：适合稀有词和长文档
- **BM25**：更好的词频归一化
- **混合评分**：结合两者优势，提供最佳搜索结果

### 🎯 会话管理
- 基于会话的记忆组织
- 自动关联记忆与会话
- 支持多项目独立记忆

### 🏷️ 分类与标签
- 7种记忆类型：事实、偏好、上下文、决策、模式、错误、洞察
- 灵活的标签系统
- 置信度评分

### 📊 分析与洞察
- 记忆统计信息
- 访问频率追踪
- 上下文摘要生成

### 🖥️ TUI交互界面
- 终端交互式仪表盘
- 快速浏览和搜索
- 键盘快捷键操作

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 无需额外依赖

### 安装

```bash
# 从PyPI安装（推荐）
pip install memcore

# 或从源码安装
git clone https://github.com/gitstq/MemCore.git
cd MemCore
pip install -e .
```

### 基本使用

```python
from memcore import MemoryEngine

# 初始化引擎
engine = MemoryEngine()

# 存储记忆
engine.remember(
    "用户偏好深色主题",
    memory_type="preference",
    tags=["ui", "theme"]
)

# 搜索记忆
results = engine.recall("深色主题")
for result in results:
    print(f"[{result.score:.2f}] {result.memory.content}")
```

### 命令行使用

```bash
# 存储记忆
memcore remember "用户偏好深色主题" --type preference --tags ui,theme

# 搜索记忆
memcore recall "深色主题"

# 列出所有记忆
memcore list

# 查看统计
memcore stats

# 启动TUI界面
memcore tui
```

---

## 📖 详细使用指南

### 记忆类型

| 类型 | 说明 | 使用场景 |
|------|------|----------|
| 📌 fact | 事实信息 | 项目配置、技术栈信息 |
| ⭐ preference | 用户偏好 | UI主题、编码风格 |
| 📍 context | 上下文信息 | 当前任务背景 |
| 🎯 decision | 设计决策 | 架构选择、技术选型 |
| 🔄 pattern | 代码模式 | 常用代码片段、设计模式 |
| ❗ error | 错误解决方案 | 已修复的bug及解决方案 |
| 💡 insight | 洞察与学习 | 最佳实践、经验总结 |

### 便捷方法

```python
# 存储偏好
engine.remember_preference("使用空格缩进，4个空格")

# 存储决策
engine.remember_decision("选择SQLite作为本地存储")

# 存储代码模式
engine.remember_pattern("使用Repository模式处理数据访问")

# 存储错误解决方案
engine.remember_error_solution("ImportError: 添加__init__.py使目录成为包")

# 存储洞察
engine.remember_insight("TF-IDF在短文本搜索中表现更好")
```

### 会话管理

```python
# 开始会话
session = engine.start_session(project_path="/my/project")

# 存储记忆（自动关联到当前会话）
engine.remember("这是会话相关的记忆")

# 结束会话
engine.end_session()
```

### 导入导出

```python
# 导出记忆
engine.export_memories("memories_backup.json")

# 导入记忆
engine.import_memories("memories_backup.json")
```

### 上下文注入

```python
# 获取格式化的上下文摘要（用于注入到AI提示词）
context = engine.get_context_summary(max_memories=20)
print(context)
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖优先**：确保在任何Python环境中都能运行
2. **简单至上**：API设计简洁直观，学习成本低
3. **可扩展性**：存储后端可插拔，易于扩展

### 技术选型

- **SQLite**：成熟稳定，支持全文搜索，无需额外服务
- **TF-IDF + BM25**：经典的文本搜索算法，无需嵌入模型
- **Dataclass**：Python原生数据结构，类型安全

### 后续迭代计划

- [ ] 支持向量嵌入（可选）
- [ ] 支持Redis存储后端
- [ ] MCP服务器集成
- [ ] Web Dashboard
- [ ] 记忆去重优化
- [ ] 记忆过期策略

---

## 📦 打包与部署指南

### 本地打包

```bash
# 安装构建工具
pip install build

# 构建包
python -m build

# 生成的包在 dist/ 目录
```

### 发布到PyPI

```bash
# 安装twine
pip install twine

# 上传到PyPI
twine upload dist/*
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 提交PR

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建Pull Request

### 提交规范

遵循Angular提交规范：
- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

---

## 📄 开源协议

本项目采用 **MIT License** 开源协议。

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
