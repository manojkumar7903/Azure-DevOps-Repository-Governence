import { Alert, Box, Chip, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function HistoryPage() {
  const { data, loading, error } = useApi(api.history);
  const repositories = useApi(api.repositories);
  if (loading || repositories.loading) return <Typography>Loading history...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (repositories.error) return <Alert severity="error">{repositories.error}</Alert>; if (!data?.length) return <Box><Typography variant="h4" mb={1}>Assessment history</Typography><Alert severity="info">No assessment history is available yet.</Alert></Box>;
  const names = new Map(repositories.data?.map(repo => [repo.id, repo.name]) || []);
  return <Box><Box mb={3}><Typography variant="h4">Assessment history</Typography><Typography color="text.secondary">Chronological governance assessment records</Typography></Box><Box sx={{ border: '1px solid #E1E6E3', borderRadius: 1, overflow: 'hidden' }}><Table><TableHead><TableRow><TableCell>Repository</TableCell><TableCell>Assessed</TableCell><TableCell>Score</TableCell><TableCell>Grade</TableCell><TableCell>Status</TableCell></TableRow></TableHead><TableBody>{data?.map(item => <TableRow key={item.id} hover><TableCell><strong>{names.get(item.repository_id) || item.repository_id}</strong></TableCell><TableCell>{new Date(item.assessed_at).toLocaleString()}</TableCell><TableCell><strong>{item.score}</strong></TableCell><TableCell><Chip size="small" label={item.grade} variant="outlined"/></TableCell><TableCell><Chip size="small" label={item.status} color={item.status === 'PASS' ? 'success' : item.status === 'FAIL' ? 'error' : 'warning'} variant="outlined"/></TableCell></TableRow>)}</TableBody></Table></Box></Box>;
}
