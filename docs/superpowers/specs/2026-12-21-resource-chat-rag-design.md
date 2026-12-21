# Resource Chat RAG Design

## Overview

When a user selects a resource on the note page, Resource Chat answers questions from that resource only. Answers come from Retrieval-Augmented Generation (RAG): retrieve the resource's stored Pinecone chunks, then generate with Gemini through a LangChain chain.

Indexing is already in place. This design covers query-time chat only.

## Decisions

- Resource Chat only. General Chat stays visible and inactive.
- Chat is blocked until the selected resource has `embedded: true`.
- Follow-up questions use the current session's recent turns. Switching resources clears the thread. History is not persisted.
- LangChain runs the RAG query path over the existing Pinecone index and Gemini models.
- Answers are grounded in retrieved chunks. The model must not invent facts that are not in those chunks.

## Architecture

1. The frontend sends the question, selected resource id, and recent session history to the backend.
2. The backend loads the resource for the authenticated email. Missing or foreign resources return 404. If `embedded` is not true, the backend returns 409.
3. LangChain embeds the question with `gemini-embedding-001` (3072 dimensions) using a query task type (`RETRIEVAL_QUERY`) so it matches the stored document vectors (`RETRIEVAL_DOCUMENT`).
4. A Pinecone retriever searches the user's namespace (`email` lowercased) with metadata filters for `note_id` and `resource_id`, and returns the top 5 chunks.
5. The chain builds a prompt from retrieved chunk text, the current question, and the last 6 history messages.
6. Gemini `gemini-3.8-flash` generates the answer. The API returns `answer` and `sources`.

Query embeddings reuse the existing Gemini client and quota retry/pacing logic. Chat must not open a second unpaced embedding path.

Indexing, chunking, and Pinecone writes stay unchanged.

## Components

### Backend

- `POST /query` route, authenticated with the existing JWT dependency.
- LangChain RAG module that owns retrieval, prompt assembly, and generation.
- Existing `PineconeResourceStore.query_resource_chunks` (or a LangChain retriever over the same index/namespace/filters).
- Existing Gemini embedding helpers, extended so query embedding uses `RETRIEVAL_QUERY`.

### Frontend

- Note page Resource Chat wiring.
- `ChatQnASection` send/disable/status/source display.
- `POST /query` client helper using `authFetch`.

## API

`POST /query`

Request:

```json
{
  "question": "What is this document about?",
  "documentId": "<resource id>",
  "history": [
    { "role": "user", "message": "..." },
    { "role": "ai", "message": "..." }
  ]
}
```

- `question` is required and non-empty.
- `documentId` is required and is the selected resource id.
- `history` is optional. The backend uses at most the last 6 messages.

Success `200`:

```json
{
  "answer": "...",
  "sources": [
    {
      "documentId": "<resource id>",
      "title": "<resource name>",
      "text": "<retrieved chunk>"
    }
  ]
}
```

Errors:

- `401` unauthenticated
- `404` resource not found for this user
- `409` resource is not embedded yet
- `422` empty question or missing `documentId`
- `502` Gemini or Pinecone failure

If retrieval returns no chunks, the API still returns `200` with an answer that the resource does not contain enough information, and `sources` is an empty list.

## Frontend Behavior

- With no resource selected, chat mode is General Chat. Send is disabled.
- With a resource selected and `embedded: true`, chat mode is Resource Chat. Send is enabled.
- With a resource selected and embedding `processing`, Send is disabled and the chat shows that embedding is still in progress, including the current percentage when available.
- With a resource selected and embedding `failed`, or `embedded` false after indexing finished, Send is disabled and the chat tells the user to update the resource to retry embedding.
- On Send, the user message is appended immediately. The UI then appends the model answer. Sources are listed under that answer.
- Selecting a different resource, or clearing the selection, clears the chat thread.
- Request failures append a short error message in the chat thread.

## Prompt Rules

The generation prompt instructs the model to:

- Answer only from the retrieved resource chunks.
- Use recent history only to understand follow-up questions.
- Say the resource does not contain enough information when the chunks do not support an answer.
- Stay concise.

## Out of Scope

- General Chat over all resources in a note
- Persisted chat history
- Streaming tokens
- Re-indexing or backfill
- Showing sources as clickable document jumps

## Testing

Backend unit tests, with Gemini and Pinecone mocked:

- Query filters by user namespace, `note_id`, and `resource_id`
- Query embedding uses the query task type
- Successful RAG response includes `answer` and `sources`
- Empty retrieval returns the insufficient-information answer
- Unauthenticated, foreign, and unready resources are rejected
- History is truncated to the last 6 messages

Frontend tests:

- Send calls `/query` for a ready selected resource
- Send stays disabled when no resource is selected or embedding is not ready
- Chat clears when the selected resource changes
- Sources render under the model answer

## User Story

US12: Resource Chat RAG. As a user, I want to ask questions about the selected resource and get answers grounded in its embedded content.
