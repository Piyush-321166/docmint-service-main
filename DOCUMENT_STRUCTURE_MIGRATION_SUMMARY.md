# Document Structure Migration Summary

## Overview
This migration restructures the document database tables to move certain fields from `document_metadata` to the main `documents` table, while keeping only specific fields in the `document_metadata` table as key-value pairs.

## Changes Made

### 1. Documents Table Changes
**Added new columns to `documents` table:**
- `edit_history` (JSONB) - Stores document edit history
- `deleted_by` (VARCHAR(255)) - Stores user ID who deleted the document
- `deleted_at` (TIMESTAMP) - Stores deletion timestamp
- `is_deleted` (BOOLEAN) - Flag for soft deletion

### 2. Document Metadata Table Changes
**Kept only these fields in `document_metadata` table:**
- `supervisor` - List of supervisors
- `authors` - List of authors
- `keywords` - List of keywords
- `date` - Document date
- `published_by` - Publisher information

**Removed from `document_metadata` table:**
- `edit_history` (moved to documents table)
- `deleted_by` (moved to documents table)
- `deleted_at` (moved to documents table)
- `is_deleted` (moved to documents table)

## Migration Process

### Step 1: Database Schema Changes
The migration script `migrate_document_structure.py` performs the following:

1. **Adds new columns to documents table:**
   ```sql
   ALTER TABLE documents ADD COLUMN IF NOT EXISTS edit_history JSONB;
   ALTER TABLE documents ADD COLUMN IF NOT EXISTS deleted_by VARCHAR(255);
   ALTER TABLE documents ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP;
   ALTER TABLE documents ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT FALSE;
   ```

2. **Migrates existing data:**
   - Fetches all documents with metadata containing the fields to be moved
   - Updates the documents table with the migrated data
   - Removes the migrated records from document_metadata table

3. **Verifies migration:**
   - Checks that new columns exist in documents table
   - Confirms old metadata records were removed

### Step 2: Code Changes

#### Model Updates
- **DocumentRecord**: Added new fields (`edit_history`, `deleted_by`, `deleted_at`, `is_deleted`)
- **DocumentMetaData**: Removed moved fields, kept only allowed fields
- **Document**: Added new fields to domain model

#### Repository Updates
- **create_document**: Now handles new fields
- **get_document_by_id**: Returns new fields from documents table
- **update_document**: Updates new fields
- **soft_delete_document**: Uses new fields instead of metadata
- **add_edit_history**: Uses new edit_history field
- **create_document_metadata**: Only stores allowed fields
- **update_metadata_records**: Only updates allowed fields

## Benefits

1. **Better Performance**: Deletion and edit history fields are now in the main table, reducing joins
2. **Cleaner Structure**: Document metadata table now only contains document-specific metadata
3. **Easier Queries**: Soft deletion and edit history can be queried directly from documents table
4. **Consistency**: All document lifecycle fields are in one place

## Migration Script Usage

```bash
# Run the migration
python migrate_document_structure.py
```

## Verification

After migration, verify:
1. New columns exist in documents table
2. Old metadata records for moved fields are removed
3. Application functions correctly with new structure

## Rollback Plan

If rollback is needed:
1. Restore old metadata records from backup
2. Remove new columns from documents table
3. Revert code changes

## API Impact

- **No breaking changes**: All existing APIs continue to work
- **Internal changes**: Data is now stored in different tables but API responses remain the same
- **Performance improvement**: Better query performance for deletion and edit history operations 