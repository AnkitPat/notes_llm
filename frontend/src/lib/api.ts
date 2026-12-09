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

export async function uploadDocument(file: File, email: string) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await authFetch(`${API_BASE_URL}/upload?email=${encodeURIComponent(email)}`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Upload failed');
  }

  return response.json();
}
