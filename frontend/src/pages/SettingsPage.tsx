import { Alert, Box, Card, CardContent, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function SettingsPage() {
  const { data, loading, error } = useApi(api.settings);
  if (loading) return <Typography>Loading settings...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;
  return <Box><Typography variant="h4" gutterBottom>Settings</Typography><Card><CardContent><Typography><strong>Mode:</strong> {data.mode}</Typography><Typography><strong>Integration:</strong> {data.integration_base_url}</Typography><Typography><strong>Timeout:</strong> {data.integration_timeout_seconds}s</Typography><Typography><strong>Database:</strong> {data.database_configured?'SQLite':'Configured'}</Typography><Alert severity="info" sx={{ mt:2 }}>V1.0 is read-only. Credentials are never stored or displayed.</Alert></CardContent></Card></Box>;
}
