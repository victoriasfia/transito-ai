import {
  AppBar,
  Box,
  Chip,
  IconButton,
  Stack,
  Toolbar,
  Tooltip,
  Typography,
} from '@mui/material';
import MenuRoundedIcon from '@mui/icons-material/MenuRounded';
import ViewSidebarOutlinedIcon from '@mui/icons-material/ViewSidebarOutlined';
import AddCommentOutlinedIcon from '@mui/icons-material/AddCommentOutlined';
import GavelRoundedIcon from '@mui/icons-material/GavelRounded';

export default function ChatHeader({
  conversationTitle,
  desktopSidebarOpen,
  onToggleMobileSidebar,
  onToggleDesktopSidebar,
  onNewConversation,
  hasActiveConversation,
}) {
  return (
    <AppBar
      position="static"
      color="inherit"
      elevation={0}
      sx={{
        bgcolor: 'rgba(255, 255, 255, 0.92)',
        backdropFilter: 'blur(8px)',
        borderBottom: '1px solid',
        borderColor: 'divider',
        zIndex: 10,
      }}
    >
      <Toolbar
        sx={{
          minHeight: { xs: 58, sm: 64 },
          px: { xs: 1.5, sm: 3 },
          justifyContent: 'space-between',
          gap: 1.5,
        }}
      >
        <Stack direction="row" spacing={1} sx={{ alignItems: 'center', minWidth: 0 }}>
          {/* Botão menu mobile */}
          <IconButton
            edge="start"
            onClick={onToggleMobileSidebar}
            aria-label="Abrir menu lateral"
            sx={{
              display: { xs: 'inline-flex', md: 'none' },
              color: 'text.secondary',
            }}
          >
            <MenuRoundedIcon />
          </IconButton>

          {/* Botão recolher/expandir sidebar no desktop */}
          <Tooltip
            title={
              desktopSidebarOpen
                ? 'Ocultar barra lateral'
                : 'Mostrar barra lateral'
            }
          >
            <IconButton
              edge="start"
              onClick={onToggleDesktopSidebar}
              aria-label="Alternar barra lateral"
              sx={{
                display: { xs: 'none', md: 'inline-flex' },
                color: 'text.secondary',
              }}
            >
              <ViewSidebarOutlinedIcon fontSize="small" />
            </IconButton>
          </Tooltip>

          
        </Stack>

        <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
          <Chip
            icon={<GavelRoundedIcon sx={{ fontSize: '15px !important' }} />}
            label="Base CTB"
            size="small"
            variant="outlined"
            color="primary"
            sx={{
              display: { xs: 'none', sm: 'inline-flex' },
              fontWeight: 600,
              borderRadius: 2,
              bgcolor: '#eff6ff',
              borderColor: '#bfdbfe',
            }}
          />

          {hasActiveConversation && (
            <Tooltip title="Novo chat">
              <IconButton
                onClick={onNewConversation}
                color="primary"
                aria-label="Iniciar nova conversa"
                sx={{
                  bgcolor: '#eff6ff',
                  borderRadius: 2,
                  '&:hover': { bgcolor: '#dbeafe' },
                }}
              >
                <AddCommentOutlinedIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          )}
        </Stack>
      </Toolbar>
    </AppBar>
  );
}
