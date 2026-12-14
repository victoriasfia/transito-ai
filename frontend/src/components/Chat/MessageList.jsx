import { useEffect, useRef, useState } from 'react';
import {
  Avatar,
  Box,
  CircularProgress,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import TrafficRoundedIcon from '@mui/icons-material/TrafficRounded';
import MessageItem from './MessageItem';
import { API_CONFIG } from '../../services/chatService';

function AssistantLoadingBlock() {
  const [showColdStartHint, setShowColdStartHint] = useState(false);

  useEffect(() => {
    if (API_CONFIG.useMock) return undefined;
    const timer = setTimeout(() => setShowColdStartHint(true), 6000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <Stack direction="row" spacing={1.5} sx={{ alignItems: 'flex-start' }}>
      <Avatar
        variant="rounded"
        sx={{
          width: 36,
          height: 36,
          borderRadius: 2.25,
          background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
          flexShrink: 0,
        }}
      >
        <TrafficRoundedIcon sx={{ fontSize: 20, color: '#ffffff' }} />
      </Avatar>

      <Paper
        variant="outlined"
        sx={{
          px: 2.25,
          py: 1.75,
          borderRadius: '4px 16px 16px 16px',
          bgcolor: '#ffffff',
          borderColor: '#dbeafe',
        }}
      >
        <Stack spacing={0.5}>
          <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
            <CircularProgress size={18} thickness={5} color="primary" />
            <Typography
              variant="body2"
              sx={{ color: 'text.secondary', fontWeight: 500 }}
            >
              Consultando artigos do CTB e resoluções do CONTRAN...
            </Typography>
          </Stack>
          {showColdStartHint && (
            <Typography
              variant="caption"
              sx={{ color: 'text.secondary', pl: 4.25, display: 'block' }}
            >
              Despertando o servidor gratuito no Render (pode levar até 50s após
              inatividade)...
            </Typography>
          )}
        </Stack>
      </Paper>
    </Stack>
  );
}

export default function MessageList({
  messages = [],
  isLoading,
  showSourcesByDefault,
  onRateMessage,
  onCopySuccess,
}) {
  const bottomAnchorRef = useRef(null);

  useEffect(() => {
    bottomAnchorRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages.length, isLoading]);

  return (
    <Box
      sx={{
        flexGrow: 1,
        overflowY: 'auto',
        px: { xs: 1.5, sm: 3, md: 4 },
        py: { xs: 2.5, sm: 3.5 },
      }}
    >
      <Stack
        spacing={3}
        sx={{
          width: '100%',
          maxWidth: 860,
          mx: 'auto',
        }}
      >
        {messages.map((msg) => (
          <MessageItem
            key={msg.id}
            message={msg}
            showSourcesByDefault={showSourcesByDefault}
            onRateMessage={onRateMessage}
            onCopySuccess={onCopySuccess}
          />
        ))}

        {/* Indicador de carregamento enquanto a IA responde */}
        {isLoading && <AssistantLoadingBlock />}

        <Box ref={bottomAnchorRef} sx={{ height: 4 }} />
      </Stack>
    </Box>
  );
}
