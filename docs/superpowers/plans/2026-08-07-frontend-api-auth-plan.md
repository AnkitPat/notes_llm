# Frontend API Authentication Centralization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Centralize authentication in frontend API calls to ensure all requests to the backend include the JWT token.

**Architecture:** Create an `authFetch` utility in `frontend/src/lib/api.ts` that wraps `fetch` and injects an `Authorization` header. Update all frontend components to use this utility.

**Tech Stack:** Next.js, NextAuth.js, Fetch API.

---

### Task 1: Create `authFetch` utility

**Files:**
- Modify: `frontend/src/lib/api.ts`

- [ ] **Step 1: Implement `authFetch`**

```typescript
import { getSession } from 'next-auth/react';
import { API_BASE_URL } from './config';

export async function authFetch(url: string, options: RequestInit = {}) {
  const session = await getSession();
  const token = (session as any)?.accessToken; // Assuming accessToken is in session

  const headers = {
    ...options.headers,
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
  };

  return fetch(url, {
    ...options,
    headers,
  });
}
```

### Task 2: Refactor `frontend/src/app/notes/[note_id]/page.tsx`

**Files:**
- Modify: `frontend/src/app/notes/[note_id]/page.tsx`

- [ ] **Step 1: Replace `fetch` with `authFetch`**

Update `fetchResources` and `fetchNote` and `handleDeleteResource` to use `authFetch`.

### Task 3: Refactor `frontend/src/app/page.tsx`

**Files:**
- Modify: `frontend/src/app/page.tsx`

- [ ] **Step 1: Replace `fetch` with `authFetch`**

Update `fetchNotes`, `handleCreateNote`, `handleUpdateNote`, and `handleDeleteNote` to use `authFetch`.

### Task 4: Refactor `frontend/src/app/waiting-verification/page.tsx`

**Files:**
- Modify: `frontend/src/app/waiting-verification/page.tsx`

- [ ] **Step 1: Replace `fetch` with `authFetch`**

Update `handleRefresh` to use `authFetch`.

### Task 5: Refactor `frontend/src/components/ProtectedRoute.tsx`

**Files:**
- Modify: `frontend/src/components/ProtectedRoute.tsx`

- [ ] **Step 1: Replace `fetch` with `authFetch`**

Update verification check `fetch` to use `authFetch`.

### Task 6: Refactor `frontend/src/components/UpsertResourceDrawer.tsx`

**Files:**
- Modify: `frontend/src/components/UpsertResourceDrawer.tsx`

- [ ] **Step 1: Replace `fetch` with `authFetch`**

Update `handleSubmit` to use `authFetch`.

### Task 7: Run tests and verify

**Files:**
- Test: `frontend/src/__tests__/*`

- [ ] **Step 1: Run tests**
Run: `npm test` (or equivalent test command in `frontend/`)
Expected: All tests pass.
