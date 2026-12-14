import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  Avatar,
  Box,
  Button,
  Chip,
  IconButton,
  Paper,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';
import PersonRoundedIcon from '@mui/icons-material/PersonRounded';
import TrafficRoundedIcon from '@mui/icons-material/TrafficRounded';
import ContentCopyRoundedIcon from '@mui/icons-material/ContentCopyRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import ThumbUpOffAltRoundedIcon from '@mui/icons-material/ThumbUpOffAltRounded';
import ThumbUpAltRoundedIcon from '@mui/icons-material/ThumbUpAltRounded';
import ThumbDownOffAltRoundedIcon from '@mui/icons-material/ThumbDownOffAltRounded';
import ThumbDownAltRoundedIcon from '@mui/icons-material/ThumbDownAltRounded';
import LegalReferences from './LegalReferences';

function formatMessageTime(isoString) {
  if (!isoString) return '';
  try {
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(new Date(isoString));
  } catch {
    return '';
  }
}

/**
 * Remove cabeçalhos genéricos e qualquer bloco "Dispositivos Legais Vigentes"
 * (inclusive de conversas antigas salvas no localStorage).
 */
function sanitizeAssistantContent(rawContent = '') {
  return rawContent
    .replace(/\n*#{1,4}\s*Dispositivos Legais Vigentes[\s\S]*$/i, '')
    .replace(
      /^\s*#{1,4}\s*(?:Fundamenta[çc][ãa]o no C[óo]digo de Tr[âa]nsito Brasileiro(?:\s*\(CTB\))?|Infra[çc][õo]es e Penalidades Identificadas)\s*\n+/gim,
      ''
    )
    .replace(
      /\n*\*Nota:\s*Resposta gerada em modo extrativo local[\s\S]*?\*\s*$/i,
      ''
    )
    .trim();
}

export default function MessageItem({
  message,
  showSourcesByDefault,
  onRateMessage,
  onCopySuccess,
}) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';
  const displayContent = isUser
    ? message.content
    : sanitizeAssistantContent(message.content);

  const handleCopy = async () => {
    const sourcesText =
      Array.isArray(message.sources) && message.sources.length > 0
        ? `\n\nFontes Legais:\n${message.sources
            .map((s) => `- ${s.code}: ${s.title} (${s.reference || 'CTB'})`)
            .join('\n')}`
        : '';

    const fullText = `${displayContent}${sourcesText}`;

    try {
      await navigator.clipboard.writeText(fullText);
      setCopied(true);
      if (onCopySuccess) {
        onCopySuccess();
      }
      setTimeout(() => setCopied(false), 2200);
    } catch {
      // Fallback caso clipboard API não esteja disponível no contexto
      const textarea = document.createElement('textarea');
      textarea.value = fullText;
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand('copy');
      document.body.removeChild(textarea);
      setCopied(true);
      if (onCopySuccess) {
        onCopySuccess();
      }
      setTimeout(() => setCopied(false), 2200);
    }
  };

  if (isUser) {
    return (
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'flex-end',
          width: '100%',
        }}
      >
        <Stack
          direction="row"
          spacing={1.5}
          sx={{
            alignItems: 'flex-start',
            maxWidth: { xs: '92%', sm: '80%' },
            flexDirection: 'row-reverse',
            gap: 1.5,
          }}
        >
          <Avatar
            sx={{
              width: 34,
              height: 34,
              bgcolor: '#e2e8f0',
              color: '#334155',
              flexShrink: 0,
              mt: 0.25,
            }}
          >
            <PersonRoundedIcon sx={{ fontSize: 20 }} />
          </Avatar>

          <Box sx={{ minWidth: 0 }}>
            <Stack
              direction="row"
              spacing={1}
              sx={{
                alignItems: 'center',
                justifyContent: 'flex-end',
                mb: 0.5,
              }}
            >
              {message.createdAt && (
                <Typography
                  variant="caption"
                  sx={{ color: 'text.secondary', fontSize: '0.71rem' }}
                >
                  {formatMessageTime(message.createdAt)}
                </Typography>
              )}
              <Typography
                variant="caption"
                sx={{ fontWeight: 700, color: 'text.primary', fontSize: '0.77rem' }}
              >
                Você
              </Typography>
            </Stack>

            <Paper
              elevation={0}
              sx={{
                px: 2.25,
                py: 1.5,
                borderRadius: '16px 4px 16px 16px',
                background: 'linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%)',
                color: '#ffffff',
                boxShadow: '0 4px 14px rgba(29, 78, 216, 0.16)',
              }}
            >
              <Typography
                variant="body1"
                sx={{
                  fontSize: '0.94rem',
                  lineHeight: 1.6,
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                }}
              >
                {message.content}
              </Typography>
            </Paper>
          </Box>
        </Stack>
      </Box>
    );
  }

  // Bloco de resposta do Assistente (TrânsitoAI)
  return (
    <Box
      sx={{
        display: 'flex',
        justifyContent: 'flex-start',
        width: '100%',
      }}
    >
      <Stack
        direction="row"
        spacing={1.5}
        sx={{
          alignItems: 'flex-start',
          width: '100%',
          maxWidth: { xs: '100%', sm: '94%' },
        }}
      >
        <Avatar
          variant="rounded"
          sx={{
            width: 36,
            height: 36,
            borderRadius: 2.25,
            background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
            boxShadow: '0 4px 10px rgba(37, 99, 235, 0.22)',
            flexShrink: 0,
            mt: 0.25,
          }}
        >
          <TrafficRoundedIcon sx={{ fontSize: 20, color: '#ffffff' }} />
        </Avatar>

        <Box sx={{ flexGrow: 1, minWidth: 0 }}>
          {/* Identificação visual da mensagem */}
          <Stack
            direction="row"
            spacing={1}
            sx={{ alignItems: 'center', mb: 0.65 }}
          >
            <Typography
              variant="caption"
              sx={{ fontWeight: 700, color: 'text.primary', fontSize: '0.8rem' }}
            >
              TrânsitoAI
            </Typography>
            <Chip
              label="CTB"
              size="small"
              sx={{
                height: 19,
                fontSize: '0.66rem',
                fontWeight: 700,
                bgcolor: '#eff6ff',
                color: 'primary.main',
                borderRadius: 1.25,
              }}
            />
            {message.createdAt && (
              <Typography
                variant="caption"
                sx={{ color: 'text.secondary', fontSize: '0.71rem' }}
              >
                {formatMessageTime(message.createdAt)}
              </Typography>
            )}
          </Stack>

          {/* Corpo da resposta em bloco distinto */}
          <Paper
            variant="outlined"
            sx={{
              p: { xs: 2, sm: 2.5 },
              borderRadius: '4px 16px 16px 16px',
              bgcolor: '#ffffff',
              borderColor: '#e2e8f0',
              boxShadow: '0 2px 10px rgba(15, 23, 42, 0.03)',
            }}
          >
            <Box className="markdown-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {displayContent}
              </ReactMarkdown>
            </Box>

            {/* Fontes e referências legais */}
            <LegalReferences
              sources={message.sources}
              defaultExpanded={showSourcesByDefault}
            />

            {/* Barra de ações: Copiar e Avaliar resposta */}
            <Stack
              direction="row"
              sx={{
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: 1,
                mt: 2,
                pt: 1.25,
                borderTop: '1px solid',
                borderColor: '#f1f5f9',
              }}
            >
              <Button
                size="small"
                variant="text"
                color={copied ? 'success' : 'secondary'}
                startIcon={
                  copied ? (
                    <CheckRoundedIcon sx={{ fontSize: 16 }} />
                  ) : (
                    <ContentCopyRoundedIcon sx={{ fontSize: 16 }} />
                  )
                }
                onClick={handleCopy}
                sx={{
                  fontSize: '0.77rem',
                  py: 0.4,
                  px: 1,
                  borderRadius: 1.75,
                }}
              >
                {copied ? 'Copiado' : 'Copiar resposta'}
              </Button>

              <Stack direction="row" spacing={0.5} sx={{ alignItems: 'center' }}>
                {message.rating && (
                  <Typography
                    variant="caption"
                    sx={{
                      color: 'text.secondary',
                      fontSize: '0.72rem',
                      mr: 0.5,
                    }}
                  >
                    Avaliação registrada
                  </Typography>
                )}

                <Tooltip title="Resposta útil">
                  <IconButton
                    size="small"
                    aria-label="Avaliar resposta positivamente"
                    onClick={() => onRateMessage(message.id, 'up')}
                    sx={{
                      color:
                        message.rating === 'up' ? 'primary.main' : 'text.secondary',
                      bgcolor:
                        message.rating === 'up' ? '#eff6ff' : 'transparent',
                      '&:hover': { bgcolor: '#eff6ff', color: 'primary.main' },
                    }}
                  >
                    {message.rating === 'up' ? (
                      <ThumbUpAltRoundedIcon sx={{ fontSize: 17 }} />
                    ) : (
                      <ThumbUpOffAltRoundedIcon sx={{ fontSize: 17 }} />
                    )}
                  </IconButton>
                </Tooltip>

                <Tooltip title="Resposta pouco útil">
                  <IconButton
                    size="small"
                    aria-label="Avaliar resposta negativamente"
                    onClick={() => onRateMessage(message.id, 'down')}
                    sx={{
                      color:
                        message.rating === 'down' ? 'error.main' : 'text.secondary',
                      bgcolor:
                        message.rating === 'down'
                          ? 'rgba(220, 38, 38, 0.08)'
                          : 'transparent',
                      '&:hover': {
                        bgcolor: 'rgba(220, 38, 38, 0.08)',
                        color: 'error.main',
                      },
                    }}
                  >
                    {message.rating === 'down' ? (
                      <ThumbDownAltRoundedIcon sx={{ fontSize: 17 }} />
                    ) : (
                      <ThumbDownOffAltRoundedIcon sx={{ fontSize: 17 }} />
                    )}
                  </IconButton>
                </Tooltip>
              </Stack>
            </Stack>
          </Paper>
        </Box>
      </Stack>
    </Box>
  );
}
