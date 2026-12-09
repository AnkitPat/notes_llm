# AuthFetch Refactoring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refactor all API `fetch` calls in the frontend to use `authFetch` and remove redundant `email` query parameters.

**Architecture:**
1.  Identify all occurrences of `fetch` in the `frontend/src` directory.
2.  Replace `fetch` with `authFetch` (importing from `@/lib/api`).
3.  Remove `email` query parameters where present, as authentication is handled by `authFetch` via the `Authorization` header.
4.  Verify changes by running build and lint commands.

**Tech Stack:** Next.js, `authFetch` (from `@/lib/api`), `next-auth`.

---

### Task 1: Refactor `frontend/src/app/page.tsx`

- [ ] **Step 1: Replace `fetch` calls with `authFetch` and remove `email` query parameters.**
- [ ] **Step 2: Verify and commit.**

### Task 2: Refactor `frontend/src/app/waiting-verification/page.tsx`

- [ ] **Step 1: Replace `fetch` calls with `authFetch` and remove `email` query parameters.**
- [ ] **Step 2: Verify and commit.**

### Task 3: Refactor `frontend/src/components/ProtectedRoute.tsx`

- [ ] **Step 1: Replace `fetch` calls with `authFetch` and remove `email` query parameters.**
- [ ] **Step 2: Verify and commit.**

### Task 4: Refactor `frontend/src/components/UpsertResourceDrawer.tsx`

- [ ] **Step 1: Replace `fetch` calls with `authFetch`.**
- [ ] **Step 2: Verify and commit.**

### Task 5: Final Validation and Commit

- [ ] **Step 1: Run build and lint checks.**
- [ ] **Step 2: Final commit.**
