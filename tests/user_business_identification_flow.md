# User vs Business Identification Flow

## How the System Identifies User Types

Your DocMint service uses a **role-based identification system** to distinguish between regular users and business users. Here's how it works:

## 1. Role Storage in Database

The system stores user roles in the `user` table:

```sql
CREATE TABLE user (
    user_id VARCHAR PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    password VARCHAR NOT NULL,
    username VARCHAR NOT NULL,
    full_name VARCHAR NOT NULL,
    phone VARCHAR,
    profile_pic_url VARCHAR,
    role VARCHAR DEFAULT 'user',  -- Key field for identification
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

**Role Values:**
- `"user"` - Regular user (default)
- `"business"` - Business user
- `"business_admin"` - Business administrator

## 2. Login Flow with Role Identification

```mermaid
sequenceDiagram
    participant Frontend as Frontend Client
    participant API as FastAPI API
    participant Auth as AuthService
    participant UserRepo as UserRepository
    participant DB as PostgreSQL Database
    
    Frontend->>API: POST /auth/login (email, password)
    API->>Auth: login(email, password)
    Auth->>UserRepo: get_user_by_email(email)
    UserRepo->>DB: SELECT * FROM user WHERE email = ?
    DB-->>UserRepo: user_record (including role field)
    UserRepo-->>Auth: UserRecord object
    
    Note over Auth: Verify password hash
    Auth->>Auth: Hash.verify(password, user_record.password)
    
    alt Password is valid
        Auth->>Auth: Create session with user role
        Auth->>Auth: Set dashboard type based on role
        Auth-->>API: LoginResponse with session + dashboard
        API-->>Frontend: {session: {...}, dashboard: "business"|"user"}
    else Password is invalid
        Auth-->>API: LoginResponse with error
        API-->>Frontend: Error response
    end
```

## 3. Role-Based Dashboard Routing

The login response includes a `dashboard` field that tells the frontend where to redirect the user:

```json
{
  "error": false,
  "session": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "ttl": 604800,
    "expiry": "2024-01-15T10:30:00",
    "username": "business@example.com",
    "email": "business@example.com",
    "role": "business",
    "user": {
      "user_id": "uuid-123",
      "email": "business@example.com",
      "username": "business_user",
      "full_name": "Business Owner",
      "phone": "+1234567890",
      "profile_pic_url": "https://minio.example.com/profile.jpg"
    }
  },
  "dashboard": "business"  // Key field for frontend routing
}
```

## 4. Dashboard Type Logic

In `AuthService.login()` method:

```python
def login(self, email: str, password: str) -> LoginResponse:
    user = self.authenticate(email, password)
    if user is None:
        return LoginResponse(error=True, code=ErrorCode.UNAUTHORIZED, msg="Invalid username or password")

    session = self._create_access_token(email)
    session.user = user
    session.role = getattr(user, 'role', 'user')  # Get role from user record

    # Set dashboard type based on role
    dashboard = "business" if session.role in ["business", "business_admin"] else "user"
    return LoginResponse(error=False, session=session, dashboard=dashboard)
```

## 5. Frontend Routing Logic

The frontend should use the `dashboard` field to route users:

```javascript
// Frontend login handler
async function handleLogin(email, password) {
    const response = await fetch('/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: `username=${email}&password=${password}`
    });
    
    const data = await response.json();
    
    if (!data.error) {
        // Store token
        localStorage.setItem('token', data.session.access_token);
        
        // Route based on dashboard type
        if (data.dashboard === 'business') {
            window.location.href = '/business-dashboard';
        } else {
            window.location.href = '/user-dashboard';
        }
    }
}
```

## 6. Role Assignment During Registration

### User Registration
```python
# In UserService.create_user()
user_record = UserRecord(
    user_id=uuidutil.get_uuid(),
    username=user_data.username,
    full_name=user_data.full_name,
    email=user_data.email,
    phone=user_data.phone,
    password=hashed_password,
    profile_pic_url=user_data.profile_pic_url,
    role="user"  # Default role for regular users
)
```

### Business Registration
```python
# In BusinessService.create_business()
user_record = UserRecord(
    user_id=uuidutil.get_uuid(),
    username=req.user.username,
    full_name=req.user.full_name,
    email=req.user.email,
    phone=req.user.phone,
    password=Hash.hash(req.password),
    profile_pic_url=req.user.profile_pic_url,
    role="business"  # Business role for business users
)
```

## 7. Authorization with Role Check

For protected endpoints, the system can check user roles:

```python
@router.get("/business-only-endpoint")
def business_only_endpoint(authorization: str = Depends(get_authorization_token)):
    auth_res = auth_service.authorize(authorization)
    if auth_res.error:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # Check if user has business role
    if auth_res.session.role not in ["business", "business_admin"]:
        raise HTTPException(status_code=403, detail="Business access required")
    
    # Process business-only logic
    return {"message": "Business access granted"}
```

## 8. Complete Identification Flow

```mermaid
flowchart TD
    A[User enters email/password] --> B[Frontend sends login request]
    B --> C[AuthService.authenticate()]
    C --> D[UserRepo.get_user_by_email()]
    D --> E[Database returns user record with role]
    E --> F[Verify password hash]
    F --> G{Password valid?}
    
    G -->|No| H[Return error]
    G -->|Yes| I[Create JWT session]
    I --> J[Set session.role from user_record.role]
    J --> K{Check role value}
    
    K -->|role = 'business' or 'business_admin'| L[dashboard = 'business']
    K -->|role = 'user' or other| M[dashboard = 'user']
    
    L --> N[Return LoginResponse with dashboard='business']
    M --> O[Return LoginResponse with dashboard='user']
    
    N --> P[Frontend redirects to /business-dashboard]
    O --> Q[Frontend redirects to /user-dashboard]
    
    H --> R[Frontend shows error message]
```

## 9. Key Points Summary

### 🔑 **Role Storage**
- Role is stored in the `user.role` field in the database
- Default value is `"user"`
- Business users get `"business"` role during registration

### 🔐 **Login Process**
- System retrieves user record including role field
- Role is attached to the session object
- Dashboard type is determined based on role

### 🎯 **Frontend Routing**
- `dashboard` field in login response tells frontend where to redirect
- `"business"` → Business dashboard
- `"user"` → User dashboard

### 🛡️ **Authorization**
- Session object contains user role for endpoint protection
- Can check `session.role` for role-based access control
- Supports multiple business roles (`business`, `business_admin`)

### 🔄 **Session Management**
- Role persists throughout the session
- JWT token contains user email, role is retrieved from database
- Role is cached in session store for performance

This system provides a clean, secure way to identify and route users based on their role while maintaining separation between user and business functionality. 