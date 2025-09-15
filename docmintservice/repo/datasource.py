"""
-- Created by: Ashok Kumar Pant
-- Email: asokpant@gmail.com
-- Created on: 23/10/2024
"""

from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase

from docmintservice.settings import Settings
from docmintservice.utils import loggerutil
from docmintservice.utils.singleton import Singleton


class Base(DeclarativeBase):
    pass


settings = Settings()  # Create an instance of Settings
logger = loggerutil.get_logger(__name__)


class DataSource(metaclass=Singleton):
    def __init__(self):
        """
        Initializes the DataSource with the given database URL
        """
        try:
            self.engine = create_engine(
                settings.DATABASE_URL,
                pool_size=20,
                max_overflow=30,
                pool_timeout=60,
                pool_recycle=3600
            )
            self.ping()
            self.Session = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        except Exception as e:
            logger.exception(f"Database connection error: {e}")
            exit(1)

    def ping(self):
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                logger.info(f"Database connection established: {result.scalar()}")
        except Exception as e:
            logger.exception(f"Database ping failed: {e}")

    def get_session(self) -> Session:
        return self.Session()

    def close_session(self, session: Session):
        if session:
            session.close()

    def create_or_migrate_tables(self):
        try:
            self.create_tables()
            self.migrate_tables()
        except OperationalError as e:
            logger.exception(f"Error managing tables: {e}")
            exit(1)

    def create_tables(self):
        try:
            if not self.check_tables_exist():
                Base.metadata.create_all(bind=self.engine)
                logger.info("Tables created successfully.")
            else:
                logger.info("Tables already exist.")
        except OperationalError as e:
            logger.exception(f"Error creating tables: {e}")
            exit(1)

    def migrate_tables(self):
        try:
            inspector = inspect(self.engine)
            for table in Base.metadata.tables.values():
                if table.name in inspector.get_table_names():
                    logger.info(f"Table '{table.name}' exists. Checking for schema changes...")
                    self.add_columns_if_needed(table)
            logger.info("Tables migration completed successfully.")
        except OperationalError as e:
            logger.exception(f"Error migrating tables: {e}")
            exit(1)

    def check_tables_exist(self):
        try:
            inspector = inspect(self.engine)
            return len(inspector.get_table_names()) > 0
        except OperationalError:
            return False

    def add_columns_if_needed(self, table):
        try:
            inspector = inspect(self.engine)
            existing_columns = {col['name'] for col in inspector.get_columns(table.name)}

            with self.engine.connect() as connection:
                for column in table.columns:
                    if column.name not in existing_columns:
                        column_type = column.type.compile(dialect=self.engine.dialect)
                        alter_stmt = f'ALTER TABLE "{table.name}" ADD COLUMN {column.name} {column_type}'

                        logger.info(f"Executing: {alter_stmt}")
                        connection.execute(text(alter_stmt))
                        logger.info(f"Column '{column.name}' added to table '{table.name}'.")
        except Exception as e:
            logger.exception(f"Error adding columns to table '{table.name}': {e}")


class Repo:
    def __init__(self, db: DataSource):
        self.db = db
        self.logger = loggerutil.get_logger(self.__class__.__name__)


# Dependency for FastAPI endpoints
from typing import Generator
from fastapi import Depends

def get_db() -> Generator[Session, None, None]:
    db = DataSource().get_session()
    try:
        yield db
    finally:
        DataSource().close_session(db)


# ✅ EXPOSE THESE FOR EASY IMPORT
db_instance = DataSource()
engine = db_instance.engine
SessionLocal = db_instance.Session
