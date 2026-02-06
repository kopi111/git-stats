# Git Stats

A Python CLI tool to analyze git repository statistics and generate beautiful terminal reports.

## Features

- **Overview stats** - Total commits, branches, tags, project timeline
- **Author statistics** - Commits, lines added/deleted per contributor
- **Activity patterns** - Commits by hour, day of week, monthly trends
- **File churn** - Most frequently modified files
- **Recent commits** - View latest commits with details

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/git-stats.git
cd git-stats

# Install in development mode
pip install -e .

# Or run directly
python -m git_stats.cli
```

## Usage

```bash
# Analyze current directory
git-stats

# Analyze specific repository
git-stats /path/to/repo

# Show only author statistics
git-stats --authors

# Show only activity patterns
git-stats --activity

# Show only file churn
git-stats --files

# Show recent commits
git-stats --recent 10

# Disable colors
git-stats --no-color

# Limit file churn results
git-stats --files --limit 20
```

## Sample Output

```
  ╔═══════════════════════════════════════════════════════════╗
  ║   ██████╗ ██╗████████╗    ███████╗████████╗ █████╗████████╗║
  ║  ██╔════╝ ██║╚══██╔══╝    ██╔════╝╚══██╔══╝██╔══██╚══██╔══╝║
  ║  ██║  ███╗██║   ██║       ███████╗   ██║   ███████║  ██║   ║
  ║  ██║   ██║██║   ██║       ╚════██║   ██║   ██╔══██║  ██║   ║
  ║  ╚██████╔╝██║   ██║       ███████║   ██║   ██║  ██║  ██║   ║
  ║   ╚═════╝ ╚═╝   ╚═╝       ╚══════╝   ╚═╝   ╚═╝  ╚═╝  ╚═╝   ║
  ╚═══════════════════════════════════════════════════════════╝

  Repository: my-awesome-project

  ────────────────────
    Overview
  ────────────────────
  • Total commits: 1,234
  • Branches: 5
  • Tags: 12
  • First commit: 2022-01-15
  • Last commit: 2024-03-20
  • Active period: 2 years, 2 months

  Commits by Author:
    john@dev.com    ████████████████████  156 (45.0%)
    jane@dev.com    ████████████           89 (26.0%)
    bob@dev.com     ██████████            102 (29.0%)
```

## Requirements

- Python 3.9+
- Git (installed and available in PATH)

No external Python dependencies required - uses only the standard library!

## License

MIT License
