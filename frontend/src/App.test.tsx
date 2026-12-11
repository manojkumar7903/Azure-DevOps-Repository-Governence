import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import App from './App';

const authSession = vi.fn();
vi.mock('./services/api', () => ({ api: { authSession, logout: vi.fn(), overview: vi.fn().mockResolvedValue({repository_count:4,assessed_count:0,average_score:0,finding_count:0,compliance:{}}), repositories: vi.fn().mockResolvedValue([]), repository: vi.fn(), assessment: vi.fn(), findings: vi.fn().mockResolvedValue([]), history: vi.fn().mockResolvedValue([]), assessments: vi.fn().mockResolvedValue([]), runAssessment: vi.fn().mockResolvedValue([]), settings: vi.fn().mockResolvedValue({app_name:'test',organization:'Demo',storage:'ephemeral',mode:'read-only',identity_provider:'Local demo',integration_timeout_seconds:10}) } }));

describe('dashboard', () => {
  it('renders overview navigation', async () => { render(<MemoryRouter initialEntries={['/overview']}><App/></MemoryRouter>); expect(await screen.findByText('Overview')).toBeInTheDocument(); expect(screen.getByText('Azure DevOps Repository Governance')).toBeInTheDocument(); });
    it('renders overview navigation for the local demo session', async () => {
      authSession.mockResolvedValue({ authenticated: true, sign_in_available: false, demo_mode: true, organization: 'Sample data' });
      render(<MemoryRouter initialEntries={['/overview']}><App/></MemoryRouter>);
      expect(await screen.findByText('Overview')).toBeInTheDocument();
      expect(screen.getByText('Demo data')).toBeInTheDocument();
    });

    it('shows the organization connector without an authenticated session', async () => {
      authSession.mockResolvedValue({ authenticated: false, sign_in_available: true });
      render(<MemoryRouter><App/></MemoryRouter>);
      expect(await screen.findByText('Connect your organization')).toBeInTheDocument();
      expect(screen.getByLabelText('Azure DevOps organization')).toBeInTheDocument();
    });
});
