"""
Core memory engine for MemCore.

The main interface for managing AI agent memories.
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import os

from memcore.models import Memory, MemoryType, Session, MemoryStats, SearchResult
from memcore.storage import StorageBackend, SQLiteStorage, JSONStorage, MemoryStorage
from memcore.search import HybridSearch


class MemoryEngine:
    """
    🧠 MemCore - Lightweight AI Agent Persistent Memory Engine
    
    A zero-dependency persistent memory solution for AI coding agents.
    
    Features:
    - 📦 Zero external dependencies (pure Python 3.8+)
    - 🗄️ Multiple storage backends (SQLite, JSON, Memory)
    - 🔍 Hybrid search (TF-IDF + BM25)
    - 🎯 Session-based memory management
    - 🏷️ Tagging and categorization
    - 📊 Memory analytics and insights
    
    Quick Start:
        >>> from memcore import MemoryEngine
        >>> engine = MemoryEngine()
        >>> engine.remember("User prefers dark mode", tags=["preference", "ui"])
        >>> results = engine.recall("dark mode")
    """
    
    def __init__(
        self,
        storage: str = "sqlite",
        storage_path: Optional[str] = None,
        project_path: Optional[str] = None,
        agent_name: str = "claude-code",
    ):
        """
        Initialize the memory engine.
        
        Args:
            storage: Storage backend type ('sqlite', 'json', 'memory')
            storage_path: Path for persistent storage (optional)
            project_path: Path to the current project
            agent_name: Name of the AI agent
        """
        self.storage_backend = self._create_storage(storage, storage_path)
        self.search_engine = HybridSearch()
        self.project_path = project_path or os.getcwd()
        self.agent_name = agent_name
        self._current_session: Optional[Session] = None
        self._memory_cache: Dict[str, Memory] = {}
        
        # Initialize search index from existing memories
        self._rebuild_search_index()
    
    def _create_storage(
        self, storage: str, storage_path: Optional[str]
    ) -> StorageBackend:
        """Create storage backend based on type."""
        if storage == "sqlite":
            return SQLiteStorage(storage_path)
        elif storage == "json":
            return JSONStorage(storage_path)
        elif storage == "memory":
            return MemoryStorage()
        else:
            raise ValueError(f"Unknown storage type: {storage}")
    
    def _rebuild_search_index(self) -> None:
        """Rebuild search index from stored memories."""
        memories = self.storage_backend.get_all_memories()
        self._memory_cache = {m.id: m for m in memories}
        
        for memory in memories:
            self.search_engine.index(memory.id, memory.content)
    
    # ==================== Session Management ====================
    
    def start_session(
        self,
        project_path: Optional[str] = None,
        agent_name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Session:
        """
        Start a new memory session.
        
        Args:
            project_path: Path to the project
            agent_name: Name of the AI agent
            metadata: Additional session metadata
            
        Returns:
            The created session
        """
        # End current session if exists
        if self._current_session:
            self.end_session()
        
        session = Session(
            project_path=project_path or self.project_path,
            agent_name=agent_name or self.agent_name,
            metadata=metadata or {},
        )
        
        self.storage_backend.save_session(session)
        self._current_session = session
        
        return session
    
    def end_session(self) -> Optional[Session]:
        """
        End the current session.
        
        Returns:
            The ended session, or None if no session was active
        """
        if not self._current_session:
            return None
        
        self._current_session.end()
        
        # Update memory count
        session_memories = [
            m for m in self._memory_cache.values()
            if m.session_id == self._current_session.id
        ]
        self._current_session.memory_count = len(session_memories)
        
        self.storage_backend.save_session(self._current_session)
        session = self._current_session
        self._current_session = None
        
        return session
    
    def get_current_session(self) -> Optional[Session]:
        """Get the current active session."""
        return self._current_session
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        return self.storage_backend.get_session(session_id)
    
    def get_all_sessions(self) -> List[Session]:
        """Get all sessions."""
        return self.storage_backend.get_all_sessions()
    
    # ==================== Memory Management ====================
    
    def remember(
        self,
        content: str,
        memory_type: Union[MemoryType, str] = MemoryType.FACT,
        tags: Optional[List[str]] = None,
        confidence: float = 1.0,
        source: str = "agent",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Memory:
        """
        Store a new memory.
        
        Args:
            content: The memory content
            memory_type: Type of memory
            tags: List of tags for categorization
            confidence: Confidence score (0.0-1.0)
            source: Source of the memory
            metadata: Additional metadata
            
        Returns:
            The created memory
        """
        if isinstance(memory_type, str):
            memory_type = MemoryType(memory_type)
        
        # Check for duplicate content
        content_hash = Memory(content=content, memory_type=memory_type).content_hash
        for existing in self._memory_cache.values():
            if existing.content_hash == content_hash:
                # Update existing memory instead of creating duplicate
                existing.touch()
                self.storage_backend.save_memory(existing)
                return existing
        
        memory = Memory(
            content=content,
            memory_type=memory_type,
            tags=tags or [],
            confidence=confidence,
            source=source,
            session_id=self._current_session.id if self._current_session else None,
            metadata=metadata or {},
        )
        
        # Save to storage
        self.storage_backend.save_memory(memory)
        
        # Update cache and search index
        self._memory_cache[memory.id] = memory
        self.search_engine.index(memory.id, memory.content)
        
        return memory
    
    def recall(
        self,
        query: str,
        limit: int = 10,
        tags: Optional[List[str]] = None,
        memory_type: Optional[Union[MemoryType, str]] = None,
        min_confidence: float = 0.0,
    ) -> List[SearchResult]:
        """
        Search for memories matching a query.
        
        Args:
            query: Search query
            limit: Maximum number of results
            tags: Filter by tags
            memory_type: Filter by memory type
            min_confidence: Minimum confidence score
            
        Returns:
            List of search results
        """
        results = self.search_engine.search(
            query=query,
            limit=limit * 2,  # Get extra for filtering
            tags=tags,
            memories=self._memory_cache,
        )
        
        # Apply additional filters
        filtered_results = []
        for result in results:
            # Filter by memory type
            if memory_type:
                if isinstance(memory_type, str):
                    memory_type = MemoryType(memory_type)
                if result.memory.memory_type != memory_type:
                    continue
            
            # Filter by confidence
            if result.memory.confidence < min_confidence:
                continue
            
            # Touch the memory (mark as accessed)
            result.memory.touch()
            self.storage_backend.save_memory(result.memory)
            
            filtered_results.append(result)
            
            if len(filtered_results) >= limit:
                break
        
        return filtered_results
    
    def get_memory(self, memory_id: str) -> Optional[Memory]:
        """
        Get a memory by ID.
        
        Args:
            memory_id: The memory ID
            
        Returns:
            The memory, or None if not found
        """
        memory = self._memory_cache.get(memory_id)
        if memory:
            memory.touch()
            self.storage_backend.save_memory(memory)
        return memory
    
    def get_all_memories(
        self,
        memory_type: Optional[Union[MemoryType, str]] = None,
        tags: Optional[List[str]] = None,
        limit: int = 100,
    ) -> List[Memory]:
        """
        Get all memories, optionally filtered.
        
        Args:
            memory_type: Filter by memory type
            tags: Filter by tags (any match)
            limit: Maximum number of results
            
        Returns:
            List of memories
        """
        memories = list(self._memory_cache.values())
        
        # Filter by type
        if memory_type:
            if isinstance(memory_type, str):
                memory_type = MemoryType(memory_type)
            memories = [m for m in memories if m.memory_type == memory_type]
        
        # Filter by tags
        if tags:
            memories = [
                m for m in memories
                if any(tag in m.tags for tag in tags)
            ]
        
        # Sort by creation date (newest first)
        memories.sort(key=lambda m: m.created_at, reverse=True)
        
        return memories[:limit]
    
    def update_memory(
        self,
        memory_id: str,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        confidence: Optional[float] = None,
        **kwargs,
    ) -> Optional[Memory]:
        """
        Update a memory.
        
        Args:
            memory_id: The memory ID
            content: New content (optional)
            tags: New tags (optional)
            confidence: New confidence (optional)
            **kwargs: Additional fields to update
            
        Returns:
            The updated memory, or None if not found
        """
        memory = self._memory_cache.get(memory_id)
        if not memory:
            return None
        
        # Update fields
        update_data = {}
        if content is not None:
            update_data['content'] = content
        if tags is not None:
            update_data['tags'] = tags
        if confidence is not None:
            update_data['confidence'] = confidence
        
        memory.update(**update_data, **kwargs)
        
        # Save and reindex
        self.storage_backend.save_memory(memory)
        
        if content:
            self.search_engine.remove(memory_id)
            self.search_engine.index(memory_id, content)
        
        return memory
    
    def forget(self, memory_id: str) -> bool:
        """
        Delete a memory.
        
        Args:
            memory_id: The memory ID
            
        Returns:
            True if deleted, False if not found
        """
        if memory_id not in self._memory_cache:
            return False
        
        del self._memory_cache[memory_id]
        self.search_engine.remove(memory_id)
        return self.storage_backend.delete_memory(memory_id)
    
    def clear_all(self) -> None:
        """Clear all memories and sessions."""
        self.storage_backend.clear()
        self._memory_cache.clear()
        self._current_session = None
        self._rebuild_search_index()
    
    # ==================== Analytics ====================
    
    def get_stats(self) -> MemoryStats:
        """
        Get memory statistics.
        
        Returns:
            Memory statistics
        """
        return self.storage_backend.get_stats()
    
    def get_context_summary(self, max_memories: int = 20) -> str:
        """
        Get a summary of recent memories for context injection.
        
        Args:
            max_memories: Maximum number of memories to include
            
        Returns:
            Formatted summary string
        """
        memories = self.get_all_memories(limit=max_memories)
        
        if not memories:
            return "No memories stored yet."
        
        lines = ["## 🧠 Memory Context\n"]
        
        # Group by type
        by_type: Dict[MemoryType, List[Memory]] = {}
        for m in memories:
            if m.memory_type not in by_type:
                by_type[m.memory_type] = []
            by_type[m.memory_type].append(m)
        
        for memory_type, type_memories in by_type.items():
            emoji = self._get_type_emoji(memory_type)
            lines.append(f"### {emoji} {memory_type.value.title()}")
            
            for m in type_memories[:5]:
                tags_str = f" [{', '.join(m.tags)}]" if m.tags else ""
                lines.append(f"- {m.content}{tags_str}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _get_type_emoji(self, memory_type: MemoryType) -> str:
        """Get emoji for memory type."""
        emojis = {
            MemoryType.FACT: "📌",
            MemoryType.PREFERENCE: "⭐",
            MemoryType.CONTEXT: "📍",
            MemoryType.DECISION: "🎯",
            MemoryType.PATTERN: "🔄",
            MemoryType.ERROR: "❗",
            MemoryType.INSIGHT: "💡",
        }
        return emojis.get(memory_type, "📝")
    
    # ==================== Export/Import ====================
    
    def export_memories(self, file_path: str) -> int:
        """
        Export all memories to a JSON file.
        
        Args:
            file_path: Path to export file
            
        Returns:
            Number of memories exported
        """
        import json
        
        memories = self.storage_backend.get_all_memories()
        data = {
            "version": "1.0.0",
            "exported_at": datetime.now().isoformat(),
            "memories": [m.to_dict() for m in memories],
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return len(memories)
    
    def import_memories(self, file_path: str, merge: bool = True) -> int:
        """
        Import memories from a JSON file.
        
        Args:
            file_path: Path to import file
            merge: If True, merge with existing; if False, replace
            
        Returns:
            Number of memories imported
        """
        import json
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not merge:
            self.clear_all()
        
        count = 0
        for memory_data in data.get("memories", []):
            memory = Memory.from_dict(memory_data)
            # Generate new ID to avoid conflicts
            memory.id = Memory(content=memory.content).id
            self.storage_backend.save_memory(memory)
            self._memory_cache[memory.id] = memory
            self.search_engine.index(memory.id, memory.content)
            count += 1
        
        return count
    
    # ==================== Convenience Methods ====================
    
    def remember_preference(self, content: str, tags: Optional[List[str]] = None) -> Memory:
        """Store a user preference."""
        return self.remember(content, MemoryType.PREFERENCE, tags or ["preference"])
    
    def remember_decision(self, content: str, tags: Optional[List[str]] = None) -> Memory:
        """Store a design decision."""
        return self.remember(content, MemoryType.DECISION, tags or ["decision"])
    
    def remember_pattern(self, content: str, tags: Optional[List[str]] = None) -> Memory:
        """Store a code pattern."""
        return self.remember(content, MemoryType.PATTERN, tags or ["pattern"])
    
    def remember_error_solution(self, content: str, tags: Optional[List[str]] = None) -> Memory:
        """Store an error solution."""
        return self.remember(content, MemoryType.ERROR, tags or ["error", "solution"])
    
    def remember_insight(self, content: str, tags: Optional[List[str]] = None) -> Memory:
        """Store an insight or learning."""
        return self.remember(content, MemoryType.INSIGHT, tags or ["insight"])
