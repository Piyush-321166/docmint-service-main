# Value Column Migration Summary

## Overview
This migration renames the `meta_data` column to `value` in the `document_metadata` table to improve clarity and consistency in the database schema.

## Changes Made

### 1. Database Migration Script
- **File**: `rename_meta_data_to_value.py`
- **Purpose**: Safely rename the `meta_data` column to `value` in the database
- **Features**:
  - Checks for table and column existence
  - Validates no conflicts with existing `value` column
  - Provides rollback functionality
  - Shows before/after table structure
  - Preserves all existing data

### 2. Model Updates
- **File**: `docmintservice/model/document_metadata_record.py`
- **Change**: Updated SQLAlchemy model to use `value` instead of `meta_data`
```python
# Before
meta_data = Column(JSON, nullable=False)   # Metadata value for this key

# After  
value = Column(JSON, nullable=False)       # Metadata value for this key
```

### 3. Repository Updates
- **File**: `docmintservice/repo/document_repo.py`
- **Changes**:
  - Updated all references from `record.meta_data` to `record.value`
  - Updated database queries to use `DocumentMetaDataRecord.value`
  - Updated helper functions to use the new column name
  - Maintained all existing functionality

### 4. Test Scripts
- **File**: `test_value_column_migration.py`
- **Purpose**: Verify the migration works correctly
- **Tests**:
  - Database structure validation
  - API functionality verification
  - Upload and edit operations

## Migration Steps

### Step 1: Backup Database
```bash
pg_dump -h localhost -U postgres -d docmint > backup_before_migration.sql
```

### Step 2: Update Database Credentials
Edit `rename_meta_data_to_value.py` and update the `DB_CONFIG`:
```python
DB_CONFIG = {
    'host': 'your_host',
    'database': 'your_database',
    'user': 'your_username',
    'password': 'your_password'
}
```

### Step 3: Stop Application
Stop your FastAPI application to prevent any conflicts during migration.

### Step 4: Run Migration
```bash
python3 rename_meta_data_to_value.py
```
Choose option 1 to run the migration.

### Step 5: Verify Migration
```bash
python3 test_value_column_migration.py
```

### Step 6: Restart Application
Start your FastAPI application with the updated code.

## Rollback Instructions

If you need to rollback the migration:

1. Stop the application
2. Run the migration script again
3. Choose option 2 (rollback)
4. Restart the application

## Benefits

1. **Improved Clarity**: `value` is more descriptive than `meta_data` for a column that stores actual values
2. **Consistency**: Aligns with common database naming conventions
3. **Maintainability**: Makes the code more readable and self-documenting
4. **No Data Loss**: All existing data is preserved during the migration

## Verification

After migration, verify that:
- ✅ Database column has been renamed from `meta_data` to `value`
- ✅ All API endpoints work correctly
- ✅ Document uploads function properly
- ✅ Document edits work as expected
- ✅ Search functionality continues to work
- ✅ All existing data is accessible

## Files Modified

1. `rename_meta_data_to_value.py` - Database migration script
2. `docmintservice/model/document_metadata_record.py` - SQLAlchemy model
3. `docmintservice/repo/document_repo.py` - Repository layer
4. `test_value_column_migration.py` - Test script
5. `update_meta_data_to_value.py` - Helper script for code updates

## Notes

- The migration is backward compatible in terms of functionality
- All existing API contracts remain the same
- The change is internal to the database schema and code
- No changes needed in API request/response models 