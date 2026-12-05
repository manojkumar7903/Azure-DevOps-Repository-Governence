import { Alert, Box, Chip, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function FindingsPage() {
  const { data, loading, error } = useApi(api.findings);
  if (loading) return <Typography>Loading findings...</Typography>; if (error) return <Alert severity="error">{error}</Alert>;
  return <Box><Typography variant="h4" gutterBottom>Findings</Typography><Table><TableHead><TableRow><TableCell>Repository</TableCell><TableCell>Severity</TableCell><TableCell>Finding</TableCell><TableCell>Recommendation</TableCell></TableRow></TableHead><TableBody>{data?.map(finding => <TableRow key={finding.id}><TableCell>{finding.repository_id || '-'}</TableCell><TableCell><Chip size="small" label={finding.severity} color={finding.severity === 'high'?'error':finding.severity === 'medium'?'warning':'default'}/></TableCell><TableCell><strong>{finding.title}</strong><br/>{finding.description}</TableCell><TableCell>{finding.recommendation}</TableCell></TableRow>)}</TableBody></Table></Box>;
}
