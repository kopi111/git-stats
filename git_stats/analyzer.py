"""Git log parsing and analysis module."""

import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional


class GitAnalyzer:
    """Analyzes git repository statistics."""

    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()
        self._validate_repo()

    def _validate_repo(self):
        """Check if the path is a valid git repository."""
        git_dir = self.repo_path / ".git"
        if not git_dir.exists():
            raise ValueError(f"Not a git repository: {self.repo_path}")

    def _run_git(self, *args) -> str:
        """Run a git command and return output."""
        result = subprocess.run(
            ["git", "-C", str(self.repo_path)] + list(args),
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Git command failed: {result.stderr}")
        return result.stdout

    def get_repo_name(self) -> str:
        """Get the repository name."""
        return self.repo_path.name

    def get_total_commits(self) -> int:
        """Get total number of commits."""
        output = self._run_git("rev-list", "--count", "HEAD")
        return int(output.strip())

    def get_commit_data(self, limit: Optional[int] = None) -> list[dict]:
        """Get detailed commit data."""
        # Format: hash|author|email|date|subject
        fmt = "%H|%an|%ae|%aI|%s"
        args = ["log", f"--format={fmt}"]
        if limit:
            args.append(f"-n{limit}")

        output = self._run_git(*args)
        commits = []

        for line in output.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|", 4)
            if len(parts) >= 5:
                commits.append({
                    "hash": parts[0],
                    "author": parts[1],
                    "email": parts[2],
                    "date": datetime.fromisoformat(parts[3]),
                    "subject": parts[4],
                })

        return commits

    def get_author_stats(self) -> dict:
        """Get commit counts and line changes per author."""
        # Get commit counts
        output = self._run_git("shortlog", "-sne", "HEAD")
        authors = {}

        for line in output.strip().split("\n"):
            if not line.strip():
                continue
            parts = line.strip().split("\t", 1)
            if len(parts) == 2:
                count = int(parts[0].strip())
                author_info = parts[1].strip()
                authors[author_info] = {"commits": count, "added": 0, "deleted": 0}

        return authors

    def get_author_line_stats(self) -> dict:
        """Get lines added/deleted per author."""
        output = self._run_git("log", "--format=%ae", "--numstat")
        stats = defaultdict(lambda: {"added": 0, "deleted": 0, "commits": 0})

        current_email = None
        for line in output.split("\n"):
            line = line.strip()
            if not line:
                continue
            if "@" in line and "\t" not in line:
                current_email = line
                stats[current_email]["commits"] += 1
            elif "\t" in line and current_email:
                parts = line.split("\t")
                if len(parts) >= 2:
                    try:
                        added = int(parts[0]) if parts[0] != "-" else 0
                        deleted = int(parts[1]) if parts[1] != "-" else 0
                        stats[current_email]["added"] += added
                        stats[current_email]["deleted"] += deleted
                    except ValueError:
                        pass

        return dict(stats)

    def get_commits_by_hour(self) -> dict[int, int]:
        """Get commit counts grouped by hour of day."""
        commits = self.get_commit_data()
        hours = defaultdict(int)

        for commit in commits:
            hour = commit["date"].hour
            hours[hour] += 1

        return dict(sorted(hours.items()))

    def get_commits_by_weekday(self) -> dict[str, int]:
        """Get commit counts grouped by day of week."""
        commits = self.get_commit_data()
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        weekdays = defaultdict(int)

        for commit in commits:
            day_idx = commit["date"].weekday()
            weekdays[days[day_idx]] += 1

        return {day: weekdays[day] for day in days}

    def get_commits_by_month(self) -> dict[str, int]:
        """Get commit counts grouped by month."""
        commits = self.get_commit_data()
        months = defaultdict(int)

        for commit in commits:
            month_key = commit["date"].strftime("%Y-%m")
            months[month_key] += 1

        return dict(sorted(months.items()))

    def get_file_churn(self, limit: int = 10) -> list[tuple[str, int]]:
        """Get most frequently modified files."""
        output = self._run_git("log", "--format=", "--name-only")
        files = defaultdict(int)

        for line in output.split("\n"):
            line = line.strip()
            if line:
                files[line] += 1

        sorted_files = sorted(files.items(), key=lambda x: x[1], reverse=True)
        return sorted_files[:limit]

    def get_recent_commits(self, limit: int = 10) -> list[dict]:
        """Get recent commits."""
        return self.get_commit_data(limit=limit)

    def get_first_commit_date(self) -> Optional[datetime]:
        """Get the date of the first commit."""
        output = self._run_git("log", "--reverse", "--format=%aI", "-1")
        if output.strip():
            return datetime.fromisoformat(output.strip())
        return None

    def get_last_commit_date(self) -> Optional[datetime]:
        """Get the date of the last commit."""
        output = self._run_git("log", "--format=%aI", "-1")
        if output.strip():
            return datetime.fromisoformat(output.strip())
        return None

    def get_branches_count(self) -> int:
        """Get number of branches."""
        output = self._run_git("branch", "-a")
        return len([l for l in output.split("\n") if l.strip()])

    def get_tags_count(self) -> int:
        """Get number of tags."""
        output = self._run_git("tag")
        return len([l for l in output.split("\n") if l.strip()])
