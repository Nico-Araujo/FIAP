import { useEffect, useState } from 'react'
import { perguntarGeneGuide } from '../api/genoma360Api'

const HISTORY_KEY = 'geneguide_historico'

function loadHistory() {
 if (typeof window === 'undefined') return []
 try {
  const salvo = window.localStorage.getItem(HISTORY_KEY)
  const historico = salvo ? JSON.parse(salvo) : []
  return Array.isArray(historico) ? historico : []
 } catch {
  window.localStorage.removeItem(HISTORY_KEY)
  return []
 }
}

function saveHistory(messages) {
 if (typeof window === 'undefined') return
 try {
  window.localStorage.setItem(HISTORY_KEY, JSON.stringify(messages))
 } catch (error) {
  console.error('[v0] Não foi possível salvar o histórico:', error)
 }
}

export default function GeneGuideChat({ initialQuestion='' }) {
 const [messages,setMessages]=useState(loadHistory); const [question,setQuestion]=useState(initialQuestion); const [loading,setLoading]=useState(false)

 useEffect(() => {
  saveHistory(messages)
 }, [messages])
 async function send(e){e?.preventDefault(); const text=question.trim(); if(!text||loading)return; const userMessage={author:'user',text}; setMessages((m)=>{const updated=[...m,userMessage]; saveHistory(updated); return updated});setQuestion('');setLoading(true);try{const data=await perguntarGeneGuide(text); const guideMessage={author:'guide',text:data.resposta||data.answer||'Não encontrei uma resposta.',sources:data.fontes||data.sources||[]};setMessages((m)=>{const updated=[...m,guideMessage]; saveHistory(updated); return updated})}catch{setMessages((m)=>{const updated=[...m,{author:'guide',text:'Não foi possível consultar o GeneGuide agora. Verifique se a API está disponível.'}];saveHistory(updated);return updated})}finally{setLoading(false)}}
 return <div className="card chat"><div className="card-header"><div><span className="eyebrow">Assistente informativo</span><h2>GeneGuide</h2></div><span className="tag">Com fontes</span></div><div className="messages">{!messages.length&&<div className="empty"><p>Faça uma pergunta sobre seu relatório para entender melhor os resultados.</p><p><strong>Sugestão:</strong> O que este resultado significa?</p></div>}{messages.map((m,i)=><div className={`message ${m.author==='user'?'user':''}`} key={i}><p>{m.text}</p>{m.sources?.length>0&&<div className="sources"><strong>Fontes consultadas</strong><br/>{m.sources.map((s,j)=><span key={j}>{s.titulo||s.title||s.nome||s}{j<m.sources.length-1?' · ':''}</span>)}</div>}</div>)}</div><form className="chat-form" onSubmit={send}><input aria-label="Pergunta para o GeneGuide" value={question} onChange={(e)=>setQuestion(e.target.value)} placeholder="Pergunte sobre seu relatório..."/><button className="primary" disabled={loading}>{loading?'Consultando...':'Enviar'}</button></form></div> }
