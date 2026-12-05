import { Alert, Box, Card, CardContent, Chip, Divider, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function SettingsPage() {
  const { data, loading, error } = useApi(api.settings);
  if (loading) return <Typography>Loading settings...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;
  return <Box><Box mb={3}><Typography variant="h4">Settings</Typography><Typography color="text.secondary">Runtime and security configuration</Typography></Box><Card><CardContent sx={{ p: 3 }}><Box display="flex" justifyContent="space-between" alignItems="center"><Typography variant="h6">Dashboard configuration</Typography><Chip label="Read-only" color="success" variant="outlined"/></Box><Divider sx={{ my: 2 }}/><Box display="grid" gap={1.5}><Typography><strong>Integration:</strong> {data.integration_base_url}</Typography><Typography><strong>Request timeout:</strong> {data.integration_timeout_seconds}s</Typography><Typography><strong>Database:</strong> {data.database_configured?'SQLite':'Configured'}</Typography><Typography><strong>Operating mode:</strong> Azure or explicit mock test mode</Typography></Box><Alert severity="info" sx={{ mt:3 }}>Azure data appears only after a valid PAT and organization are configured. Credentials are not stored or displayed by the dashboard.</Alert></CardContent></Card></Box>;
}
