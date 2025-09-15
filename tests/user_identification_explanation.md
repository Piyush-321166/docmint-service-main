# How DocMint Identifies User vs Business

## The Role-Based System

Your DocMint service uses a **role field** in the user database to distinguish between regular users and business users.

## 1. Database Storage

```sql
-- In the user table
role VARCHAR DEFAULT 'user'  -- Key field for identification
```

**Role Values:**
- `"user"` - Regular user (default)
- `"business"` - Business user  
- `"business_admin"` - Business administrator

## 2. Login Flow

When a user logs in:

1. **System retrieves user record** from database (including role field)
2. **Verifies password** 
3. **Creates session** with user role attached
4. **Determines dashboard type** based on role
5. **Returns response** with dashboard routing info

## 3. Login Response

```json
{
  "session": {
    "access_token": "jwt_token_here",
    "role": "business",  // From database
    "user": { /* user details */ }
  },
  "dashboard": "business"  // Frontend routing hint
}
```

## 4. Dashboard Logic

```python
# In AuthService.login()
dashboard = "business" if session.role in ["business", "business_admin"] else "user"
```

## 5. Frontend Routing

```javascript
// Frontend uses dashboard field to route
if (response.dashboard === 'business') {
    window.location.href = '/business-dashboard';
} else {
    window.location.href = '/user-dashboard';
}
```

## 6. Role Assignment

- **User signup**: `role = "user"`
- **Business signup**: `role = "business"`

## 7. Authorization

For protected endpoints:
```python
if auth_res.session.role not in ["business", "business_admin"]:
    raise HTTPException(status_code=403, detail="Business access required")
```

## Summary

The system identifies user types through the `role` field in the database, which is set during registration and used during login to determine the appropriate dashboard and access levels. 