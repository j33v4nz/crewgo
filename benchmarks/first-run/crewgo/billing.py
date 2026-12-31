def bill(seconds):
    """Return cents owed after three free minutes shared across all calls."""
    minutes = sum((duration + 59) // 60 for duration in seconds)
    return max(0, minutes - 3) * 7
