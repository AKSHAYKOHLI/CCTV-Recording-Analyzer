def format_size(size):

    units = ["Bytes", "KB", "MB", "GB", "TB"]

    unit = 0

    while size >= 1024 and unit < len(units) - 1:

        size /= 1024

        unit += 1

    return f"{size:.2f} {units[unit]}"


def format_duration(seconds):

    seconds = int(seconds)

    hours = seconds // 3600

    minutes = (seconds % 3600) // 60

    seconds = seconds % 60

    if hours:

        return f"{hours}h {minutes}m {seconds}s"

    if minutes:

        return f"{minutes}m {seconds}s"

    return f"{seconds}s"

def format_interval(interval):

    total_seconds = int(
        interval.total_seconds()
    )

    return format_duration(
        total_seconds
    )