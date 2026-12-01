const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, options) {
  const response = await fetch(`${BASE_URL}${path}`, { headers: { 'Content-Type': 'application/json' }, ...options })
  if (!response.ok) throw new Error(`Não foi possível carregar ${path}`)
  return response.json()
}

export const obterRelatorio = () => request('/relatorio')
export const obterResumo = () => request('/resumo')
export const perguntarGeneGuide = (pergunta) => request('/geneguide/perguntar', { method: 'POST', body: JSON.stringify({ pergunta }) })
