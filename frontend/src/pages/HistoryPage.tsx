import { Alert, Box, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function HistoryPage() {
  const { data, loading, error } = useApi(api.history);
  if (loading) return <Typography>Loading history...</Typography>; if (error) return <Alert severity="error">{error}</Alert>;
  return <Box><Typography variant="h4" gutterBottom>Assessment History</Typography><Table><TableHead><TableRow><TableCell>Repository</TableCell><TableCell>Assessed</TableCell><TableCell>Score</TableCell><TableCell>Grade</TableCell><TableCell>Status</TableCell></TableRow></TableHead><TableBody>{data?.map(item => <TableRow key={item.id}><TableCell>{item.repository_id}</TableCell><TableCell>{new Date(item.assessed_at).toLocaleString()}</TableCell><TableCell>{item.score}</TableCell><TableCell>{item.grade}</TableCell><TableCell>{item.status}</TableCell></TableRow>)}</TableBody></Table></Box>;
}
