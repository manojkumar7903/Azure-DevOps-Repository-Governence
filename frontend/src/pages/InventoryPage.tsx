import { Alert, Box, Chip, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function InventoryPage() {
  const navigate = useNavigate(); const { data, loading, error } = useApi(api.repositories);
  if (loading) return <Typography>Loading inventory...</Typography>; if (error) return <Alert severity="error">{error}</Alert>;
  return <Box><Typography variant="h4" gutterBottom>Repository Inventory</Typography><Table><TableHead><TableRow><TableCell>Name</TableCell><TableCell>Project</TableCell><TableCell>Default branch</TableCell><TableCell>Status</TableCell></TableRow></TableHead><TableBody>{data?.map(repo => <TableRow hover key={repo.id} sx={{ cursor:'pointer' }} onClick={() => navigate(`/repositories/${repo.id}`)}><TableCell>{repo.name}</TableCell><TableCell>{repo.project_name}</TableCell><TableCell>{repo.default_branch || '-'}</TableCell><TableCell><Chip size="small" label={repo.is_disabled?'Disabled':'Enabled'} color={repo.is_disabled?'default':'success'}/></TableCell></TableRow>)}</TableBody></Table></Box>;
}
