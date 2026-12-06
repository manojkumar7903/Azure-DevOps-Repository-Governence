import { Alert, Box, Button, Card, CardContent, Chip, Grid, LinearProgress, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import DownloadIcon from '@mui/icons-material/Download';
import HubOutlinedIcon from '@mui/icons-material/HubOutlined';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';

export default function OverviewPage() {
  const { data, loading, error } = useApi(api.overview);
  const repositories = useApi(api.repositories);
  const findings = useApi(api.findings);
  if (loading) return <Typography>Loading overview...</Typography>; if (error) return <Alert severity="error">{error}</Alert>; if (!data) return null;

  const exportCsv = async () => {
    const [liveRepositories, liveAssessments] = await Promise.all([api.repositories(), api.assessments()]);
    const latest = new Map(liveAssessments.map(item => [item.repository_id, item]) || []);
    const escape = (value: unknown) => `"${String(value ?? '').replace(/"/g, '""')}"`;
    const rows = liveRepositories.map(repo => {
      const assessment = latest.get(repo.id);
      return [repo.name, repo.project_name, (repo.default_branch || '').replace('refs/heads/', ''), assessment?.score ?? '', assessment?.status ?? 'NOT_ASSESSED', assessment?.assessed_at ?? ''];
    });
    const csv = [['Repository','Project','Default Branch','Governance Score','Assessment Status','Assessed At'], ...rows].map(row => row.map(escape).join(',')).join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8;' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `repository-governance-${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  const projectNames = [...new Set(repositories.data?.map(repo => repo.project_name).filter(Boolean) || [])];
  const cards = [['Repositories',data.repository_count],['Assessed',data.assessed_count],['Average score',data.average_score],['Findings',data.finding_count]];
  return <Box><Box mb={2}><Card sx={{ maxWidth: 420, borderLeft: '4px solid #087E8B' }}><CardContent sx={{ display: 'flex', alignItems: 'center', gap: 1.5, py: '12px !important' }}><Box sx={{ width: 42, height: 42, borderRadius: 1, bgcolor: '#087E8B', color: '#fff', display: 'grid', placeItems: 'center' }}><HubOutlinedIcon/></Box><Box><Typography variant="subtitle1" fontWeight={750}>Azure DevOps</Typography><Typography variant="body2" color="text.secondary">Repository governance workspace</Typography></Box></CardContent></Card></Box><Box display="flex" justifyContent="space-between" alignItems={{ xs: 'stretch', sm: 'center' }} flexDirection={{ xs: 'column', sm: 'row' }} gap={2} mb={3}><Box><Typography variant="h4">Governance overview</Typography><Typography color="text.secondary">Live repository posture across accessible Azure DevOps projects</Typography></Box><Box display="flex" gap={1} flexWrap="wrap"><Button variant="outlined" startIcon={<DownloadIcon/>} onClick={exportCsv}>Export CSV</Button><Button variant="contained" startIcon={<RefreshIcon/>} onClick={() => api.runAssessment().then(() => window.location.reload())}>Run assessment</Button></Box></Box><Grid container spacing={2}>{cards.map(([label,value],index) => <Grid item xs={12} sm={6} lg={3} key={String(label)}><Card sx={{ height: '100%', borderTop: `3px solid ${['#087E8B','#D66A45','#C9851C','#3F7D63'][index]}` }}><CardContent sx={{ p: 2.5 }}><Typography color="text.secondary" sx={{ mb: 1 }}>{label}</Typography><Typography variant="h3" sx={{ fontSize: 38 }}>{value}</Typography></CardContent></Card></Grid>)}</Grid><Grid container spacing={2} mt={0.25}><Grid item xs={12} md={7}><Card sx={{ height: '100%' }}><CardContent sx={{ p: 2.5 }}><Box display="flex" justifyContent="space-between" alignItems="center" mb={2}><Typography variant="h6">Current findings</Typography><Chip size="small" label={`${findings.data?.length || 0} open`} color={findings.data?.length ? 'warning':'success'} variant="outlined"/></Box>{findings.data?.length ? <Table size="small"><TableHead><TableRow><TableCell>Repository</TableCell><TableCell>Severity</TableCell><TableCell>Finding</TableCell></TableRow></TableHead><TableBody>{findings.data.slice(0, 5).map(finding => <TableRow key={finding.id}><TableCell><strong>{finding.repository_name || finding.repository_id}</strong></TableCell><TableCell><Chip size="small" label={finding.severity.toUpperCase()} color={finding.severity === 'critical'||finding.severity === 'high'?'error':'warning'} variant="outlined"/></TableCell><TableCell>{finding.title}</TableCell></TableRow>)}</TableBody></Table> : <Alert severity="success">No unresolved findings from the latest assessment.</Alert>}</CardContent></Card></Grid><Grid item xs={12} md={5}><Card sx={{ height: '100%' }}><CardContent sx={{ p: 2.5 }}><Typography variant="h6" mb={2}>Coverage summary</Typography><Box display="flex" justifyContent="space-between" mb={1}><Typography color="text.secondary">Accessible projects</Typography><strong>{projectNames.length}</strong></Box><LinearProgress variant="determinate" value={data.repository_count ? Math.min(100, (data.assessed_count / data.repository_count) * 100) : 0} sx={{ height: 8, borderRadius: 4, mb: 2 }}/><Box display="flex" justifyContent="space-between"><Typography color="text.secondary">Repository coverage</Typography><strong>{data.repository_count ? Math.round((data.assessed_count / data.repository_count) * 100) : 0}%</strong></Box><Typography variant="body2" color="text.secondary" mt={2}>CSV exports include repository, project, branch, score, status, and assessment timestamp.</Typography></CardContent></Card></Grid></Grid></Box>;
}
