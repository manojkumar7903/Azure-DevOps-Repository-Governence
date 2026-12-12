import { Alert, Box, Button, Card, CardContent, Chip, Grid, Typography } from '@mui/material';
import { useParams } from 'react-router-dom';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function DetailsPage() {
  const { id } = useParams(); const repo = useApi(() => api.repository(id || '')); const assessment = useApi(() => api.assessment(id || ''));
  const error = repo.error || assessment.error;
  if (repo.loading || assessment.loading) return <Typography>Loading repository...</Typography>; if (error) return <Alert severity="error">{error}</Alert>;
  if (!repo.data || !assessment.data) return null;
  return <Box><Box mb={3}><Typography variant="h4">{repo.data.name}</Typography><Typography color="text.secondary">{repo.data.project_name}</Typography></Box><Grid container spacing={2}><Grid item xs={12} md={4}><Card sx={{ height: '100%' }}><CardContent><Typography color="text.secondary">Project</Typography><Typography variant="h6">{repo.data.project_name}</Typography><Typography mt={3} color="text.secondary">Default branch</Typography><Chip label={(repo.data.default_branch || '-').replace('refs/heads/', '')} variant="outlined" sx={{ mt: 1 }}/></CardContent></Card></Grid><Grid item xs={12} md={8}><Card sx={{ height: '100%' }}><CardContent><Box display="flex" alignItems="center" gap={2}><Typography variant="h3">{assessment.data.score}</Typography><Chip label={assessment.data.grade} color={assessment.data.score >= 75 ? 'success':'warning'} variant="outlined"/></Box><Typography mt={1}>Status: <strong>{assessment.data.status}</strong></Typography><Typography>Policies evaluated: {assessment.data.policy_count}</Typography>{repo.data.web_url && <Button href={repo.data.web_url} target="_blank" rel="noopener noreferrer" variant="outlined" sx={{ mt:2 }}>Open in Azure DevOps</Button>}</CardContent></Card></Grid></Grid></Box>;
}
