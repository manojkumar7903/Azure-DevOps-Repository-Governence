import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import FindingsPage from './pages/FindingsPage';
import InventoryPage from './pages/InventoryPage';
import OverviewPage from './pages/OverviewPage';

const mocks = vi.hoisted(() => ({
  repositories: vi.fn(),
  findings: vi.fn(),
  overview: vi.fn(),
  assessments: vi.fn(),
  runAssessment: vi.fn(),
}));

vi.mock('./services/api', () => ({
  api: {
    repositories: mocks.repositories,
    findings: mocks.findings,
    overview: mocks.overview,
    assessments: mocks.assessments,
    runAssessment: mocks.runAssessment,
  },
}));

beforeEach(() => {
  vi.clearAllMocks();
  mocks.runAssessment.mockResolvedValue([]);
});

describe('quality states', () => {
  it('shows the empty inventory state', async () => {
    mocks.repositories.mockResolvedValue([]);
    render(<MemoryRouter><InventoryPage /></MemoryRouter>);
    expect(await screen.findByText(/No live repositories are loaded/i)).toBeInTheDocument();
  });

  it('shows inventory loading and error states', async () => {
    mocks.repositories.mockImplementation(() => new Promise(() => undefined));
    const { rerender } = render(<MemoryRouter><InventoryPage /></MemoryRouter>);
    expect(screen.getByText('Loading inventory...')).toBeInTheDocument();

    mocks.repositories.mockRejectedValue(new Error('Inventory unavailable'));
    rerender(<MemoryRouter key="inventory-error"><InventoryPage /></MemoryRouter>);
    expect(await screen.findByText('Inventory unavailable')).toBeInTheDocument();
  });

  it('shows the empty findings state', async () => {
    mocks.findings.mockResolvedValue([]);
    render(<FindingsPage />);
    expect(await screen.findByText(/No findings are available/i)).toBeInTheDocument();
  });

  it('shows findings loading and error states', async () => {
    mocks.findings.mockImplementation(() => new Promise(() => undefined));
    const { rerender } = render(<FindingsPage />);
    expect(screen.getByText('Loading findings...')).toBeInTheDocument();

    mocks.findings.mockRejectedValue(new Error('Findings unavailable'));
    rerender(<FindingsPage key="findings-error" />);
    expect(await screen.findByText('Findings unavailable')).toBeInTheDocument();
  });

  it('exports overview data as CSV', async () => {
    mocks.overview.mockResolvedValue({ repository_count: 1, assessed_count: 1, average_score: 90, finding_count: 0, compliance: {} });
    mocks.repositories.mockResolvedValue([{ id: 'repo-1', name: 'Repo', project_name: 'Project', default_branch: 'refs/heads/main', is_disabled: false }]);
    mocks.assessments.mockResolvedValue([{ id: 1, repository_id: 'repo-1', score: 90, grade: 'A', status: 'PASS', assessed_at: '2026-01-01', policy_count: 5 }]);
    mocks.findings.mockResolvedValue([]);

    const createObjectURL = vi.fn(() => 'blob:test');
    const revokeObjectURL = vi.fn();
    Object.defineProperty(URL, 'createObjectURL', { value: createObjectURL, configurable: true });
    Object.defineProperty(URL, 'revokeObjectURL', { value: revokeObjectURL, configurable: true });
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);

    render(<OverviewPage />);
    const exportButton = await screen.findByRole('button', { name: 'Export CSV' });
    fireEvent.click(exportButton);

    await vi.waitFor(() => expect(createObjectURL).toHaveBeenCalled());
    expect(revokeObjectURL).toHaveBeenCalledWith('blob:test');
  });
});
