"""Summarize the current state of support tickets."""

from collections import Counter


def summarize(rows):
    """Count open statuses using the last row at each ticket's highest revision."""
    latest = {}
    for row in rows:
        ticket = row["id"]
        revision = row["revision"]
        if ticket not in latest or revision >= latest[ticket][0]:
            latest[ticket] = (revision, row["status"])

    return dict(Counter(status for _, status in latest.values() if status != "closed"))
