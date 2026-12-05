import { Alert, Box, Button, Chip, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function InventoryPage() {
  const navigate = useNavigate(); const { data, loading, error } = useApi(api.repositories);
  if (loading) return <Typography>Loading inventory...</Typography>; if (error) return <Alert severity="error">{error}</Alert>;
  return <Box><Box display="flex" justifyContent="space-between" alignItems={{ xs: 'stretch', sm: 'center' }} flexDirection={{ xs: 'column', sm: 'row' }} gap={2} mb={3}><Box><Typography variant="h4">Repository inventory</Typography><Typography color="text.secondary">Accessible Azure DevOps projects and repositories</Typography></Box><Button variant="outlined" startIcon={<RefreshIcon/>} onClick={() => api.runAssessment().then(() => window.location.reload())}>Refresh</Button></Box>{!data?.length ? <Alert severity="info">No live repositories are loaded. Enter Azure DevOps credentials and run an assessment.</Alert> : <TableContainer sx={{ border: '1px solid #E1E6E3', borderRadius: 1 }}><Table size="medium"><TableHead><TableRow><TableCell>Name</TableCell><TableCell>Project</TableCell><TableCell>Default branch</TableCell><TableCell>Status</TableCell></TableRow></TableHead><TableBody>{data.map(repo => <TableRow hover key={repo.id} sx={{ cursor:'pointer' }} onClick={() => navigate(`/repositories/${repo.id}`)}><TableCell><strong>{repo.name}</strong></TableCell><TableCell>{repo.project_name}</TableCell><TableCell><Chip size="small" label={(repo.default_branch || '-').replace('refs/heads/', '')} variant="outlined"/></TableCell><TableCell><Chip size="small" label={repo.is_disabled?'Disabled':'Enabled'} color={repo.is_disabled?'default':'success'} variant="outlined"/></TableCell></TableRow>)}</TableBody></Table></TableContainer>}</Box>;
}
