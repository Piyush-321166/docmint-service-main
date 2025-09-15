#!/usr/bin/env python3
"""
Test script to verify that the edit endpoint fix works correctly.
"""

import requests
import json

# Configuration
BASE_URL = "http://0.0.0.0:8003"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJyYXNpa0BnbWFpbC5jb20iLCJleHAiOjE3NTQzMTMyMTF9.0t7hEOsR6h4EIFB25xxzVG0emJHMhAmpf1e7V6FRADM"

def test_edit_endpoint_fix():
    """Test that the edit endpoint works correctly without crashing."""
    
    print("=== Testing Edit Endpoint Fix ===")
    
    # First, let's upload a document
    print("\n1. Uploading a test document...")
    upload_data = {
        'folder_id': '77f47987-e906-47bd-bf33-6c1e1b8e3a51',
        'document_name': 'edit_fix_test.pdf',
        'business_id': 'test-business',
        'authors': 'test author',
        'keywords': 'test keyword',
        'supervisor': 'test supervisor',
        'published_date': '2025-01-01',
        'published_by_email': 'test@example.com'
    }
    
    files = {
        'file': ('edit_fix_test.pdf', b'dummy file content', 'application/pdf')
    }
    
    try:
        upload_response = requests.post(
            f"{BASE_URL}/documents/upload",
            data=upload_data,
            files=files,
            headers={'Authorization': f'Bearer {AUTH_TOKEN}'}
        )
        
        if upload_response.status_code == 200:
            upload_result = upload_response.json()
            document_id = upload_result.get('document_id')
            print(f"✅ Document uploaded successfully with ID: {document_id}")
            
        else:
            print(f"❌ Upload failed: {upload_response.status_code}")
            print(f"Response: {upload_response.text}")
            return
            
    except Exception as e:
        print(f"❌ Error during upload: {e}")
        return
    
    # Test 1: Edit with only description (minimal edit)
    print("\n2. Testing edit with only description...")
    
    edit_data_1 = {
        "description": "Test edit with only description"
    }
    
    try:
        edit_response = requests.patch(
            f"{BASE_URL}/documents/{document_id}/edit",
            json=edit_data_1,
            headers={
                'Authorization': f'Bearer {AUTH_TOKEN}',
                'Content-Type': 'application/json'
            }
        )
        
        if edit_response.status_code == 200:
            edit_result = edit_response.json()
            print(f"✅ Edit with description successful!")
            
            # Check if edit_history was created
            meta_data = edit_result.get('meta_data', {})
            edit_history = meta_data.get('edit_history', [])
            if isinstance(edit_history, list) and len(edit_history) > 0:
                print(f"✅ Edit history created: {len(edit_history)} entries")
            else:
                print(f"❌ Edit history not created properly: {edit_history}")
                
        else:
            print(f"❌ Edit failed: {edit_response.status_code}")
            print(f"Response: {edit_response.text}")
            
    except Exception as e:
        print(f"❌ Error during edit: {e}")
    
    # Test 2: Edit with authors, keywords, and supervisors
    print("\n3. Testing edit with authors, keywords, and supervisors...")
    
    edit_data_2 = {
        "description": "Test edit with all fields",
        "authors": ["new author 1", "new author 2"],
        "keywords": ["new keyword 1", "new keyword 2"],
        "supervisor": ["new supervisor 1", "new supervisor 2"]
    }
    
    try:
        edit_response = requests.patch(
            f"{BASE_URL}/documents/{document_id}/edit",
            json=edit_data_2,
            headers={
                'Authorization': f'Bearer {AUTH_TOKEN}',
                'Content-Type': 'application/json'
            }
        )
        
        if edit_response.status_code == 200:
            edit_result = edit_response.json()
            print(f"✅ Edit with all fields successful!")
            
            # Check if edit_history was updated
            meta_data = edit_result.get('meta_data', {})
            edit_history = meta_data.get('edit_history', [])
            if isinstance(edit_history, list) and len(edit_history) > 1:
                print(f"✅ Edit history updated: {len(edit_history)} entries")
            else:
                print(f"❌ Edit history not updated properly: {edit_history}")
            
            # Check if fields were updated
            authors = meta_data.get('authors')
            keywords = meta_data.get('keywords')
            supervisors = meta_data.get('supervisor')
            
            if authors == edit_data_2['authors']:
                print("✅ Authors updated correctly")
            else:
                print("❌ Authors not updated correctly")
                
            if keywords == edit_data_2['keywords']:
                print("✅ Keywords updated correctly")
            else:
                print("❌ Keywords not updated correctly")
                
            if supervisors == edit_data_2['supervisor']:
                print("✅ Supervisors updated correctly")
            else:
                print("❌ Supervisors not updated correctly")
                
        else:
            print(f"❌ Edit failed: {edit_response.status_code}")
            print(f"Response: {edit_response.text}")
            
    except Exception as e:
        print(f"❌ Error during edit: {e}")
    
    # Test 3: Multiple edits to test edit_history accumulation
    print("\n4. Testing multiple edits...")
    
    for i in range(3):
        edit_data = {
            "description": f"Edit number {i + 1}",
            "authors": [f"author {i + 1}"]
        }
        
        try:
            edit_response = requests.patch(
                f"{BASE_URL}/documents/{document_id}/edit",
                json=edit_data,
                headers={
                    'Authorization': f'Bearer {AUTH_TOKEN}',
                    'Content-Type': 'application/json'
                }
            )
            
            if edit_response.status_code == 200:
                edit_result = edit_response.json()
                meta_data = edit_result.get('meta_data', {})
                edit_history = meta_data.get('edit_history', [])
                print(f"✅ Edit {i + 1} successful - {len(edit_history)} history entries")
            else:
                print(f"❌ Edit {i + 1} failed: {edit_response.status_code}")
                
        except Exception as e:
            print(f"❌ Error during edit {i + 1}: {e}")
    
    print("\n=== Edit Endpoint Fix Test Complete ===")
    print("If no errors occurred, the edit endpoint fix is working correctly!")

if __name__ == "__main__":
    test_edit_endpoint_fix() 