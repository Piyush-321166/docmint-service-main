#!/usr/bin/env python3
"""
Test script to verify the new key-value metadata structure.
"""

import requests
import json

# Configuration
BASE_URL = "http://0.0.0.0:8003"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJyYXNpa0BnbWFpbC5jb20iLCJleHAiOjE3NTQzMTMyMTF9.0t7hEOsR6h4EIFB25xxzVG0emJHMhAmpf1e7V6FRADM"

def test_key_value_structure():
    """Test the new key-value metadata structure."""
    
    print("=== Testing Key-Value Metadata Structure ===")
    
    # Test data
    test_data = {
        'authors': 'rashik,keshar,ashok',
        'keywords': 'test,demo,keyvalue',
        'supervisor': 'test supervisor,dr smith,prof jones',
        'project': 'AI Research',
        'department': 'Computer Science',
        'rating': '4.5',
        'folder_id': '77f47987-e906-47bd-bf33-6c1e1b8e3a51',
        'business_id': 'test-business',
        'published_date': '2025-01-01',
        'published_by_email': 'test@example.com'
    }
    
    print(f"Test data: {test_data}")
    
    # Test the test-upload endpoint
    print("\n1. Testing /test-upload endpoint with key-value data...")
    try:
        response = requests.post(
            f"{BASE_URL}/documents/test-upload",
            data=test_data,
            headers={'Authorization': f'Bearer {AUTH_TOKEN}'}
        )
        
        if response.status_code == 200:
            result = response.json()
            meta_data = result.get('meta_data', {})
            
            print(f"✅ Test upload successful!")
            print(f"Meta data: {json.dumps(meta_data, indent=2)}")
            
            # Verify all fields are present
            expected_fields = ['authors', 'keywords', 'supervisor', 'project', 'department', 'rating']
            for field in expected_fields:
                if field in meta_data:
                    print(f"✅ {field}: {meta_data[field]}")
                else:
                    print(f"❌ {field}: missing")
                    
        else:
            print(f"❌ Test upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing upload: {e}")
    
    print("\n=== Test Complete ===")
    print("Check your database to see the key-value structure:")
    print("SELECT document_id, key, meta_data FROM document_metadata ORDER BY document_id, key;")

if __name__ == "__main__":
    test_key_value_structure() 