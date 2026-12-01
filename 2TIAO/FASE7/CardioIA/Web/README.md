# CardioIA Web

Interface React + Vite desenvolvida por [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/), importada da [revisão de origem](https://github.com/Vitoriabg/Vitoriabg-CARDIO-IA-7/commit/7c7d7e0ebf34e32ee55b0ab882cbc07af4f39ba8). Inclui login, seleção de caso, painel, histórico, análise e conversa pelo [contrato da API](../docs/contrato-api.md).

## Desenvolvimento local

```bash
npm ci
VITE_API_BASE_URL=http://127.0.0.1:8000 npm run dev
```

Inclua a origem exata do Vite, por exemplo `http://localhost:5173`, em `CARDIOIA_ALLOWED_ORIGINS` no backend. Use as credenciais de demonstração do `.env` local do backend. A interface não substitui respostas da API por dados fictícios quando a configuração está ausente.

## Vercel

A [Web de produção](https://nico-cardioia-fase7.vercel.app/) usa o repositório privado `Nico-Araujo/CARDIO-IA-7`, com Root Directory `Web`, preset Vite, `npm run build` e saída `dist`. A branch de produção é `main`. O `vercel.json` mantém as rotas SPA e desativa cache do `runtime-config.json`.

Defina `CARDIOIA_API_BASE_URL` na Vercel com a origem HTTPS vigente do backend. O build grava a origem em `dist/runtime-config.json`. Configure `CARDIOIA_ALLOWED_ORIGINS` com o domínio de produção da Vercel e reinicie o backend. O arquivo público tem apenas versão e endereço, sem credenciais. Quando o túnel mudar, atualize a variável e redeploy a Web; um APK que aponta para esse arquivo não precisa de novo build por causa do endereço da API.

A integração com FastAPI e Ollama foi conferida em navegador [localmente](../docs/evidencias/web_local.json) e [em produção](../docs/evidencias/web_vercel.json), com [captura do painel](../docs/evidencias/web_vercel_painel.jpg). O [histórico da Vercel](https://vercel.com/nicolas-araujo/nico-cardioia-fase7/deployments?environment=production) registra os deploys de produção.

## Perfis no LinkedIn

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/)
