from collections import Counter


def summarize(rows):
    """Count non-closed ticket statuses, breaking revision ties by input order."""
    latest = {}
    for row in rows:
        ticket = row["id"]
        revision = row["revision"]
        if ticket not in latest or revision >= latest[ticket][0]:
            latest[ticket] = (revision, row["status"])

    return dict(Counter(status for _, status in latest.values() if status != "closed"))
