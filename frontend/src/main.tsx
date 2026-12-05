import React from 'react';
import ReactDOM from 'react-dom/client';
import { CssBaseline, ThemeProvider, createTheme } from '@mui/material';
import { BrowserRouter } from 'react-router-dom';
import App from './App';

const theme = createTheme({
  palette: {
    primary: { main: '#087E8B', dark: '#075963', contrastText: '#ffffff' },
    secondary: { main: '#D66A45' },
    error: { main: '#C43D42' },
    warning: { main: '#C9851C' },
    success: { main: '#3F7D63' },
    background: { default: '#F4F5F1', paper: '#FFFFFF' },
    text: { primary: '#1E2927', secondary: '#66736F' },
  },
  shape: { borderRadius: 6 },
  typography: { fontFamily: '"Aptos", "Segoe UI", sans-serif', h4: { fontWeight: 730 }, h5: { fontWeight: 720 }, h6: { fontWeight: 700 } },
  components: { MuiAppBar: { styleOverrides: { root: { boxShadow: 'none', borderBottom: '1px solid #DFE5E1' } } }, MuiCard: { styleOverrides: { root: { boxShadow: '0 5px 18px rgba(30,41,39,0.06)', border: '1px solid #E3E8E5' } } }, MuiTableHead: { styleOverrides: { root: { '& .MuiTableCell-head': { backgroundColor: '#EEF2EF', color: '#4E5D59', fontWeight: 700 } } } } },
});

ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><ThemeProvider theme={theme}><CssBaseline/><BrowserRouter><App/></BrowserRouter></ThemeProvider></React.StrictMode>);
