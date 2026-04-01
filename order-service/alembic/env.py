"""Alembic environment configuration for order-service."""

import importlib.util
import os
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

SERVICE_ROOT = Path(__file__).resolve().parents[1]
ROOT_DIR = SERVICE_ROOT.parent
SERVICE_IMPORT_ROOTS = (
    ROOT_DIR / "order-service",
    ROOT_DIR / "shooping",
    ROOT_DIR / "notification-service",
)


def _load_module_from_file(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module spec for {file_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_order_migration_bindings() -> tuple[str, object]:
    imports_module = _load_module_from_file(
        "order_service_alembic_imports_module",
        ROOT_DIR / "shared" / "runtime" / "imports.py",
    )

    with imports_module.isolated_service_imports(
        service_roots=SERVICE_IMPORT_ROOTS,
        extra_sys_paths=(ROOT_DIR, SERVICE_ROOT),
    ):
        infrastructure_db = _load_module_from_file(
            "order_service_alembic_infrastructure_db_module",
            SERVICE_ROOT / "infrastructure" / "db.py",
        )
        infrastructure_models = _load_module_from_file(
            "order_service_alembic_infrastructure_models_module",
            SERVICE_ROOT / "infrastructure" / "models.py",
        )
        return infrastructure_db.DATABASE_URL, infrastructure_models.Base


DATABASE_URL, Base = _load_order_migration_bindings()

config = context.config

if DATABASE_URL:
    config.set_main_option("sqlalchemy.url", DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if os.getenv("ORDER_ALEMBIC_SKIP_RUN", "false").lower() != "true":
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()
