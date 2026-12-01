import { useEffect, useRef, useState } from 'react'
import { perguntarGeneGuide } from '../api/genoma360Api'
export default function GeneGuideChat({ initialQuestion = '' }) {
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState(initialQuestion)
  const [loading, setLoading] = useState(false)
  const messageList = useRef(null)
  useEffect(() => { if (messageList.current) messageList.current.scrollTop = messageList.current.scrollHeight }, [messages])
  useEffect(() => { setQuestion(initialQuestion) }, [initialQuestion])
  const clear = () => { setMessages([]); try { localStorage.removeItem('geneguide_historico') } catch {} }
  async function send(e) {
    e.preventDefault()
    const text = question.trim()
    if (!text || loading) return
    setMessages(m => [...m, { author: 'user', text }]); setQuestion(''); setLoading(true)
    try {
      const data = await perguntarGeneGuide(text)
      setMessages(m => [...m, { author: 'guide', text: data.resposta, sources: data.fontes, requestId: data.request_id, state: data.estado, provider: data.provedor, warning: data.aviso }])
    } catch (error) { setMessages(m => [...m, { author: 'guide', text: error.message, state: 'indisponivel' }]) }
    finally { setLoading(false) }
  }
  return <div className="card chat">
    <div className="card-header"><div><span className="eyebrow">Assistente educacional</span><h2>GeneGuide</h2></div><button className="ghost" onClick={clear} disabled={loading}>Limpar conversa</button></div>
    <p className="stat-label">Use somente perguntas sobre o relatório fictício. Não informe dados pessoais ou de saúde. A conversa fica apenas na memória desta tela.</p>
    <div className="messages" aria-live="polite" ref={messageList}>
      {!messages.length && <div className="empty"><p>Qual parte do relatório você gostaria de compreender?</p><p>Sugestão: O que consta sobre metabolismo de lactose?</p></div>}
      {messages.map((m, i) => <div className={`message ${m.author === 'user' ? 'user' : ''}`} key={i}>
        <p style={{ whiteSpace: 'pre-wrap' }}>{m.text}</p>
        {m.warning && <p className="disclaimer" role="status">{m.warning}</p>}
        {m.sources?.length > 0 && <div className="sources"><strong>Fontes utilizadas</strong>{m.sources.map(s => <div key={s.id}>{s.id} · {s.titulo} · {s.secao}{s.pagina ? ` · página ${s.pagina}` : ''}</div>)}</div>}
        {m.requestId && <details className="trace"><summary>Registro da resposta</summary><p>{m.state} · {m.provider === 'mock' ? 'Simulação offline (MockLLM)' : m.provider}<br />Identificador: {m.requestId}</p></details>}
      </div>)}
    </div>
    <form className="chat-form" onSubmit={send}><input aria-label="Pergunta para o GeneGuide" value={question} maxLength={2000} onChange={e => setQuestion(e.target.value)} placeholder="Pergunte sobre o relatório fictício…" /><button className="primary" disabled={loading || !question.trim()}>{loading ? 'Consultando…' : 'Enviar'}</button></form>
  </div>
}
