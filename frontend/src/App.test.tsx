import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import App from './App';

vi.mock('./services/api', () => ({ api: { overview: vi.fn().mockResolvedValue({repository_count:4,assessed_count:0,average_score:0,finding_count:0,compliance:{}}), repositories: vi.fn().mockResolvedValue([]), repository: vi.fn(), assessment: vi.fn(), findings: vi.fn().mockResolvedValue([]), history: vi.fn().mockResolvedValue([]), settings: vi.fn().mockResolvedValue({app_name:'test',integration_base_url:'http://integration:8002',integration_timeout_seconds:10,database_configured:true,mode:'read-only'}) } }));

describe('dashboard', () => {
  it('renders overview navigation', async () => { render(<MemoryRouter initialEntries={['/overview']}><App/></MemoryRouter>); expect(await screen.findByText('Overview')).toBeInTheDocument(); expect(screen.getByText('Azure DevOps Repository Governance')).toBeInTheDocument(); });
});
