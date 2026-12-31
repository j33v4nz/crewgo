"""Compute call charges in cents."""


def bill(seconds):
    """Round each call up to minutes, then waive three minutes total."""
    minutes = sum((duration + 59) // 60 for duration in seconds)
    return max(0, minutes - 3) * 7
