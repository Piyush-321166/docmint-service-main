#!/usr/bin/env python3
"""
Migration script to remove created_at and updated_at columns from document_metadata table.
"""

import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from docmintservice.settings import Settings

def run_migration():
    """Remove created_at and updated_at columns from document_metadata table."""
    
    settings = Settings()
    
    # Database connection parameters
    db_params = {
        'host': settings.DATABASE_HOST,
        'port': settings.DATABASE_PORT,
        'database': settings.DATABASE_NAME,
        'user': settings.DATABASE_USER,
        'password': settings.DATABASE_PASSWORD
    }
    
    try:
        # Connect to the database
        print("Connecting to database...")
        conn = psycopg2.connect(**db_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if columns exist before removing them
        print("Checking if columns exist...")
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata' 
            AND column_name IN ('created_at', 'updated_at')
        """)
        
        existing_columns = [row[0] for row in cursor.fetchall()]
        print(f"Found existing columns: {existing_columns}")
        
        # Remove created_at column if it exists
        if 'created_at' in existing_columns:
            print("Removing created_at column...")
            cursor.execute("ALTER TABLE document_metadata DROP COLUMN created_at")
            print("✓ created_at column removed successfully")
        else:
            print("created_at column does not exist, skipping...")
        
        # Remove updated_at column if it exists
        if 'updated_at' in existing_columns:
            print("Removing updated_at column...")
            cursor.execute("ALTER TABLE document_metadata DROP COLUMN updated_at")
            print("✓ updated_at column removed successfully")
        else:
            print("updated_at column does not exist, skipping...")
        
        # Verify the changes
        print("Verifying table structure...")
        cursor.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata' 
            ORDER BY ordinal_position
        """)
        
        columns = cursor.fetchall()
        print("Current document_metadata table structure:")
        for column in columns:
            print(f"  - {column[0]}: {column[1]}")
        
        print("\n✅ Migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        sys.exit(1)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("Starting migration to remove timestamp columns from document_metadata table...")
    run_migration() 