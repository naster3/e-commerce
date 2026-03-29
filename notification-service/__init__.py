"""Notification service package metadata.

This package intentionally avoids eager cross-package imports because the
monorepo contains multiple top-level modules with generic names such as
`domain`, `application` and `infrastructure`.
"""

__version__ = "1.0.0"
__author__ = "Notification Service Team"

__all__ = ["__version__", "__author__"]
