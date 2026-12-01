import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  AlertCircle, ArrowRight, CalendarDays, CheckCircle2, ChevronDown, ChevronRight, Clock3,
  FlaskConical, HandHeart, Info, Layers3, ListChecks, Package, TrendingUp, Wheat,
} from "lucide-react";
import "./panel.css";

const PRODUCTS = { pao_frances: "Pão francês", pao_doce: "Pão doce", croissant: "Croissant" };
const WINDOWS = {
  before_last_batch: "15h · Antes do último lote",
  before_close: "17h · Antes do fechamento",
};
const FORECAST_ORIGINS = {
  model: "Previsões do modelo treinado.",
  file: "Previsões carregadas de um arquivo.",
  examples: "Previsões de exemplo.",
};
const ACTIONS = {
  reduce_next_batch: { label: "Reduzir o último lote", badge: "Em atenção", tone: "attention", icon: TrendingUp },
  offer_surplus: { label: "Reservar para oferta", badge: "Em atenção", tone: "attention", icon: HandHeart },
  maintain_plan: { label: "Manter o plano", badge: "Baixa sobra", tone: "stable", icon: CheckCircle2 },
  review_data: { label: "Revisar dados", badge: "Dados incompletos", tone: "blocked", icon: AlertCircle },
};
const ptNumber = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });
const ptDate = new Intl.DateTimeFormat("pt-BR", {
  day: "2-digit", month: "short", year: "numeric", timeZone: "America/Sao_Paulo",
});
const ptTime = new Intl.DateTimeFormat("pt-BR", {
  hour: "2-digit", minute: "2-digit", timeZone: "America/Sao_Paulo",
});
const STORAGE_KEY = "padaria-decisions-v1";

function formatUnits(value, empty = "—") {
  return value == null ? empty : `${ptNumber.format(value)} un.`;
}

function actionPresentation(recommendation) {
  if (recommendation.reason_code === "no_feasible_action") {
    return { label: "Manter o plano", badge: "Sem ação disponível", tone: "unavailable", icon: Info };
  }
  return ACTIONS[recommendation.action];
}

function readDecisions() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || "{}");
    return saved && typeof saved === "object" && !Array.isArray(saved) ? saved : {};
  } catch {
    return {};
  }
}

function decisionKey(scenario, record, version) {
  return [version, scenario.scenario_id, record.cutoff_at, record.product_id].join("|");
}

function currentReceipt(saved, recommendation) {
  return saved?.action === recommendation.action &&
    saved?.quantity_units === recommendation.quantity_units &&
    saved?.act_by_at === recommendation.act_by_at &&
    saved?.reason === recommendation.reason ? saved : null;
}

async function requestJson(path, options) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Não foi possível concluir a operação.");
  return data;
}

function Header() {
  return (
    <header className="topbar">
      <div className="topbar-inner">
        <div className="brand">
          <span className="brand-icon"><Wheat size={23} aria-hidden="true" /></span>
          <span><strong>Previsão de sobras</strong><small>Padaria demonstrativa</small></span>
        </div>
        <span className="demo-tag"><FlaskConical size={15} aria-hidden="true" /> Dados simulados</span>
      </div>
    </header>
  );
}

function SelectFilter({ id, label, icon: Icon, value, onChange, children }) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <div className="select-frame">
        <Icon size={17} aria-hidden="true" />
        <select id={id} value={value} onChange={(event) => onChange(event.target.value)}>{children}</select>
        <ChevronDown size={16} aria-hidden="true" />
      </div>
    </div>
  );
}

function Metric({ icon: Icon, label, value, detail, accent }) {
  return (
    <div className="metric">
      <span className={accent ? "metric-icon accent" : "metric-icon"}><Icon size={19} aria-hidden="true" /></span>
      <div><p>{label}</p><strong>{value}</strong><small>{detail}</small></div>
    </div>
  );
}

