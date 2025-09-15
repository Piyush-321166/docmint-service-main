#!/usr/bin/env python3
"""
Migration script to convert single 'supervisor' field to 'supervisors' list in existing document metadata.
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

def migrate_supervisor_to_supervisors():
    """Migrate existing 'supervisor' fields to 'supervisors' list in document_metadata table."""
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Get all records with 'supervisor' field
        cursor.execute("""
            SELECT metadata_id, document_id, meta_data 
            FROM document_metadata 
            WHERE meta_data->>'supervisor' IS NOT NULL
        """)
        
        records = cursor.fetchall()
        print(f"Found {len(records)} records with 'supervisor' field to migrate")
        
        updated_count = 0
        for record in records:
            metadata_id, document_id, meta_data = record
            
            if meta_data and isinstance(meta_data, dict):
                # Check if 'supervisor' exists and is a string (not already a list)
                if 'supervisor' in meta_data and isinstance(meta_data['supervisor'], str):
                    # Convert 'supervisor' string to 'supervisor' list
                    supervisor_value = meta_data['supervisor']
                    
                    # If it's a comma-separated string, split it
                    if ',' in supervisor_value:
                        supervisors_list = [supervisor.strip() for supervisor in supervisor_value.split(',')]
                    else:
                        supervisors_list = [supervisor_value.strip()]
                    
                    # Update the metadata
                    meta_data['supervisor'] = supervisors_list
                    
                    # Update the record
                    cursor.execute("""
                        UPDATE document_metadata 
                        SET meta_data = %s, updated_at = %s 
                        WHERE metadata_id = %s
                    """, (json.dumps(meta_data), datetime.now(), metadata_id))
                    
                    updated_count += 1
                    print(f"Updated record {metadata_id} for document {document_id}: {supervisor_value} -> {supervisors_list}")
        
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
    print("Starting migration of 'supervisor' to supervisors list...")
    print("Please make sure to:")
    print("1. Update the DB_CONFIG with your actual database credentials")
    print("2. Backup your database before running this script")
    print("3. Stop your FastAPI application during migration")
    
    # Run the migration
    migrate_supervisor_to_supervisors()
    
    print("Migration completed!") 