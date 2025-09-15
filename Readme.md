# PyPDFProcessor

PyPDFProcessor is a Python library for processing PDF files. It allows you to extract metadata, images, and text from PDFs and store them in a PostgreSQL database and MinIO bucket.

## Features

- Extract metadata from PDFs
- Store metadata in a PostgreSQL database
- Split text into chunks and calculate embeddings
- Process PDF files and convert them into new PDFs
- List all documents in the database

### This API is for uploading documents, here we upload documents to the MinIO bucket, store metadata in the database, and find embeddings and store them in the database

```python
@router.post("/upload/file/")
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile, header_request: Request, controller: FileUploadView = Depends()):
    ...
```

### This API is for processing PDF files, here we convert JSON data and images stored in the database and MinIO bucket to a new PDF using PyMuPDF

```python
@router.get("/pdfs/{pdf_id}")
async def process_file_router(pdf_id: str, controller: ProcessFileController = Depends()):
    ...
```

### This API is for getting a document by ID

```python
@router.get("/documents/{doc_id}")
async def get_document(doc_id: str, controller: GetDocumentController = Depends()):
    ...
```

### This API is for listing all documents (limit 10 for now)

```python
@router.get("/documents")
async def get_all_documents(controller: GetDocumentController = Depends()):
    ...
```

### This API is for finding the similarity among documents by ID, using embeddings or vector similarity, L2 distance

```python
@router.get("/similars")
async def similar_handler(header_request: Request, id: str, index: int, similar_search_controller: SimilarSearchController = Depends()):
    ...
```

### This API is for searching the documents by query, using embeddings or vector similarity, L2 distance

```python
@router.get("/search")
async def search_handler(header_request: Request, similar_search_controller: SimilarSearchController = Depends()):
    ...
```

### This API is for searching the documents by query, using embeddings or vector similarity, L2 distance

```python
@router.post("/search")
async def search_handler(header_request: Request, searchRequest: SearchRequest, similar_search_controller: SimilarSearchController = Depends()):
    ...
```

## What happens when we call:

1. **POST `/upload/file/`**
   - i. FastAPI receives the request and handles uploading the document to MinIO.
   - ii. After uploading the document, we receive the URL and start extracting metadata.
   - iii. After extracting metadata, we store it in the database and also calculate embeddings and store them in the database.

2. **GET `/pdfs/{pdf_id}`**
   - i. FastAPI receives the request and handles processing the PDF for converting JSON data to a document file.

3. **GET `/documents/{doc_id}`**
   - i. FastAPI receives the request and handles getting the document by ID.

4. **GET `/documents`**
   - i. FastAPI receives the request and handles getting all documents.

5. **GET `/similars`**
   - i. FastAPI receives the request and handles getting similar documents by ID.
   - ii. In the query parameter, we pass `/similars?id=<document-id>&index=10`.

6. **GET `/search`**
   - i. FastAPI receives the request and handles getting similar documents by ID.
   - ii. In the query parameter, we pass `/search?query=<query>&index=10&enable_vector_search=false&enable_query_search=false`.

7. **POST `/search`**
   - i. FastAPI receives the request and handles getting similar documents by ID.
   - ii. In the body, we pass JSON like:
     ```json
     {
       "query_text": "query",
       "index": 10,
       "enable_query_search": false
     }
     ```

