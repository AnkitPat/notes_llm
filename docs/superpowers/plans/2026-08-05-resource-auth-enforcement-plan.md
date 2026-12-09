# Resource Authentication Enforcement Plan

## Implementation Steps

1. **Setup & Verification**
    - Ensure `backend/routes/auth_deps.py` is correctly configured for `get_current_user`.
    - Review `backend/routes/resources.py` to identify all necessary changes.

2. **Backend Implementation**
    - Update `backend/routes/resources.py` to import `get_current_user`.
    - Update `get_resources` to use `Depends(get_current_user)` and filter by email.
    - Update `create_resource` to use `Depends(get_current_user)` and include `email` in the new resource document.

3. **Testing**
    - Update `backend/tests/test_mongodb_routes.py` to simulate authenticated requests with authorization headers.
    - Add tests for data isolation (ensuring users only see their own resources).
    - Add tests for resource creation (ensuring the `email` field is correctly populated).
    - Run `pytest` to ensure all tests pass.

## Validation
- Verify backend tests pass.
- Confirm existing resources (no email field) still behave as expected (or handle as appropriate).
- Commit changes.
