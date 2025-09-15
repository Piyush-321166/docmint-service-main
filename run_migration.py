#!/usr/bin/env python3
"""
Simple script to run the migrations.
"""

from migrate_author_to_authors import migrate_author_to_authors
from migrate_supervisor_to_supervisors import migrate_supervisor_to_supervisors

if __name__ == "__main__":
    print("Running migration to convert 'author' to 'authors'...")
    migrate_author_to_authors()
    print("Author migration completed!")
    
    print("\nRunning migration to convert 'supervisor' to supervisors list...")
    migrate_supervisor_to_supervisors()
    print("Supervisor migration completed!")
    
    print("\nAll migrations completed!") 