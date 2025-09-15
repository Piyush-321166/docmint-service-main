#!/usr/bin/env python3
"""
Test script to verify the edit endpoint functionality with authors, keywords, and supervisors.
"""

import requests
import json

# Configuration
BASE_URL = "http://0.0.0.0:8003"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJyYXNpa0BnbWFpbC5jb20iLCJleHAiOjE3NTQzMTMyMTF9.0t7hEOsR6h4EIFB25xxzVG0emJHMhAmpf1e7V6FRADM"

def test_edit_endpoint():
    """Test the edit endpoint with authors, keywords, and supervisors."""
    
    print("=== Testing Edit Endpoint with Authors, Keywords, and Supervisors ===")
    
    # First, let's upload a document to get a document_id
    print("\n1. Uploading a test document...")
    upload_data = {
        'folder_id': '77f47987-e906-47bd-bf33-6c1e1b8e3a51',
        'document_name': 'test_edit_document.pdf',
        'business_id': 'test-business',
        'authors': 'original author 1,original author 2',
        'keywords': 'original keyword 1,original keyword 2',
        'supervisor': 'original supervisor 1,original supervisor 2',
        'published_date': '2025-01-01',
        'published_by_email': 'test@example.com'
    }
    
    files = {
        'file': ('test_edit_document.pdf', b'dummy file content', 'application/pdf')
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
            
        else:
            print(f"❌ Upload failed: {upload_response.status_code}")
            print(f"Response: {upload_response.text}")
            return
            
    except Exception as e:
        print(f"❌ Error during upload: {e}")
        return
    
    # Now test the edit endpoint
    print("\n2. Testing edit endpoint with new authors, keywords, and supervisors...")
    
    edit_data = {
        "description": "Updated document metadata",
        "authors": ["new author 1", "new author 2", "new author 3"],
        "keywords": ["new keyword 1", "new keyword 2"],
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
            print(f"Updated authors: {updated_meta.get('authors')}")
            print(f"Updated keywords: {updated_meta.get('keywords')}")
            print(f"Updated supervisors: {updated_meta.get('supervisor')}")
            
            # Verify the changes
            if updated_meta.get('authors') == edit_data['authors']:
                print("✅ Authors updated correctly")
            else:
                print("❌ Authors not updated correctly")
                
            if updated_meta.get('keywords') == edit_data['keywords']:
                print("✅ Keywords updated correctly")
            else:
                print("❌ Keywords not updated correctly")
                
            if updated_meta.get('supervisor') == edit_data['supervisor']:
                print("✅ Supervisors updated correctly")
            else:
                print("❌ Supervisors not updated correctly")
                
        else:
            print(f"❌ Edit failed: {edit_response.status_code}")
            print(f"Response: {edit_response.text}")
            
    except Exception as e:
        print(f"❌ Error during edit: {e}")
    
    # Test partial updates (only some fields)
    print("\n3. Testing partial edit (only authors)...")
    
    partial_edit_data = {
        "description": "Partial update - only authors",
        "authors": ["partial author 1", "partial author 2"]
    }
    
    try:
        partial_edit_response = requests.patch(
            f"{BASE_URL}/documents/{document_id}/edit",
            json=partial_edit_data,
            headers={
                'Authorization': f'Bearer {AUTH_TOKEN}',
                'Content-Type': 'application/json'
            }
        )
        
        if partial_edit_response.status_code == 200:
            partial_result = partial_edit_response.json()
            print(f"✅ Partial edit successful!")
            
            # Show updated metadata
            partial_meta = partial_result.get('meta_data', {})
            print(f"Authors after partial edit: {partial_meta.get('authors')}")
            print(f"Keywords after partial edit: {partial_meta.get('keywords')}")
            print(f"Supervisors after partial edit: {partial_meta.get('supervisor')}")
            
            # Verify only authors changed
            if partial_meta.get('authors') == partial_edit_data['authors']:
                print("✅ Authors updated correctly in partial edit")
            else:
                print("❌ Authors not updated correctly in partial edit")
                
            if partial_meta.get('keywords') == edit_data['keywords']:
                print("✅ Keywords preserved correctly in partial edit")
            else:
                print("❌ Keywords not preserved correctly in partial edit")
                
            if partial_meta.get('supervisor') == edit_data['supervisor']:
                print("✅ Supervisors preserved correctly in partial edit")
            else:
                print("❌ Supervisors not preserved correctly in partial edit")
                
        else:
            print(f"❌ Partial edit failed: {partial_edit_response.status_code}")
            print(f"Response: {partial_edit_response.text}")
            
    except Exception as e:
        print(f"❌ Error during partial edit: {e}")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_edit_endpoint() 