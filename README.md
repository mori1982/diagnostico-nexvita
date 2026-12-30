# Diagnóstico de Gestão NexVita — front-end v1

Site estático, sem build e sem dependências. Para rodar local: `python3 -m http.server` nesta pasta e abra `http://localhost:8000`. Precisa ser servido por HTTP (o `fetch("questions.json")` não funciona em `file://`).

## Arquivos
| Arquivo | O que é |
|---|---|
| `index.html` | Casca da página (logo, `<main id="app">`, rodapé com links de privacidade e cookies) |
| `tokens.css` | Tokens oficiais da marca (cópia de `nexvita-brand/tokens.css`, **não editar aqui**) |
| `styles.css` | Estilos das telas, só com variáveis dos tokens |
| `consent.js` | Banner de consentimento LGPD, gestão de preferências de cookies e tags de campanha |
| `app.js` | Fluxo: intro → 15 perguntas → contato → resultado + card compartilhável |
| `questions.json` | Conteúdo e pontuação (v1) |
| `privacidade.html` | Redirecionamento para a Política de Privacidade oficial (`https://www.nexvita.com/privacidade/`) |
| `assets/` | Logo petróleo, logo papel (para o card) e ícone XV (favicon) |
| `preview/` | PNGs das telas (390px) e dos cards 1080×1350 / 1080×1920 |

## Schema do `questions.json`
```jsonc
{
  "scoring": { "maxPerQuestion": 4, "insightThresholds": { "mid": 40, "high": 80 } },
  "areas":    [{ "id": "atendimento", "name": "Atendimento e experiência do paciente",
                 "insights": { "low": "...", "mid": "...", "high": "..." } }],
  "questions":[{ "id": "q1", "area": "atendimento", "text": "...?",
                 "options": [{ "label": "Mais de um dia", "points": 0 }, ...] }],
  "levels":   [{ "min": 0, "max": 39, "label": "Operação no limite", "description": "..." }],
  "invite":   { "text": "Sua clínica tirou [NOTA]. ...", "signature": "Equipe NexVita",
                "button": "Falar no WhatsApp",
                "whatsappNumber": "5500000000000",   // DDI+DDD+número, só dígitos (configurado em config.js)
                "whatsappMessage": "Olá, ... tirou [NOTA]. ..." }
}
```
Regras: nota da área = soma dos pontos / (nº de perguntas da área × `maxPerQuestion`) × 100; nota geral = média das áreas (arredondada). Insight: `< mid` → low, `< high` → mid, senão high. `[NOTA]` é substituído pela nota geral. Mudar perguntas/textos = só editar o JSON.

## Privacidade e consentimento
- A Política de Privacidade oficial está em `https://www.nexvita.com/privacidade/` (referenciada no banner de cookies, no checkbox `#lgpd`, no rodapé e via redirecionamento em `privacidade.html`).
- O link **Cookies** no rodapé (`#nv-cookies-link`) permite rever ou revogar o consentimento a qualquer momento.

## Card compartilhável
Gerado em `<canvas>` puro (`makeCard("feed"|"story")` em `app.js`), 1080×1350 e 1080×1920, com o logo `assets/nexvita-papel.png`, Hedvig e Inter. `downloadCard()` usa o Web Share API com arquivo no celular (abre "Salvar imagem"/Instagram) e cai para download de PNG no desktop. Tudo client-side; não precisa de servidor nem de html-to-image. Se o logo for servido de outro domínio, precisa de CORS, senão o canvas fica "tainted" e o download falha.

## Integração
- `config.js`: `ENDPOINT_URL` (Apps Script `/exec`; vazio = não envia) e `WHATSAPP_NUMBER` (único lugar do número).
- `submitLead` faz POST `text/plain` `no-cors`; envio em segundo plano com 1 retry após 3 s; o resultado aparece mesmo se falhar.
- Payload plano no formato de `apps-script/Code.gs` (`q1..q15` = A–D, `nota_*`, `faixa`, `utm_*`, `origem=?src=`, `referrer`, `website`=honeypot).
- Insight por área: baixa `<40`, média `40–79`, alta `≥80`. Nota geral = `round(média das áreas sem arredondar)`; faixa sobre a nota arredondada.
- `?demo=` só funciona em `localhost`/`127.0.0.1`. Testes: `node test_whatsapp.js`, `python3 test_flow.py` e `python3 test_tracking.py`.
