import { render, screen, waitFor } from '@testing-library/react';
import ResourceContentDisplay from '../components/ResourceContentDisplay';
import { Resource } from '../types/dashboard';
import { expect, test, vi } from 'vitest';
import { useSession } from 'next-auth/react';

vi.mock('next-auth/react', () => ({
  useSession: vi.fn(),
  getSession: vi.fn().mockResolvedValue({ accessToken: 'token' }),
}));

test('renders iframe for Link type resource', () => {
  vi.mocked(useSession).mockReturnValue({ data: null, status: 'unauthenticated' } as never);
  const mockResource: Resource = {
    id: '1',
    title: 'Test Link',
    type: 'Link',
    content: 'https://example.com',
  };
  render(<ResourceContentDisplay selectedResource={mockResource} onRemoveResource={() => {}} />);

  const iframe = screen.getByTitle('Test Link');
  expect(iframe).toBeInTheDocument();
  expect(iframe).toHaveAttribute('src', 'https://example.com');
});

test('renders iframe for Document type resource using signed URL', async () => {
  vi.mocked(useSession).mockReturnValue({
    data: { accessToken: 'token' },
    status: 'authenticated',
  } as never);
  global.fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: vi.fn().mockResolvedValue({ url: 'https://cdn.example.com/file.pdf' }),
  });

  const mockResource: Resource = {
    id: 'doc-1',
    title: 'Spec PDF',
    type: 'Document',
    content: '',
  };
  render(<ResourceContentDisplay selectedResource={mockResource} onRemoveResource={() => {}} />);

  await waitFor(() => {
    expect(screen.getByTitle('Spec PDF')).toHaveAttribute('src', 'https://cdn.example.com/file.pdf');
  });
});
