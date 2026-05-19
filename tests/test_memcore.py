"""
Tests for MemCore memory engine.
"""

import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import os

from memcore import MemoryEngine, Memory, MemoryType, Session
from memcore.storage import SQLiteStorage, JSONStorage, MemoryStorage
from memcore.search import HybridSearch, TextProcessor


class TestMemory:
    """Tests for Memory model."""
    
    def test_memory_creation(self):
        """Test creating a memory."""
        memory = Memory(
            content="Test memory content",
            memory_type=MemoryType.FACT,
            tags=["test", "unit"],
        )
        
        assert memory.content == "Test memory content"
        assert memory.memory_type == MemoryType.FACT
        assert memory.tags == ["test", "unit"]
        assert memory.confidence == 1.0
        assert memory.id is not None
        assert memory.created_at is not None
    
    def test_memory_type_from_string(self):
        """Test creating memory type from string."""
        memory = Memory(
            content="Test",
            memory_type="preference",
        )
        assert memory.memory_type == MemoryType.PREFERENCE
    
    def test_memory_touch(self):
        """Test memory access tracking."""
        memory = Memory(content="Test")
        assert memory.access_count == 0
        assert memory.last_accessed is None
        
        memory.touch()
        assert memory.access_count == 1
        assert memory.last_accessed is not None
    
    def test_memory_update(self):
        """Test memory update."""
        memory = Memory(content="Original")
        memory.update(content="Updated", confidence=0.8)
        
        assert memory.content == "Updated"
        assert memory.confidence == 0.8
    
    def test_memory_serialization(self):
        """Test memory to_dict and from_dict."""
        original = Memory(
            content="Test content",
            memory_type=MemoryType.DECISION,
            tags=["important"],
            confidence=0.9,
        )
        
        data = original.to_dict()
        restored = Memory.from_dict(data)
        
        assert restored.content == original.content
        assert restored.memory_type == original.memory_type
        assert restored.tags == original.tags
        assert restored.confidence == original.confidence


class TestSession:
    """Tests for Session model."""
    
    def test_session_creation(self):
        """Test creating a session."""
        session = Session(
            project_path="/test/project",
            agent_name="claude-code",
        )
        
        assert session.project_path == "/test/project"
        assert session.agent_name == "claude-code"
        assert session.id is not None
        assert session.started_at is not None
        assert session.ended_at is None
    
    def test_session_end(self):
        """Test ending a session."""
        session = Session(project_path="/test")
        session.end()
        
        assert session.ended_at is not None
        assert session.duration_seconds is not None


