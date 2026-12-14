import { useEffect, useState } from 'react';
import { Alert, Box, Snackbar } from '@mui/material';
import Sidebar from './components/Sidebar/Sidebar';
import ChatHeader from './components/Header/ChatHeader';
import WelcomeScreen from './components/Chat/WelcomeScreen';
import MessageList from './components/Chat/MessageList';
import MessageInput from './components/Chat/MessageInput';
import SettingsDialog from './components/Settings/SettingsDialog';
import { useChat } from './hooks/useChat';
import { warmupBackend } from './services/chatService';

export default function App() {
  const {
    conversations,
    activeConversation,
    activeConversationId,
    isLoading,
    error,
    settings,
    startNewConversation,
    selectConversation,
    deleteConversation,
    clearAllConversations,
    sendMessage,
    rateMessage,
    updateSettings,
    clearError,
  } = useChat();

  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [desktopSidebarOpen, setDesktopSidebarOpen] = useState(true);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [copyFeedbackOpen, setCopyFeedbackOpen] = useState(false);

  // Aciona wake-up antecipado do backend gratuito no Render ao abrir o app
  useEffect(() => {
    warmupBackend();
  }, []);

  return (
    <Box
      sx={{
        display: 'flex',
        height: '100dvh',
        width: '100vw',
        overflow: 'hidden',
        bgcolor: 'background.default',
      }}
    >
      {/* Sidebar lateral escura */}
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        mobileOpen={mobileSidebarOpen}
        desktopOpen={desktopSidebarOpen}
        onMobileClose={() => setMobileSidebarOpen(false)}
        onNewConversation={startNewConversation}
        onSelectConversation={selectConversation}
        onDeleteConversation={deleteConversation}
        onOpenSettings={() => setSettingsOpen(true)}
      />

      {/* Área principal clara (Cabeçalho + Mensagens/Boas-vindas + Campo de Entrada) */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          minWidth: 0,
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          bgcolor: 'background.default',
        }}
      >
        <ChatHeader
          conversationTitle={activeConversation?.title}
          desktopSidebarOpen={desktopSidebarOpen}
          onToggleMobileSidebar={() => setMobileSidebarOpen((prev) => !prev)}
          onToggleDesktopSidebar={() => setDesktopSidebarOpen((prev) => !prev)}
          onNewConversation={startNewConversation}
          hasActiveConversation={Boolean(activeConversation)}
        />

        {activeConversation ? (
          <MessageList
            messages={activeConversation.messages}
            isLoading={isLoading}
            showSourcesByDefault={settings.showSourcesByDefault}
            onRateMessage={rateMessage}
            onCopySuccess={() => setCopyFeedbackOpen(true)}
          />
        ) : (
          <WelcomeScreen
            onSelectSuggestion={sendMessage}
            disabled={isLoading}
          />
        )}

        <MessageInput
          onSendMessage={sendMessage}
          isLoading={isLoading}
          enterToSend={settings.enterToSend}
        />
      </Box>

      {/* Modal de Configurações */}
      <SettingsDialog
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        settings={settings}
        onUpdateSettings={updateSettings}
        conversationsCount={conversations.length}
        onClearAllConversations={clearAllConversations}
      />

      {/* Notificação de cópia para área de transferência */}
      <Snackbar
        open={copyFeedbackOpen}
        autoHideDuration={2400}
        onClose={() => setCopyFeedbackOpen(false)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert
          onClose={() => setCopyFeedbackOpen(false)}
          severity="success"
          variant="filled"
          sx={{ borderRadius: 2.5 }}
        >
          Resposta e referências legais copiadas!
        </Alert>
      </Snackbar>

      {/* Notificação de erro de comunicação */}
      <Snackbar
        open={Boolean(error)}
        autoHideDuration={4500}
        onClose={clearError}
        anchorOrigin={{ vertical: 'top', horizontal: 'center' }}
      >
        <Alert
          onClose={clearError}
          severity="error"
          variant="filled"
          sx={{ borderRadius: 2.5 }}
        >
          {error}
        </Alert>
      </Snackbar>
    </Box>
  );
}
