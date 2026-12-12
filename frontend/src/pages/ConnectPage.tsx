import { useState, type FormEvent } from 'react';
import { Alert, Box, Button, Card, CardContent, Container, Dialog, DialogContent, DialogTitle, Divider, Link, Stack, TextField, Typography } from '@mui/material';
import HubOutlinedIcon from '@mui/icons-material/HubOutlined';
import DomainOutlinedIcon from '@mui/icons-material/DomainOutlined';
import LockOutlinedIcon from '@mui/icons-material/LockOutlined';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';

interface ConnectPageProps {
  signInAvailable: boolean;
  error?: string;
}

export default function ConnectPage({ signInAvailable, error }: ConnectPageProps) {
  const [organization, setOrganization] = useState('');
  const [validationError, setValidationError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [privacyOpen, setPrivacyOpen] = useState(false);

  const connect = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const value = organization.trim();
    if (!/^[A-Za-z0-9][A-Za-z0-9-]{0,62}$/.test(value)) {
      setValidationError('Enter your Azure DevOps organization name, such as contoso.');
      return;
    }
    setValidationError('');
    setSubmitting(true);
    window.location.assign(`/auth/login?organization=${encodeURIComponent(value)}`);
  };

  return <Box sx={{ minHeight: '100vh', display: 'grid', alignItems: 'center', py: { xs: 3, md: 6 }, background: 'linear-gradient(135deg, #F2F6F4 0%, #E8F0EE 58%, #F7F1E9 100%)' }}>
    <Container maxWidth="lg">
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: 'minmax(0, .95fr) minmax(390px, .75fr)' }, gap: { xs: 3, md: 8 }, alignItems: 'center' }}>
        <Box sx={{ maxWidth: 620 }}>
          <Stack direction="row" spacing={1.5} alignItems="center" mb={5}>
            <Box sx={{ width: 46, height: 46, borderRadius: 1.5, display: 'grid', placeItems: 'center', bgcolor: '#087E8B', color: '#fff' }}><HubOutlinedIcon/></Box>
            <Typography variant="h6" fontWeight={760}>RepoSignal</Typography>
          </Stack>
          <Typography variant="overline" sx={{ color: '#087E8B', fontWeight: 750 }}>AZURE DEVOPS GOVERNANCE</Typography>
          <Typography variant="h2" sx={{ mt: 1, mb: 2, maxWidth: 580, fontSize: { xs: 38, sm: 48, md: 56 }, lineHeight: 1.06, fontWeight: 760 }}>A clear view of your repository safeguards.</Typography>
          <Typography variant="h6" sx={{ color: 'text.secondary', fontWeight: 400, maxWidth: 570, lineHeight: 1.6 }}>Review branch policies, spot gaps, and understand governance posture across the projects you can access.</Typography>
          <Stack direction="row" spacing={3} flexWrap="wrap" useFlexGap mt={4}>
            <Stack direction="row" spacing={1} alignItems="center"><LockOutlinedIcon fontSize="small" color="success"/><Typography variant="body2">Read-only access</Typography></Stack>
            <Stack direction="row" spacing={1} alignItems="center"><DomainOutlinedIcon fontSize="small" color="primary"/><Typography variant="body2">Your organization scope</Typography></Stack>
          </Stack>
        </Box>

        <Card sx={{ maxWidth: 480, width: '100%', justifySelf: { xs: 'stretch', md: 'end' }, borderRadius: 2, boxShadow: '0 20px 55px rgba(27,54,49,.12)' }}>
          <CardContent sx={{ p: { xs: 2.5, sm: 4 } }}>
            <Typography variant="h5" mb={.75}>Connect your organization</Typography>
            <Typography color="text.secondary" mb={3}>Continue securely with your Microsoft work account.</Typography>
            {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
            {!signInAvailable && <Alert severity="warning" sx={{ mb: 2 }}>Sign-in is not configured for this deployment. The app owner must register the Entra application and configure its callback URL.</Alert>}
            <Box component="form" onSubmit={connect}>
              <TextField fullWidth label="Azure DevOps organization" placeholder="contoso" value={organization} onChange={event => setOrganization(event.target.value)} error={Boolean(validationError)} helperText={validationError || 'Enter the name from dev.azure.com/your-organization'} autoComplete="organization" autoFocus/>
              <Button fullWidth type="submit" variant="contained" size="large" endIcon={<ArrowForwardIcon/>} disabled={!signInAvailable || submitting} sx={{ mt: 2.5, py: 1.35 }}>Continue with Microsoft</Button>
            </Box>
            <Divider sx={{ my: 3 }}/>
            <Stack direction="row" spacing={1.25} alignItems="flex-start">
              <LockOutlinedIcon sx={{ color: '#3F7D63', mt: .25 }} fontSize="small"/>
              <Typography variant="body2" color="text.secondary">No PAT is requested. Repository and assessment data stay in short-lived session memory and are cleared when the session expires.</Typography>
            </Stack>
            <Typography variant="caption" display="block" color="text.secondary" mt={2}>Access is limited to the organization you enter and the permissions granted by your account.</Typography>
            <Button variant="text" size="small" onClick={() => setPrivacyOpen(true)} sx={{ mt: 1, px: 0 }}>Data &amp; privacy</Button>
          </CardContent>
        </Card>
      </Box>
      <Dialog open={privacyOpen} onClose={() => setPrivacyOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>How this dashboard handles your data</DialogTitle>
        <DialogContent>
          <Stack spacing={2}>
            <Typography><strong>Access:</strong> Microsoft Entra delegates your existing read-only Azure DevOps access. We do not ask for or store a PAT.</Typography>
            <Typography><strong>Token:</strong> An access token stays in Integration Service memory and is never sent to frontend JavaScript.</Typography>
            <Typography><strong>Repository data:</strong> Inventory, findings, and assessment history are kept in temporary server memory for your session; they are not written to a database.</Typography>
            <Typography><strong>Retention:</strong> Session data is cleared on sign-out, expiry, or service restart.</Typography>
            <Typography><strong>Actions:</strong> The app reads governance settings only. It cannot change repositories, policies, permissions, branches, or pull requests.</Typography>
          </Stack>
        </DialogContent>
      </Dialog>
    </Container>
  </Box>;
}
