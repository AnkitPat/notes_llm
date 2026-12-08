import { render, waitFor } from '@testing-library/react';
import LoginPage from '@/app/login/page';
import { useSession } from 'next-auth/react';
import { useRouter } from 'next/navigation';
import { vi, describe, it, expect, beforeEach } from 'vitest';

vi.mock('next-auth/react', () => ({
  useSession: vi.fn(),
  signIn: vi.fn(),
}));

vi.mock('next/navigation', () => ({
  useRouter: vi.fn(),
}));

describe('LoginPage', () => {
  const replace = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useRouter).mockReturnValue({ replace } as never);
  });

  it('does not redirect while the session is loading', () => {
    vi.mocked(useSession).mockReturnValue({ data: null, status: 'loading' } as never);
    render(<LoginPage />);
    expect(replace).not.toHaveBeenCalled();
  });

  it('does not redirect when unauthenticated', () => {
    vi.mocked(useSession).mockReturnValue({ data: null, status: 'unauthenticated' } as never);
    render(<LoginPage />);
    expect(replace).not.toHaveBeenCalled();
  });

  it('redirects home only after authentication', async () => {
    vi.mocked(useSession).mockReturnValue({
      data: { user: { email: 'user@test.com' } },
      status: 'authenticated',
    } as never);
    render(<LoginPage />);
    await waitFor(() => expect(replace).toHaveBeenCalledWith('/'));
  });
});
