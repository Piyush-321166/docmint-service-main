# DocMint Simplified Role System

## Overview
Your DocMint service now uses a **simplified two-role system**:
- `"user"` - Regular users (default)
- `"business"` - Business users (with admin privileges)

## Role Assignment

### 1. Regular User Registration
```python
# In UserRepo.create_user()
role="user"  # Default role for regular users
```

### 2. Business User Registration  
```python
# In BusinessService.create_business()
user_record = UserRecord(
    # ... other fields
    role="business"  # Business users get business role
)
```

## Login & Dashboard Routing

### Login Response
```json
{
  "session": {
    "access_token": "jwt_token",
    "role": "business",  // or "user"
    "user": { /* user details */ }
  },
  "dashboard": "business"  // or "user"
}
```

### Dashboard Logic
```python
# In AuthService.login()
dashboard = "business" if session.role == "business" else "user"
```

## Frontend Implementation

### Login Handler
```javascript
// After successful login
if (response.dashboard === 'business') {
    // Redirect to business dashboard
    window.location.href = '/business-dashboard';
} else {
    // Redirect to user dashboard
    window.location.href = '/user-dashboard';
}
```

### Route Protection
```javascript
// Check user role for protected routes
if (user.role !== 'business') {
    // Redirect to user dashboard or show error
    window.location.href = '/user-dashboard';
}
```

## Authorization in Backend

### Business-Only Endpoints
```python
# In your API routes
auth_res = auth_service.authorize(token)
if auth_res.session.role != "business":
    raise HTTPException(status_code=403, detail="Business access required")
```

### User-Only Endpoints
```python
# For user-specific endpoints
auth_res = auth_service.authorize(token)
if auth_res.session.role != "user":
    raise HTTPException(status_code=403, detail="User access required")
```

## Future Expansion

When you're ready to add more business roles later:

1. **Add new role values** to the database
2. **Update dashboard logic** to handle new roles
3. **Add role-based permissions** for different business functions
4. **Create business user management** endpoints

### Example Future Roles
```python
# Future business roles
BUSINESS_ROLES = [
    "business_admin",    # Full business access
    "business_manager",  # Manage documents and users
    "business_viewer",   # View-only access
    "business_editor"    # Edit documents only
]
```

## Current System Benefits

✅ **Simple and clear** - Only two roles to manage  
✅ **Easy to understand** - Straightforward logic  
✅ **Future-ready** - Easy to expand later  
✅ **Secure** - Role-based access control  
✅ **Scalable** - Can add more roles when needed  

## Database Schema

```sql
-- User table with role field
CREATE TABLE user (
    user_id VARCHAR PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    password VARCHAR NOT NULL,
    username VARCHAR NOT NULL,
    full_name VARCHAR NOT NULL,
    phone VARCHAR,
    profile_pic_url VARCHAR,
    role VARCHAR DEFAULT 'user',  -- Key field for role identification
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

This simplified system provides a solid foundation that you can easily expand when you need more granular business roles in the future. 