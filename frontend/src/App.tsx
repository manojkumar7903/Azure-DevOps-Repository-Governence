import { Alert, AppBar, Box, Button, Chip, CircularProgress, Drawer, IconButton, List, ListItemButton, ListItemIcon, ListItemText, Toolbar, Typography, useMediaQuery, useTheme } from '@mui/material';
import MenuIcon from '@mui/icons-material/Menu';
import DashboardIcon from '@mui/icons-material/Dashboard';
import InventoryIcon from '@mui/icons-material/Inventory2';
import WarningIcon from '@mui/icons-material/WarningAmber';
import HistoryIcon from '@mui/icons-material/History';
import SettingsIcon from '@mui/icons-material/Settings';
import { useEffect, useState } from 'react';
import { Link, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import OverviewPage from './pages/OverviewPage';
import InventoryPage from './pages/InventoryPage';
import DetailsPage from './pages/DetailsPage';
import FindingsPage from './pages/FindingsPage';
import HistoryPage from './pages/HistoryPage';
import SettingsPage from './pages/SettingsPage';
import ConnectPage from './pages/ConnectPage';
import { api } from './services/api';

type AuthSession = Awaited<ReturnType<typeof api.authSession>>;

const drawerWidth = 220;
const links = [
  ['/overview','Overview',<DashboardIcon/>], ['/inventory','Inventory',<InventoryIcon/>], ['/findings','Findings',<WarningIcon/>], ['/history','History',<HistoryIcon/>], ['/settings','Settings',<SettingsIcon/>],
] as const;

export default function App() {
  const location = useLocation();
  const theme = useTheme();
  const mobile = useMediaQuery(theme.breakpoints.down('md'));
  const [open, setOpen] = useState(false);
  const [session, setSession] = useState<AuthSession>();
  const [authError, setAuthError] = useState<string>();

  useEffect(() => {
    let active = true;
    api.authSession()
      .then(value => { if (active) setSession(value); })
      .catch((error: Error) => {
        if (active) {
          setAuthError(error.message);
          setSession({ authenticated: false, sign_in_available: false });
        }
      });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    const handleExpired = () => setSession({ authenticated: false, sign_in_available: true });
    window.addEventListener('ado:auth-expired', handleExpired);
    return () => window.removeEventListener('ado:auth-expired', handleExpired);
  }, []);

  if (!session) return <Box sx={{ minHeight: '100vh', display: 'grid', placeItems: 'center' }}><CircularProgress/></Box>;
  if (!session.authenticated) return <ConnectPage signInAvailable={session.sign_in_available} error={authError}/>;

  const signOut = async () => {
    try { await api.clearSession(); } catch { /* Expiring memory remains inaccessible after cookie deletion. */ }
    try { await api.logout(); } finally { window.location.assign('/'); }
  };

  const navigation = <><Toolbar><Typography variant="subtitle1" fontWeight={750}>Governance Console</Typography></Toolbar><List sx={{ px: 1 }}>{links.map(([path,label,icon]) => <ListItemButton component={Link} to={path} key={path} selected={location.pathname.startsWith(path)} onClick={() => setOpen(false)} sx={{ mb: .5, borderRadius: 1, '&.Mui-selected': { bgcolor: '#E7F1EF', color: '#075963', '& .MuiListItemIcon-root': { color: '#087E8B' } } }}><ListItemIcon sx={{ minWidth: 40 }}>{icon}</ListItemIcon><ListItemText primary={label}/></ListItemButton>)}</List></>;

  return <Box sx={{ display: 'flex' }}>
    <AppBar position="fixed" color="inherit" sx={{ zIndex: theme => theme.zIndex.drawer + 1 }}><Toolbar><IconButton color="inherit" edge="start" onClick={() => setOpen(true)} sx={{ mr: 2, display: { md: 'none' } }}><MenuIcon/></IconButton><Typography variant="h6" sx={{ color: '#1E2927', flexGrow: 1 }}>Azure DevOps Governance</Typography><Chip size="small" label={session.demo_mode ? 'Demo data' : session.organization} color={session.demo_mode ? 'warning' : 'success'} variant="outlined" sx={{ mr: 1.5, maxWidth: 200 }}/>{!session.demo_mode && <Button color="inherit" onClick={signOut}>Sign out</Button>}</Toolbar></AppBar>
    {mobile ? <Drawer open={open} onClose={() => setOpen(false)}><Box sx={{ width: drawerWidth }}>{navigation}</Box></Drawer> : <Drawer variant="permanent" sx={{ width: drawerWidth, '& .MuiDrawer-paper': { width: drawerWidth, boxSizing: 'border-box', bgcolor: '#FBFCFA', borderRight: '1px solid #DFE5E1' } }}>{navigation}</Drawer>}
    <Box component="main" sx={{ flexGrow: 1, p: 3, minWidth: 0 }}><Toolbar/><Routes>
      <Route path="/" element={<Navigate to="/overview" replace/>}/>
      <Route path="/overview" element={<OverviewPage/>}/><Route path="/inventory" element={<InventoryPage/>}/>
      <Route path="/repositories/:id" element={<DetailsPage/>}/><Route path="/findings" element={<FindingsPage/>}/>
      <Route path="/history" element={<HistoryPage/>}/><Route path="/settings" element={<SettingsPage/>}/>
    </Routes></Box>
  </Box>;
}
