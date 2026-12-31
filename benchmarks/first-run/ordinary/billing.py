def bill(seconds):
    """Return the total charge in cents after three free minutes per bill."""
    minutes = sum((duration + 59) // 60 for duration in seconds)
    return max(0, minutes - 3) * 7