function ProductsTable({ records, selected, onSelect }) {
  return (
    <section className="surface products" aria-labelledby="products-title">
      <div className="section-heading">
        <div><h2 id="products-title">Produtos no corte</h2><p>Ordenados pela sobra prevista no fechamento.</p></div>
        <Package size={20} aria-hidden="true" />
      </div>
      <div className="table-wrap">
        <table>
          <thead><tr><th scope="col">Produto</th><th scope="col">Estoque</th><th scope="col">Sobra prevista</th><th scope="col">Situação</th></tr></thead>
          <tbody>
            {records.map((record) => {
              const status = actionPresentation(record.recommendation);
              const Icon = status.icon;
              const active = record.product_id === selected.product_id;
              return (
                <tr key={record.product_id} data-active={active}>
                  <th scope="row">
                    <button className="product-button" type="button" onClick={() => onSelect(record.product_id)}
                      aria-pressed={active} aria-controls="recommendation-panel">
                      <span className="product-symbol"><Wheat size={17} aria-hidden="true" /></span>
                      {PRODUCTS[record.product_id]} <ChevronRight className="row-chevron" size={15} aria-hidden="true" />
                    </button>
                  </th>
                  <td>{formatUnits(record.input.stock_units)}</td>
                  <td className="forecast-cell">{formatUnits(record.forecast.expected_surplus_units)}</td>
                  <td><span className={`badge ${status.tone}`}><Icon size={14} aria-hidden="true" />{status.badge}</span></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function DecisionDialog({ product, recommendation, choice, onCancel, onConfirm }) {
  const dialog = useRef(null);
  useEffect(() => {
    dialog.current.showModal();
  }, []);
  const approved = choice === "approved";
  return (
    <dialog ref={dialog} aria-labelledby="decision-title" onCancel={(event) => { event.preventDefault(); onCancel(); }}>
      <h2 id="decision-title">{approved ? "Confirmar sugestão" : "Dispensar sugestão"}</h2>
      <p>{product} · {actionPresentation(recommendation).label.toLowerCase()} · {formatUnits(recommendation.quantity_units)}</p>
      <p>{approved ? "A aprovação será registrada para esta demonstração." : "O plano atual será mantido neste cenário."}</p>
      <div className="dialog-actions">
        <button className="secondary" autoFocus type="button" onClick={onCancel}>Voltar</button>
        <button className="primary" type="button" onClick={onConfirm}>Confirmar {approved ? "aprovação" : "dispensa"}</button>
      </div>
    </dialog>
  );
}

function Recommendation({ record, receipt, isSaving, error, onChoose }) {
  const recommendation = record.recommendation;
  const { label, tone, icon: Icon } = actionPresentation(recommendation);
  const pending = recommendation.status === "pending_approval";
  return (
    <section className="surface recommendation" id="recommendation-panel" aria-labelledby="recommendation-title">
      <div className="section-heading">
        <div><h2 id="recommendation-title">Recomendação do agente</h2><p>{PRODUCTS[record.product_id]}</p></div>
        <ListChecks size={21} aria-hidden="true" />
      </div>
      <div className={`action-banner ${tone}`}>
        <span className="action-icon"><Icon size={20} aria-hidden="true" /></span>
        <div><strong>{label}</strong><small>{pending ? "Requer sua decisão" : "Sem mudança sugerida"}</small></div>
        {pending ? <b>{formatUnits(recommendation.quantity_units)}</b> : null}
      </div>
      <p className="reason">{recommendation.reason}</p>
      {recommendation.act_by_at && (
        <p className="deadline"><Clock3 size={16} aria-hidden="true" /> Decidir até <strong>{ptTime.format(new Date(recommendation.act_by_at))}</strong></p>
      )}
      {receipt && <p className="receipt" id="decision-receipt" tabIndex={-1} role="status"><CheckCircle2 size={17} aria-hidden="true" />
        {receipt.decision === "approved" ? "Aprovação registrada para a simulação." : "Sugestão dispensada."}
      </p>}
      {error && <p className="error-message" id="decision-error" tabIndex={-1} role="alert">{error}</p>}
      {pending && !receipt && (
        <div className="recommendation-actions">
          <button type="button" className="primary" disabled={isSaving} onClick={() => onChoose("approved")}>
            {isSaving ? "Registrando…" : "Aprovar sugestão"} <ArrowRight size={16} aria-hidden="true" />
          </button>
          <button type="button" className="secondary" disabled={isSaving} onClick={() => onChoose("dismissed")}>Dispensar</button>
        </div>
      )}
    </section>
  );
}

function Comparison({ record, metrics }) {
  const rows = [
    ["Descarte", "discarded_units"],
    ["Descarte evitado", "avoided_units"],
    ["Redução do descarte", "avoided_percent"],
    ["Redistribuição", "redistributed_units"],
    ["Demanda não atendida", "unmet_demand_units"],
  ];
  const greatestReduction = metrics ? Math.max(metrics.adjusted.avoided_units, metrics.redistributed.avoided_units) : 0;
  return (
    <section className="surface comparison" aria-labelledby="comparison-title">
      <div className="section-heading">
        <div><h2 id="comparison-title">Comparação de cenários</h2><p>{PRODUCTS[record.product_id]} · Demanda sintética</p></div>
        {greatestReduction > 0 && <span className="avoided">Até {formatUnits(greatestReduction)} de descarte evitado</span>}
      </div>
      {metrics ? (
        <>
          <div className="table-wrap">
            <table className="impact-table">
              <thead><tr><th scope="col">Indicador</th><th scope="col">Operação habitual</th><th scope="col">Ajuste do lote</th><th scope="col">Redistribuição</th></tr></thead>
              <tbody>
                {rows.map(([label, key]) => (
                  <tr key={key}>
                    <th scope="row">{label}</th>
                    {[metrics.baseline, metrics.adjusted, metrics.redistributed].map((outcome, index) => {
                      const value = outcome[key];
                      return <td key={index}>{key === "avoided_percent" && value != null ? `${ptNumber.format(value)}%` : formatUnits(value)}</td>;
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="comparison-note"><Info size={16} aria-hidden="true" /> As três alternativas usam a mesma demanda. A redução percentual fica sem valor quando o descarte habitual é zero.</p>
        </>
      ) : <p className="empty-comparison"><Info size={18} aria-hidden="true" /> A comparação fica disponível com os dois cortes completos e a trajetória de demanda do produto.</p>}
    </section>
  );
}

function App() {
  const [data, setData] = useState(null);
  const [loadError, setLoadError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [scenarioId, setScenarioId] = useState("");
  const [window, setWindow] = useState("before_close");
  const [product, setProduct] = useState("");
  const [decisions, setDecisions] = useState(readDecisions);
  const [choice, setChoice] = useState("");
  const [saving, setSaving] = useState(false);
  const [decisionError, setDecisionError] = useState("");
  const focusAfterDialog = useRef(null);

  useEffect(() => {
    const controller = new AbortController();
    requestJson("/api/scenarios", { signal: controller.signal })
      .then((payload) => {
        if (!payload.scenarios.length) throw new Error("Nenhum cenário simulado disponível.");
        setData(payload);
      })
      .catch((error) => {
        if (!controller.signal.aborted) setLoadError(error.message);
      });
    return () => controller.abort();
  }, [attempt]);

  useEffect(() => {
    if (decisionError) document.getElementById("decision-error")?.focus();
  }, [decisionError]);

  if (!data) {
    return (
      <><Header /><main className="workspace">
        <h1>Sobras no fechamento</h1>
        {loadError ? (
          <div className="surface system-state" role="alert">
            <AlertCircle size={24} aria-hidden="true" />
            <div><strong>Não foi possível carregar os cenários.</strong><p>{loadError}</p></div>
            <button type="button" className="secondary" onClick={() => { setLoadError(""); setAttempt(attempt + 1); }}>Tentar novamente</button>
          </div>
        ) : <p className="surface system-state" role="status">Carregando cenários simulados…</p>}
      </main></>
    );
  }

  const scenario = data.scenarios.find((item) => item.scenario_id === scenarioId) || data.scenarios[0];
  const windows = Object.keys(WINDOWS).filter((id) => scenario.records.some((record) => record.window === id));
  const currentWindow = windows.includes(window) ? window : windows[0];
  const records = scenario.records.filter((record) => record.window === currentWindow)
    .sort((left, right) => (right.forecast.expected_surplus_units ?? -1) - (left.forecast.expected_surplus_units ?? -1));
  const selected = records.find((record) => record.product_id === product) || records[0];
  const decisionVersion = `${data.agent_version}:${data.forecast_origin}`;
  const key = decisionKey(scenario, selected, decisionVersion);
  const receipt = currentReceipt(decisions[key], selected.recommendation);
  const comparison = data.comparisons.find((item) => item.scenario_id === scenario.scenario_id &&
    item.product_id === selected.product_id);
  const withForecast = records.filter((record) => record.forecast.expected_surplus_units != null);
  const total = withForecast.reduce((sum, record) => sum + record.forecast.expected_surplus_units, 0);
  const awaiting = records.filter((record) => record.recommendation.status === "pending_approval" &&
    !currentReceipt(decisions[decisionKey(scenario, record, decisionVersion)], record.recommendation)).length;

  function selectProduct(value) {
    setDecisionError("");
    setProduct(value);
  }

  function closeDialog() {
    setChoice("");
    requestAnimationFrame(() => focusAfterDialog.current?.focus());
  }

  async function submitDecision() {
    const request = {
      scenario_id: scenario.scenario_id,
      product_id: selected.product_id,
      cutoff_at: selected.cutoff_at,
      decision: choice,
      expected: selected.recommendation,
    };
    setChoice("");
    setSaving(true);
    setDecisionError("");
    try {
      const result = await requestJson("/api/decisions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      });
      setDecisions((current) => {
        const next = { ...current, [key]: result };
        try { sessionStorage.setItem(STORAGE_KEY, JSON.stringify(next)); } catch { /* A demonstração continua em memória. */ }
        return next;
      });
      requestAnimationFrame(() => {
        (document.getElementById("decision-receipt") || document.getElementById("recommendation-title"))?.focus();
      });
    } catch (error) {
      setDecisionError(error.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <Header />
      <main className="workspace" id="main-content">
        <div className="page-heading">
          <div><h1>Sobras no fechamento</h1><p>{FORECAST_ORIGINS[data.forecast_origin]} Compare os produtos e decida o que fazer antes de fechar às 19h.</p></div>
          <div className="filters">
            <SelectFilter id="scenario" label="Dia simulado" icon={CalendarDays} value={scenario.scenario_id}
              onChange={(value) => { setScenarioId(value); selectProduct(""); }}>
              {data.scenarios.map((item) => (
                <option key={item.scenario_id} value={item.scenario_id}>
                  {ptDate.format(new Date(`${item.business_date}T12:00:00-03:00`))}
                </option>
              ))}
            </SelectFilter>
            <SelectFilter id="window" label="Horário de corte" icon={Clock3} value={currentWindow}
              onChange={(value) => { setWindow(value); selectProduct(""); }}>
              {windows.map((id) => <option key={id} value={id}>{WINDOWS[id]}</option>)}
            </SelectFilter>
          </div>
        </div>
        <div className="metrics">
          <Metric icon={TrendingUp} label="Sobra prevista" value={formatUnits(withForecast.length ? total : null)}
            detail={withForecast.length === records.length ? "No fechamento do dia" : "Produtos com previsão disponível"} accent />
          <Metric icon={Layers3} label="Produtos com previsão" value={`${withForecast.length} de ${records.length}`}
            detail="Neste horário de corte" />
          <Metric icon={ListChecks} label="Ações pendentes" value={awaiting}
            detail={awaiting === 1 ? "Aguardando sua decisão" : awaiting ? "Aguardando revisão" : "Nenhuma ação a aprovar"} />
        </div>
        <div className="main-grid">
          <ProductsTable records={records} selected={selected} onSelect={selectProduct} />
          <Recommendation record={selected} receipt={receipt} isSaving={saving} error={decisionError}
            onChoose={(value) => { focusAfterDialog.current = document.activeElement; setChoice(value); }} />
        </div>
        <Comparison record={selected} metrics={comparison?.metrics} />
        {choice && <DecisionDialog product={PRODUCTS[selected.product_id]} recommendation={selected.recommendation}
          choice={choice} onCancel={closeDialog} onConfirm={submitDecision} />}
      </main>
    </>
  );
}

createRoot(document.getElementById("root")).render(<App />);
