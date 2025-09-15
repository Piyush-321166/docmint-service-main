#!/usr/bin/env python3
"""
Test script to verify multiple supervisors functionality.
"""

import requests
import json

# Configuration
BASE_URL = "http://0.0.0.0:8003"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJyYXNpa0BnbWFpbC5jb20iLCJleHAiOjE3NTQzMTMyMTF9.0t7hEOsR6h4EIFB25xxzVG0emJHMhAmpf1e7V6FRADM"

def test_multiple_supervisors():
    """Test the multiple supervisors functionality."""
    
    print("=== Testing Multiple Supervisors Functionality ===")
    
    # Test data with multiple supervisors
    test_data = {
        'authors': 'rashik,keshar,ashok',
        'keywords': 'test,demo,supervisors',
        'supervisor': 'dr smith,prof jones,dr brown,ms wilson',  # Multiple supervisors
        'folder_id': '77f47987-e906-47bd-bf33-6c1e1b8e3a51',
        'business_id': 'test-business',
        'published_date': '2025-01-01',
        'published_by_email': 'test@example.com'
    }
    
    print(f"Test data: {test_data}")
    
    # Test the test-upload endpoint
    print("\n1. Testing /test-upload endpoint with multiple supervisors...")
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
            
            # Verify supervisors field
            if 'supervisor' in meta_data:
                supervisors = meta_data['supervisor']
                print(f"✅ Supervisors field is present: {supervisors}")
                if isinstance(supervisors, list):
                    print(f"✅ Supervisors is a list with {len(supervisors)} items")
                    print(f"✅ Supervisor items: {supervisors}")
                    
                    # Check if all expected supervisors are present
                    expected_supervisors = ['dr smith', 'prof jones', 'dr brown', 'ms wilson']
                    for expected in expected_supervisors:
                        if expected in supervisors:
                            print(f"✅ Found expected supervisor: {expected}")
                        else:
                            print(f"❌ Missing expected supervisor: {expected}")
                else:
                    print(f"❌ Supervisors is not a list: {type(supervisors)}")
            else:
                print(f"❌ Supervisors field is missing")
                
        else:
            print(f"❌ Test upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing upload: {e}")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_multiple_supervisors() 