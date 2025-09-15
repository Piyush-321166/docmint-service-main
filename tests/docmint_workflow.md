# DocMint Service - System Workflow Diagram

## Complete System Architecture

```mermaid
graph TB
    %% External Components
    Client[Frontend Client]
    MinIO[(MinIO Storage)]
    DB[(PostgreSQL Database)]
    
    %% API Gateway
    API[FastAPI Application]
    
    %% Authentication Flow
    subgraph "Authentication Layer"
        AuthService[Auth Service]
        JWT[JWT Token Manager]
        SessionStore[Session Store]
    end
    
    %% Business Logic Layer
    subgraph "Service Layer"
        UserService[User Service]
        BusinessService[Business Service]
        DocumentService[Document Service]
    end
    
    %% Data Access Layer
    subgraph "Repository Layer"
        UserRepo[User Repository]
        BusinessRepo[Business Repository]
        DocumentRepo[Document Repository]
    end
    
    %% Domain Models
    subgraph "Domain Layer"
        UserModel[User Model]
        BusinessModel[Business Model]
        DocumentModel[Document Model]
    end
    
    %% Database Models
    subgraph "Database Layer"
        UserRecord[User Record]
        BusinessRecord[Business Record]
        BusinessUserRecord[Business User Record]
        DocumentRecord[Document Record]
    end
    
    %% Connections
    Client --> API
    API --> AuthService
    API --> UserService
    API --> BusinessService
    API --> DocumentService
    
    AuthService --> JWT
    AuthService --> SessionStore
    AuthService --> UserRepo
    
    UserService --> UserRepo
    BusinessService --> BusinessRepo
    BusinessService --> UserRepo
    DocumentService --> DocumentRepo
    
    UserRepo --> UserRecord
    BusinessRepo --> BusinessRecord
    BusinessRepo --> BusinessUserRecord
    DocumentRepo --> DocumentRecord
    
    UserRecord --> DB
    BusinessRecord --> DB
    BusinessUserRecord --> DB
    DocumentRecord --> DB
    
    DocumentService --> MinIO
    UserService --> MinIO
```

## User Registration & Authentication Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as FastAPI
    participant Auth as AuthService
    participant UserS as UserService
    participant UserR as UserRepo
    participant DB as Database
    participant JWT as JWT Manager
    
    %% User Signup
    C->>API: POST /user/signup
    API->>UserS: create_user(request)
    UserS->>UserR: create_user(user_data, password)
    UserR->>DB: INSERT user record
    DB-->>UserR: user_id
    UserR-->>UserS: User object
    UserS-->>API: CreateUserResponse
    API-->>C: Success/Error response
    
    %% User Login
    C->>API: POST /auth/login
    API->>Auth: login(email, password)
    Auth->>UserR: get_user_by_email(email)
    UserR->>DB: SELECT user by email
    DB-->>UserR: user record
    Auth->>Auth: verify_password(password, hash)
    Auth->>JWT: create_access_token(email)
    JWT-->>Auth: JWT token
    Auth->>Auth: create_session(token, user)
    Auth-->>API: LoginResponse with dashboard type
    API-->>C: JWT token + dashboard info
```

## Business Registration Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as FastAPI
    participant BusinessS as BusinessService
    participant UserS as UserService
    participant UserR as UserRepo
    participant BusinessR as BusinessRepo
    participant DB as Database
    
    C->>API: POST /business/signup
    API->>BusinessS: create_business(request)
    
    %% Create User in same transaction
    BusinessS->>UserR: get_user_by_email(email)
    UserR->>DB: SELECT user by email
    DB-->>UserR: user record (if exists)
    
    alt User doesn't exist
        BusinessS->>DB: BEGIN TRANSACTION
        BusinessS->>UserR: create_user_record(user_data, password, role="business")
        UserR->>DB: INSERT user record
        DB-->>UserR: user_id
        BusinessS->>BusinessR: create_business_record(business_data, user_id)
        BusinessR->>DB: INSERT business record
        DB-->>BusinessR: business_id
        BusinessS->>DB: COMMIT TRANSACTION
    else User exists
        BusinessS-->>API: Error: User already exists
        API-->>C: Error response
    end
    
    BusinessS-->>API: CreateBusinessResponse
    API-->>C: Success/Error response
```

