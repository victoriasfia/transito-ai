import {
  Avatar,
  Box,
  Card,
  CardActionArea,
  CardContent,
  Chip,
  Stack,
  Typography,
} from '@mui/material';
import TrafficRoundedIcon from '@mui/icons-material/TrafficRounded';
import SpeedRoundedIcon from '@mui/icons-material/SpeedRounded';
import LocalBarRoundedIcon from '@mui/icons-material/LocalBarRounded';
import BadgeOutlinedIcon from '@mui/icons-material/BadgeOutlined';
import PhoneIphoneRoundedIcon from '@mui/icons-material/PhoneIphoneRounded';
import ChildCareRoundedIcon from '@mui/icons-material/ChildCareRounded';
import GavelRoundedIcon from '@mui/icons-material/GavelRounded';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import { SUGGESTED_QUESTIONS } from '../../data/mockCtbResponses';

const ICON_MAP = {
  speed: SpeedRoundedIcon,
  local_bar: LocalBarRoundedIcon,
  badge: BadgeOutlinedIcon,
  phone_iphone: PhoneIphoneRoundedIcon,
  child_care: ChildCareRoundedIcon,
  gavel: GavelRoundedIcon,
};

export default function WelcomeScreen({ onSelectSuggestion, disabled }) {
  return (
    <Box
      sx={{
        flexGrow: 1,
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: { xs: 'flex-start', md: 'center' },
        px: { xs: 2, sm: 3, md: 4 },
        py: { xs: 3, sm: 5 },
      }}
    >
      <Box sx={{ width: '100%', maxWidth: 860 }}>
        {/* Bloco de boas-vindas */}
        <Stack
          spacing={1.75}
          sx={{
            alignItems: 'center',
            textAlign: 'center',
            mb: { xs: 3.5, sm: 5 },
          }}
        >

          

          <Typography
            variant="h4"
            sx={{
              fontSize: { xs: '1.45rem', sm: '1.85rem', md: '2.05rem' },
              color: 'text.primary',
              maxWidth: 640,
            }}
          >
            Qual sua dúvida sobre normas de trânsito hoje?
          </Typography>

          <Typography
            variant="body1"
            color="text.secondary"
            sx={{
              maxWidth: 610,
              fontSize: { xs: '0.92rem', sm: '0.98rem' },
              lineHeight: 1.6,
            }}
          >
            Consulte artigos do <strong>CTB (Lei nº 9.503/1997)</strong>, valores e
            pontuação de infrações, regras de habilitação (CNH), resoluções do CONTRAN
            e prazos para recursos de multas.
          </Typography>
        </Stack>

        {/* Sugestões de perguntas sobre o CTB */}
        <Box sx={{ mb: 1.5 }}>
          <Typography
            variant="caption"
            sx={{
              display: 'block',
              mb: 1.5,
              fontWeight: 700,
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              color: 'text.secondary',
            }}
          >
            Sugestões de consultas frequentes
          </Typography>

          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: {
                xs: '1fr',
                sm: 'repeat(2, 1fr)',
                lg: 'repeat(3, 1fr)',
              },
              gap: 1.75,
            }}
          >
            {SUGGESTED_QUESTIONS.map((item) => {
              const IconComponent = ICON_MAP[item.icon] || GavelRoundedIcon;
              return (
                <Card
                  key={item.id}
                  variant="outlined"
                  sx={{
                    borderRadius: 3,
                    borderColor: '#e2e8f0',
                    bgcolor: 'background.paper',
                    transition:
                      'transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease',
                    '&:hover': {
                      borderColor: '#93c5fd',
                      transform: 'translateY(-2px)',
                      boxShadow: '0 8px 20px rgba(15, 23, 42, 0.06)',
                    },
                  }}
                >
                  <CardActionArea
                    disabled={disabled}
                    onClick={() => onSelectSuggestion(item.prompt)}
                    sx={{
                      height: '100%',
                      display: 'flex',
                      alignItems: 'stretch',
                      justifyContent: 'flex-start',
                    }}
                  >
                    <CardContent
                      sx={{
                        p: 2.25,
                        width: '100%',
                        display: 'flex',
                        flexDirection: 'column',
                        justifyContent: 'space-between',
                        gap: 1.25,
                      }}
                    >
                      <Box>
                        <Stack
                          direction="row"
                          sx={{
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            mb: 1.25,
                          }}
                        >
                          <Avatar
                            variant="rounded"
                            sx={{
                              width: 34,
                              height: 34,
                              borderRadius: 2,
                              bgcolor: '#eff6ff',
                              color: 'primary.main',
                            }}
                          >
                            <IconComponent sx={{ fontSize: 19 }} />
                          </Avatar>

                          <Typography
                            variant="caption"
                            sx={{
                              color: 'primary.main',
                              fontWeight: 600,
                              bgcolor: '#f8fafc',
                              px: 1,
                              py: 0.3,
                              borderRadius: 1.5,
                              border: '1px solid #e2e8f0',
                            }}
                          >
                            {item.category}
                          </Typography>
                        </Stack>

                        <Typography
                          variant="subtitle2"
                          sx={{ color: 'text.primary', mb: 0.5 }}
                        >
                          {item.title}
                        </Typography>

                        <Typography
                          variant="body2"
                          color="text.secondary"
                          sx={{ fontSize: '0.83rem', lineHeight: 1.48 }}
                        >
                          {item.prompt}
                        </Typography>
                      </Box>

                      <Stack
                        direction="row"
                        spacing={0.5}
                        sx={{ alignItems: 'center', color: 'primary.main', pt: 0.5 }}
                      >
                        <Typography
                          variant="caption"
                          sx={{ fontWeight: 600, fontSize: '0.76rem' }}
                        >
                          Consultar norma
                        </Typography>
                        <ArrowForwardRoundedIcon sx={{ fontSize: 14 }} />
                      </Stack>
                    </CardContent>
                  </CardActionArea>
                </Card>
              );
            })}
          </Box>
        </Box>
      </Box>
    </Box>
  );
}
