# Notes Authentication Enforcement Plan

## Tasks
1. [ ] **Update `backend/routes/notes.py`**
    - Import `Depends` from `fastapi`.
    - Import `get_current_user` from `routes.auth_deps`.
    - Update all route handlers to include `email: str = Depends(get_current_user)`.
    - Update `get_notes` query: `db.notes.find({"userId": email})`.
    - Update `create_note` logic: set `userId` to `email`.
    - Update `get_note`, `update_note_name`, `update_note`, `delete_note` to check note ownership: `{"_id": obj_id, "userId": email}`.
2. [ ] **Update tests**
    - Update `backend/tests/test_mongodb_routes.py` (or relevant test files) to include authentication in requests.
    - Add test cases to verify data isolation.
3. [ ] **Verification**
    - Run `pytest` to ensure all tests pass.
    - Run linting/formatting checks.
4. [ ] **Commit**
    - Commit changes with message: "feat: enforce auth on notes route".
