import { useState } from 'react';
import {
  Box,
  CircularProgress,
  IconButton,
  Paper,
  Stack,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material';
import SendRoundedIcon from '@mui/icons-material/SendRounded';

export default function MessageInput({
  onSendMessage,
  isLoading,
  enterToSend = true,
}) {
  const [text, setText] = useState('');

  const canSend = text.trim().length > 0 && !isLoading;

  const handleSubmit = (event) => {
    if (event) event.preventDefault();
    if (!canSend) return;
    onSendMessage(text);
    setText('');
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey && enterToSend) {
      event.preventDefault();
      handleSubmit();
    }
  };

  return (
    <Box
      component="footer"
      sx={{
        px: { xs: 1.5, sm: 3, md: 4 },
        pt: 1.25,
        pb: { xs: 1.5, sm: 2.25 },
        bgcolor: 'background.default',
        borderTop: '1px solid',
        borderColor: 'rgba(226, 232, 240, 0.85)',
      }}
    >
      <Box sx={{ maxWidth: 860, mx: 'auto' }}>
        <Paper
          component="form"
          onSubmit={handleSubmit}
          elevation={0}
          sx={{
            display: 'flex',
            alignItems: 'flex-end',
            gap: 1,
            px: 2,
            py: 1,
            borderRadius: 3.5,
            bgcolor: '#ffffff',
            border: '1.5px solid',
            borderColor: '#cbd5e1',
            boxShadow: '0 4px 16px rgba(15, 23, 42, 0.05)',
            transition: 'border-color 0.16s ease, box-shadow 0.16s ease',
            '&:focus-within': {
              borderColor: 'primary.main',
              boxShadow: '0 4px 20px rgba(29, 78, 216, 0.12)',
            },
          }}
        >
          <TextField
            fullWidth
            multiline
            maxRows={6}
            variant="standard"
            placeholder={
              isLoading
                ? 'Aguarde a resposta do assistente...'
                : 'Pergunte sobre artigos do CTB, multas, CNH ou recursos...'
            }
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={handleKeyDown}
            slotProps={{
              input: {
                disableUnderline: true,
                'aria-label': 'Mensagem para o assistente de trânsito',
                sx: {
                  fontSize: '0.95rem',
                  lineHeight: 1.55,
                  py: 0.65,
                  color: 'text.primary',
                },
              },
            }}
          />

          <Tooltip
            title={
              isLoading
                ? 'Processando resposta...'
                : canSend
                ? 'Enviar mensagem (Enter)'
                : 'Digite uma pergunta'
            }
          >
            <span>
              <IconButton
                type="submit"
                color="primary"
                disabled={!canSend}
                aria-label="Enviar mensagem"
                sx={{
                  width: 40,
                  height: 40,
                  mb: 0.15,
                  borderRadius: 2.5,
                  bgcolor: canSend ? 'primary.main' : '#f1f5f9',
                  color: canSend ? '#ffffff' : '#94a3b8',
                  transition: 'all 0.16s ease',
                  '&:hover': {
                    bgcolor: canSend ? 'primary.dark' : '#f1f5f9',
                  },
                  '&.Mui-disabled': {
                    bgcolor: '#f1f5f9',
                    color: '#94a3b8',
                  },
                }}
              >
                {isLoading ? (
                  <CircularProgress size={19} thickness={5} color="primary" />
                ) : (
                  <SendRoundedIcon sx={{ fontSize: 19 }} />
                )}
              </IconButton>
            </span>
          </Tooltip>
        </Paper>

        <Stack
          direction="row"
          sx={{
            justifyContent: 'space-between',
            alignItems: 'center',
            mt: 0.85,
            px: 0.75,
          }}
        >
          <Typography
            variant="caption"
            sx={{
              color: 'text.secondary',
              fontSize: '0.72rem',
              textAlign: { xs: 'center', sm: 'left' },
              width: { xs: '100%', sm: 'auto' },
            }}
          >
            Caráter informativo baseado no CTB. Consulte sempre os órgãos oficiais
            (SENATRAN/DETRAN).
          </Typography>

          <Typography
            variant="caption"
            sx={{
              display: { xs: 'none', sm: 'block' },
              color: '#64748b',
              fontSize: '0.72rem',
            }}
          >
            <strong>Enter</strong> para enviar • <strong>Shift + Enter</strong> para
            quebrar linha
          </Typography>
        </Stack>
      </Box>
    </Box>
  );
}
