"""
Command-line interface for MemCore.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from memcore import __version__
from memcore.core import MemoryEngine
from memcore.models import MemoryType


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="memcore",
        description="🧠 MemCore - Lightweight AI Agent Persistent Memory Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  memcore remember "User prefers dark mode" --type preference --tags ui,theme
  memcore recall "dark mode"
  memcore list --type preference
  memcore stats
  memcore tui
        """,
    )
    
    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    
    parser.add_argument(
        "--storage", "-s",
        choices=["sqlite", "json", "memory"],
        default="sqlite",
        help="Storage backend type (default: sqlite)",
    )
    
    parser.add_argument(
        "--path", "-p",
        type=str,
        help="Storage path (optional)",
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # remember command
    remember_parser = subparsers.add_parser(
        "remember",
        help="Store a new memory",
        description="Store a new memory in the engine",
    )
    remember_parser.add_argument(
        "content",
        type=str,
        help="Memory content",
    )
    remember_parser.add_argument(
        "--type", "-t",
        choices=[t.value for t in MemoryType],
        default="fact",
        help="Memory type (default: fact)",
    )
    remember_parser.add_argument(
        "--tags",
        type=str,
        default="",
        help="Comma-separated tags",
    )
    remember_parser.add_argument(
        "--confidence", "-c",
        type=float,
        default=1.0,
        help="Confidence score 0.0-1.0 (default: 1.0)",
    )
    
    # recall command
    recall_parser = subparsers.add_parser(
        "recall",
        help="Search memories",
        description="Search for memories matching a query",
    )
    recall_parser.add_argument(
        "query",
        type=str,
        help="Search query",
    )
    recall_parser.add_argument(
        "--limit", "-l",
        type=int,
        default=10,
        help="Maximum results (default: 10)",
    )
    recall_parser.add_argument(
        "--tags",
        type=str,
        default="",
        help="Filter by comma-separated tags",
    )
    recall_parser.add_argument(
        "--type", "-t",
        choices=[t.value for t in MemoryType],
        help="Filter by memory type",
    )
    recall_parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output as JSON",
    )
    
    # list command
    list_parser = subparsers.add_parser(
        "list",
        help="List all memories",
        description="List all stored memories",
    )
    list_parser.add_argument(
        "--type", "-t",
        choices=[t.value for t in MemoryType],
        help="Filter by memory type",
    )
    list_parser.add_argument(
        "--tags",
        type=str,
        default="",
        help="Filter by comma-separated tags",
    )
    list_parser.add_argument(
        "--limit", "-l",
        type=int,
        default=50,
        help="Maximum results (default: 50)",
    )
    list_parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output as JSON",
    )
    
    # get command
    get_parser = subparsers.add_parser(
        "get",
        help="Get a memory by ID",
        description="Retrieve a specific memory by its ID",
    )
    get_parser.add_argument(
        "id",
        type=str,
        help="Memory ID",
    )
    
    # delete command
    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete a memory",
        description="Delete a memory by ID",
    )
    delete_parser.add_argument(
        "id",
        type=str,
        help="Memory ID to delete",
    )
    
    # stats command
    subparsers.add_parser(
        "stats",
        help="Show memory statistics",
        description="Display statistics about stored memories",
    )
    
    # session commands
    session_parser = subparsers.add_parser(
        "session",
        help="Session management",
        description="Manage memory sessions",
    )
    session_parser.add_argument(
        "action",
        choices=["start", "end", "list", "current"],
        help="Session action",
    )
    session_parser.add_argument(
        "--project",
        type=str,
        help="Project path for new session",
    )
    
    # export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export memories",
        description="Export all memories to a JSON file",
    )
    export_parser.add_argument(
        "file",
        type=str,
        help="Output file path",
    )
    
    # import command
    import_parser = subparsers.add_parser(
        "import",
        help="Import memories",
        description="Import memories from a JSON file",
    )
    import_parser.add_argument(
        "file",
        type=str,
        help="Input file path",
    )
    import_parser.add_argument(
        "--replace",
        action="store_true",
        help="Replace existing memories",
    )
    
    # clear command
    subparsers.add_parser(
        "clear",
        help="Clear all memories",
        description="Delete all memories and sessions",
    )
    
    # context command
    context_parser = subparsers.add_parser(
        "context",
        help="Get context summary",
        description="Get a formatted summary for context injection",
    )
    context_parser.add_argument(
        "--max",
        type=int,
        default=20,
        help="Maximum memories to include (default: 20)",
    )
    
    # TUI command
    subparsers.add_parser(
        "tui",
        help="Launch TUI dashboard",
        description="Launch interactive terminal dashboard",
    )
    
    return parser


