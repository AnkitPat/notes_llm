import { API_BASE_URL } from './config';
import { getSession } from 'next-auth/react';
import type { Resource } from '@/types/dashboard';

export async function authFetch(url: string, options: RequestInit = {}) {
  const session = await getSession();
  const token = (session as { accessToken?: string } | null)?.accessToken;
  const headers = {
    ...(options.headers as Record<string, string> | undefined),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
  return fetch(url, { ...options, headers });
}

async function readJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json();
}

export function mapResource(raw: {
  _id?: string;
  id?: string;
  type: Resource['type'] | string;
  name?: string;
  title?: string;
  content?: string;
  link?: string;
  embedded?: boolean;
  embeddingStatus?: Resource['embeddingStatus'];
  embeddingProgress?: number;
}): Resource {
  return {
    id: String(raw.id || raw._id),
    type: raw.type as Resource['type'],
    title: raw.title || raw.name || '',
    content: raw.type === 'Link' ? raw.link || raw.content || '' : raw.content || '',
    embedded: raw.embedded,
    embeddingStatus: raw.embeddingStatus,
    embeddingProgress: raw.embeddingProgress,
  };
}

export async function checkUserStatus(email: string): Promise<{ verified: boolean }> {
  const response = await fetch(`${API_BASE_URL}/check-status/${encodeURIComponent(email)}`);
  return readJson(response);
}

export async function listNotes() {
  const response = await authFetch(`${API_BASE_URL}/notes`);
  return readJson<Array<{ _id: string; name: string; userId: string }>>(response);
}

export async function createNote(name: string) {
  const response = await authFetch(`${API_BASE_URL}/notes`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name }),
  });
  return readJson<{ id: string }>(response);
}

export async function updateNote(id: string, name: string) {
  const response = await authFetch(`${API_BASE_URL}/notes/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name }),
  });
  return readJson(response);
}

export async function deleteNote(id: string) {
  const response = await authFetch(`${API_BASE_URL}/notes/${id}`, { method: 'DELETE' });
  return readJson(response);
}

export async function getNote(id: string) {
  const response = await authFetch(`${API_BASE_URL}/notes/${id}`);
  return readJson<{ _id: string; name: string }>(response);
}

export async function listResources(noteId: string) {
  const response = await authFetch(`${API_BASE_URL}/notes/${noteId}/resources`);
  const data = await readJson<Array<Parameters<typeof mapResource>[0]>>(response);
  return data.map(mapResource);
}

export async function deleteResource(id: string) {
  const response = await authFetch(`${API_BASE_URL}/resources/${id}`, { method: 'DELETE' });
  return readJson(response);
}

export async function getSignedUrl(resourceId: string) {
  const response = await authFetch(`${API_BASE_URL}/resources/${resourceId}/signed-url`);
  return readJson<{ url: string }>(response);
}

export async function uploadDocument(file: File) {
  const formData = new FormData();
  formData.append('file', file);
  const response = await authFetch(`${API_BASE_URL}/upload`, {
    method: 'POST',
    body: formData,
  });
  return readJson<{ id: string; title: string; filePath?: string; webViewLink?: string }>(response);
}
