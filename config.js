// Configuração do Diagnóstico NexVita — único lugar para editar, sem build.
window.DIAG_CONFIG = {
  // Agenda do diagnóstico (link de texto na tela final, logo depois da nota). Só a origem, sem path.
  // A página pública de agendamento ainda não existe (hoje o host redireciona para /login):
  // quando o link real existir, troca-se só esta constante. Vazio = o link não aparece.
  AGENDA_DIAGNOSTICO_URL: "https://agenda.nexvita.com",
  // URL do Web App do Google Apps Script (termina em /exec). Vazio = não envia nada.
  ENDPOINT_URL: "https://script.google.com/macros/s/AKfycbw6D8Z0I7VnUUIssbgRHdUfW47rqoSbM8nDPp9Dh-W9g3m8aYI1iMeWpdIAl5hnPVIB/exec",
  // WhatsApp do Mori, só dígitos com DDI+DDD (ex.: 5511999999999). PLACEHOLDER até a Virginia mandar.
  WHATSAPP_NUMBER: "5511936244354",
  // ID do Meta Pixel (só dígitos). Vazio = pixel não carrega.
  META_PIXEL_ID: "1092369830292295",
  // ID do GA4 (G-XXXX). Vazio = sem GA4 / generate_lead.
  GA4_ID: ""
};
