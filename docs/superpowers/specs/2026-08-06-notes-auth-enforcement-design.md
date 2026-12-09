# Notes Authentication Enforcement Design

## Overview
Enforce authentication and data isolation on all `/notes` API endpoints to ensure users can only access their own notes and that new notes are correctly associated with the authenticated user.

## Proposed Solution
- Use `get_current_user` dependency from `backend/routes/auth_deps.py` in all relevant endpoints.
- Update `GET /notes` to filter MongoDB queries by `email` (using `userId`).
- Update `POST /notes` to associate the authenticated user's email with the new note.
- Handle existing notes lacking the `userId` field gracefully (optional, but good practice).
- Protect `PUT`, `PATCH`, and `DELETE` /notes/{note_id} by ensuring the note belongs to the user.

## Key Components
- `backend/routes/notes.py`:
  - Modify `get_notes` to accept `email` dependency and add `email` to `find` query.
  - Modify `create_note` to accept `email` dependency and add it to `new_note` dictionary.
  - Add auth dependency to `get_note`, `update_note_name`, `update_note`, `delete_note`.
  - Validate ownership of note for `update` and `delete` operations.

## Testing Strategy
- Update existing tests in `backend/tests/` to mock/include authentication headers.
- Add new test case to verify data isolation (e.g., User A cannot see/modify User B's notes).
- Add new test case to verify `email` is persisted during note creation.
