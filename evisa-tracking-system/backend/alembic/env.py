"""
Alembic migration environment.

Alembic reads this file to know:
1. How to connect to the database (DATABASE_URL from .env)
2. Which models exist (Base.metadata from SQLAlchemy)
"""

import sys
from logging.config import fileConfig
from pathlib import Path

# Add backend/ folder to Python path so "from app..." imports work
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from alembic import context
from sqlalchemy import engine_from_config, pool

# Import all models so Alembic sees every table definition
import app.models  # noqa: F401
from app.core.config import get_settings
from app.core.database import Base

# Alembic Config object (reads alembic.ini)
config = context.config

# Load DATABASE_URL from environment / .env into Alembic config.
# On Render, set DATABASE_URL in the Web Service environment variables.
# Do not hardcode a local connection string here.
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Set up Python logging from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata from all models — Alembic compares this to the DB
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Run migrations without a live DB connection.
    Generates SQL script only.
    """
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
    """
    Run migrations with a live DB connection (normal mode).
    """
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


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
