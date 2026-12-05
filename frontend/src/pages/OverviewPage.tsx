import { Alert, Box, Button, Card, CardContent, Grid, Typography } from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function OverviewPage() {
  const { data, loading, error } = useApi(api.overview);
  if (loading) return <Typography>Loading overview...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;
  const cards = [['Repositories',data.repository_count],['Assessed',data.assessed_count],['Average score',data.average_score],['Findings',data.finding_count]];
  return <Box><Box display="flex" justifyContent="space-between" alignItems={{ xs: 'stretch', sm: 'center' }} flexDirection={{ xs: 'column', sm: 'row' }} gap={2} mb={3}><Box><Typography variant="h4">Governance overview</Typography><Typography color="text.secondary">Live repository posture across accessible Azure DevOps projects</Typography></Box><Button variant="contained" startIcon={<RefreshIcon/>} onClick={() => api.runAssessment().then(() => window.location.reload())}>Run assessment</Button></Box><Grid container spacing={2}>{cards.map(([label,value],index) => <Grid item xs={12} sm={6} lg={3} key={String(label)}><Card sx={{ height: '100%', borderTop: `3px solid ${['#087E8B','#D66A45','#C9851C','#3F7D63'][index]}` }}><CardContent sx={{ p: 2.5 }}><Typography color="text.secondary" sx={{ mb: 1 }}>{label}</Typography><Typography variant="h3" sx={{ fontSize: 38 }}>{value}</Typography></CardContent></Card></Grid>)}</Grid></Box>;
}
