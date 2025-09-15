#!/usr/bin/env python3
"""
Migration script to fix 'author' field to 'authors' in existing document metadata.
Run this script to update your existing database records.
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

def migrate_author_to_authors():
    """Migrate existing 'author' fields to 'authors' in document_metadata table."""
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Get all records with 'author' field
        cursor.execute("""
            SELECT metadata_id, document_id, meta_data 
            FROM document_metadata 
            WHERE meta_data->>'author' IS NOT NULL
        """)
        
        records = cursor.fetchall()
        print(f"Found {len(records)} records with 'author' field to migrate")
        
        updated_count = 0
        for record in records:
            metadata_id, document_id, meta_data = record
            
            if meta_data and isinstance(meta_data, dict):
                # Check if 'author' exists and 'authors' doesn't
                if 'author' in meta_data and 'authors' not in meta_data:
                    # Convert 'author' to 'authors' array
                    author_value = meta_data['author']
                    if isinstance(author_value, str):
                        # If it's a comma-separated string, split it
                        if ',' in author_value:
                            authors_list = [author.strip() for author in author_value.split(',')]
                        else:
                            authors_list = [author_value.strip()]
                    elif isinstance(author_value, list):
                        authors_list = author_value
                    else:
                        authors_list = [str(author_value)]
                    
                    # Update the metadata
                    meta_data['authors'] = authors_list
                    del meta_data['author']
                    
                    # Update the record
                    cursor.execute("""
                        UPDATE document_metadata 
                        SET meta_data = %s, updated_at = %s 
                        WHERE metadata_id = %s
                    """, (json.dumps(meta_data), datetime.now(), metadata_id))
                    
                    updated_count += 1
                    print(f"Updated record {metadata_id} for document {document_id}")
        
        # Commit changes
        conn.commit()
        print(f"Migration completed! Updated {updated_count} records.")
        
    except Exception as e:
        print(f"Error during migration: {e}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == "__main__":
    print("Starting migration of 'author' to 'authors' field...")
    print("Please make sure to:")
    print("1. Update the DB_CONFIG with your actual database credentials")
    print("2. Backup your database before running this script")
    print("3. Stop your FastAPI application during migration")
    
    # Run the migration
    migrate_author_to_authors()
    
    print("Migration completed!") 