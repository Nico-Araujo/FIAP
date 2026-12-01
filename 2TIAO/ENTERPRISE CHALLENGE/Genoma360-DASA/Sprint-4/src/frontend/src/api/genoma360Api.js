const BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, { ...options, headers: { 'Content-Type': 'application/json', ...options.headers }, signal: AbortSignal.timeout(40000) })
  const data = await response.json()
  if (!response.ok) throw new Error(data?.detail?.mensagem || (typeof data.detail === 'string' ? data.detail : 'Não foi possível concluir a consulta.'))
  return data
}
export const obterRelatorio = () => request('/relatorio')
export const obterResumo = () => request('/resumo')
export const obterSaude = () => request('/health/live')
export const perguntarGeneGuide = pergunta => request('/geneguide/perguntar', { method: 'POST', body: JSON.stringify({ pergunta }) })
