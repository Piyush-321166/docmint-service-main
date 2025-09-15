#!/usr/bin/env python3
"""
Migration script to restructure document tables:
1. Move edit_history, deleted_by, deleted_at, is_deleted from document_metadata to documents table
2. Keep only supervisor, authors, keywords, date in document_metadata table
"""

import os
import sys
import logging
from datetime import datetime, timezone
from sqlalchemy import create_engine, text, MetaData, Table, Column, String, DateTime, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.exc import SQLAlchemyError

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from docmintservice.repo.datasource import DataSource
from docmintservice.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_database_url():
    """Get database URL from settings"""
    return f"postgresql://{settings.DATABASE_USER}:{settings.DATABASE_PASSWORD}@{settings.DATABASE_HOST}:{settings.DATABASE_PORT}/{settings.DATABASE_NAME}"

def add_columns_to_documents_table(engine):
    """Add new columns to documents table"""
    try:
        with engine.connect() as conn:
            # Add new columns to documents table
            alter_queries = [
                "ALTER TABLE documents ADD COLUMN IF NOT EXISTS edit_history JSONB",
                "ALTER TABLE documents ADD COLUMN IF NOT EXISTS deleted_by VARCHAR(255)",
                "ALTER TABLE documents ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP",
                "ALTER TABLE documents ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT FALSE"
            ]
            
            for query in alter_queries:
                logger.info(f"Executing: {query}")
                conn.execute(text(query))
                conn.commit()
            
            logger.info("Successfully added new columns to documents table")
            
    except SQLAlchemyError as e:
        logger.error(f"Error adding columns to documents table: {e}")
        raise

def migrate_data_from_metadata_to_documents(engine):
    """Migrate data from document_metadata to documents table"""
    try:
        with engine.connect() as conn:
            # Get all documents that have metadata
            result = conn.execute(text("""
                SELECT DISTINCT document_id 
                FROM document_metadata 
                WHERE key IN ('edit_history', 'deleted_by', 'deleted_at', 'is_deleted')
            """))
            
            document_ids = [row[0] for row in result.fetchall()]
            logger.info(f"Found {len(document_ids)} documents with metadata to migrate")
            
            for document_id in document_ids:
                logger.info(f"Migrating data for document: {document_id}")
                
                # Get metadata for this document
                metadata_result = conn.execute(text("""
                    SELECT key, value 
                    FROM document_metadata 
                    WHERE document_id = :document_id 
                    AND key IN ('edit_history', 'deleted_by', 'deleted_at', 'is_deleted')
                """), {"document_id": document_id})
                
                metadata_dict = {row[0]: row[1] for row in metadata_result.fetchall()}
                
                # Update documents table with migrated data
                update_query = """
                    UPDATE documents 
                    SET edit_history = :edit_history,
                        deleted_by = :deleted_by,
                        deleted_at = :deleted_at,
                        is_deleted = :is_deleted
                    WHERE document_id = :document_id
                """
                
                conn.execute(text(update_query), {
                    "document_id": document_id,
                    "edit_history": metadata_dict.get('edit_history'),
                    "deleted_by": metadata_dict.get('deleted_by'),
                    "deleted_at": metadata_dict.get('deleted_at'),
                    "is_deleted": metadata_dict.get('is_deleted', False)
                })
                
                # Delete migrated records from document_metadata
                delete_query = """
                    DELETE FROM document_metadata 
                    WHERE document_id = :document_id 
                    AND key IN ('edit_history', 'deleted_by', 'deleted_at', 'is_deleted')
                """
                
                conn.execute(text(delete_query), {"document_id": document_id})
                
            conn.commit()
            logger.info("Successfully migrated data from document_metadata to documents table")
            
    except SQLAlchemyError as e:
        logger.error(f"Error migrating data: {e}")
        raise

def verify_migration(engine):
    """Verify that migration was successful"""
    try:
        with engine.connect() as conn:
            # Check if new columns exist in documents table
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'documents' 
                AND column_name IN ('edit_history', 'deleted_by', 'deleted_at', 'is_deleted')
            """))
            
            columns = [row[0] for row in result.fetchall()]
            logger.info(f"New columns in documents table: {columns}")
            
            # Check if old metadata records were removed
            result = conn.execute(text("""
                SELECT COUNT(*) 
                FROM document_metadata 
                WHERE key IN ('edit_history', 'deleted_by', 'deleted_at', 'is_deleted')
            """))
            
            count = result.fetchone()[0]
            logger.info(f"Remaining old metadata records: {count}")
            
            if count == 0:
                logger.info("✅ Migration verification successful!")
            else:
                logger.warning(f"⚠️  {count} old metadata records still exist")
                
    except SQLAlchemyError as e:
        logger.error(f"Error verifying migration: {e}")
        raise

def main():
    """Main migration function"""
    logger.info("Starting document structure migration...")
    
    try:
        # Get database connection
        db_url = get_database_url()
        engine = create_engine(db_url)
        
        # Step 1: Add new columns to documents table
        logger.info("Step 1: Adding new columns to documents table...")
        add_columns_to_documents_table(engine)
        
        # Step 2: Migrate data from document_metadata to documents table
        logger.info("Step 2: Migrating data from document_metadata to documents table...")
        migrate_data_from_metadata_to_documents(engine)
        
        # Step 3: Verify migration
        logger.info("Step 3: Verifying migration...")
        verify_migration(engine)
        
        logger.info("🎉 Document structure migration completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 