import { Alert, Box, Card, CardContent, Chip, Divider, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function SettingsPage() {
  const { data, loading, error } = useApi(api.settings);
  if (loading) return <Typography>Loading settings...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;
  return <Box><Box mb={3}><Typography variant="h4">Settings</Typography><Typography color="text.secondary">Runtime and privacy controls</Typography></Box><Card><CardContent sx={{ p: 3 }}><Box display="flex" justifyContent="space-between" alignItems="center"><Typography variant="h6">Session configuration</Typography><Chip label="Read-only" color="success" variant="outlined"/></Box><Divider sx={{ my: 2 }}/><Box display="grid" gap={1.5}><Typography><strong>Identity:</strong> Microsoft Entra ID</Typography><Typography><strong>Organization:</strong> {data.organization}</Typography><Typography><strong>Storage:</strong> Session-only memory</Typography><Typography><strong>Retention:</strong> Data is cleared when your session expires or the service restarts</Typography></Box><Alert severity="info" sx={{ mt:3 }}>No PAT is collected. Repository inventory, findings, and history are not written to a database.</Alert></CardContent></Card></Box>;
}
