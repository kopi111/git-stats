"""Output formatting utilities with colors."""

from datetime import datetime
from typing import Optional

# ANSI color codes
COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "bright_red": "\033[91m",
    "bright_green": "\033[92m",
    "bright_yellow": "\033[93m",
    "bright_blue": "\033[94m",
    "bright_magenta": "\033[95m",
    "bright_cyan": "\033[96m",
}


class Formatter:
    """Formats output with colors and styling."""

    def __init__(self, use_colors: bool = True):
        self.use_colors = use_colors

    def _c(self, text: str, *styles: str) -> str:
        """Apply color/style to text."""
        if not self.use_colors:
            return text
        prefix = "".join(COLORS.get(s, "") for s in styles)
        return f"{prefix}{text}{COLORS['reset']}"

    def header(self, text: str) -> str:
        """Format a section header."""
        line = "─" * (len(text) + 4)
        return f"\n{self._c(line, 'dim')}\n  {self._c(text, 'bold', 'cyan')}\n{self._c(line, 'dim')}"

    def subheader(self, text: str) -> str:
        """Format a subsection header."""
        return f"\n  {self._c(text, 'bold', 'yellow')}"

    def title(self, repo_name: str) -> str:
        """Format the main title."""
        banner = """
  ╔═══════════════════════════════════════════════════════════╗
  ║                                                           ║
  ║   ██████╗ ██╗████████╗    ███████╗████████╗ █████╗████████╗║
  ║  ██╔════╝ ██║╚══██╔══╝    ██╔════╝╚══██╔══╝██╔══██╚══██╔══╝║
  ║  ██║  ███╗██║   ██║       ███████╗   ██║   ███████║  ██║   ║
  ║  ██║   ██║██║   ██║       ╚════██║   ██║   ██╔══██║  ██║   ║
  ║  ╚██████╔╝██║   ██║       ███████║   ██║   ██║  ██║  ██║   ║
  ║   ╚═════╝ ╚═╝   ╚═╝       ╚══════╝   ╚═╝   ╚═╝  ╚═╝  ╚═╝   ║
  ║                                                           ║
  ╚═══════════════════════════════════════════════════════════╝
"""
        return self._c(banner, 'bright_cyan') + f"\n  Repository: {self._c(repo_name, 'bold', 'green')}"

    def stat_line(self, label: str, value: str, icon: str = "•") -> str:
        """Format a single stat line."""
        return f"  {self._c(icon, 'cyan')} {label}: {self._c(str(value), 'bold', 'white')}"

    def author_line(self, author: str, commits: int, added: int, deleted: int, pct: float) -> str:
        """Format an author stats line."""
        return (
            f"  {self._c(author, 'bright_yellow')}\n"
            f"    Commits: {self._c(str(commits), 'bold')} ({pct:.1f}%)  "
            f"{self._c(f'+{added}', 'green')} / {self._c(f'-{deleted}', 'red')}"
        )

    def commit_line(self, hash_short: str, author: str, date: datetime, subject: str) -> str:
        """Format a commit line."""
        date_str = date.strftime("%Y-%m-%d %H:%M")
        return (
            f"  {self._c(hash_short[:7], 'yellow')} "
            f"{self._c(date_str, 'dim')} "
            f"{self._c(author, 'cyan')}\n"
            f"    {subject[:60]}{'...' if len(subject) > 60 else ''}"
        )

    def file_line(self, filename: str, count: int, bar_width: int = 20, max_count: int = 1) -> str:
        """Format a file churn line."""
        bar_len = int((count / max_count) * bar_width) if max_count > 0 else 0
        bar = self._c("█" * bar_len, 'green') + self._c("░" * (bar_width - bar_len), 'dim')
        return f"  {bar} {self._c(str(count), 'bold'):>4}  {self._c(filename, 'white')}"

    def success(self, text: str) -> str:
        """Format success message."""
        return f"  {self._c('✓', 'green')} {text}"

    def error(self, text: str) -> str:
        """Format error message."""
        return f"  {self._c('✗', 'red')} {self._c(text, 'red')}"

    def warning(self, text: str) -> str:
        """Format warning message."""
        return f"  {self._c('⚠', 'yellow')} {self._c(text, 'yellow')}"

    def divider(self, char: str = "─", width: int = 60) -> str:
        """Format a divider line."""
        return f"  {self._c(char * width, 'dim')}"

    def format_duration(self, start: Optional[datetime], end: Optional[datetime]) -> str:
        """Format the duration between two dates."""
        if not start or not end:
            return "N/A"

        delta = end - start
        days = delta.days
        years = days // 365
        months = (days % 365) // 30
        remaining_days = days % 30

        parts = []
        if years > 0:
            parts.append(f"{years} year{'s' if years > 1 else ''}")
        if months > 0:
            parts.append(f"{months} month{'s' if months > 1 else ''}")
        if remaining_days > 0 and years == 0:
            parts.append(f"{remaining_days} day{'s' if remaining_days > 1 else ''}")

        return ", ".join(parts) if parts else "Less than a day"

    def format_number(self, n: int) -> str:
        """Format a number with thousand separators."""
        return f"{n:,}"
