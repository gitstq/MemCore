"""
Storage backends for MemCore memory engine.

Supports multiple storage backends:
- SQLite (default, persistent)
- JSON file (simple, portable)
- In-memory (fast, ephemeral)
"""

from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import sqlite3
import threading
from contextlib import contextmanager

from memcore.models import Memory, MemoryType, Session, MemoryStats


class StorageBackend(ABC):
    """Abstract base class for storage backends."""
    
    @abstractmethod
    def save_memory(self, memory: Memory) -> None:
        """Save a memory to storage."""
        pass
    
    @abstractmethod
    def get_memory(self, memory_id: str) -> Optional[Memory]:
        """Retrieve a memory by ID."""
        pass
    
    @abstractmethod
    def get_all_memories(self) -> List[Memory]:
        """Retrieve all memories."""
        pass
    
    @abstractmethod
    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory by ID."""
        pass
    
    @abstractmethod
    def search_memories(self, query: str, limit: int = 10) -> List[Memory]:
        """Search memories by content."""
        pass
    
    @abstractmethod
    def save_session(self, session: Session) -> None:
        """Save a session."""
        pass
    
    @abstractmethod
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        pass
    
    @abstractmethod
    def get_all_sessions(self) -> List[Session]:
        """Get all sessions."""
        pass
    
    @abstractmethod
    def get_stats(self) -> MemoryStats:
        """Get memory statistics."""
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Clear all data."""
        pass


