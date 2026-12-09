import { useState } from 'react';
import {
  Avatar,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Divider,
  Drawer,
  IconButton,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import ChatBubbleOutlineRoundedIcon from '@mui/icons-material/ChatBubbleOutlineRounded';
import DeleteOutlineRoundedIcon from '@mui/icons-material/DeleteOutlineRounded';
import SettingsOutlinedIcon from '@mui/icons-material/SettingsOutlined';
import TrafficRoundedIcon from '@mui/icons-material/TrafficRounded';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import { SIDEBAR_WIDTH, sidebarPalette } from '../../theme/theme';

function formatRelativeDate(isoString) {
  if (!isoString) return '';
  try {
    const date = new Date(isoString);
    return new Intl.DateTimeFormat('pt-BR', {
      day: '2-digit',
      month: 'short',
    }).format(date);
  } catch {
    return '';
  }
}

export default function Sidebar({
  conversations,
  activeConversationId,
  mobileOpen,
  desktopOpen,
  onMobileClose,
  onNewConversation,
  onSelectConversation,
  onDeleteConversation,
  onOpenSettings,
}) {
  const [pendingDelete, setPendingDelete] = useState(null);

  const handleNewChatClick = () => {
    onNewConversation();
    onMobileClose();
  };

  const handleSelectClick = (conversationId) => {
    onSelectConversation(conversationId);
    onMobileClose();
  };

  const handleRequestDelete = (event, conversation) => {
    event.stopPropagation();
    setPendingDelete(conversation);
  };

  const handleConfirmDelete = () => {
    if (pendingDelete) {
      onDeleteConversation(pendingDelete.id);
      setPendingDelete(null);
    }
  };

  const drawerContent = (
    <Box
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        bgcolor: sidebarPalette.bg,
        color: sidebarPalette.textPrimary,
        userSelect: 'none',
      }}
    >
      {/* Topo: Logo e nome do assistente */}
      <Box sx={{ px: 2.25, pt: 2.5, pb: 2 }}>
        <Stack
          direction="row"
          sx={{ alignItems: 'center', justifyContent: 'space-between' }}
        >
          <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
            <Box>
              <Typography
                variant="subtitle1"
                sx={{
                  color: sidebarPalette.textPrimary,
                  fontWeight: 700,
                  lineHeight: 1.2,
                  letterSpacing: '-0.01em',
                }}
              >
                TrânsitoAI
              </Typography>
              <Typography
                variant="caption"
                sx={{
                  color: sidebarPalette.textSecondary,
                  display: 'block',
                  fontSize: '0.73rem',
                }}
              >
                Assistente do CTB
              </Typography>
            </Box>
          </Stack>

          <IconButton
            onClick={onMobileClose}
            size="small"
            aria-label="Fechar menu lateral"
            sx={{
              display: { xs: 'inline-flex', md: 'none' },
              color: sidebarPalette.textSecondary,
              '&:hover': { bgcolor: sidebarPalette.hover, color: '#fff' },
            }}
          >
            <CloseRoundedIcon fontSize="small" />
          </IconButton>
        </Stack>

        {/* Botão Nova Conversa */}
        <Button
          fullWidth
          variant="contained"
          color="primary"
          startIcon={<AddRoundedIcon />}
          onClick={handleNewChatClick}
          sx={{
            mt: 2.5,
            py: 1.15,
            px: 2,
            borderRadius: 2.5,
            justifyContent: 'flex-start',
            fontWeight: 600,
            fontSize: '0.9rem',
            background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
            '&:hover': {
              background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
            },
          }}
        >
          Nova conversa
        </Button>
      </Box>

      <Divider sx={{ borderColor: sidebarPalette.border }} />

      {/* Lista de Histórico de Conversas */}
      <Box sx={{ px: 2.25, pt: 2, pb: 0.75 }}>
        <Typography
          variant="caption"
          sx={{
            color: sidebarPalette.textMuted,
            fontWeight: 700,
            textTransform: 'uppercase',
            letterSpacing: '0.06em',
            fontSize: '0.69rem',
          }}
        >
          Histórico de conversas ({conversations.length})
        </Typography>
      </Box>

      <Box
        sx={{
          flexGrow: 1,
          overflowY: 'auto',
          px: 1.25,
          pb: 1.5,
        }}
      >
        {conversations.length === 0 ? (
          <Box
            sx={{
              mx: 1,
              mt: 1.5,
              p: 2,
              borderRadius: 2.5,
              bgcolor: 'rgba(255, 255, 255, 0.03)',
              border: `1px dashed ${sidebarPalette.border}`,
              textAlign: 'center',
            }}
          >
            <Typography
              variant="body2"
              sx={{ color: sidebarPalette.textSecondary, fontSize: '0.82rem' }}
            >
              Nenhuma conversa salva.
            </Typography>
            <Typography
              variant="caption"
              sx={{ color: sidebarPalette.textMuted, display: 'block', mt: 0.5 }}
            >
              Envie uma dúvida sobre o CTB para iniciar.
            </Typography>
          </Box>
        ) : (
          <List disablePadding sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
            {conversations.map((conv) => {
              const isSelected = conv.id === activeConversationId;
              return (
                <ListItem
                  key={conv.id}
                  disablePadding
                  sx={{
                    position: 'relative',
                    '&:hover .delete-chat-btn': {
                      opacity: 1,
                    },
                  }}
                >
                  <ListItemButton
                    selected={isSelected}
                    onClick={() => handleSelectClick(conv.id)}
                    sx={{
                      borderRadius: 2.25,
                      py: 1,
                      pl: 1.5,
                      pr: 5,
                      border: '1px solid',
                      borderColor: isSelected
                        ? sidebarPalette.activeBorder
                        : 'transparent',
                      bgcolor: isSelected ? sidebarPalette.active : 'transparent',
                      '&.Mui-selected': {
                        bgcolor: sidebarPalette.active,
                        '&:hover': {
                          bgcolor: 'rgba(37, 99, 235, 0.28)',
                        },
                      },
                      '&:hover': {
                        bgcolor: sidebarPalette.hover,
                      },
                    }}
                  >
                    <ListItemIcon sx={{ minWidth: 32 }}>
                      <ChatBubbleOutlineRoundedIcon
                        sx={{
                          fontSize: 17,
                          color: isSelected
                            ? '#60a5fa'
                            : sidebarPalette.textSecondary,
                        }}
                      />
                    </ListItemIcon>
                    <ListItemText
                      primary={conv.title}
                      secondary={formatRelativeDate(conv.updatedAt || conv.createdAt)}
                      slotProps={{
                        primary: {
                          noWrap: true,
                          fontSize: '0.86rem',
                          fontWeight: isSelected ? 600 : 400,
                          color: isSelected
                            ? '#ffffff'
                            : sidebarPalette.textPrimary,
                        },
                        secondary: {
                          noWrap: true,
                          fontSize: '0.71rem',
                          color: sidebarPalette.textMuted,
                        },
                      }}
                    />
                  </ListItemButton>

                  <Tooltip title="Excluir conversa" placement="right">
                    <IconButton
                      size="small"
                      aria-label={`Excluir conversa ${conv.title}`}
                      className="delete-chat-btn"
                      onClick={(e) => handleRequestDelete(e, conv)}
                      sx={{
                        position: 'absolute',
                        right: 8,
                        top: '50%',
                        transform: 'translateY(-50%)',
                        opacity: { xs: 0.85, md: isSelected ? 0.9 : 0 },
                        transition: 'opacity 0.15s ease, color 0.15s ease',
                        color: sidebarPalette.textSecondary,
                        '&:hover': {
                          color: '#f87171',
                          bgcolor: 'rgba(239, 68, 68, 0.14)',
                        },
                      }}
                    >
                      <DeleteOutlineRoundedIcon sx={{ fontSize: 18 }} />
                    </IconButton>
                  </Tooltip>
                </ListItem>
              );
            })}
          </List>
        )}
      </Box>

      <Divider sx={{ borderColor: sidebarPalette.border }} />

      {/* Rodapé da Sidebar: Acesso às Configurações */}
      <Box sx={{ p: 1.5 }}>
        <ListItemButton
          onClick={() => {
            onMobileClose();
            onOpenSettings();
          }}
          sx={{
            borderRadius: 2.25,
            py: 1.15,
            px: 1.5,
            '&:hover': {
              bgcolor: sidebarPalette.hover,
            },
          }}
        >
          <ListItemIcon sx={{ minWidth: 34 }}>
            <SettingsOutlinedIcon
              sx={{ fontSize: 20, color: sidebarPalette.textSecondary }}
            />
          </ListItemIcon>
          <ListItemText
            primary="Configurações"
            
            slotProps={{
              primary: {
                fontSize: '0.88rem',
                fontWeight: 500,
                color: sidebarPalette.textPrimary,
              },
              secondary: {
                fontSize: '0.72rem',
                color: sidebarPalette.textMuted,
              },
            }}
          />
        </ListItemButton>
      </Box>
    </Box>
  );

  return (
    <>
      {/* Drawer temporário para dispositivos móveis */}
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={onMobileClose}
        ModalProps={{ keepMounted: true }}
        sx={{
          display: { xs: 'block', md: 'none' },
          '& .MuiDrawer-paper': {
            width: SIDEBAR_WIDTH,
            boxSizing: 'border-box',
            borderRight: 'none',
            bgcolor: sidebarPalette.bg,
          },
        }}
      >
        {drawerContent}
      </Drawer>

      {/* Drawer lateral fixo/colapsável para desktop */}
      <Box
        component="nav"
        aria-label="Histórico e navegação lateral"
        sx={{
          display: { xs: 'none', md: 'block' },
          width: desktopOpen ? SIDEBAR_WIDTH : 0,
          flexShrink: 0,
          transition: 'width 0.22s cubic-bezier(0.4, 0, 0.2, 1)',
        }}
      >
        <Drawer
          variant="persistent"
          open={desktopOpen}
          sx={{
            '& .MuiDrawer-paper': {
              width: SIDEBAR_WIDTH,
              boxSizing: 'border-box',
              borderRight: `1px solid ${sidebarPalette.border}`,
              bgcolor: sidebarPalette.bg,
            },
          }}
        >
          {drawerContent}
        </Drawer>
      </Box>

      {/* Confirmação de exclusão de conversa */}
      <Dialog
        open={Boolean(pendingDelete)}
        onClose={() => setPendingDelete(null)}
        maxWidth="xs"
        fullWidth
      >
        <DialogTitle sx={{ fontWeight: 700, pb: 1 }}>
          Excluir conversa?
        </DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ fontSize: '0.92rem' }}>
            A conversa{' '}
            <Box component="span" sx={{ fontWeight: 600, color: 'text.primary' }}>
              &ldquo;{pendingDelete?.title}&rdquo;
            </Box>{' '}
            será removida permanentemente do histórico local deste navegador.
          </DialogContentText>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button
            variant="outlined"
            color="secondary"
            onClick={() => setPendingDelete(null)}
          >
            Cancelar
          </Button>
          <Button
            variant="contained"
            color="error"
            onClick={handleConfirmDelete}
          >
            Excluir
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
}
