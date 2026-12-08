# Backend JWT Authentication Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Secure the FastAPI backend by implementing JWT token verification, allowing for per-user data isolation.

**Architecture:** Frontend NextAuth JWTs are verified by FastAPI using a shared `NEXTAUTH_SECRET`. FastAPI dependency `get_current_user` extracts the email and validates the token. Routes are updated to use this dependency.

**Tech Stack:** FastAPI, PyJWT, Python.

---

## File Structure

- **Backend:** `backend/routes/auth_deps.py` (new dependency), `backend/routes/notes.py` (modify), `backend/routes/resources.py` (modify).

---

### Task 1: Backend Authentication Dependency

**Files:**
- Create: `backend/routes/auth_deps.py`
- Test: `backend/tests/test_auth.py` (modify existing or create new)

- [ ] **Step 1: Write test for missing/invalid token**
```python
import pytest
from fastapi import HTTPException
from routes.auth_deps import get_current_user

def test_get_current_user_no_header():
    with pytest.raises(HTTPException) as excinfo:
        get_current_user(None)
    assert excinfo.value.status_code == 401
```

- [ ] **Step 2: Implement `get_current_user`**
In `backend/routes/auth_deps.py`:
```python
import jwt
import os
from fastapi import Depends, HTTPException, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()
SECRET = os.getenv("NEXTAUTH_SECRET")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        return payload.get("email")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

- [ ] **Step 3: Run test to verify it passes**
Run: `pytest backend/tests/test_auth.py`

- [ ] **Step 4: Commit**
```bash
git add backend/routes/auth_deps.py backend/tests/test_auth.py
git commit -m "feat: add JWT auth dependency"
```

### Task 2: Update Resources Route with Auth

**Files:**
- Modify: `backend/routes/resources.py`

- [ ] **Step 1: Apply `get_current_user` dependency**
Modify `get_resources`:
```python
from routes.auth_deps import get_current_user

@router.get("/notes/{note_id}/resources")
async def get_resources(note_id: str, email: str = Depends(get_current_user)):
    # Add email filter to query
    cursor = db.resources.find({"noteId": ObjectId(note_id), "email": email})
    # ... rest of the function
```

- [ ] **Step 2: Update `create_resource` to include email**
```python
@router.post("/resources")
async def create_resource(res: ResourceCreate, email: str = Depends(get_current_user)):
    new_res = {
        # ... existing fields
        "email": email 
    }
    # ...
```

- [ ] **Step 3: Commit**
```bash
git add backend/routes/resources.py
git commit -m "feat: enforce auth on resources route"
```

### Task 3: Update Notes Route with Auth

**Files:**
- Modify: `backend/routes/notes.py`

- [ ] **Step 1: Apply `get_current_user` dependency**
Apply the same pattern as Task 2 to all note-related routes in `backend/routes/notes.py`.

- [ ] **Step 2: Commit**
```bash
git add backend/routes/notes.py
git commit -m "feat: enforce auth on notes route"
```
