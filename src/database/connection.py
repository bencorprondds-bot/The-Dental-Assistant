"""
Database connection management.

Handles SQLite database connection with optional encryption support.
Uses SQLAlchemy for ORM and aiosqlite for async operations.
"""

import asyncio
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import AsyncGenerator, Optional

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from src.config.settings import get_settings
from src.core.logging import get_logger
from src.database.models import Base

logger = get_logger(__name__)


class Database:
    """
    Manages database connections and sessions.

    Supports both regular SQLite and encrypted SQLite (via SQLCipher pragma).
    """

    def __init__(
        self,
        database_path: Optional[Path] = None,
        encryption_key: Optional[str] = None,
        echo: bool = False,
    ):
        """
        Initialize database connection.

        Args:
            database_path: Path to SQLite database file. Uses settings default if None.
            encryption_key: Optional encryption key for SQLCipher.
            echo: Whether to log SQL statements.
        """
        settings = get_settings()
        self.database_path = database_path or settings.get_database_path()
        self.encryption_key = encryption_key
        self.echo = echo or settings.debug

        self._engine = None
        self._session_factory = None

    @property
    def database_url(self) -> str:
        """Get the async database URL."""
        return f"sqlite+aiosqlite:///{self.database_path}"

    async def initialize(self) -> None:
        """
        Initialize the database engine and create tables.

        Should be called once at application startup.
        """
        logger.info("Initializing database", path=str(self.database_path))

        # Ensure parent directory exists
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

        # Create async engine
        self._engine = create_async_engine(
            self.database_url,
            echo=self.echo,
            # Use StaticPool for SQLite to handle async properly
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )

        # Setup encryption if key provided (for SQLCipher)
        if self.encryption_key:
            @event.listens_for(self._engine.sync_engine, "connect")
            def set_sqlite_pragma(dbapi_connection, connection_record):
                cursor = dbapi_connection.cursor()
                # SQLCipher encryption pragma
                cursor.execute(f"PRAGMA key = '{self.encryption_key}'")
                cursor.close()

        # Setup SQLite pragmas for performance and safety
        @event.listens_for(self._engine.sync_engine, "connect")
        def set_sqlite_settings(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            # Enable foreign keys
            cursor.execute("PRAGMA foreign_keys = ON")
            # Use WAL mode for better concurrency
            cursor.execute("PRAGMA journal_mode = WAL")
            # Synchronous mode for durability
            cursor.execute("PRAGMA synchronous = NORMAL")
            cursor.close()

        # Create session factory
        self._session_factory = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

        # Create all tables
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        logger.info("Database initialized successfully")

    async def close(self) -> None:
        """Close the database connection."""
        if self._engine:
            await self._engine.dispose()
            logger.info("Database connection closed")

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Get a database session context manager.

        Usage:
            async with database.session() as session:
                # Use session
                await session.execute(...)
        """
        if not self._session_factory:
            raise RuntimeError("Database not initialized. Call initialize() first.")

        session = self._session_factory()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    async def execute(self, query, params=None):
        """
        Execute a raw SQL query.

        Args:
            query: SQL query string.
            params: Query parameters.

        Returns:
            Query result.
        """
        async with self.session() as session:
            result = await session.execute(text(query), params or {})
            return result

    async def health_check(self) -> bool:
        """
        Check if database is accessible.

        Returns:
            True if database is healthy.
        """
        try:
            async with self.session() as session:
                await session.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error("Database health check failed", error=str(e))
            return False


# Global database instance (singleton)
_database: Optional[Database] = None


def get_database() -> Database:
    """
    Get the global database instance.

    Returns:
        Database instance.

    Raises:
        RuntimeError: If database not initialized.
    """
    global _database
    if _database is None:
        _database = Database()
    return _database


async def init_database(
    database_path: Optional[Path] = None,
    encryption_key: Optional[str] = None,
) -> Database:
    """
    Initialize the global database instance.

    Args:
        database_path: Optional custom database path.
        encryption_key: Optional encryption key.

    Returns:
        Initialized database instance.
    """
    global _database
    _database = Database(database_path, encryption_key)
    await _database.initialize()
    return _database
