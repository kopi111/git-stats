#!/usr/bin/env python3
"""Git Stats CLI - Analyze your git commit history."""

import argparse
import sys
from pathlib import Path

from .analyzer import GitAnalyzer
from .charts import horizontal_bar, table, sparkline
from .formatters import Formatter


def main():
    parser = argparse.ArgumentParser(
        prog="git-stats",
        description="Analyze git repository statistics and generate reports",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to git repository (default: current directory)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    parser.add_argument(
        "--authors",
        action="store_true",
        help="Show only author statistics",
    )
    parser.add_argument(
        "--activity",
        action="store_true",
        help="Show only activity statistics (hours/days)",
    )
    parser.add_argument(
        "--files",
        action="store_true",
        help="Show only file churn statistics",
    )
    parser.add_argument(
        "--recent",
        type=int,
        metavar="N",
        help="Show N most recent commits",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Limit results for file churn (default: 10)",
    )

    args = parser.parse_args()

    # Initialize formatter and analyzer
    fmt = Formatter(use_colors=not args.no_color)

    try:
        analyzer = GitAnalyzer(args.path)
    except ValueError as e:
        print(fmt.error(str(e)))
        sys.exit(1)
    except Exception as e:
        print(fmt.error(f"Failed to analyze repository: {e}"))
        sys.exit(1)

    # Determine what to show
    show_all = not (args.authors or args.activity or args.files or args.recent)

    # Print title
    print(fmt.title(analyzer.get_repo_name()))

    # Overview section (always show unless specific flag)
    if show_all:
        print(fmt.header("Overview"))
        print(fmt.stat_line("Total commits", fmt.format_number(analyzer.get_total_commits())))
        print(fmt.stat_line("Branches", analyzer.get_branches_count()))
        print(fmt.stat_line("Tags", analyzer.get_tags_count()))

        first_date = analyzer.get_first_commit_date()
        last_date = analyzer.get_last_commit_date()
        if first_date:
            print(fmt.stat_line("First commit", first_date.strftime("%Y-%m-%d")))
        if last_date:
            print(fmt.stat_line("Last commit", last_date.strftime("%Y-%m-%d")))
        print(fmt.stat_line("Active period", fmt.format_duration(first_date, last_date)))

    # Author statistics
    if show_all or args.authors:
        print(fmt.header("Author Statistics"))

        author_stats = analyzer.get_author_line_stats()
        if author_stats:
            total_commits = sum(s["commits"] for s in author_stats.values())

            # Sort by commits
            sorted_authors = sorted(
                author_stats.items(),
                key=lambda x: x[1]["commits"],
                reverse=True
            )

            print(fmt.subheader("Commits by Author"))
            commit_data = {
                email[:30]: stats["commits"]
                for email, stats in sorted_authors[:10]
            }
            for line in horizontal_bar(commit_data, max_width=30, show_percentage=True):
                print(line)

            print(fmt.subheader("Detailed Author Stats"))
            headers = ["Author", "Commits", "Added", "Deleted"]
            rows = []
            for email, stats in sorted_authors[:10]:
                rows.append([
                    email[:25] + "..." if len(email) > 25 else email,
                    str(stats["commits"]),
                    f"+{stats['added']}",
                    f"-{stats['deleted']}",
                ])
            for line in table(headers, rows, alignments=['l', 'r', 'r', 'r']):
                print(line)

    # Activity statistics
    if show_all or args.activity:
        print(fmt.header("Activity Patterns"))

        # Commits by weekday
        print(fmt.subheader("Commits by Day of Week"))
        weekday_data = analyzer.get_commits_by_weekday()
        for line in horizontal_bar(weekday_data, max_width=35, empty_char=""):
            print(line)

        # Commits by hour
        print(fmt.subheader("Commits by Hour of Day"))
        hour_data = analyzer.get_commits_by_hour()
        # Group into time periods
        periods = {
            "Night (0-5)": sum(hour_data.get(h, 0) for h in range(0, 6)),
            "Morning (6-11)": sum(hour_data.get(h, 0) for h in range(6, 12)),
            "Afternoon (12-17)": sum(hour_data.get(h, 0) for h in range(12, 18)),
            "Evening (18-23)": sum(hour_data.get(h, 0) for h in range(18, 24)),
        }
        for line in horizontal_bar(periods, max_width=35, empty_char=""):
            print(line)

        # Monthly activity sparkline
        print(fmt.subheader("Monthly Activity"))
        monthly_data = analyzer.get_commits_by_month()
        if monthly_data:
            months = list(monthly_data.keys())
            values = list(monthly_data.values())
            spark = sparkline(values, width=min(40, len(values)))
            print(f"  {spark}")
            if len(months) >= 2:
                print(f"  {months[0]} {'─' * (len(spark) - len(months[0]) - len(months[-1]))} {months[-1]}")

    # File churn
    if show_all or args.files:
        print(fmt.header("File Churn"))
        print(fmt.subheader(f"Most Modified Files (top {args.limit})"))

        file_churn = analyzer.get_file_churn(limit=args.limit)
        if file_churn:
            max_count = file_churn[0][1] if file_churn else 1
            for filename, count in file_churn:
                print(fmt.file_line(filename, count, max_count=max_count))
        else:
            print("  No file data available")

    # Recent commits
    if args.recent:
        print(fmt.header(f"Recent Commits (last {args.recent})"))
        recent = analyzer.get_recent_commits(limit=args.recent)
        for commit in recent:
            print(fmt.commit_line(
                commit["hash"],
                commit["author"],
                commit["date"],
                commit["subject"],
            ))
            print()

    print(fmt.divider())
    print()


if __name__ == "__main__":
    main()