def print_memory(memory, show_details: bool = True) -> None:
    """Print a memory to stdout."""
    type_emoji = {
        "fact": "📌",
        "preference": "⭐",
        "context": "📍",
        "decision": "🎯",
        "pattern": "🔄",
        "error": "❗",
        "insight": "💡",
    }
    
    emoji = type_emoji.get(memory.memory_type.value, "📝")
    tags_str = f" [{', '.join(memory.tags)}]" if memory.tags else ""
    
    print(f"{emoji} [{memory.id}] {memory.content}{tags_str}")
    
    if show_details:
        print(f"   Type: {memory.memory_type.value} | Confidence: {memory.confidence:.2f}")
        print(f"   Created: {memory.created_at.strftime('%Y-%m-%d %H:%M')}")
        if memory.access_count > 0:
            print(f"   Accessed: {memory.access_count} times")


def cmd_remember(args, engine: MemoryEngine) -> int:
    """Handle remember command."""
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    
    memory = engine.remember(
        content=args.content,
        memory_type=args.type,
        tags=tags,
        confidence=args.confidence,
    )
    
    print(f"✅ Memory stored: [{memory.id}]")
    print_memory(memory)
    return 0


def cmd_recall(args, engine: MemoryEngine) -> int:
    """Handle recall command."""
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    
    results = engine.recall(
        query=args.query,
        limit=args.limit,
        tags=tags if tags else None,
        memory_type=args.type,
    )
    
    if not results:
        print("No memories found matching query.")
        return 0
    
    if args.json:
        data = [r.to_dict() for r in results]
        print(json.dumps(data, indent=2))
    else:
        print(f"Found {len(results)} memories:\n")
        for result in results:
            print(f"[{result.score:.2f}] ", end="")
            print_memory(result.memory, show_details=False)
            if result.highlights:
                for h in result.highlights[:1]:
                    print(f"   → {h}")
            print()
    
    return 0


def cmd_list(args, engine: MemoryEngine) -> int:
    """Handle list command."""
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    
    memories = engine.get_all_memories(
        memory_type=args.type,
        tags=tags if tags else None,
        limit=args.limit,
    )
    
    if not memories:
        print("No memories found.")
        return 0
    
    if args.json:
        data = [m.to_dict() for m in memories]
        print(json.dumps(data, indent=2))
    else:
        print(f"📋 {len(memories)} memories:\n")
        for memory in memories:
            print_memory(memory, show_details=False)
    
    return 0


def cmd_get(args, engine: MemoryEngine) -> int:
    """Handle get command."""
    memory = engine.get_memory(args.id)
    
    if not memory:
        print(f"❌ Memory not found: {args.id}")
        return 1
    
    print_memory(memory, show_details=True)
    return 0


def cmd_delete(args, engine: MemoryEngine) -> int:
    """Handle delete command."""
    if engine.forget(args.id):
        print(f"✅ Memory deleted: {args.id}")
        return 0
    else:
        print(f"❌ Memory not found: {args.id}")
        return 1