class TestStorage:
    """Tests for storage backends."""
    
    def test_memory_storage(self):
        """Test in-memory storage."""
        storage = MemoryStorage()
        
        memory = Memory(content="Test memory")
        storage.save_memory(memory)
        
        retrieved = storage.get_memory(memory.id)
        assert retrieved is not None
        assert retrieved.content == "Test memory"
        
        all_memories = storage.get_all_memories()
        assert len(all_memories) == 1
        
        assert storage.delete_memory(memory.id)
        assert storage.get_memory(memory.id) is None
    
    def test_sqlite_storage(self):
        """Test SQLite storage."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = SQLiteStorage(db_path)
            
            memory = Memory(
                content="SQLite test",
                memory_type=MemoryType.PREFERENCE,
                tags=["test"],
            )
            storage.save_memory(memory)
            
            retrieved = storage.get_memory(memory.id)
            assert retrieved is not None
            assert retrieved.content == "SQLite test"
            assert retrieved.memory_type == MemoryType.PREFERENCE
            
            # Test search
            results = storage.search_memories("SQLite")
            assert len(results) == 1
    
    def test_json_storage(self):
        """Test JSON storage."""
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test.json")
            storage = JSONStorage(json_path)
            
            memory = Memory(content="JSON test")
            storage.save_memory(memory)
            
            # Verify file exists
            assert os.path.exists(json_path)
            
            # Create new storage instance to test persistence
            storage2 = JSONStorage(json_path)
            retrieved = storage2.get_memory(memory.id)
            assert retrieved is not None
            assert retrieved.content == "JSON test"


class TestSearch:
    """Tests for search functionality."""
    
    def test_text_processor(self):
        """Test text tokenization."""
        tokens = TextProcessor.tokenize("Hello World! This is a test.")
        
        assert "hello" in tokens
        assert "world" in tokens
        assert "test" in tokens
        # Stop words should be removed
        assert "is" not in tokens
        assert "a" not in tokens
    
    def test_hybrid_search(self):
        """Test hybrid search."""
        from memcore.models import Memory as TestMemory
        
        search = HybridSearch()
        
        # Create test memories
        memories = {
            "1": TestMemory(content="Python is a programming language", id="1"),
            "2": TestMemory(content="JavaScript is also a programming language", id="2"),
            "3": TestMemory(content="Apples are fruits", id="3"),
        }
        
        # Index some documents
        for doc_id, memory in memories.items():
            search.index(doc_id, memory.content)
        
        # Search for programming
        results = search.search("programming", memories=memories)
        assert len(results) >= 2
        
        # Search for Python
        results = search.search("Python", memories=memories)
        assert len(results) >= 1


class TestMemoryEngine:
    """Tests for MemoryEngine."""
    
    def test_remember_and_recall(self):
        """Test storing and retrieving memories."""
        engine = MemoryEngine(storage="memory")
        
        # Store a memory
        memory = engine.remember(
            content="User prefers dark mode",
            memory_type=MemoryType.PREFERENCE,
            tags=["ui", "theme"],
        )
        
        assert memory.id is not None
        
        # Recall the memory
        results = engine.recall("dark mode")
        assert len(results) >= 1
        assert "dark mode" in results[0].memory.content.lower()
    
    def test_session_management(self):
        """Test session management."""
        engine = MemoryEngine(storage="memory")
        
        session = engine.start_session(project_path="/test/project")
        assert session is not None
        assert session.project_path == "/test/project"
        
        # Store memory in session
        engine.remember("Session memory")
        
        # End session
        ended = engine.end_session()
        assert ended is not None
        assert ended.duration_seconds is not None
    
    def test_memory_types(self):
        """Test different memory types."""
        engine = MemoryEngine(storage="memory")
        
        # Store different types
        engine.remember_preference("User likes Python")
        engine.remember_decision("Use SQLite for storage")
        engine.remember_pattern("Repository pattern for data access")
        engine.remember_error_solution("Fix import error by adding __init__.py")
        engine.remember_insight("TF-IDF works well for short texts")
        
        # Verify counts
        memories = engine.get_all_memories()
        assert len(memories) == 5
        
        # Filter by type
        preferences = engine.get_all_memories(memory_type=MemoryType.PREFERENCE)
        assert len(preferences) == 1
    
    def test_stats(self):
        """Test memory statistics."""
        engine = MemoryEngine(storage="memory")
        
        engine.remember("Memory 1", memory_type=MemoryType.FACT)
        engine.remember("Memory 2", memory_type=MemoryType.FACT)
        engine.remember("Memory 3", memory_type=MemoryType.PREFERENCE)
        
        stats = engine.get_stats()
        
        assert stats.total_memories == 3
        assert "fact" in stats.memories_by_type
        assert stats.memories_by_type["fact"] == 2
    
    def test_export_import(self):
        """Test export and import."""
        engine = MemoryEngine(storage="memory")
        
        # Store some memories
        engine.remember("Export test 1")
        engine.remember("Export test 2")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            export_path = os.path.join(tmpdir, "export.json")
            
            # Export
            count = engine.export_memories(export_path)
            assert count == 2
            
            # Import to new engine
            engine2 = MemoryEngine(storage="memory")
            imported = engine2.import_memories(export_path)
            assert imported == 2
    
    def test_context_summary(self):
        """Test context summary generation."""
        engine = MemoryEngine(storage="memory")
        
        engine.remember("Test fact", memory_type=MemoryType.FACT)
        engine.remember("Test preference", memory_type=MemoryType.PREFERENCE)
        
        summary = engine.get_context_summary()
        
        assert "Memory Context" in summary
        assert "Fact" in summary
        assert "Preference" in summary


class TestCLI:
    """Tests for CLI functionality."""
    
    def test_cli_import(self):
        """Test CLI module imports correctly."""
        from memcore.cli import create_parser
        
        parser = create_parser()
        assert parser is not None
        
        # Test parsing remember command
        args = parser.parse_args(["remember", "test content"])
        assert args.command == "remember"
        assert args.content == "test content"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
