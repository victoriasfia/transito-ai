import { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  FormControl,
  FormControlLabel,
  IconButton,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Switch,
  Typography,
} from '@mui/material';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import DeleteSweepOutlinedIcon from '@mui/icons-material/DeleteSweepOutlined';
import ApiRoundedIcon from '@mui/icons-material/ApiRounded';
import { API_CONFIG } from '../../services/chatService';

export default function SettingsDialog({
  open,
  onClose,
  settings,
  onUpdateSettings,
  conversationsCount,
  onClearAllConversations,
}) {
  const [confirmClear, setConfirmClear] = useState(false);

  const handleClose = () => {
    setConfirmClear(false);
    onClose();
  };

  const handleClearConfirmed = () => {
    onClearAllConversations();
    setConfirmClear(false);
    onClose();
  };

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle
        sx={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          fontWeight: 700,
          pb: 1.5,
        }}
      >
        Configurações do Assistente
        <IconButton onClick={handleClose} size="small" aria-label="Fechar configurações">
          <CloseRoundedIcon />
        </IconButton>
      </DialogTitle>

      <Divider />

      <DialogContent sx={{ py: 2.5 }}>
        <Stack spacing={3}>
          {/* Estilo de resposta */}
          <Box>
            <Typography variant="subtitle2" sx={{ mb: 1, color: 'text.primary' }}>
              Formato das respostas jurídicas
            </Typography>
            <FormControl fullWidth size="small">
              <InputLabel id="response-style-label">Nível de detalhamento</InputLabel>
              <Select
                labelId="response-style-label"
                label="Nível de detalhamento"
                value={settings.responseStyle || 'detailed'}
                onChange={(e) =>
                  onUpdateSettings({ responseStyle: e.target.value })
                }
              >
                <MenuItem value="detailed">
                  Detalhado (Artigos, tabelas comparativas e observações)
                </MenuItem>
                <MenuItem value="concise">
                  Objetivo (Síntese direta da norma e penalidade)
                </MenuItem>
              </Select>
            </FormControl>
          </Box>

          {/* Preferências de interface */}
          <Box>
            <Typography variant="subtitle2" sx={{ mb: 0.5, color: 'text.primary' }}>
              Preferências de interação
            </Typography>
            <Stack spacing={0.5}>
              <FormControlLabel
                control={
                  <Switch
                    color="primary"
                    checked={Boolean(settings.showSourcesByDefault)}
                    onChange={(e) =>
                      onUpdateSettings({ showSourcesByDefault: e.target.checked })
                    }
                  />
                }
                label={
                  <Typography variant="body2">
                    Exibir fontes e referências legais expandidas nas respostas
                  </Typography>
                }
              />

              <FormControlLabel
                control={
                  <Switch
                    color="primary"
                    checked={Boolean(settings.enterToSend)}
                    onChange={(e) =>
                      onUpdateSettings({ enterToSend: e.target.checked })
                    }
                  />
                }
                label={
                  <Typography variant="body2">
                    Enviar mensagem ao pressionar Enter (Shift + Enter para nova linha)
                  </Typography>
                }
              />
            </Stack>
          </Box>

          <Divider />

          {/* Status de preparação para FastAPI */}
          <Box>
            <Stack direction="row" spacing={1} sx={{ alignItems: 'center', mb: 1 }}>
              <ApiRoundedIcon color="primary" fontSize="small" />
              <Typography variant="subtitle2">
                Camada de Serviço (Preparada para FastAPI)
              </Typography>
            </Stack>
            <Alert
              severity="info"
              variant="outlined"
              sx={{
                borderRadius: 2.5,
                bgcolor: '#f8fafc',
                '& .MuiAlert-message': { fontSize: '0.82rem' },
              }}
            >
              Modo ativo:{' '}
              <strong>
                {API_CONFIG.useMock
                  ? 'Respostas Simuladas Localmente (CTB)'
                  : 'Conectado à API FastAPI'}
              </strong>
              <br />
              Endpoint configurado: <code>{API_CONFIG.baseUrl}</code>
            </Alert>
          </Box>

          <Divider />

          {/* Armazenamento local */}
          <Box>
            <Typography variant="subtitle2" sx={{ mb: 0.5 }}>
              Histórico local (localStorage)
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
              Você possui <strong>{conversationsCount}</strong>{' '}
              {conversationsCount === 1 ? 'conversa salva' : 'conversas salvas'} neste
              navegador.
            </Typography>

            {!confirmClear ? (
              <Button
                variant="outlined"
                color="error"
                size="small"
                startIcon={<DeleteSweepOutlinedIcon />}
                disabled={conversationsCount === 0}
                onClick={() => setConfirmClear(true)}
              >
                Limpar todo o histórico
              </Button>
            ) : (
              <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
                <Button
                  variant="contained"
                  color="error"
                  size="small"
                  onClick={handleClearConfirmed}
                >
                  Confirmar exclusão total
                </Button>
                <Button
                  variant="text"
                  color="secondary"
                  size="small"
                  onClick={() => setConfirmClear(false)}
                >
                  Cancelar
                </Button>
              </Stack>
            )}
          </Box>
        </Stack>
      </DialogContent>

      <Divider />

      <DialogActions sx={{ px: 3, py: 2 }}>
        <Button variant="contained" onClick={handleClose}>
          Concluir
        </Button>
      </DialogActions>
    </Dialog>
  );
}