def cmd_stats(args, engine: MemoryEngine) -> int:
    """Handle stats command."""
    stats = engine.get_stats()
    
    print("📊 Memory Statistics\n")
    print(f"  Total Memories: {stats.total_memories}")
    print(f"  Total Sessions: {stats.total_sessions}")
    print(f"  Average Confidence: {stats.average_confidence:.2f}")
    print(f"  Total Access Count: {stats.total_access_count}")
    
    if stats.memories_by_type:
        print("\n  By Type:")
        for mtype, count in stats.memories_by_type.items():
            print(f"    • {mtype}: {count}")
    
    if stats.oldest_memory:
        print(f"\n  Oldest: {stats.oldest_memory.strftime('%Y-%m-%d %H:%M')}")
    if stats.newest_memory:
        print(f"  Newest: {stats.newest_memory.strftime('%Y-%m-%d %H:%M')}")
    
    return 0


def cmd_session(args, engine: MemoryEngine) -> int:
    """Handle session command."""
    if args.action == "start":
        session = engine.start_session(project_path=args.project)
        print(f"✅ Session started: [{session.id}]")
        print(f"   Project: {session.project_path}")
    elif args.action == "end":
        session = engine.end_session()
        if session:
            print(f"✅ Session ended: [{session.id}]")
            print(f"   Duration: {session.duration_seconds:.1f}s")
            print(f"   Memories: {session.memory_count}")
        else:
            print("No active session to end.")
    elif args.action == "list":
        sessions = engine.get_all_sessions()
        print(f"📋 {len(sessions)} sessions:\n")
        for s in sessions:
            status = "🟢 active" if not s.ended_at else "⚫ ended"
            print(f"{status} [{s.id}] {s.project_path}")
            print(f"   Started: {s.started_at.strftime('%Y-%m-%d %H:%M')}")
            print(f"   Memories: {s.memory_count}")
    elif args.action == "current":
        session = engine.get_current_session()
        if session:
            print(f"🟢 Current session: [{session.id}]")
            print(f"   Project: {session.project_path}")
        else:
            print("No active session.")
    
    return 0


def cmd_export(args, engine: MemoryEngine) -> int:
    """Handle export command."""
    count = engine.export_memories(args.file)
    print(f"✅ Exported {count} memories to {args.file}")
    return 0


def cmd_import(args, engine: MemoryEngine) -> int:
    """Handle import command."""
    count = engine.import_memories(args.file, merge=not args.replace)
    print(f"✅ Imported {count} memories from {args.file}")
    return 0


def cmd_clear(args, engine: MemoryEngine) -> int:
    """Handle clear command."""
    confirm = input("⚠️  Clear all memories? This cannot be undone. [y/N] ")
    if confirm.lower() == 'y':
        engine.clear_all()
        print("✅ All memories cleared.")
        return 0
    else:
        print("Cancelled.")
        return 1


def cmd_context(args, engine: MemoryEngine) -> int:
    """Handle context command."""
    summary = engine.get_context_summary(max_memories=args.max)
    print(summary)
    return 0


def cmd_tui(args, engine: MemoryEngine) -> int:
    """Handle TUI command."""
    try:
        from memcore.tui import run_tui
        run_tui(engine)
        return 0
    except ImportError:
        print("❌ TUI requires terminal support. Try running in a proper terminal.")
        print("   Falling back to stats view...")
        return cmd_stats(args, engine)


def main() -> int:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Create engine
    engine = MemoryEngine(
        storage=args.storage,
        storage_path=args.path,
    )
    
    # Dispatch command
    commands = {
        "remember": cmd_remember,
        "rm": cmd_remember,
        "recall": cmd_recall,
        "rc": cmd_recall,
        "list": cmd_list,
        "ls": cmd_list,
        "get": cmd_get,
        "delete": cmd_delete,
        "del": cmd_delete,
        "stats": cmd_stats,
        "session": cmd_session,
        "export": cmd_export,
        "import": cmd_import,
        "clear": cmd_clear,
        "context": cmd_context,
        "tui": cmd_tui,
    }
    
    handler = commands.get(args.command)
    if handler:
        return handler(args, engine)
    else:
        print(f"Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
