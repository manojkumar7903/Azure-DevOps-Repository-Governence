import { Alert, Box, Card, CardContent, Grid, Typography } from '@mui/material';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function OverviewPage() {
  const { data, loading, error } = useApi(api.overview);
  if (loading) return <Typography>Loading overview...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;
  const cards = [['Repositories',data.repository_count],['Assessed',data.assessed_count],['Average score',data.average_score],['Findings',data.finding_count]];
  return <Box><Typography variant="h4" gutterBottom>Overview</Typography><Grid container spacing={2}>{cards.map(([label,value]) => <Grid item xs={12} sm={6} md={3} key={String(label)}><Card><CardContent><Typography color="text.secondary">{label}</Typography><Typography variant="h4">{value}</Typography></CardContent></Card></Grid>)}</Grid></Box>;
}
