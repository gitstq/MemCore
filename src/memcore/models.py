"""
Data models for MemCore memory engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import hashlib
import json
import uuid


class MemoryType(Enum):
    """Types of memory entries."""
    FACT = "fact"           # Factual information
    PREFERENCE = "preference"  # User preferences
    CONTEXT = "context"     # Contextual information
    DECISION = "decision"   # Design decisions
    PATTERN = "pattern"     # Code patterns
    ERROR = "error"         # Error solutions
    INSIGHT = "insight"     # Insights and learnings


@dataclass
class Memory:
    """
    A single memory entry in the memory engine.
    
    Attributes:
        content: The actual memory content
        memory_type: Type classification of the memory
        tags: List of tags for categorization
        confidence: Confidence score (0.0-1.0)
        source: Source of the memory (e.g., 'user', 'agent', 'inferred')
        session_id: ID of the session when this memory was created
        metadata: Additional metadata
    """
    content: str
    memory_type: MemoryType = MemoryType.FACT
    tags: List[str] = field(default_factory=list)
    confidence: float = 1.0
    source: str = "agent"
    session_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Auto-generated fields
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate and normalize fields after initialization."""
        if isinstance(self.memory_type, str):
            self.memory_type = MemoryType(self.memory_type)
        if not 0 <= self.confidence <= 1:
            raise ValueError(f"Confidence must be between 0 and 1, got {self.confidence}")
        self._compute_content_hash()
    
    def _compute_content_hash(self) -> str:
        """Compute a hash of the content for deduplication."""
        return hashlib.sha256(self.content.encode()).hexdigest()[:16]
    
    @property
    def content_hash(self) -> str:
        """Get the content hash for deduplication."""
        return self._compute_content_hash()
    
    def touch(self) -> None:
        """Mark this memory as accessed."""
        self.access_count += 1
        self.last_accessed = datetime.now()
    
    def update(self, new_content: Optional[str] = None, **kwargs) -> None:
        """Update memory fields."""
        if new_content:
            self.content = new_content
        for key, value in kwargs.items():
            if hasattr(self, key) and key not in ('id', 'created_at', 'content_hash'):
                setattr(self, key, value)
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert memory to dictionary for serialization."""
        return {
            "id": self.id,
            "content": self.content,
            "memory_type": self.memory_type.value,
            "tags": self.tags,
            "confidence": self.confidence,
            "source": self.source,
            "session_id": self.session_id,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "access_count": self.access_count,
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None,
            "content_hash": self.content_hash,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Memory":
        """Create memory from dictionary."""
        # Make a copy to avoid modifying the original
        data = data.copy()
        data["memory_type"] = MemoryType(data["memory_type"])
        data["created_at"] = datetime.fromisoformat(data["created_at"])
        data["updated_at"] = datetime.fromisoformat(data["updated_at"])
        if data.get("last_accessed"):
            data["last_accessed"] = datetime.fromisoformat(data["last_accessed"])
        # Remove content_hash as it's computed, not a field
        data.pop("content_hash", None)
        return cls(**data)


@dataclass
class SearchResult:
    """
    A search result from the memory engine.
    
    Attributes:
        memory: The matching memory
        score: Relevance score (0.0-1.0)
        match_type: How the match was found ('exact', 'semantic', 'tag', 'hybrid')
        highlights: Highlighted snippets from the content
    """
    memory: Memory
    score: float = 1.0
    match_type: str = "hybrid"
    highlights: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "memory": self.memory.to_dict(),
            "score": self.score,
            "match_type": self.match_type,
            "highlights": self.highlights,
        }


@dataclass
class Session:
    """
    A session represents a conversation or work session with the AI agent.
    
    Attributes:
        project_path: Path to the project being worked on
        agent_name: Name of the AI agent (e.g., 'claude-code', 'cursor')
        metadata: Additional session metadata
    """
    project_path: str
    agent_name: str = "claude-code"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Auto-generated fields
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    memory_count: int = 0
    
    def end(self) -> None:
        """End the session."""
        self.ended_at = datetime.now()
    
    @property
    def duration_seconds(self) -> Optional[float]:
        """Get session duration in seconds."""
        if self.ended_at:
            return (self.ended_at - self.started_at).total_seconds()
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "project_path": self.project_path,
            "agent_name": self.agent_name,
            "metadata": self.metadata,
            "started_at": self.started_at.isoformat(),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "memory_count": self.memory_count,
            "duration_seconds": self.duration_seconds,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Session":
        """Create session from dictionary."""
        data["started_at"] = datetime.fromisoformat(data["started_at"])
        if data.get("ended_at"):
            data["ended_at"] = datetime.fromisoformat(data["ended_at"])
        return cls(**data)


@dataclass
class MemoryStats:
    """Statistics about the memory engine."""
    total_memories: int = 0
    total_sessions: int = 0
    memories_by_type: Dict[str, int] = field(default_factory=dict)
    memories_by_tag: Dict[str, int] = field(default_factory=dict)
    average_confidence: float = 0.0
    oldest_memory: Optional[datetime] = None
    newest_memory: Optional[datetime] = None
    total_access_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "total_memories": self.total_memories,
            "total_sessions": self.total_sessions,
            "memories_by_type": self.memories_by_type,
            "memories_by_tag": self.memories_by_tag,
            "average_confidence": self.average_confidence,
            "oldest_memory": self.oldest_memory.isoformat() if self.oldest_memory else None,
            "newest_memory": self.newest_memory.isoformat() if self.newest_memory else None,
            "total_access_count": self.total_access_count,
        }
