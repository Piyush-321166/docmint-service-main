#!/usr/bin/env python3
"""
Test script to verify that the backward compatibility fix works correctly.
"""

import requests
import json

# Configuration
BASE_URL = "http://0.0.0.0:8003"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJyYXNpa0BnbWFpbC5jb20iLCJleHAiOjE3NTQzMTMyMTF9.0t7hEOsR6h4EIFB25xxzVG0emJHMhAmpf1e7V6FRADM"

def test_backward_compatibility():
    """Test that the backward compatibility fix works for existing documents."""
    
    print("=== Testing Backward Compatibility Fix ===")
    
    # First, let's upload a document with single supervisor (old format)
    print("\n1. Uploading a document with single supervisor (old format)...")
    upload_data = {
        'folder_id': '77f47987-e906-47bd-bf33-6c1e1b8e3a51',
        'document_name': 'backward_compat_test.pdf',
        'business_id': 'test-business',
        'authors': 'single author',
        'keywords': 'single keyword',
        'supervisor': 'single supervisor',  # Single supervisor (old format)
        'published_date': '2025-01-01',
        'published_by_email': 'test@example.com'
    }
    
    files = {
        'file': ('backward_compat_test.pdf', b'dummy file content', 'application/pdf')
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
            
            # Show original metadata
            original_meta = upload_result.get('meta_data', {})
            print(f"Original authors: {original_meta.get('authors')}")
            print(f"Original keywords: {original_meta.get('keywords')}")
            print(f"Original supervisors: {original_meta.get('supervisor')}")
            
            # Verify that supervisor is now a list
            supervisors = original_meta.get('supervisor')
            if isinstance(supervisors, list):
                print(f"✅ Supervisor correctly converted to list: {supervisors}")
            else:
                print(f"❌ Supervisor not converted to list: {type(supervisors)}")
            
        else:
            print(f"❌ Upload failed: {upload_response.status_code}")
            print(f"Response: {upload_response.text}")
            return
            
    except Exception as e:
        print(f"❌ Error during upload: {e}")
        return
    
    # Now test getting the document to see if it loads correctly
    print("\n2. Testing document retrieval (should not crash)...")
    
    try:
        # Get the document list to see if it loads without errors
        list_response = requests.get(
            f"{BASE_URL}/documents/list",
            headers={'Authorization': f'Bearer {AUTH_TOKEN}'}
        )
        
        if list_response.status_code == 200:
            list_result = list_response.json()
            documents = list_result.get('documents', [])
            print(f"✅ Document list retrieved successfully. Found {len(documents)} documents.")
            
            # Look for our test document
            test_doc = None
            for doc in documents:
                if doc.get('document_id') == document_id:
                    test_doc = doc
                    break
            
            if test_doc:
                print(f"✅ Test document found in list")
                meta_data = test_doc.get('meta_data', {})
                supervisors = meta_data.get('supervisor')
                if isinstance(supervisors, list):
                    print(f"✅ Supervisor still a list after retrieval: {supervisors}")
                else:
                    print(f"❌ Supervisor not a list after retrieval: {type(supervisors)}")
            else:
                print(f"⚠️ Test document not found in list (might be filtered)")
                
        else:
            print(f"❌ Document list failed: {list_response.status_code}")
            print(f"Response: {list_response.text}")
            
    except Exception as e:
        print(f"❌ Error during document retrieval: {e}")
    
    # Test editing the document
    print("\n3. Testing document edit with new supervisors...")
    
    edit_data = {
        "description": "Testing edit with multiple supervisors",
        "supervisor": ["new supervisor 1", "new supervisor 2", "new supervisor 3"]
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
            print(f"✅ Document edited successfully!")
            
            # Show updated metadata
            updated_meta = edit_result.get('meta_data', {})
            print(f"Updated supervisors: {updated_meta.get('supervisor')}")
            
            # Verify the update
            if updated_meta.get('supervisor') == edit_data['supervisor']:
                print("✅ Supervisors updated correctly")
            else:
                print("❌ Supervisors not updated correctly")
                
        else:
            print(f"❌ Edit failed: {edit_response.status_code}")
            print(f"Response: {edit_response.text}")
            
    except Exception as e:
        print(f"❌ Error during edit: {e}")
    
    print("\n=== Backward Compatibility Test Complete ===")
    print("If no errors occurred, the backward compatibility fix is working correctly!")

if __name__ == "__main__":
    test_backward_compatibility() 