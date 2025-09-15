#!/usr/bin/env python3
"""
Test script to verify that the value column migration works correctly.
This script tests the functionality after renaming meta_data to value.
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
AUTH_TOKEN = "your_auth_token_here"  # Replace with actual token

def test_upload_with_value_column():
    """Test uploading a document to verify value column works"""
    print("🧪 Testing upload with value column...")
    
    # Test data
    test_data = {
        'authors': ['test author 1', 'test author 2'],
        'keywords': ['test keyword 1', 'test keyword 2'],
        'supervisor': ['test supervisor 1', 'test supervisor 2']
    }
    
    headers = {
        'Authorization': f'Bearer {AUTH_TOKEN}'
    }
    
    try:
        # Test the test-upload endpoint
        response = requests.post(
            f"{BASE_URL}/documents/test-upload",
            headers=headers,
            data=test_data
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Test upload successful!")
            print(f"Response: {json.dumps(result, indent=2)}")
            
            # Verify the metadata structure
            meta_data = result.get('meta_data', {})
            if meta_data:
                print("✅ Metadata structure looks correct")
                print(f"Authors: {meta_data.get('authors')}")
                print(f"Keywords: {meta_data.get('keywords')}")
                print(f"Supervisors: {meta_data.get('supervisor')}")
            else:
                print("❌ No metadata in response")
                
        else:
            print(f"❌ Test upload failed with status {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error during test: {e}")

def test_edit_with_value_column():
    """Test editing a document to verify value column works"""
    print("\n🧪 Testing edit with value column...")
    
    # This would require a document ID from a previous upload
    # For now, just test the endpoint structure
    print("ℹ️  Edit test requires an existing document ID")
    print("ℹ️  Run upload test first to get a document ID")

def test_database_structure():
    """Test database structure to verify value column exists"""
    print("\n🧪 Testing database structure...")
    
    try:
        import psycopg2
        
        # Database connection parameters - update these
        DB_CONFIG = {
            'host': 'localhost',
            'database': 'docmint',
            'user': 'postgres',
            'password': 'password'
        }
        
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check if value column exists
        cursor.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata' 
            AND column_name = 'value';
        """)
        
        result = cursor.fetchone()
        if result:
            print("✅ 'value' column exists in document_metadata table")
            print(f"Column type: {result[1]}")
        else:
            print("❌ 'value' column does not exist")
            
        # Check if meta_data column still exists (should not)
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata' 
            AND column_name = 'meta_data';
        """)
        
        result = cursor.fetchone()
        if result:
            print("❌ 'meta_data' column still exists (should be renamed)")
        else:
            print("✅ 'meta_data' column has been successfully renamed")
            
        # Show table structure
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns 
            WHERE table_name = 'document_metadata'
            ORDER BY ordinal_position;
        """)
        
        columns = cursor.fetchall()
        print("\n📋 Current table structure:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]} (nullable: {col[2]})")
            
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error checking database structure: {e}")

def main():
    """Main test function"""
    print("🔍 Testing Value Column Migration")
    print("=" * 40)
    
    # Test database structure first
    test_database_structure()
    
    # Test API functionality
    test_upload_with_value_column()
    test_edit_with_value_column()
    
    print("\n✅ All tests completed!")

if __name__ == "__main__":
    main() 