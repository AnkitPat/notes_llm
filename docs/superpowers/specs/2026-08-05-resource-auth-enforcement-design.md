# Resource Authentication Enforcement Design

## Overview
Enforce authentication and data isolation on all `/resources` API endpoints to ensure users can only access their own resources and that new resources are correctly associated with the authenticated user.

## Proposed Solution
- Use `get_current_user` dependency from `backend/routes/auth_deps.py` in all relevant endpoints.
- Update `GET /resources` (and similar query endpoints) to filter MongoDB queries by `email`.
- Update `POST /resources` to associate the authenticated user's email with the new document.
- Handle existing resources lacking the `email` field gracefully, perhaps by considering them as "legacy" or "shared".

## Key Components
- `backend/routes/resources.py`:
  - Modify `get_resources` to accept `email` dependency and add `email` to `find` query.
  - Modify `create_resource` to accept `email` dependency and add it to `new_res` dictionary.

## Testing Strategy
- Update existing tests in `backend/tests/test_mongodb_routes.py` to mock/include authentication headers.
- Add new test case to verify data isolation (e.g., User A cannot see User B's resources).
- Add new test case to verify `email` is persisted during resource creation.
