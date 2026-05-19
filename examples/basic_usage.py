"""
Example: Basic Memory Management
=================================

This example demonstrates basic memory operations with MemCore.
"""

from memcore import MemoryEngine, MemoryType

# Initialize the memory engine
engine = MemoryEngine()

# Start a session
session = engine.start_session(project_path="/my/project")
print(f"Session started: {session.id}")

# Store different types of memories
# 1. User preference
engine.remember_preference(
    "User prefers dark mode for all UI components",
    tags=["ui", "theme", "accessibility"]
)

# 2. Design decision
engine.remember_decision(
    "Using SQLite for local storage due to zero-config requirement",
    tags=["architecture", "storage"]
)

# 3. Code pattern
engine.remember_pattern(
    "Repository pattern for data access layer with async support",
    tags=["pattern", "architecture", "async"]
)

# 4. Error solution
engine.remember_error_solution(
    "ImportError for relative imports: Add __init__.py to make directory a package",
    tags=["python", "import", "common-error"]
)

# 5. Insight
engine.remember_insight(
    "TF-IDF works better than BM25 for short text search in this use case",
    tags=["search", "nlp", "optimization"]
)

# Search memories
print("\nSearching for 'storage':")
results = engine.recall("storage")
for result in results:
    print(f"  [{result.score:.2f}] {result.memory.content}")

# Get statistics
stats = engine.get_stats()
print(f"\nTotal memories: {stats.total_memories}")
print(f"By type: {stats.memories_by_type}")

# Generate context summary
print("\n" + engine.get_context_summary())

# End session
engine.end_session()
