"""Raise value-free boundary errors without retaining ambient exception data."""

from typing import NoReturn


def raise_detached(error: Exception) -> NoReturn:
    """Preserve an existing error and explicit cause while discarding context."""
    try:
        raise error
    except Exception as caught:
        caught.__context__ = None
        raise
