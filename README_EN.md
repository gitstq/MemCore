<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<h1 align="center">🧠 MemCore</h1>

<p align="center">
  <strong>Lightweight AI Agent Persistent Memory Engine</strong>
</p>

<p align="center">
  <a href="README.md">简体中文</a> •
  <a href="README_zh-TW.md">繁體中文</a> •
  <a href="README_EN.md">English</a>
</p>

---

## 🎉 Introduction

**MemCore** is a lightweight persistent memory engine designed specifically for AI coding agents. It helps AI assistants "remember" important information such as user preferences, design decisions, and code patterns without needing to re-explain them in every session.

### 💡 Problems Solved

- 🔁 **Repetitive Explanations**: Re-explaining project architecture and preferences in every new session
- 📝 **Context Loss**: Built-in memory (like CLAUDE.md) has limited capacity and becomes outdated
- 🎯 **Forgotten Decisions**: Important design decisions cannot be retained across sessions
- 🐛 **Recurring Errors**: Solutions to resolved errors cannot be remembered

### ✨ Key Differentiators

| Feature | MemCore | Other Solutions |
|---------|---------|-----------------|
| Dependencies | ✅ Zero dependencies, pure Python | ❌ Requires vector databases |
| Storage | ✅ SQLite/JSON/Memory | ❌ Only specific backends |
| Search | ✅ TF-IDF + BM25 hybrid | ❌ Keyword matching only |
| TUI | ✅ Built-in interactive UI | ❌ None |
| Export | ✅ JSON import/export | ❌ None |

---

## ✨ Core Features

### 📦 Zero Dependencies
- Pure Python 3.8+ implementation, no external dependencies required
- Works out of the box, no vector database or embedding model configuration needed

### 🗄️ Multiple Storage Backends
- **SQLite**: Default persistent storage with full-text search support
- **JSON**: Simple and portable, suitable for small projects
- **Memory**: In-memory mode, ideal for testing and temporary sessions

### 🔍 Hybrid Search Engine
- **TF-IDF**: Good for rare terms and long documents
- **BM25**: Better term frequency normalization
- **Hybrid Scoring**: Combines both for optimal search results

### 🎯 Session Management
- Session-based memory organization
- Automatic memory-session association
- Support for independent memory across multiple projects

### 🏷️ Classification & Tags
- 7 memory types: fact, preference, context, decision, pattern, error, insight
- Flexible tagging system
- Confidence scoring

### 📊 Analytics & Insights
- Memory statistics
- Access frequency tracking
- Context summary generation

### 🖥️ TUI Interactive Interface
- Terminal interactive dashboard
- Quick browsing and searching
- Keyboard shortcut operations

---

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- No additional dependencies required

### Installation

```bash
# Install from PyPI (recommended)
pip install memcore

# Or install from source
git clone https://github.com/gitstq/MemCore.git
cd MemCore
pip install -e .
```

### Basic Usage

```python
from memcore import MemoryEngine

# Initialize engine
engine = MemoryEngine()

# Store memory
engine.remember(
    "User prefers dark theme",
    memory_type="preference",
    tags=["ui", "theme"]
)

# Search memories
results = engine.recall("dark theme")
for result in results:
    print(f"[{result.score:.2f}] {result.memory.content}")
```

### CLI Usage

```bash
# Store memory
memcore remember "User prefers dark theme" --type preference --tags ui,theme

# Search memories
memcore recall "dark theme"

# List all memories
memcore list

# View statistics
memcore stats

# Launch TUI interface
memcore tui
```

---

## 📖 Detailed Usage Guide

### Memory Types

| Type | Description | Use Case |
|------|-------------|----------|
| 📌 fact | Factual information | Project config, tech stack info |
| ⭐ preference | User preferences | UI theme, coding style |
| 📍 context | Contextual information | Current task background |
| 🎯 decision | Design decisions | Architecture choices, tech selection |
| 🔄 pattern | Code patterns | Common code snippets, design patterns |
| ❗ error | Error solutions | Fixed bugs and solutions |
| 💡 insight | Insights and learnings | Best practices, experience summaries |

### Convenience Methods

```python
# Store preference
engine.remember_preference("Use space indentation, 4 spaces")

# Store decision
engine.remember_decision("Choose SQLite for local storage")

# Store code pattern
engine.remember_pattern("Use Repository pattern for data access")

# Store error solution
engine.remember_error_solution("ImportError: Add __init__.py to make directory a package")

# Store insight
engine.remember_insight("TF-IDF performs better for short text search")
```

### Session Management

```python
# Start session
session = engine.start_session(project_path="/my/project")

# Store memory (automatically associated with current session)
engine.remember("This is a session-related memory")

# End session
engine.end_session()
```

### Import/Export

```python
# Export memories
engine.export_memories("memories_backup.json")

# Import memories
engine.import_memories("memories_backup.json")
```

### Context Injection

```python
# Get formatted context summary (for injecting into AI prompts)
context = engine.get_context_summary(max_memories=20)
print(context)
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Dependencies First**: Ensure it runs in any Python environment
2. **Simplicity First**: Simple and intuitive API design, low learning curve
3. **Extensibility**: Pluggable storage backends, easy to extend

### Tech Stack Choices

- **SQLite**: Mature and stable, supports full-text search, no additional services needed
- **TF-IDF + BM25**: Classic text search algorithms, no embedding models required
- **Dataclass**: Python native data structures, type-safe

### Future Roadmap

- [ ] Optional vector embedding support
- [ ] Redis storage backend
- [ ] MCP server integration
- [ ] Web Dashboard
- [ ] Memory deduplication optimization
- [ ] Memory expiration policies

---

## 📦 Packaging & Deployment

### Local Build

```bash
# Install build tools
pip install build

# Build package
python -m build

# Generated packages in dist/ directory
```

### Publish to PyPI

```bash
# Install twine
pip install twine

# Upload to PyPI
twine upload dist/*
```

---

## 🤝 Contributing

We welcome all forms of contributions!

### Submitting PRs

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add some feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

### Commit Convention

Follow Angular commit convention:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related

---

## 📄 License

This project is licensed under the **MIT License**.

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
