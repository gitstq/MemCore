"""
Terminal User Interface (TUI) for MemCore.

Provides an interactive dashboard for managing memories.
"""

import sys
from datetime import datetime
from typing import List, Optional

from memcore.core import MemoryEngine
from memcore.models import Memory, MemoryType, SearchResult


class Colors:
    """ANSI color codes."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # Foreground colors
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # Background colors
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"


def clear_screen() -> None:
    """Clear the terminal screen."""
    print("\033[2J\033[H", end="")


def move_cursor(row: int, col: int) -> None:
    """Move cursor to position."""
    print(f"\033[{row};{col}H", end="")


def hide_cursor() -> None:
    """Hide the cursor."""
    print("\033[?25l", end="")


def show_cursor() -> None:
    """Show the cursor."""
    print("\033[?25h", end="")


class TUIDashboard:
    """
    Interactive TUI dashboard for MemCore.
    
    Features:
    - Memory browser with pagination
    - Search functionality
    - Statistics view
    - Session management
    """
    
    PAGE_SIZE = 10
    
    def __init__(self, engine: MemoryEngine):
        """Initialize TUI dashboard."""
        self.engine = engine
        self.current_page = 0
        self.selected_index = 0
        self.mode = "browse"  # browse, search, stats, help
        self.search_query = ""
        self.search_results: List[SearchResult] = []
        self.message = ""
        self.running = True
    
    def run(self) -> None:
        """Run the TUI main loop."""
        try:
            hide_cursor()
            while self.running:
                self.render()
                self.handle_input()
        finally:
            show_cursor()
            clear_screen()
    
    def render(self) -> None:
        """Render the current view."""
        clear_screen()
        
        # Header
        self.render_header()
        
        # Main content based on mode
        if self.mode == "browse":
            self.render_browse()
        elif self.mode == "search":
            self.render_search()
        elif self.mode == "stats":
            self.render_stats()
        elif self.mode == "help":
            self.render_help()
        
        # Footer
        self.render_footer()
    
    def render_header(self) -> None:
        """Render the header."""
        print(f"{Colors.BOLD}{Colors.CYAN}{'═' * 60}{Colors.RESET}")
        print(f"{Colors.BOLD}  🧠 MemCore Dashboard{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'═' * 60}{Colors.RESET}")
        print()
        
        # Mode tabs
        tabs = [
            ("browse", "Browse"),
            ("search", "Search"),
            ("stats", "Stats"),
            ("help", "Help"),
        ]
        
        tab_str = "  "
        for mode, label in tabs:
            if self.mode == mode:
                tab_str += f"{Colors.BG_BLUE}{Colors.WHITE} {label} {Colors.RESET} "
            else:
                tab_str += f" {label} "
        
        print(tab_str)
        print(f"{Colors.DIM}{'─' * 60}{Colors.RESET}")
    
    def render_browse(self) -> None:
        """Render the browse view."""
        memories = self.engine.get_all_memories(limit=100)
        total_pages = max(1, (len(memories) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        
        # Pagination
        start = self.current_page * self.PAGE_SIZE
        end = start + self.PAGE_SIZE
        page_memories = memories[start:end]
        
        print(f"\n{Colors.BOLD}  📋 All Memories ({len(memories)} total){Colors.RESET}")
        print(f"{Colors.DIM}  Page {self.current_page + 1}/{total_pages}{Colors.RESET}\n")
        
        if not page_memories:
            print(f"{Colors.DIM}  No memories yet. Press 'a' to add one.{Colors.RESET}")
            return
        
        for i, memory in enumerate(page_memories):
            is_selected = i == self.selected_index
            prefix = f"{Colors.BG_BLUE}▶{Colors.RESET} " if is_selected else "  "
            
            emoji = self._get_type_emoji(memory.memory_type)
            tags_str = f" {Colors.DIM}[{', '.join(memory.tags[:3])}]{Colors.RESET}" if memory.tags else ""
            
            if is_selected:
                print(f"{prefix}{Colors.BOLD}{emoji} [{memory.id}] {memory.content[:50]}{'...' if len(memory.content) > 50 else ''}{tags_str}{Colors.RESET}")
            else:
                print(f"{prefix}{emoji} [{memory.id}] {memory.content[:50]}{'...' if len(memory.content) > 50 else ''}{tags_str}")
    
    def render_search(self) -> None:
        """Render the search view."""
        print(f"\n{Colors.BOLD}  🔍 Search Memories{Colors.RESET}")
        print(f"  Query: {self.search_query}_")
        print()
        
        if self.search_query:
            results = self.engine.recall(self.search_query, limit=20)
            self.search_results = results
            
            if results:
                print(f"  {Colors.GREEN}Found {len(results)} results:{Colors.RESET}\n")
                for i, result in enumerate(results[:self.PAGE_SIZE]):
                    is_selected = i == self.selected_index
                    prefix = f"{Colors.BG_BLUE}▶{Colors.RESET} " if is_selected else "  "
                    
                    emoji = self._get_type_emoji(result.memory.memory_type)
                    score = f"{Colors.DIM}[{result.score:.2f}]{Colors.RESET} "
                    
                    if is_selected:
                        print(f"{prefix}{Colors.BOLD}{score}{emoji} {result.memory.content[:45]}{'...' if len(result.memory.content) > 45 else ''}{Colors.RESET}")
                    else:
                        print(f"{prefix}{score}{emoji} {result.memory.content[:45]}{'...' if len(result.memory.content) > 45 else ''}")
            else:
                print(f"  {Colors.DIM}No results found.{Colors.RESET}")
        else:
            print(f"  {Colors.DIM}Type to search...{Colors.RESET}")
    
    def render_stats(self) -> None:
        """Render the statistics view."""
        stats = self.engine.get_stats()
        
        print(f"\n{Colors.BOLD}  📊 Memory Statistics{Colors.RESET}\n")
        
        # Overview
        print(f"  {Colors.CYAN}Overview{Colors.RESET}")
        print(f"  ├─ Total Memories: {Colors.BOLD}{stats.total_memories}{Colors.RESET}")
        print(f"  ├─ Total Sessions: {Colors.BOLD}{stats.total_sessions}{Colors.RESET}")
        print(f"  ├─ Avg Confidence: {Colors.BOLD}{stats.average_confidence:.2f}{Colors.RESET}")
        print(f"  └─ Total Accesses: {Colors.BOLD}{stats.total_access_count}{Colors.RESET}")
        
        # By type
        if stats.memories_by_type:
            print(f"\n  {Colors.CYAN}By Type{Colors.RESET}")
            for mtype, count in stats.memories_by_type.items():
                emoji = self._get_type_emoji(MemoryType(mtype))
                bar = "█" * min(count, 20)
                print(f"  {emoji} {mtype:12} {Colors.GREEN}{bar}{Colors.RESET} {count}")
        
        # Timeline
        if stats.oldest_memory:
            print(f"\n  {Colors.CYAN}Timeline{Colors.RESET}")
            print(f"  ├─ Oldest: {stats.oldest_memory.strftime('%Y-%m-%d %H:%M')}")
            print(f"  └─ Newest: {stats.newest_memory.strftime('%Y-%m-%d %H:%M')}")
    
    def render_help(self) -> None:
        """Render the help view."""
        print(f"\n{Colors.BOLD}  ❓ Keyboard Shortcuts{Colors.RESET}\n")
        
        shortcuts = [
            ("↑/↓", "Navigate memories"),
            ("←/→", "Change page"),
            ("Tab", "Switch mode"),
            ("a", "Add new memory"),
            ("s", "Search mode"),
            ("/", "Quick search"),
            ("d", "Delete selected"),
            ("r", "Refresh"),
            ("q/Esc", "Quit"),
        ]
        
        for key, desc in shortcuts:
            print(f"  {Colors.BOLD}{key:10}{Colors.RESET} {desc}")
        
        print(f"\n{Colors.BOLD}  📝 Memory Types{Colors.RESET}\n")
        
        types = [
            ("📌 fact", "Factual information"),
            ("⭐ preference", "User preferences"),
            ("📍 context", "Contextual information"),
            ("🎯 decision", "Design decisions"),
            ("🔄 pattern", "Code patterns"),
            ("❗ error", "Error solutions"),
            ("💡 insight", "Insights and learnings"),
        ]
        
        for emoji_type, desc in types:
            print(f"  {emoji_type:15} {desc}")
    
    def render_footer(self) -> None:
        """Render the footer."""
        print()
        print(f"{Colors.DIM}{'─' * 60}{Colors.RESET}")
        
        if self.message:
            print(f"  {Colors.YELLOW}{self.message}{Colors.RESET}")
        else:
            print(f"  {Colors.DIM}Press 'h' for help, 'q' to quit{Colors.RESET}")
    
    def handle_input(self) -> None:
        """Handle user input."""
        try:
            # Read single character
            ch = sys.stdin.read(1)
            
            if ch == 'q' or ch == '\x1b':  # q or Escape
                self.running = False
            elif ch == '\t':  # Tab
                self.switch_mode()
            elif ch == 'h':
                self.mode = "help"
            elif ch == 's':
                self.mode = "search"
                self.search_query = ""
                self.selected_index = 0
            elif ch == '/':
                self.mode = "search"
                self.search_query = ""
            elif ch == 'b':
                self.mode = "browse"
            elif ch == 'r':
                self.message = "Refreshed!"
            elif ch == 'a':
                self.add_memory_prompt()
            elif ch == 'd':
                self.delete_selected()
            elif self.mode == "search" and ch not in ('\x1b', '\r', '\n'):
                self.search_query += ch
                self.selected_index = 0
            elif ch == '\x1b':  # Escape sequence
                # Read rest of sequence
                seq = sys.stdin.read(2)
                if seq == '[A':  # Up
                    self.selected_index = max(0, self.selected_index - 1)
                elif seq == '[B':  # Down
                    self.selected_index += 1
                elif seq == '[C':  # Right
                    self.current_page += 1
                elif seq == '[D':  # Left
                    self.current_page = max(0, self.current_page - 1)
            
        except Exception:
            pass
    
    def switch_mode(self) -> None:
        """Switch to next mode."""
        modes = ["browse", "search", "stats"]
        current_idx = modes.index(self.mode) if self.mode in modes else 0
        self.mode = modes[(current_idx + 1) % len(modes)]
        self.selected_index = 0
    
    def add_memory_prompt(self) -> None:
        """Prompt to add a new memory."""
        # This is a simplified version - in a real TUI you'd have an input field
        self.message = "Press 'a' then type content (simplified)"
    
    def delete_selected(self) -> None:
        """Delete the selected memory."""
        memories = self.engine.get_all_memories(limit=100)
        start = self.current_page * self.PAGE_SIZE
        page_memories = memories[start:start + self.PAGE_SIZE]
        
        if self.selected_index < len(page_memories):
            memory = page_memories[self.selected_index]
            if self.engine.forget(memory.id):
                self.message = f"Deleted memory [{memory.id}]"
    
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


def run_tui(engine: MemoryEngine) -> None:
    """
    Run the TUI dashboard.
    
    Args:
        engine: MemoryEngine instance
    """
    import tty
    import termios
    
    # Save terminal settings
    old_settings = termios.tcgetattr(sys.stdin)
    
    try:
        # Set terminal to raw mode
        tty.setraw(sys.stdin)
        
        # Run dashboard
        dashboard = TUIDashboard(engine)
        dashboard.run()
        
    finally:
        # Restore terminal settings
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