## Document Upload Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as FastAPI
    participant Auth as AuthService
    participant DocS as DocumentService
    participant DocR as DocumentRepo
    participant MinIO as MinIO Storage
    participant DB as Database
    
    C->>API: POST /documents/upload (with file)
    API->>Auth: authorize(token)
    Auth-->>API: user_id
    
    alt Authorization successful
        API->>API: Validate file type (PDF only)
        API->>API: Save file to temp location
        API->>DocS: upload_document(document, file_path)
        DocS->>MinIO: upload_file(file_path, object_name)
        MinIO-->>DocS: file_url
        DocS->>DocR: create_document_record(document_data)
        DocR->>DB: INSERT document record
        DB-->>DocR: document_id
        DocS-->>API: DocumentUploadResponse
        API-->>C: Success response with document_url
    else Authorization failed
        API-->>C: 401 Unauthorized
    end
```

## Profile Picture Upload Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as FastAPI
    participant UserS as UserService
    participant MinIO as MinIO Storage
    participant UserR as UserRepo
    participant DB as Database
    
    C->>API: POST /user/signup (with base64 image)
    API->>UserS: create_user(request)
    
    UserS->>UserS: decode_base64_image(image_data)
    UserS->>UserS: save_to_temp_file(image_data)
    UserS->>MinIO: upload_file(temp_path, filename)
    MinIO-->>UserS: profile_pic_url
    UserS->>UserR: create_user(user_data, profile_pic_url)
    UserR->>DB: INSERT user record
    DB-->>UserR: user_id
    UserS-->>API: CreateUserResponse
    API-->>C: Success response
```

## Database Schema Relationships

```mermaid
erDiagram
    USER {
        string user_id PK
        string email UK
        string password
        string username
        string full_name
        string phone
        string profile_pic_url
        string role
        datetime created_at
        datetime updated_at
    }
    
    BUSINESS {
        string business_id PK
        string name
        string email UK
        string phone UK
        string user_id FK
        string industry_type
        string address
        string profile_pic_url
        datetime created_at
        datetime updated_at
    }
    
    BUSINESS_USER {
        string business_user_id PK
        string user_id FK
        string business_id FK
        string role
        datetime created_at
        datetime updated_at
    }
    
    DOCUMENT {
        string document_id PK
        string document_name
        string document_url
        string user_id FK
        string business_id FK
        json meta_data
        datetime created_at
        datetime updated_at
    }
    
    USER ||--o{ BUSINESS : "owns"
    USER ||--o{ BUSINESS_USER : "belongs_to"
    BUSINESS ||--o{ BUSINESS_USER : "has_users"
    USER ||--o{ DOCUMENT : "uploads"
    BUSINESS ||--o{ DOCUMENT : "owns"
```

## API Endpoints Overview

```mermaid
graph LR
    subgraph "Authentication Endpoints"
        A1[POST /auth/login]
        A2[POST /auth/token]
        A3[POST /auth/logout]
    end
    
    subgraph "User Endpoints"
        U1[POST /user/signup]
        U2[GET /user/users]
        U3[GET /user/{user_id}]
        U4[PUT /user/update/{user_id}]
        U5[POST /user/update_password]
    end
    
    subgraph "Business Endpoints"
        B1[POST /business/signup]
        B2[GET /business/list_businesses]
        B3[GET /business/{business_id}]
    end
    
    subgraph "Document Endpoints"
        D1[POST /documents/upload]
        D2[POST /documents/list]
    end
    
    Client --> A1
    Client --> A2
    Client --> A3
    Client --> U1
    Client --> U2
    Client --> U3
    Client --> U4
    Client --> U5
    Client --> B1
    Client --> B2
    Client --> B3
    Client --> D1
    Client --> D2
```

## Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Frontend Layer"
        UI[User Interface]
    end
    
    subgraph "API Gateway"
        Router[FastAPI Router]
        Middleware[CORS Middleware]
        Auth[Authentication]
    end
    
    subgraph "Business Logic"
        Services[Service Layer]
        Validation[Input Validation]
        BusinessRules[Business Rules]
    end
    
    subgraph "Data Layer"
        Repos[Repository Layer]
        Models[SQLAlchemy Models]
        Cache[Session Cache]
    end
    
    subgraph "Storage Layer"
        PostgreSQL[(PostgreSQL)]
        MinIO[(MinIO Storage)]
        FileSystem[File System]
    end
    
    UI --> Router
    Router --> Middleware
    Middleware --> Auth
    Auth --> Services
    Services --> Validation
    Validation --> BusinessRules
    BusinessRules --> Repos
    Repos --> Models
    Models --> PostgreSQL
    Repos --> MinIO
    Services --> FileSystem