class SQLiteStorage(StorageBackend):
    """
    SQLite-based persistent storage backend.
    
    Features:
    - Thread-safe with connection pooling
    - Full-text search support
    - Automatic schema migration
    - Efficient querying with indexes
    """
    
    SCHEMA_VERSION = 1
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize SQLite storage.
        
        Args:
            db_path: Path to SQLite database file. Defaults to ~/.memcore/memories.db
        """
        if db_path is None:
            db_path = str(Path.home() / ".memcore" / "memories.db")
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._local = threading.local()
        self._init_db()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a thread-local database connection."""
        if not hasattr(self._local, 'connection') or self._local.connection is None:
            self._local.connection = sqlite3.connect(
                str(self.db_path),
                check_same_thread=False,
                detect_types=sqlite3.PARSE_DECLTYPES
            )
            self._local.connection.row_factory = sqlite3.Row
            # Enable foreign keys
            self._local.connection.execute("PRAGMA foreign_keys = ON")
            # Enable WAL mode for better concurrency
            self._local.connection.execute("PRAGMA journal_mode = WAL")
        return self._local.connection
    
    @contextmanager
    def _transaction(self):
        """Context manager for database transactions."""
        conn = self._get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    
    def _init_db(self) -> None:
        """Initialize database schema."""
        with self._transaction() as conn:
            # Create memories table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    memory_type TEXT NOT NULL DEFAULT 'fact',
                    tags TEXT NOT NULL DEFAULT '[]',
                    confidence REAL NOT NULL DEFAULT 1.0,
                    source TEXT NOT NULL DEFAULT 'agent',
                    session_id TEXT,
                    metadata TEXT NOT NULL DEFAULT '{}',
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    access_count INTEGER NOT NULL DEFAULT 0,
                    last_accessed TIMESTAMP,
                    content_hash TEXT NOT NULL
                )
            """)
            
            # Create sessions table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    project_path TEXT NOT NULL,
                    agent_name TEXT NOT NULL DEFAULT 'claude-code',
                    metadata TEXT NOT NULL DEFAULT '{}',
                    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    ended_at TIMESTAMP,
                    memory_count INTEGER NOT NULL DEFAULT 0
                )
            """)
            
            # Create indexes
            conn.execute("CREATE INDEX IF NOT EXISTS idx_memories_type ON memories(memory_type)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_memories_session ON memories(session_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_memories_created ON memories(created_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_memories_hash ON memories(content_hash)")
            
            # Create FTS table for full-text search
            conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                    id, content, tags,
                    content='memories',
                    content_rowid='rowid'
                )
            """)
            
            # Triggers to keep FTS in sync
            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
                    INSERT INTO memories_fts(rowid, id, content, tags)
                    VALUES (new.rowid, new.id, new.content, new.tags);
                END
            """)
            
            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS memories_ad AFTER DELETE ON memories BEGIN
                    INSERT INTO memories_fts(memories_fts, rowid, id, content, tags)
                    VALUES('delete', old.rowid, old.id, old.content, old.tags);
                END
            """)
            
            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS memories_au AFTER UPDATE ON memories BEGIN
                    INSERT INTO memories_fts(memories_fts, rowid, id, content, tags)
                    VALUES('delete', old.rowid, old.id, old.content, old.tags);
                    INSERT INTO memories_fts(rowid, id, content, tags)
                    VALUES (new.rowid, new.id, new.content, new.tags);
                END
            """)
            
            # Schema version table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER PRIMARY KEY
                )
            """)
            
            # Set schema version
            conn.execute("""
                INSERT OR IGNORE INTO schema_version (version) VALUES (?)
            """, (self.SCHEMA_VERSION,))
    
    def save_memory(self, memory: Memory) -> None:
        """Save a memory to storage."""
        with self._transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO memories (
                    id, content, memory_type, tags, confidence, source,
                    session_id, metadata, created_at, updated_at,
                    access_count, last_accessed, content_hash
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                memory.id,
                memory.content,
                memory.memory_type.value,
                json.dumps(memory.tags),
                memory.confidence,
                memory.source,
                memory.session_id,
                json.dumps(memory.metadata),
                memory.created_at,
                memory.updated_at,
                memory.access_count,
                memory.last_accessed,
                memory.content_hash,
            ))
    
    def get_memory(self, memory_id: str) -> Optional[Memory]:
        """Retrieve a memory by ID."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT * FROM memories WHERE id = ?", (memory_id,)
        ).fetchone()
        
        if row:
            return self._row_to_memory(row)
        return None
    
    def get_all_memories(self) -> List[Memory]:
        """Retrieve all memories."""
        conn = self._get_connection()
        rows = conn.execute(
            "SELECT * FROM memories ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_memory(row) for row in rows]
    
    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory by ID."""
        with self._transaction() as conn:
            cursor = conn.execute(
                "DELETE FROM memories WHERE id = ?", (memory_id,)
            )
            return cursor.rowcount > 0
    
    def search_memories(self, query: str, limit: int = 10) -> List[Memory]:
        """Search memories using full-text search."""
        conn = self._get_connection()
        
        # Use FTS for searching
        rows = conn.execute("""
            SELECT m.* FROM memories m
            JOIN memories_fts fts ON m.id = fts.id
            WHERE memories_fts MATCH ?
            ORDER BY bm25(memories_fts) ASC
            LIMIT ?
        """, (query, limit)).fetchall()
        
        return [self._row_to_memory(row) for row in rows]
    
    def save_session(self, session: Session) -> None:
        """Save a session."""
        with self._transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO sessions (
                    id, project_path, agent_name, metadata,
                    started_at, ended_at, memory_count
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                session.id,
                session.project_path,
                session.agent_name,
                json.dumps(session.metadata),
                session.started_at,
                session.ended_at,
                session.memory_count,
            ))
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ).fetchone()
        
        if row:
            return self._row_to_session(row)
        return None
    
    def get_all_sessions(self) -> List[Session]:
        """Get all sessions."""
        conn = self._get_connection()
        rows = conn.execute(
            "SELECT * FROM sessions ORDER BY started_at DESC"
        ).fetchall()
        return [self._row_to_session(row) for row in rows]
    
    def get_stats(self) -> MemoryStats:
        """Get memory statistics."""
        conn = self._get_connection()
        
        stats = MemoryStats()
        
        # Total memories
        row = conn.execute("SELECT COUNT(*) as count FROM memories").fetchone()
        stats.total_memories = row['count']
        
        # Total sessions
        row = conn.execute("SELECT COUNT(*) as count FROM sessions").fetchone()
        stats.total_sessions = row['count']
        
        # Memories by type
        rows = conn.execute(
            "SELECT memory_type, COUNT(*) as count FROM memories GROUP BY memory_type"
        ).fetchall()
        stats.memories_by_type = {row['memory_type']: row['count'] for row in rows}
        
        # Average confidence
        row = conn.execute(
            "SELECT AVG(confidence) as avg FROM memories"
        ).fetchone()
        stats.average_confidence = row['avg'] or 0.0
        
        # Oldest and newest
        row = conn.execute(
            "SELECT MIN(created_at) as oldest, MAX(created_at) as newest FROM memories"
        ).fetchone()
        stats.oldest_memory = datetime.fromisoformat(row['oldest']) if row['oldest'] else None
        stats.newest_memory = datetime.fromisoformat(row['newest']) if row['newest'] else None
        
        # Total access count
        row = conn.execute(
            "SELECT SUM(access_count) as total FROM memories"
        ).fetchone()
        stats.total_access_count = row['total'] or 0
        
        return stats
    
    def clear(self) -> None:
        """Clear all data."""
        with self._transaction() as conn:
            conn.execute("DELETE FROM memories")
            conn.execute("DELETE FROM sessions")
    
    def _row_to_memory(self, row: sqlite3.Row) -> Memory:
        """Convert a database row to a Memory object."""
        return Memory(
            id=row['id'],
            content=row['content'],
            memory_type=MemoryType(row['memory_type']),
            tags=json.loads(row['tags']),
            confidence=row['confidence'],
            source=row['source'],
            session_id=row['session_id'],
            metadata=json.loads(row['metadata']),
            created_at=datetime.fromisoformat(row['created_at']) if isinstance(row['created_at'], str) else row['created_at'],
            updated_at=datetime.fromisoformat(row['updated_at']) if isinstance(row['updated_at'], str) else row['updated_at'],
            access_count=row['access_count'],
            last_accessed=datetime.fromisoformat(row['last_accessed']) if row['last_accessed'] else None,
        )
    
    def _row_to_session(self, row: sqlite3.Row) -> Session:
        """Convert a database row to a Session object."""
        return Session(
            id=row['id'],
            project_path=row['project_path'],
            agent_name=row['agent_name'],
            metadata=json.loads(row['metadata']),
            started_at=datetime.fromisoformat(row['started_at']) if isinstance(row['started_at'], str) else row['started_at'],
            ended_at=datetime.fromisoformat(row['ended_at']) if row['ended_at'] else None,
            memory_count=row['memory_count'],
        )


class JSONStorage(StorageBackend):
    """
    JSON file-based storage backend.
    
    Simple and portable, but not recommended for large datasets.
    """
    
    def __init__(self, file_path: Optional[str] = None):
        """
        Initialize JSON storage.
        
        Args:
            file_path: Path to JSON file. Defaults to ~/.memcore/memories.json
        """
        if file_path is None:
            file_path = str(Path.home() / ".memcore" / "memories.json")
        
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._lock = threading.Lock()
        self._data = self._load()
    
    def _load(self) -> Dict[str, Any]:
        """Load data from JSON file."""
        if self.file_path.exists():
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"memories": [], "sessions": []}
    
    def _save(self) -> None:
        """Save data to JSON file."""
        with self._lock:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
    
    def save_memory(self, memory: Memory) -> None:
        """Save a memory."""
        with self._lock:
            # Remove existing memory with same ID
            self._data["memories"] = [
                m for m in self._data["memories"] if m["id"] != memory.id
            ]
            self._data["memories"].append(memory.to_dict())
        self._save()
    
    def get_memory(self, memory_id: str) -> Optional[Memory]:
        """Get a memory by ID."""
        for m in self._data["memories"]:
            if m["id"] == memory_id:
                return Memory.from_dict(m)
        return None
    
    def get_all_memories(self) -> List[Memory]:
        """Get all memories."""
        return [Memory.from_dict(m) for m in self._data["memories"]]
    
    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory."""
        with self._lock:
            original_count = len(self._data["memories"])
            self._data["memories"] = [
                m for m in self._data["memories"] if m["id"] != memory_id
            ]
            deleted = len(self._data["memories"]) < original_count
        if deleted:
            self._save()
        return deleted
    
    def search_memories(self, query: str, limit: int = 10) -> List[Memory]:
        """Search memories (simple string matching)."""
        query_lower = query.lower()
        results = []
        for m in self._data["memories"]:
            if query_lower in m["content"].lower():
                results.append(Memory.from_dict(m))
                if len(results) >= limit:
                    break
        return results
    
    def save_session(self, session: Session) -> None:
        """Save a session."""
        with self._lock:
            self._data["sessions"] = [
                s for s in self._data["sessions"] if s["id"] != session.id
            ]
            self._data["sessions"].append(session.to_dict())
        self._save()
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        for s in self._data["sessions"]:
            if s["id"] == session_id:
                return Session.from_dict(s)
        return None
    
    def get_all_sessions(self) -> List[Session]:
        """Get all sessions."""
        return [Session.from_dict(s) for s in self._data["sessions"]]
    
    def get_stats(self) -> MemoryStats:
        """Get statistics."""
        memories = self.get_all_memories()
        stats = MemoryStats()
        stats.total_memories = len(memories)
        stats.total_sessions = len(self._data["sessions"])
        
        for m in memories:
            mtype = m.memory_type.value
            stats.memories_by_type[mtype] = stats.memories_by_type.get(mtype, 0) + 1
            stats.total_access_count += m.access_count
        
        if memories:
            stats.average_confidence = sum(m.confidence for m in memories) / len(memories)
            stats.oldest_memory = min(m.created_at for m in memories)
            stats.newest_memory = max(m.created_at for m in memories)
        
        return stats
    
    def clear(self) -> None:
        """Clear all data."""
        with self._lock:
            self._data = {"memories": [], "sessions": []}
        self._save()


class MemoryStorage(StorageBackend):
    """
    In-memory storage backend.
    
    Fast but ephemeral - data is lost when the process ends.
    Useful for testing and temporary sessions.
    """
    
    def __init__(self):
        """Initialize in-memory storage."""
        self._memories: Dict[str, Memory] = {}
        self._sessions: Dict[str, Session] = {}
        self._lock = threading.Lock()
    
    def save_memory(self, memory: Memory) -> None:
        """Save a memory."""
        with self._lock:
            self._memories[memory.id] = memory
    
    def get_memory(self, memory_id: str) -> Optional[Memory]:
        """Get a memory by ID."""
        return self._memories.get(memory_id)
    
    def get_all_memories(self) -> List[Memory]:
        """Get all memories."""
        return list(self._memories.values())
    
    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory."""
        with self._lock:
            if memory_id in self._memories:
                del self._memories[memory_id]
                return True
            return False
    
    def search_memories(self, query: str, limit: int = 10) -> List[Memory]:
        """Search memories (simple string matching)."""
        query_lower = query.lower()
        results = []
        for memory in self._memories.values():
            if query_lower in memory.content.lower():
                results.append(memory)
                if len(results) >= limit:
                    break
        return results
    
    def save_session(self, session: Session) -> None:
        """Save a session."""
        with self._lock:
            self._sessions[session.id] = session
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        return self._sessions.get(session_id)
    
    def get_all_sessions(self) -> List[Session]:
        """Get all sessions."""
        return list(self._sessions.values())
    
    def get_stats(self) -> MemoryStats:
        """Get statistics."""
        stats = MemoryStats()
        stats.total_memories = len(self._memories)
        stats.total_sessions = len(self._sessions)
        
        for memory in self._memories.values():
            mtype = memory.memory_type.value
            stats.memories_by_type[mtype] = stats.memories_by_type.get(mtype, 0) + 1
            stats.total_access_count += memory.access_count
        
        if self._memories:
            stats.average_confidence = sum(m.confidence for m in self._memories.values()) / len(self._memories)
            stats.oldest_memory = min(m.created_at for m in self._memories.values())
            stats.newest_memory = max(m.created_at for m in self._memories.values())
        
        return stats
    
    def clear(self) -> None:
        """Clear all data."""
        with self._lock:
            self._memories.clear()
            self._sessions.clear()
