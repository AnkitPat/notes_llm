# Frontend API Authentication Centralization Design

**Goal:** Centralize authentication in frontend API calls to ensure all requests to the backend include the JWT token.

**Proposed Approach:**
1.  Extend `frontend/src/lib/api.ts` to export an `authFetch` function.
2.  `authFetch` will wrap the native `fetch` API.
3.  It will use `getSession` from `next-auth/react` to retrieve the active session.
4.  If a session exists and contains an access token, it will be injected into the request headers as `Authorization: Bearer <accessToken>`.
5.  If a session does not exist, the request may still proceed (depending on endpoint) or be aborted if unauthorized.
6.  Update all identified `fetch` calls in the frontend to use `authFetch`.

**Components Impacted:**
- `frontend/src/app/notes/[note_id]/page.tsx`
- `frontend/src/app/page.tsx`
- `frontend/src/app/waiting-verification/page.tsx`
- `frontend/src/components/ProtectedRoute.tsx`
- `frontend/src/components/UpsertResourceDrawer.tsx`

**Testing:**
- Verify that backend requests now contain the `Authorization` header.
- Run existing frontend tests to ensure no regressions.