```

## Security & Authentication Flow

```mermaid
flowchart TD
    subgraph "Client Side"
        Login[Login Request]
        Token[JWT Token]
    end
    
    subgraph "API Gateway"
        AuthCheck[Auth Middleware]
        TokenValidation[Token Validation]
        RoleCheck[Role Check]
    end
    
    subgraph "Backend Services"
        AuthService[Auth Service]
        UserService[User Service]
        BusinessService[Business Service]
        DocumentService[Document Service]
    end
    
    subgraph "Security Components"
        PasswordHash[Password Hashing]
        SessionStore[Session Store]
        JWTManager[JWT Manager]
    end
    
    Login --> AuthCheck
    Token --> TokenValidation
    TokenValidation --> RoleCheck
    RoleCheck --> AuthService
    AuthService --> PasswordHash
    AuthService --> SessionStore
    AuthService --> JWTManager
    AuthService --> UserService
    AuthService --> BusinessService
    AuthService --> DocumentService
```

## Error Handling & Response Flow

```mermaid
flowchart TD
    subgraph "Request Flow"
        Request[Client Request]
        Validation[Input Validation]
        Auth[Authentication]
        Business[Business Logic]
        Database[Database Operation]
    end
    
    subgraph "Error Handling"
        ValidationError[Validation Error]
        AuthError[Authentication Error]
        BusinessError[Business Logic Error]
        DatabaseError[Database Error]
        SystemError[System Error]
    end
    
    subgraph "Response Flow"
        SuccessResponse[Success Response]
        ErrorResponse[Error Response]
        Logging[Error Logging]
    end
    
    Request --> Validation
    Validation --> ValidationError
    Validation --> Auth
    Auth --> AuthError
    Auth --> Business
    Business --> BusinessError
    Business --> Database
    Database --> DatabaseError
    Database --> SuccessResponse
    
    ValidationError --> ErrorResponse
    AuthError --> ErrorResponse
    BusinessError --> ErrorResponse
    DatabaseError --> ErrorResponse
    SystemError --> ErrorResponse
    
    ErrorResponse --> Logging
    SuccessResponse --> Request
```

## Deployment & Infrastructure

```mermaid
graph TB
    subgraph "Client Layer"
        Web[Web Browser]
        Mobile[Mobile App]
        API_Client[API Client]
    end
    
    subgraph "Load Balancer"
        LB[Load Balancer]
    end
    
    subgraph "Application Layer"
        API1[FastAPI Instance 1]
        API2[FastAPI Instance 2]
        API3[FastAPI Instance N]
    end
    
    subgraph "Database Layer"
        PrimaryDB[(Primary PostgreSQL)]
        ReplicaDB[(Read Replica)]
    end
    
    subgraph "Storage Layer"
        MinIO1[MinIO Instance 1]
        MinIO2[MinIO Instance 2]
    end
    
    subgraph "Monitoring"
        Logs[Application Logs]
        Metrics[Performance Metrics]
        Alerts[Alert System]
    end
    
    Web --> LB
    Mobile --> LB
    API_Client --> LB
    
    LB --> API1
    LB --> API2
    LB --> API3
    
    API1 --> PrimaryDB
    API2 --> PrimaryDB
    API3 --> PrimaryDB
    
    API1 --> ReplicaDB
    API2 --> ReplicaDB
    API3 --> ReplicaDB
    
    API1 --> MinIO1
    API2 --> MinIO2
    API3 --> MinIO1
    
    API1 --> Logs
    API2 --> Logs
    API3 --> Logs
    
    Logs --> Metrics
    Metrics --> Alerts
```

## Key Features Summary

### 🔐 **Authentication & Authorization**
- JWT-based authentication
- Role-based access control (user/business)
- Session management
- Password hashing with bcrypt

### 👥 **User Management**
- User registration and profile management
- Profile picture upload to MinIO
- Password update functionality
- User listing with pagination

### 🏢 **Business Management**
- Business registration with user creation
- Business-user relationships
- Business profile management
- Industry type and address tracking

### 📄 **Document Management**
- PDF document upload and storage
- MinIO integration for file storage
- Document metadata support
- User and business document association

### 🗄️ **Data Architecture**
- PostgreSQL with connection pooling
- Foreign key constraints with cascade deletes
- Transaction management for data integrity
- Audit trails with timestamps

### 🚀 **Scalability Features**
- Connection pooling
- Pagination support
- Async/await patterns
- Docker containerization ready
- CORS configuration for frontend integration

This workflow diagram provides a comprehensive view of your DocMint service architecture, showing how all components interact and the flow of data through the system. 