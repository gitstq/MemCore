"""
🧠 MemCore - Lightweight AI Agent Persistent Memory Engine
===========================================================

A zero-dependency persistent memory solution for AI coding agents.
Supports multiple storage backends, hybrid search, and session management.

Features:
- 📦 Zero external dependencies (pure Python 3.8+)
- 🗄️ Multiple storage backends (SQLite, JSON, Memory)
- 🔍 Hybrid search (TF-IDF + BM25)
- 🎯 Session-based memory management
- 🏷️ Tagging and categorization
- 📊 Memory analytics and insights
- 🖥️ Interactive TUI dashboard

Quick Start:
    >>> from memcore import MemoryEngine
    >>> engine = MemoryEngine()
    >>> engine.remember("User prefers dark mode", tags=["preference", "ui"])
    >>> results = engine.recall("dark mode")
"""

__version__ = "1.0.0"
__author__ = "MemCore Team"
__all__ = [
    "MemoryEngine",
    "Memory",
    "MemoryType",
    "StorageBackend",
    "SearchResult",
    "Session",
]

from memcore.core import MemoryEngine
from memcore.models import Memory, MemoryType, SearchResult, Session
from memcore.storage import StorageBackend
