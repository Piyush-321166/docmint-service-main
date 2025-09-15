#!/usr/bin/env python3
"""
Migration script to rename 'meta_data' column to 'value' in document_metadata table.
"""

import psycopg2
from datetime import datetime

# Database connection parameters - update these with your actual values
DB_CONFIG = {
    'host': 'localhost',
    'database': 'docmint',
    'user': 'postgres',
    'password': 'ksar'
}

def rename_meta_data_to_value():
    """Rename the 'meta_data' column to 'value' in document_metadata table."""
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("Starting migration to rename 'meta_data' column to 'value'...")
        
        # Check if the table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'document_metadata'
            );
        """)
        
        table_exists = cursor.fetchone()[0]
        if not table_exists:
            print("❌ Table 'document_metadata' does not exist!")
            return
        
        # Check if meta_data column exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.columns 
                WHERE table_name = 'document_metadata' 
                AND column_name = 'meta_data'
            );
        """)
        
        meta_data_exists = cursor.fetchone()[0]
        if not meta_data_exists:
            print("❌ Column 'meta_data' does not exist in document_metadata table!")
            return
        
        # Check if value column already exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.columns 
                WHERE table_name = 'document_metadata' 
                AND column_name = 'value'
            );
        """)
        
        value_exists = cursor.fetchone()[0]
        if value_exists:
            print("❌ Column 'value' already exists in document_metadata table!")
            print("Please drop the 'value' column first or choose a different name.")
            return
        
        # Get current table structure
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata'
            ORDER BY ordinal_position;
        """)
        
        columns = cursor.fetchall()
        print(f"Current table structure:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]} (nullable: {col[2]}, default: {col[3]})")
        
        # Rename the column
        print("\nRenaming 'meta_data' column to 'value'...")
        cursor.execute("""
            ALTER TABLE document_metadata 
            RENAME COLUMN meta_data TO value;
        """)
        
        # Verify the change
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata'
            ORDER BY ordinal_position;
        """)
        
        new_columns = cursor.fetchall()
        print(f"\nNew table structure:")
        for col in new_columns:
            print(f"  - {col[0]}: {col[1]} (nullable: {col[2]}, default: {col[3]})")
        
        # Check if any data was preserved
        cursor.execute("SELECT COUNT(*) FROM document_metadata;")
        record_count = cursor.fetchone()[0]
        print(f"\nTotal records in table: {record_count}")
        
        # Commit changes
        conn.commit()
        print("✅ Migration completed successfully!")
        print("Column 'meta_data' has been renamed to 'value'")
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def rollback_migration():
    """Rollback: rename 'value' column back to 'meta_data'."""
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("Rolling back migration: renaming 'value' column back to 'meta_data'...")
        
        # Check if value column exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.columns 
                WHERE table_name = 'document_metadata' 
                AND column_name = 'value'
            );
        """)
        
        value_exists = cursor.fetchone()[0]
        if not value_exists:
            print("❌ Column 'value' does not exist in document_metadata table!")
            return
        
        # Rename the column back
        cursor.execute("""
            ALTER TABLE document_metadata 
            RENAME COLUMN value TO meta_data;
        """)
        
        # Commit changes
        conn.commit()
        print("✅ Rollback completed successfully!")
        print("Column 'value' has been renamed back to 'meta_data'")
        
    except Exception as e:
        print(f"❌ Error during rollback: {e}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == "__main__":
    print("Database Migration: Rename 'meta_data' to 'value'")
    print("=" * 50)
    print("Please make sure to:")
    print("1. Update the DB_CONFIG with your actual database credentials")
    print("2. Backup your database before running this script")
    print("3. Stop your FastAPI application during migration")
    print("4. Update your code to use 'value' instead of 'meta_data'")
    print()
    
    choice = input("Choose an option:\n1. Run migration (rename meta_data to value)\n2. Rollback migration (rename value back to meta_data)\n3. Exit\nEnter your choice (1-3): ")
    
    if choice == "1":
        rename_meta_data_to_value()
    elif choice == "2":
        rollback_migration()
    elif choice == "3":
        print("Exiting...")
    else:
        print("Invalid choice. Exiting...") 