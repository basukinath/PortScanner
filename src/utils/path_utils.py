"""Utility helpers for path resolution.

Centralizes logic for converting a relative path (using forward slashes) to
an absolute path rooted at the current file's directory. This logic was
previously duplicated across multiple scanner scripts.

Author: Basuki (Hacktoberfest 2025 contribution)
"""

from __future__ import absolute_import
import os


def get_absolute_path(relative_path):
    """Return absolute path for a project-relative path.

    The existing code split relative paths using '/'. This keeps backward
    compatibility while supporting Windows paths by joining components with
    ``os.path.join``.

    Args:
        relative_path (str): A relative path using '/' as separator.

    Returns:
        str: The absolute, normalized path.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))  # .../src/utils
    # Move up one directory to stay consistent with prior implementations
    # which anchored at the script's directory (scanner.py etc.). Those
    # scripts live under src/, so we go to their parent with dirname.
    src_dir = os.path.dirname(base_dir)
    split_path = relative_path.split("/")
    return os.path.normpath(os.path.join(src_dir, *split_path))


__all__ = ["get_absolute_path"]
