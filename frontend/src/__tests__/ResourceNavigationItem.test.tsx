import '@testing-library/jest-dom';
import { render, screen, fireEvent } from '@testing-library/react';
import { ResourceNavigationItem } from '../components/ResourceNavigationItem';
import { vi } from 'vitest';

describe('ResourceNavigationItem', () => {
  const dummyResource = { id: 'doc-1', type: 'Document' as const, title: 'Test Document', content: '...' };

  it('renders the resource title', () => {
    render(<ResourceNavigationItem resource={dummyResource} selected={false} onClick={() => {}} onEdit={() => {}} onDelete={() => {}} />);
    expect(screen.getByText('Test Document')).toBeInTheDocument();
  });

  it('shows embedding percentage under the resource name', () => {
    render(
      <ResourceNavigationItem
        resource={{ ...dummyResource, embeddingStatus: 'processing', embeddingProgress: 42 }}
        selected={false}
        onClick={() => {}}
        onEdit={() => {}}
        onDelete={() => {}}
      />
    );
    expect(screen.getByText('Embedding 42%')).toBeInTheDocument();
  });

  it('calls onClick when clicked', () => {
    const onClickMock = vi.fn();
    render(<ResourceNavigationItem resource={dummyResource} selected={false} onClick={onClickMock} />);
    fireEvent.click(screen.getByText('Test Document'));
    expect(onClickMock).toHaveBeenCalledTimes(1);
  });

  it('applies selected styling when selected', () => {
    const { container } = render(<ResourceNavigationItem resource={dummyResource} selected={true} onClick={() => {}} />);
    const button = container.querySelector('.MuiListItemButton-root');
    expect(button).toHaveClass('Mui-selected');
  });
});
