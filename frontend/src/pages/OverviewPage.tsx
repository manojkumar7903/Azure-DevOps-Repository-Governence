import { Alert, Box, Button, Card, CardContent, Grid, Typography } from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function OverviewPage() {
  const { data, loading, error } = useApi(api.overview);
  if (loading) return <Typography>Loading overview...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;
  const cards = [['Repositories',data.repository_count],['Assessed',data.assessed_count],['Average score',data.average_score],['Findings',data.finding_count]];
  return <Box><Box display="flex" justifyContent="space-between" alignItems="center" mb={2}><Box><Typography variant="h4">Governance overview</Typography><Typography color="text.secondary">Live repository posture across accessible projects</Typography></Box><Button variant="contained" startIcon={<RefreshIcon/>} onClick={() => api.runAssessment().then(() => window.location.reload())}>Refresh assessment</Button></Box><Grid container spacing={2}>{cards.map(([label,value]) => <Grid item xs={12} sm={6} md={3} key={String(label)}><Card sx={{ borderTop: '3px solid #087E8B' }}><CardContent><Typography color="text.secondary" sx={{ mb:1 }}>{label}</Typography><Typography variant="h4">{value}</Typography></CardContent></Card></Grid>)}</Grid></Box>;
}
