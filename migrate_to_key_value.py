#!/usr/bin/env python3
"""
Migration script to convert existing JSON metadata to key-value structure.
This script will:
1. Add the 'key' column to the document_metadata table
2. Convert existing JSON metadata to individual key-value rows
3. Remove the old JSON structure
"""

import psycopg2
import json
from datetime import datetime

# Database connection parameters - update these with your actual values
DB_CONFIG = {
    'host': 'localhost',
    'database': 'docmint',  # Update with your database name
    'user': 'postgres',     # Update with your username
    'password': 'password'  # Update with your password
}

def migrate_to_key_value():
    """Migrate existing JSON metadata to key-value structure."""
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Step 1: Add the 'key' column if it doesn't exist
        print("Step 1: Adding 'key' column...")
        try:
            cursor.execute("""
                ALTER TABLE document_metadata 
                ADD COLUMN IF NOT EXISTS key VARCHAR(100)
            """)
            conn.commit()
            print("✅ 'key' column added successfully")
        except Exception as e:
            print(f"⚠️  'key' column might already exist: {e}")
        
        # Step 2: Get all existing metadata records
        print("\nStep 2: Fetching existing metadata records...")
        cursor.execute("""
            SELECT metadata_id, document_id, meta_data 
            FROM document_metadata 
            WHERE meta_data IS NOT NULL
        """)
        
        records = cursor.fetchall()
        print(f"Found {len(records)} metadata records to migrate")
        
        # Step 3: Convert each record to key-value structure
        print("\nStep 3: Converting to key-value structure...")
        migrated_count = 0
        
        for record in records:
            metadata_id, document_id, meta_data = record
            
            if meta_data and isinstance(meta_data, dict):
                # Delete the original record
                cursor.execute("DELETE FROM document_metadata WHERE metadata_id = %s", (metadata_id,))
                
                # Create new key-value records
                for key, value in meta_data.items():
                    # Handle backward compatibility: convert 'author' to 'authors'
                    if key == 'author':
                        key = 'authors'
                    
                    cursor.execute("""
                        INSERT INTO document_metadata 
                        (document_id, key, meta_data, created_at, updated_at) 
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        document_id, 
                        key, 
                        json.dumps(value), 
                        datetime.now(), 
                        datetime.now()
                    ))
                
                migrated_count += 1
                print(f"✅ Migrated document {document_id} with {len(meta_data)} metadata fields")
        
        # Commit changes
        conn.commit()
        print(f"\n✅ Migration completed! Migrated {migrated_count} documents.")
        
        # Step 4: Verify the migration
        print("\nStep 4: Verifying migration...")
        cursor.execute("""
            SELECT document_id, key, meta_data 
            FROM document_metadata 
            ORDER BY document_id, key
        """)
        
        verification_records = cursor.fetchall()
        print(f"Found {len(verification_records)} key-value records after migration")
        
        # Show sample of migrated data
        if verification_records:
            print("\nSample migrated data:")
            current_doc = None
            for doc_id, key, value in verification_records[:10]:  # Show first 10 records
                if doc_id != current_doc:
                    print(f"\nDocument: {doc_id}")
                    current_doc = doc_id
                print(f"  {key}: {value}")
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == "__main__":
    print("Starting migration to key-value metadata structure...")
    print("Please make sure to:")
    print("1. Update the DB_CONFIG with your actual database credentials")
    print("2. Backup your database before running this script")
    print("3. Stop your FastAPI application during migration")
    
    # Run the migration
    migrate_to_key_value()
    
    print("\nMigration completed!") 