import re


def slugify(text: str) -> str:
    """The pull request's change: lowercase, hyphen-separated slugs."""
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower())
    return text.strip("-")
