import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { UpsertResourceDrawer } from '../components/UpsertResourceDrawer';
import { vi } from 'vitest';
import { SessionProvider, getSession } from 'next-auth/react';

vi.mock('next-auth/react', async () => {
  const actual = await vi.importActual<typeof import('next-auth/react')>('next-auth/react');
  return {
    ...actual,
    getSession: vi.fn(),
  };
});

describe('UpsertResourceDrawer', () => {
  const mockOnClose = vi.fn();
  const mockOnUpsert = vi.fn();

  const renderWithSession = (ui: React.ReactElement) => {
    return render(
      <SessionProvider session={{ user: { email: 'test@example.com' }, expires: '...' } as any}>
        {ui}
      </SessionProvider>
    );
  };

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn());
    vi.mocked(getSession).mockResolvedValue({
      accessToken: 'test-token',
      user: { email: 'test@example.com' },
      expires: '...',
    } as never);
  });

  it('calls onUpsert with correct parameters when Create is clicked', async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: 'new-id' }),
    });

    renderWithSession(<UpsertResourceDrawer open={true} onClose={mockOnClose} onUpsert={mockOnUpsert} noteId="test-note-id" mode="create" />);
    
    // Fill title
    const titleInput = screen.getByLabelText(/Title/i);
    fireEvent.change(titleInput, { target: { value: 'Test Title' } });
    
    // Fill content
    const contentInput = screen.getByLabelText(/Content/i);
    fireEvent.change(contentInput, { target: { value: 'Test Content' } });
    
    // Click Create
    const createButton = screen.getByText(/Create/i);
    fireEvent.click(createButton);
    
    await waitFor(() => {
        expect(mockOnUpsert).toHaveBeenCalledWith(expect.objectContaining({type: 'Note', title: 'Test Title', content: 'Test Content'}));
    });
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/resources'),
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({
          Authorization: 'Bearer test-token',
        }),
      })
    );
  });

  it('shows create form again when reopened after a successful create', async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: 'new-id' }),
    });

  const drawerProps = {
    onClose: mockOnClose,
    onUpsert: mockOnUpsert,
    noteId: 'test-note-id',
    mode: 'create' as const,
  };

    const { rerender } = renderWithSession(<UpsertResourceDrawer open={true} {...drawerProps} />);

    fireEvent.change(screen.getByLabelText(/Title/i), { target: { value: 'test2' } });
    fireEvent.change(screen.getByLabelText(/Content/i), { target: { value: 'asdjksjdksd' } });
    fireEvent.click(screen.getByText(/^Create$/i));

    await waitFor(() => {
      expect(screen.getByText(/Created Resource/i)).toBeInTheDocument();
    });

    rerender(
      <SessionProvider session={{ user: { email: 'test@example.com' }, expires: '...' } as any}>
        <UpsertResourceDrawer open={false} {...drawerProps} />
      </SessionProvider>
    );
    rerender(
      <SessionProvider session={{ user: { email: 'test@example.com' }, expires: '...' } as any}>
        <UpsertResourceDrawer open={true} {...drawerProps} />
      </SessionProvider>
    );

    expect(screen.getByText(/Add New Resource/i)).toBeInTheDocument();
    expect(screen.queryByText(/Created Resource/i)).not.toBeInTheDocument();
    expect(screen.getByLabelText(/Title/i)).toHaveValue('');
  });

  it('calls onUpsert with correct parameters when Update is clicked in edit mode', async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: 'existing-id' }),
    });

    const initialData = { id: 'existing-id', title: 'Old Title', type: 'Note' as any, content: 'Old Content' };
    
    renderWithSession(<UpsertResourceDrawer open={true} onClose={mockOnClose} onUpsert={mockOnUpsert} noteId="test-note-id" mode="edit" initialData={initialData as any} />);
    
    // Update title
    const titleInput = screen.getByLabelText(/Title/i);
    fireEvent.change(titleInput, { target: { value: 'New Title' } });
    
    // Click Update
    const updateButton = screen.getByText(/Update/i);
    fireEvent.click(updateButton);
    
    await waitFor(() => {
        expect(mockOnUpsert).toHaveBeenCalledWith(expect.objectContaining({id: 'existing-id', title: 'New Title'}));
    });
  });
});
