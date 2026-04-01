"""Compatibility wrapper for legacy imports.

Use `login_jwt.core.config` for new code.
"""

from login_jwt.core.config import (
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
