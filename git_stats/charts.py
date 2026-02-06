"""ASCII chart generation for terminal output."""

from typing import Union


def horizontal_bar(
    data: dict[str, Union[int, float]],
    max_width: int = 40,
    bar_char: str = "█",
    empty_char: str = "░",
    show_values: bool = True,
    show_percentage: bool = False,
) -> list[str]:
    """
    Generate horizontal bar chart lines.

    Args:
        data: Dictionary of label -> value
        max_width: Maximum bar width in characters
        bar_char: Character to use for filled portion
        empty_char: Character to use for empty portion (set to "" for no background)
        show_values: Show numeric values after bars
        show_percentage: Show percentages instead of raw values

    Returns:
        List of formatted strings for each bar
    """
    if not data:
        return ["No data"]

    max_val = max(data.values()) if data.values() else 1
    total = sum(data.values())
    max_label_len = max(len(str(k)) for k in data.keys())

    lines = []
    for label, value in data.items():
        # Calculate bar length
        if max_val > 0:
            bar_len = int((value / max_val) * max_width)
        else:
            bar_len = 0

        # Build the bar
        bar = bar_char * bar_len
        if empty_char:
            bar += empty_char * (max_width - bar_len)

        # Build the value string
        if show_percentage and total > 0:
            pct = (value / total) * 100
            value_str = f"{value:>6} ({pct:.1f}%)"
        elif show_values:
            value_str = f"{value:>6}"
        else:
            value_str = ""

        # Format the line
        line = f"  {label:<{max_label_len}}  {bar} {value_str}"
        lines.append(line)

    return lines


def vertical_bar(
    data: dict[str, Union[int, float]],
    height: int = 10,
    bar_char: str = "█",
    label_width: int = 3,
) -> list[str]:
    """
    Generate vertical bar chart lines.

    Args:
        data: Dictionary of label -> value
        height: Height of the chart in lines
        bar_char: Character to use for bars
        label_width: Width for each column label

    Returns:
        List of strings representing the chart
    """
    if not data:
        return ["No data"]

    max_val = max(data.values()) if data.values() else 1
    labels = list(data.keys())
    values = list(data.values())

    lines = []

    # Generate each row from top to bottom
    for row in range(height, 0, -1):
        threshold = (row / height) * max_val
        line = "  "
        for val in values:
            if val >= threshold:
                line += bar_char.center(label_width)
            else:
                line += " " * label_width
        lines.append(line)

    # Add separator
    lines.append("  " + "─" * (len(labels) * label_width))

    # Add labels
    label_line = "  "
    for label in labels:
        label_line += str(label)[:label_width].center(label_width)
    lines.append(label_line)

    return lines


def sparkline(values: list[Union[int, float]], width: int = 20) -> str:
    """
    Generate a sparkline representation of values.

    Args:
        values: List of numeric values
        width: Target width (values will be sampled if needed)

    Returns:
        String sparkline
    """
    if not values:
        return ""

    # Sparkline characters (8 levels)
    chars = "▁▂▃▄▅▆▇█"

    # Sample values if needed
    if len(values) > width:
        step = len(values) / width
        sampled = [values[int(i * step)] for i in range(width)]
    else:
        sampled = values

    min_val = min(sampled)
    max_val = max(sampled)
    range_val = max_val - min_val if max_val != min_val else 1

    result = ""
    for v in sampled:
        # Normalize to 0-7 range
        idx = int(((v - min_val) / range_val) * 7)
        idx = min(7, max(0, idx))
        result += chars[idx]

    return result


def progress_bar(
    current: int,
    total: int,
    width: int = 30,
    fill_char: str = "█",
    empty_char: str = "░",
) -> str:
    """
    Generate a progress bar.

    Args:
        current: Current value
        total: Total value
        width: Bar width in characters
        fill_char: Character for filled portion
        empty_char: Character for empty portion

    Returns:
        Progress bar string with percentage
    """
    if total <= 0:
        return f"[{empty_char * width}] 0%"

    pct = min(100, (current / total) * 100)
    filled = int((pct / 100) * width)

    bar = fill_char * filled + empty_char * (width - filled)
    return f"[{bar}] {pct:.1f}%"


def table(
    headers: list[str],
    rows: list[list[str]],
    alignments: list[str] = None,
) -> list[str]:
    """
    Generate a simple ASCII table.

    Args:
        headers: List of column headers
        rows: List of rows (each row is a list of values)
        alignments: List of alignments ('l', 'r', 'c') per column

    Returns:
        List of strings representing the table
    """
    if not headers or not rows:
        return ["No data"]

    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)))

    # Default alignments
    if not alignments:
        alignments = ['l'] * len(headers)

    def format_cell(val: str, width: int, align: str) -> str:
        val = str(val)
        if align == 'r':
            return val.rjust(width)
        elif align == 'c':
            return val.center(width)
        return val.ljust(width)

    lines = []

    # Header
    header_line = "  │ ".join(
        format_cell(h, col_widths[i], alignments[i])
        for i, h in enumerate(headers)
    )
    lines.append(f"  {header_line}")

    # Separator
    sep = "─┼─".join("─" * w for w in col_widths)
    lines.append(f"  {sep}")

    # Rows
    for row in rows:
        row_line = " │ ".join(
            format_cell(row[i] if i < len(row) else "", col_widths[i], alignments[i])
            for i in range(len(headers))
        )
        lines.append(f"  {row_line}")

    return lines


def heatmap_hour_day(data: dict[tuple[int, int], int]) -> list[str]:
    """
    Generate a heatmap of commits by hour and day.

    Args:
        data: Dictionary of (day_index, hour) -> count

    Returns:
        List of strings representing the heatmap
    """
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    # Heat characters from low to high
    heat_chars = " ░▒▓█"

    if not data:
        return ["No data"]

    max_val = max(data.values()) if data.values() else 1

    lines = []
    # Hour header
    hour_header = "      " + "".join(f"{h:2}" if h % 3 == 0 else "  " for h in range(24))
    lines.append(hour_header)

    for day_idx, day_name in enumerate(days):
        line = f"  {day_name} "
        for hour in range(24):
            count = data.get((day_idx, hour), 0)
            if max_val > 0:
                level = int((count / max_val) * (len(heat_chars) - 1))
            else:
                level = 0
            line += heat_chars[level] * 2
        lines.append(line)

    return lines
