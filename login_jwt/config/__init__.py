"""Service settings package for ``login_jwt``.

This package is the single source of truth for environment-driven settings.
Compatibility modules such as ``login_jwt.core.config`` re-export these symbols
so external imports keep working while the internal layout becomes clearer.
"""

from .settings import (
    Config,
    DevelopmentConfig,
    ENV_CONFIG_DICT,
    ProductionConfig,
    TestingConfig,
    get_config,
)

__all__ = [
    "Config",
    "DevelopmentConfig",
    "TestingConfig",
    "ProductionConfig",
    "ENV_CONFIG_DICT",
    "get_config",
]
