import { useState } from 'react';
import {
  Box,
  Button,
  Chip,
  Collapse,
  Link,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import MenuBookRoundedIcon from '@mui/icons-material/MenuBookRounded';
import GavelRoundedIcon from '@mui/icons-material/GavelRounded';
import ExpandMoreRoundedIcon from '@mui/icons-material/ExpandMoreRounded';
import ExpandLessRoundedIcon from '@mui/icons-material/ExpandLessRounded';
import OpenInNewRoundedIcon from '@mui/icons-material/OpenInNewRounded';

export default function LegalReferences({
  sources = [],
  defaultExpanded = false,
}) {
  const [expanded, setExpanded] = useState(Boolean(defaultExpanded));

  if (!Array.isArray(sources) || sources.length === 0) {
    return null;
  }

  return (
    <Box sx={{ mt: 1.5 }}>
      <Button
        size="small"
        variant="text"
        color="primary"
        onClick={() => setExpanded((prev) => !prev)}
        startIcon={<MenuBookRoundedIcon sx={{ fontSize: 16 }} />}
        endIcon={
          expanded ? (
            <ExpandLessRoundedIcon fontSize="small" />
          ) : (
            <ExpandMoreRoundedIcon fontSize="small" />
          )
        }
        sx={{
          py: 0.35,
          px: 1,
          ml: -1,
          borderRadius: 1.75,
          fontSize: '0.77rem',
          fontWeight: 600,
          color: 'text.secondary',
          '&:hover': {
            color: 'primary.main',
            bgcolor: '#eff6ff',
          },
        }}
      >
        {expanded
          ? `Ocultar fundamentação (${sources.length})`
          : `Fontes e Referências (${sources.length})`}
      </Button>

      {/* Cards exibidos apenas quando o usuário clica explicitamente para expandir */}
      <Collapse in={expanded} timeout="auto" unmountOnExit>
        <Stack spacing={1} sx={{ mt: 1 }}>
          {sources.map((source, index) => (
            <Paper
              key={`${source.code}-${index}`}
              variant="outlined"
              sx={{
                p: 1.35,
                borderRadius: 2.25,
                bgcolor: '#f8fafc',
                borderColor: '#dbeafe',
                display: 'flex',
                flexDirection: 'column',
                gap: 0.35,
              }}
            >
              <Stack
                direction="row"
                sx={{
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: 0.75,
                }}
              >
                <Chip
                  icon={<GavelRoundedIcon sx={{ fontSize: '13px !important' }} />}
                  label={source.code}
                  size="small"
                  sx={{
                    height: 24,
                    bgcolor: '#dbeafe',
                    color: '#1e3a8a',
                    fontWeight: 700,
                    fontSize: '0.73rem',
                    borderRadius: 1.5,
                  }}
                />
                {source.reference && (
                  <Typography
                    variant="caption"
                    sx={{ color: 'text.secondary', fontSize: '0.72rem' }}
                  >
                    {source.reference}
                  </Typography>
                )}
              </Stack>

              {source.title && (
                <Typography
                  variant="body2"
                  sx={{
                    color: '#1e293b',
                    fontSize: '0.82rem',
                    fontWeight: 600,
                    mt: 0.25,
                  }}
                >
                  {source.title}
                </Typography>
              )}

              {source.excerpt && (
                <Typography
                  variant="caption"
                  sx={{
                    color: '#475569',
                    fontSize: '0.77rem',
                    lineHeight: 1.45,
                    fontStyle: 'italic',
                    borderLeft: '2px solid #93c5fd',
                    pl: 1,
                    mt: 0.35,
                  }}
                >
                  &ldquo;{source.excerpt}&rdquo;
                </Typography>
              )}

              {source.source_url && (
                <Box sx={{ mt: 0.35 }}>
                  <Link
                    href={source.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    underline="hover"
                    sx={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: 0.5,
                      fontSize: '0.75rem',
                      fontWeight: 600,
                    }}
                  >
                    Ver texto oficial no Planalto
                    <OpenInNewRoundedIcon sx={{ fontSize: 13 }} />
                  </Link>
                </Box>
              )}
            </Paper>
          ))}
        </Stack>
      </Collapse>
    </Box>
  );
}
