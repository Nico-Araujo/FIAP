import { useEffect, useState } from 'react'
import { obterRelatorio, obterResumo, obterSaude } from './api/genoma360Api'
import AncestralidadeChart from './components/AncestralidadeChart'
import Disclaimer from './components/Disclaimer'
import GeneGuideChat from './components/GeneGuideChat'

export default function App() {
  const [page, setPage] = useState('dashboard')
  const [report, setReport] = useState(null)
  const [summary, setSummary] = useState(null)
  const [health, setHealth] = useState(null)
  const [selected, setSelected] = useState(null)
  const [suggestion, setSuggestion] = useState('')
  const [error, setError] = useState('')
  const [summaryError, setSummaryError] = useState('')
  useEffect(() => {
    let active = true
    obterRelatorio().then(r => { if (active) setReport(r) }).catch(e => { if (active) setError(e.message) })
    obterResumo().then(s => { if (active) setSummary(s) }).catch(e => { if (active) setSummaryError(e.message) })
    obterSaude().then(s => { if (active) setHealth(s) }).catch(() => {})
    return () => { active = false }
  }, [])
  const go = next => { setPage(next); window.scrollTo({ top: 0, behavior: 'smooth' }) }
  const openGuide = question => { setSuggestion(question || ''); go('guide') }
  const results = report?.resultados || []
  const characteristics = report?.caracteristicas || []
  const name = report?.perfil?.nome_ficticio || 'Perfil fictício'
  const showDetail = item => { setSelected(item); go('detail') }
  return <div className="app">
    <header className="topbar"><div className="brand"><span className="brand-mark">G</span>Genoma<span style={{ color: '#6b63ce' }}>360</span></div><nav className="nav"><button className={page === 'dashboard' ? 'active' : ''} onClick={() => go('dashboard')}>Visão geral</button><button className={page === 'guide' ? 'active' : ''} onClick={() => openGuide()}>GeneGuide</button></nav></header>
    <main className="container">
      <div className="mode-notice" role="status">{health ? (health.provedor_configurado === 'mock' ? 'Modo de demonstração offline · MockLLM · respostas por modelo extrativo' : `Gemini · ${health.modelo_configurado}${health.fallback_offline_habilitado ? " · modo offline disponível em caso de falha" : ""}`) : 'Verificando conexão com a aplicação…'}</div>
      {page === 'dashboard' ? <>
        <div className="hero"><div className="hero-copy"><span className="eyebrow">Dados fictícios, com contexto</span><h1>Explore o relatório.</h1><p>Resultados, ancestralidade e características de um perfil simulado, com fontes para acompanhar cada explicação.</p></div><div className="profile-chip"><div className="avatar">G</div><div><strong>{name}</strong><div className="stat-label">Perfil de demonstração</div></div></div></div>
        {error ? <div className="disclaimer" role="alert"><p>{error} Os dados não puderam ser carregados.</p><button className="ghost" onClick={() => window.location.reload()}>Tentar novamente</button></div> : !report ? <p role="status">Carregando o relatório…</p> : <>
          <div className="grid grid-3"><div className="card"><div className="stat-label">Resultados</div><div className="metric">{results.length}</div></div><div className="card"><div className="stat-label">Características</div><div className="metric">{characteristics.length}</div></div><div className="card"><div className="stat-label">Fontes do resumo</div><div className="metric">{summary ? summary.fontes.length : '—'}</div></div></div>
          <section className="section grid grid-2"><div className="card"><div className="card-header"><div><span className="eyebrow">Estimativas simuladas</span><h2>Ancestralidade</h2></div></div><AncestralidadeChart data={report.ancestralidade} /></div><div className="card"><div className="card-header"><div><span className="eyebrow">Leitura rápida</span><h2>Resumo do relatório</h2></div></div><div className="summary-copy" style={{ whiteSpace: 'pre-wrap' }}>{summary?.resumo || summaryError || 'Preparando resumo…'}</div>{summary?.fallback && <p className="disclaimer" role="status">{summary.aviso}</p>}{summary?.provedor === 'mock' && <p className="stat-label">Resumo extrativo de demonstração; não representa uma avaliação do Gemini.</p>}<button className="primary" onClick={() => openGuide()}>Conversar com o GeneGuide</button></div></section>
          <section className="section"><span className="eyebrow">Resultados do relatório</span><h2>Explore os resultados</h2><div className="results">{results.map(r => <button className="result" key={r.id} onClick={() => showDetail(r)}><span className="tag">{r.categoria}</span><div className="result-title">{r.titulo}</div><div className="stat-label">{r.classificacao}</div></button>)}</div></section>
          <section className="section"><span className="eyebrow">Características simuladas</span><h2>Outras características</h2><div className="results">{characteristics.map(c => <button className="result" key={c.id} onClick={() => showDetail(c)}><div className="result-title">{c.titulo}</div><div className="stat-label">{c.id} · página {c.pagina}</div></button>)}</div></section>
        </>}
      </> : page === 'guide' ? <><div className="hero"><div><span className="eyebrow">GeneGuide</span><h1>Compreenda cada resultado.</h1><p>Faça perguntas sobre o documento fictício e consulte as fontes da resposta.</p></div></div><GeneGuideChat initialQuestion={suggestion} /></> : <><button className="back" onClick={() => go('dashboard')}>← Voltar ao relatório</button><div className="detail-copy"><span className="eyebrow">{selected?.categoria || 'Característica'}</span><h1>{selected?.titulo}</h1>{selected?.classificacao && <p><strong>{selected.classificacao}</strong></p>}<p>{selected?.explicacao_simplificada || selected?.texto_original || selected?.descricao}</p><p className="stat-label">Fonte: {selected?.id} · {selected?.secao} · página {selected?.pagina}</p>{selected?.id === 'RES005' && <p className="disclaimer">O rótulo fictício usa “absorção”, enquanto a descrição fala de “conversão”. Essa formulação requer revisão e não permite inferir deficiência ou absorção intestinal.</p>}<button className="primary" onClick={() => openGuide(`Explique o resultado ${selected?.titulo} do relatório fictício.`)}>Perguntar sobre este resultado</button></div></>}
      <Disclaimer />
    </main>
  </div>
}
