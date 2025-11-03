from datetime import datetime


def get_timestamp() -> str:
    """Return a timestamp of the current datetime."""
    date_format = "%Y-%m-%d %H:%M:%S"
    return datetime.now().strftime(date_format)
