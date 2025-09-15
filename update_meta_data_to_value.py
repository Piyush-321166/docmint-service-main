#!/usr/bin/env python3
"""
Script to update remaining instances of meta_data to value in document_repo.py
"""

import re

def update_file():
    """Update all remaining meta_data references to value in document_repo.py"""
    
    file_path = "docmintservice/repo/document_repo.py"
    
    # Read the file
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Replace all remaining instances of record.meta_data with record.value
    # This is a more targeted approach to avoid conflicts
    content = re.sub(r'record\.meta_data', 'record.value', content)
    
    # Write back to file
    with open(file_path, 'w') as f:
        f.write(content)
    
    print("✅ Updated all remaining meta_data references to value")

if __name__ == "__main__":
    update_file() 