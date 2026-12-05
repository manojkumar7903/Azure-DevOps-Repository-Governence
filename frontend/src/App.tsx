import { AppBar, Box, Drawer, List, ListItemButton, ListItemIcon, ListItemText, Toolbar, Typography } from '@mui/material';
import DashboardIcon from '@mui/icons-material/Dashboard';
import InventoryIcon from '@mui/icons-material/Inventory2';
import WarningIcon from '@mui/icons-material/WarningAmber';
import HistoryIcon from '@mui/icons-material/History';
import SettingsIcon from '@mui/icons-material/Settings';
import { Link, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import OverviewPage from './pages/OverviewPage';
import InventoryPage from './pages/InventoryPage';
import DetailsPage from './pages/DetailsPage';
import FindingsPage from './pages/FindingsPage';
import HistoryPage from './pages/HistoryPage';
import SettingsPage from './pages/SettingsPage';

const drawerWidth = 220;
const links = [
  ['/overview','Overview',<DashboardIcon/>], ['/inventory','Inventory',<InventoryIcon/>], ['/findings','Findings',<WarningIcon/>], ['/history','History',<HistoryIcon/>], ['/settings','Settings',<SettingsIcon/>],
] as const;

export default function App() {
  const location = useLocation();
  return <Box sx={{ display: 'flex' }}>
    <AppBar position="fixed" sx={{ zIndex: theme => theme.zIndex.drawer + 1 }}><Toolbar><Typography variant="h6">Repository Governance</Typography></Toolbar></AppBar>
    <Drawer variant="permanent" sx={{ width: drawerWidth, '& .MuiDrawer-paper': { width: drawerWidth, boxSizing: 'border-box' } }}>
      <Toolbar/><List>{links.map(([path,label,icon]) => <ListItemButton component={Link} to={path} key={path} selected={location.pathname.startsWith(path)}><ListItemIcon>{icon}</ListItemIcon><ListItemText primary={label}/></ListItemButton>)}</List>
    </Drawer>
    <Box component="main" sx={{ flexGrow: 1, p: 3, minWidth: 0 }}><Toolbar/><Routes>
      <Route path="/" element={<Navigate to="/overview" replace/>}/>
      <Route path="/overview" element={<OverviewPage/>}/><Route path="/inventory" element={<InventoryPage/>}/>
      <Route path="/repositories/:id" element={<DetailsPage/>}/><Route path="/findings" element={<FindingsPage/>}/>
      <Route path="/history" element={<HistoryPage/>}/><Route path="/settings" element={<SettingsPage/>}/>
    </Routes></Box>
  </Box>;
}
