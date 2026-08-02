"""Helper utilities."""


def extract_start_payload(text: str) -> str | None:
    """Extract payload from start parameter if needed."""
    if not text:
        return None
    parts = text.split()
    return parts[0]
