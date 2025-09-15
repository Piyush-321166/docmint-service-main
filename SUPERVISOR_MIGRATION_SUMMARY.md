# Multiple Supervisors Migration Summary

## Overview
This document summarizes the changes made to support multiple supervisors in the DocMint service, similar to how authors and keywords are handled.

## Changes Made

### 1. Domain Model Updates

**File: `docmintservice/domain/document_meta.py`**
- Changed `supervisor: Optional[str] = None` to `supervisor: Optional[List[str]] = None`
- Now supports a list of supervisors instead of a single supervisor

### 2. API Route Updates

**File: `docmintservice/api/routers/document_routes.py`**

#### Upload Endpoint (`/upload`)
- Changed parameter from `supervisor: Optional[str] = Form(None)` to `supervisor: Optional[TypingList[str]] = Form(None)`
- Added comprehensive supervisor processing logic similar to authors and keywords:
  - Handles both list format and comma-separated string format
  - Processes malformed JSON strings from frontend
  - Splits comma-separated values into individual supervisors
  - Strips whitespace from each supervisor name

#### Test Upload Endpoint (`/test-upload`)
- Updated to handle multiple supervisors
- Added logging for supervisor processing
- Updated metadata object creation to use processed supervisors list

#### Update Endpoints
- **New endpoint**: `PUT /{document_id}/authors-keywords-supervisors` - Updates authors, keywords, and supervisors
- **Backward compatibility**: `PUT /{document_id}/authors-keywords` - Updates only authors and keywords (ignores supervisor field)

### 3. Request/Response Model Updates

**File: `docmintservice/domain/document_req_res.py`**
- Updated `AuthorsKeywordsUpdateRequest` to include `supervisor: Optional[List[str]] = None`
- Renamed comment to reflect the new functionality

### 4. Test Files Updates

**File: `debug_upload.py`**
- Updated test data to use multiple supervisors: `'supervisor': 'ashok sir,dr smith,prof jones'`

**File: `test_key_value_structure.py`**
- Updated test data to use multiple supervisors: `'supervisor': 'test supervisor,dr smith,prof jones'`

### 5. Migration Scripts

**New File: `migrate_supervisor_to_supervisors.py`**
- Migration script to convert existing single supervisor strings to supervisor lists
- Handles comma-separated supervisor strings
- Updates database records to use the new list format

**File: `run_migration.py`**
- Updated to run both author and supervisor migrations
- Provides clear feedback for each migration step

**New File: `test_multiple_supervisors.py`**
- Test script to verify multiple supervisors functionality
- Tests the `/test-upload` endpoint with multiple supervisors
- Validates that supervisors are properly stored as a list

## Database Migration

### Running the Migration
1. **Backup your database** before running migrations
2. **Stop your FastAPI application** during migration
3. **Update database credentials** in migration scripts
4. **Run the migration**:
   ```bash
   python run_migration.py
   ```

### What the Migration Does
- Finds all records with `supervisor` field as a string
- Converts comma-separated supervisor strings to lists
- Updates the database to use the new list format
- Preserves existing supervisor data

## API Usage Examples

### Upload with Multiple Supervisors
```bash
curl -X POST "http://localhost:8003/documents/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@document.pdf" \
  -F "folder_id=YOUR_FOLDER_ID" \
  -F "supervisor=dr smith,prof jones,dr brown"
```

### Update Supervisors
```bash
curl -X PUT "http://localhost:8003/documents/{document_id}/authors-keywords-supervisors" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "supervisor": ["dr smith", "prof jones", "dr brown"]
  }'
```

## Backward Compatibility

- Existing single supervisor data will be automatically migrated to list format
- The old `/authors-keywords` endpoint still works but ignores supervisor updates
- New `/authors-keywords-supervisors` endpoint handles all three fields
- Frontend can continue using comma-separated strings for supervisor input

## Testing

Run the test script to verify functionality:
```bash
python test_multiple_supervisors.py
```

This will test:
- Multiple supervisor upload
- Proper list conversion
- Data validation
- API response format

## Summary

The changes enable the DocMint service to handle multiple supervisors per document, providing the same flexibility as authors and keywords. The migration ensures existing data is preserved and converted to the new format, while maintaining backward compatibility for existing API consumers.

## Edit Endpoint Enhancement

### Updated Edit Endpoint (`PATCH /{document_id}/edit`)

The edit endpoint has been enhanced to support editing authors, keywords, and supervisors:

**Request Model:**
```json
{
  "description": "Optional description of the edit",
  "authors": ["author1", "author2", "author3"],
  "keywords": ["keyword1", "keyword2"],
  "supervisor": ["supervisor1", "supervisor2", "supervisor3"]
}
```

**Features:**
- **Partial Updates**: You can update only specific fields (e.g., only authors)
- **Flexible Input**: Accepts both arrays and comma-separated strings
- **Edit History**: Tracks all changes with timestamps and user information
- **Data Validation**: Processes and validates input similar to upload endpoint

**Usage Examples:**

```bash
# Update all fields
curl -X PATCH "http://localhost:8003/documents/{document_id}/edit" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Updated document metadata",
    "authors": ["new author 1", "new author 2"],
    "keywords": ["new keyword 1", "new keyword 2"],
    "supervisor": ["new supervisor 1", "new supervisor 2"]
  }'

# Update only authors
curl -X PATCH "http://localhost:8003/documents/{document_id}/edit" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Updated authors only",
    "authors": ["author 1", "author 2"]
  }'
```

**Testing:**
Run the test script to verify edit functionality:
```bash
python test_edit_endpoint.py
``` 