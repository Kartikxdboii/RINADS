import { useState, useEffect, useRef } from 'react'
import {
  Shield, Activity, AlertTriangle, CheckCircle, Zap,
  BarChart3, Network, Brain, TreePine, Layers,
  Clock, TrendingUp, Eye, ChevronRight, Play, RotateCcw,
  Radio, Wifi, Target, Crosshair, Lock, Server, Database,
  ArrowRight, CircleDot, Cpu, GitBranch, FlaskConical
} from 'lucide-react'
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, BarChart, Bar, Legend, RadarChart,
  Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  RadialBarChart, RadialBar
} from 'recharts'
import './App.css'

const API_BASE = 'http://localhost:8000'

// ── Helpers ──
function buildTimeline(flows) {
  const hours = {}
  for (let i = 0; i < 24; i++) hours[i] = { time: `${String(i).padStart(2, '0')}:00`, normal: 0, attack: 0 }
  flows.forEach(f => {
    const h = parseInt(f.time?.split(':')[0], 10)
    if (!isNaN(h) && hours[h]) {
      if (f.isAttack) hours[h].attack++
      else hours[h].normal++
    }
  })
  return Object.values(hours)
}

function buildAttackDistribution(flows) {
  const colors = {
    DDoS: '#ef4444', PortScan: '#f59e0b', 'DoS Hulk': '#8b5cf6',
    Bot: '#06b6d4', 'SSH-Patator': '#10b981', 'DoS GoldenEye': '#f97316',
    'DoS slowloris': '#a78bfa', 'DoS Slowhttptest': '#fb923c',
    'FTP-Patator': '#14b8a6', BENIGN: '#64748b', Other: '#475569'
  }
  const counts = {}
  flows.filter(f => f.isAttack).forEach(f => {
    const t = f.attackType || 'Other'
    counts[t] = (counts[t] || 0) + 1
  })
  return Object.entries(counts)
    .sort((a, b) => b[1] - a[1])
    .map(([name, value]) => ({ name, value, color: colors[name] || '#475569' }))
}

function formatUptime(seconds) {
  if (!seconds) return '—'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  if (h > 0) return `${h}h ${m}m`
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

const MODELS = [
  { pass: 1, name: 'Isolation Forest', type: 'Unsupervised', accuracy: 81.6, fpr: 12.9, auc: 0.730, weight: 10, color: '#ef4444', icon: TreePine, desc: 'Statistical anomaly screening' },
  { pass: 2, name: 'LSTM + Attention', type: 'Deep Learning (RNN)', accuracy: 97.9, fpr: 1.8, auc: 0.9975, weight: 25, color: '#f59e0b', icon: Brain, desc: 'Temporal pattern detection' },
  { pass: 3, name: 'GNN (GAT)', type: 'Graph Neural Net', accuracy: 98.4, fpr: 0.6, auc: 0.9989, weight: 30, color: '#10b981', icon: Network, desc: 'Coordinated attack detection' },
  { pass: 4, name: 'Random Forest', type: 'Supervised Ensemble', accuracy: 99.3, fpr: 0.77, auc: null, weight: 35, color: '#3b82f6', icon: Layers, desc: 'Attack type classification' },
]

const RADAR_DATA = [
  { metric: 'Accuracy', IF: 81.6, LSTM: 97.9, GNN: 98.4, RF: 99.3 },
  { metric: 'Precision', IF: 72, LSTM: 96, GNN: 97.5, RF: 99 },
  { metric: 'Recall', IF: 54.5, LSTM: 96.2, GNN: 93.7, RF: 99.3 },
  { metric: 'F1 Score', IF: 62, LSTM: 96, GNN: 95.5, RF: 99.2 },
  { metric: 'Speed', IF: 99, LSTM: 60, GNN: 55, RF: 95 },
]

// ═══════════════════════════════════════════
// MAIN APP
// ═══════════════════════════════════════════
export default function App() {
  const [flows, setFlows] = useState([])
  const [apiStatus, setApiStatus] = useState(null)
  const [stats, setStats] = useState({ totalDetections: 0, totalAttacks: 0, accuracy: 99.74, fpr: 0.14 })
  const [activeTab, setActiveTab] = useState('dashboard')
  const [simData, setSimData] = useState(null)
  const [simPolling, setSimPolling] = useState(false)
  const simInterval = useRef(null)

  // Health polling
  useEffect(() => {
    const check = () => {
      fetch(`${API_BASE}/health`).then(r => r.json()).then(d => setApiStatus(d)).catch(() => setApiStatus(null))
    }
    check()
    const iv = setInterval(check, 10000)
    return () => clearInterval(iv)
  }, [])

  // Stats polling
  useEffect(() => {
    if (!apiStatus) return
    const fetchStats = () => {
      fetch(`${API_BASE}/stats`).then(r => r.json()).then(d => {
        setStats(prev => ({ ...prev, totalDetections: d.total_detections || prev.totalDetections, totalAttacks: d.total_attacks || prev.totalAttacks }))
      }).catch(() => {})
    }
    fetchStats()
    const iv = setInterval(fetchStats, 5000)
    return () => clearInterval(iv)
  }, [apiStatus])

  // Simulation polling
  useEffect(() => {
    if (!simPolling || !apiStatus) return
    const poll = () => {
      fetch(`${API_BASE}/simulate/results`).then(r => r.json()).then(d => {
        setSimData(d)
        if (d.live_flows?.length > 0) {
          setFlows(prev => {
            const simFlows = d.live_flows.map((f, i) => ({
              id: Date.now() + i + Math.random() * 10000,
              time: f.time,
              srcIP: `10.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}`,
              dstIP: `192.168.1.${Math.floor(Math.random()*255)}`,
              dstPort: [80,443,22,8080,3306][Math.floor(Math.random()*5)],
              isAttack: f.is_attack,
              confidence: f.confidence,
              attackType: f.attack_type,
              scores: f.scores,
              scenario: f.scenario,
            }))
            return [...simFlows.slice(0,20), ...prev.slice(0,30)].slice(0,50)
          })
        }
      }).catch(() => {})
    }
    poll()
    simInterval.current = setInterval(poll, 2000)
    return () => { if (simInterval.current) clearInterval(simInterval.current) }
  }, [simPolling, apiStatus])

  const startSimPolling = () => {
    fetch(`${API_BASE}/simulate/clear`, { method: 'POST' }).catch(() => {})
    setSimData(null)
    setSimPolling(true)
    setActiveTab('simulation')
  }

  const stopSimPolling = () => {
    setSimPolling(false)
    if (simInterval.current) clearInterval(simInterval.current)
  }

  const tabs = [
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3, section: 'Overview' },
    { id: 'pipeline', label: 'Pipeline', icon: GitBranch, section: 'Overview' },
    { id: 'models', label: 'Models', icon: Cpu, section: 'Overview' },
    { id: 'crosstest', label: 'Cross-Test', icon: FlaskConical, section: 'Overview' },
    { id: 'live', label: 'Live Feed', icon: Activity, section: 'Monitoring' },
    { id: 'threats', label: 'Threats', icon: AlertTriangle, section: 'Monitoring' },
  ]

  const liveTabs = [
    { id: 'capture', label: 'Sniffer', icon: Wifi, section: 'Live Capture' },
    { id: 'attacks', label: 'Attacks', icon: Zap, section: 'Live Capture' },
  ]

  const renderNavSection = (sectionName, items) => (
    <div className="nav-section" key={sectionName}>
      <div className="nav-label">{sectionName}</div>
      {items.map(t => (
        <div key={t.id}
          className={`nav-item ${activeTab === t.id ? 'active' : ''}`}
          onClick={() => {
            setActiveTab(t.id)
            if (t.id === 'capture') setSimPolling(true)
          }}>
          <t.icon /> {t.label}
        </div>
      ))}
    </div>
  )

  // Group tabs by section
  const sections = {}
  tabs.forEach(t => { if (!sections[t.section]) sections[t.section] = []; sections[t.section].push(t) })

  return (
    <div className="app">
      <nav className="sidebar">
        <div className="logo">
          <div className="logo-icon">R</div>
          <div className="logo-text">
            <h1>RINADS</h1>
            <span>Intrusion Detection</span>
          </div>
        </div>

        {Object.entries(sections).map(([name, items]) => renderNavSection(name, items))}
        {apiStatus && renderNavSection('Live Capture', liveTabs)}

        <div className="status-badge">
          <div>
            <span className={`dot ${apiStatus ? '' : 'offline'}`}></span>
            <span className="label">{apiStatus ? 'System Online' : 'Offline'}</span>
          </div>
          <div className="sub">
            {apiStatus ? `Uptime: ${formatUptime(apiStatus.uptime_seconds)} · 4 models loaded` : 'Start API server to connect'}
          </div>
        </div>
      </nav>

      <main className="main-content">
        {activeTab === 'dashboard' && <DashboardView stats={stats} flows={flows} apiStatus={apiStatus} />}
        {activeTab === 'pipeline' && <PipelineView />}
        {activeTab === 'models' && <ModelsView />}
        {activeTab === 'crosstest' && <CrossDatasetView />}
        {activeTab === 'live' && <LiveFeedView flows={flows} />}
        {activeTab === 'threats' && <ThreatsView flows={flows} />}
        {activeTab === 'capture' && <CaptureView simData={simData} flows={flows} polling={simPolling} />}
        {activeTab === 'attacks' && <AttacksView />}
      </main>
    </div>
  )
}


// ═══════════════════════════════════════════
// DASHBOARD VIEW
// ═══════════════════════════════════════════
function DashboardView({ stats, flows, apiStatus }) {
  const attackRate = stats.totalDetections > 0 ? ((stats.totalAttacks / stats.totalDetections) * 100).toFixed(1) : '0'

  return (
    <>
      <div className="page-header">
        <div>
          <h2>Detection Dashboard</h2>
          <div className="subtitle">Real-time network anomaly monitoring · 4-model ensemble pipeline</div>
        </div>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center', fontSize: 12, color: 'var(--text-muted)' }}>
          <Clock size={13} />
          {new Date().toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })}
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card blue">
          <div className="icon-wrap"><Shield size={18} /></div>
          <div className="label">Pipeline Accuracy</div>
          <div className="value">{stats.accuracy}%</div>
          <div className="change up">+0.44% vs best individual model</div>
        </div>
        <div className="stat-card green">
          <div className="icon-wrap"><Database size={18} /></div>
          <div className="label">Flows Analyzed</div>
          <div className="value">{stats.totalDetections > 1000 ? `${(stats.totalDetections/1000).toFixed(1)}K` : stats.totalDetections.toLocaleString()}</div>
          <div className="change up">2.83M dataset · CIC-IDS2017</div>
        </div>
        <div className="stat-card red">
          <div className="icon-wrap"><AlertTriangle size={18} /></div>
          <div className="label">Attacks Detected</div>
          <div className="value">{stats.totalAttacks.toLocaleString()}</div>
          <div className="change down">FPR: {stats.fpr}% · {attackRate}% attack rate</div>
        </div>
        <div className="stat-card purple">
          <div className="icon-wrap"><Zap size={18} /></div>
          <div className="label">ROC-AUC Score</div>
          <div className="value">0.9999</div>
          <div className="change up">Near-perfect class separation</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-panel">
          <h3><TrendingUp size={15} /> Detection Timeline</h3>
          <ResponsiveContainer width="100%" height={250}>
            <AreaChart data={buildTimeline(flows)}>
              <defs>
                <linearGradient id="gNor" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#10b981" stopOpacity={0.25} />
                  <stop offset="100%" stopColor="#10b981" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="gAtk" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#ef4444" stopOpacity={0.25} />
                  <stop offset="100%" stopColor="#ef4444" stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="time" stroke="#334155" fontSize={10} tickLine={false} axisLine={false} />
              <YAxis stroke="#334155" fontSize={10} tickLine={false} axisLine={false} />
              <Tooltip contentStyle={{ background: '#151d35', border: '1px solid rgba(255,255,255,0.07)', borderRadius: 10, fontSize: 12, boxShadow: '0 12px 30px rgba(0,0,0,0.5)' }} />
              <Area type="monotone" dataKey="normal" stroke="#10b981" fill="url(#gNor)" strokeWidth={2} dot={false} />
              <Area type="monotone" dataKey="attack" stroke="#ef4444" fill="url(#gAtk)" strokeWidth={2} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel">
          <h3><Eye size={15} /> Attack Distribution</h3>
          {buildAttackDistribution(flows).length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={buildAttackDistribution(flows)} cx="50%" cy="48%" innerRadius={52} outerRadius={82}
                  dataKey="value" paddingAngle={3} stroke="none">
                  {buildAttackDistribution(flows).map((e, i) => <Cell key={i} fill={e.color} />)}
                </Pie>
                <Tooltip contentStyle={{ background: '#151d35', border: '1px solid rgba(255,255,255,0.07)', borderRadius: 10, fontSize: 12 }} />
                <Legend iconType="circle" iconSize={7} wrapperStyle={{ fontSize: 11, color: '#94a3b8' }} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-state">
              <Eye size={32} />
              <div>No attack data yet</div>
              <div style={{ fontSize: 11, marginTop: 4 }}>Run a simulation to populate</div>
            </div>
          )}
        </div>
      </div>

      <div className="feed-panel">
        <h3><Activity size={15} /> Recent Detections</h3>
        {flows.length > 0
          ? <FlowTable flows={flows.slice(0, 10)} />
          : <div className="empty-state">
              <Server size={28} />
              <div>No detections yet</div>
              <div style={{ fontSize: 11, marginTop: 4 }}>Start a live capture or run the attack simulation</div>
            </div>
        }
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// PIPELINE VIEW
// ═══════════════════════════════════════════
function PipelineView() {
  return (
    <>
      <div className="page-header">
        <div>
          <h2>Multi-Pass Detection Pipeline</h2>
          <div className="subtitle">4-model ensemble — each model analyzes traffic from a unique perspective</div>
        </div>
      </div>

      <div className="pipeline-flow">
        {MODELS.map((m, i) => (
          <div key={m.pass} style={{ display: 'flex', alignItems: 'center', gap: 6, flex: 1 }}>
            <div className="pipeline-step">
              <div className="step-name" style={{ color: m.color }}>Pass {m.pass}</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 6 }}>{m.name}</div>
              <div className="step-score" style={{ color: m.color }}>{m.accuracy}%</div>
              <div style={{ fontSize: 10, color: 'var(--text-ghost)', marginTop: 4 }}>Weight: {m.weight}%</div>
            </div>
            {i < MODELS.length - 1 && <div className="pipeline-arrow"><ChevronRight size={16} /></div>}
          </div>
        ))}
        <div className="pipeline-arrow"><ArrowRight size={16} /></div>
        <div className="pipeline-step" style={{ border: '1px solid rgba(59,130,246,0.35)', boxShadow: '0 0 25px rgba(59,130,246,0.1)' }}>
          <div className="step-name" style={{ color: 'var(--accent-blue)' }}>★ COMBINED</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 6 }}>Weighted Ensemble</div>
          <div className="step-score" style={{ color: 'var(--accent-blue)' }}>99.74%</div>
          <div style={{ fontSize: 10, color: 'var(--accent-green)', marginTop: 4 }}>AUC: 0.9999</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-panel">
          <h3><BarChart3 size={15} /> Accuracy Comparison</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={[
              { name: 'Isolation Forest', accuracy: 81.6, fill: '#ef4444' },
              { name: 'LSTM+Attention', accuracy: 97.9, fill: '#f59e0b' },
              { name: 'GNN (GAT)', accuracy: 98.4, fill: '#10b981' },
              { name: 'Random Forest', accuracy: 99.3, fill: '#3b82f6' },
              { name: '★ Pipeline', accuracy: 99.74, fill: '#8b5cf6' },
            ]} layout="vertical" margin={{ left: 110 }}>
              <XAxis type="number" domain={[75, 100]} stroke="#334155" fontSize={10} tickLine={false} axisLine={false} />
              <YAxis type="category" dataKey="name" stroke="#64748b" fontSize={11} tickLine={false} axisLine={false} width={105} />
              <Tooltip contentStyle={{ background: '#151d35', border: '1px solid rgba(255,255,255,0.07)', borderRadius: 10, fontSize: 12 }} formatter={v => `${v}%`} />
              <Bar dataKey="accuracy" radius={[0, 6, 6, 0]} barSize={24}>
                {['#ef4444','#f59e0b','#10b981','#3b82f6','#8b5cf6'].map((c, i) => <Cell key={i} fill={c} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel">
          <h3><Target size={15} /> Model Radar</h3>
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={RADAR_DATA}>
              <PolarGrid stroke="rgba(255,255,255,0.06)" />
              <PolarAngleAxis dataKey="metric" tick={{ fontSize: 10, fill: '#64748b' }} />
              <PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
              <Radar name="IF" dataKey="IF" stroke="#ef4444" fill="#ef4444" fillOpacity={0.06} strokeWidth={1.5} />
              <Radar name="LSTM" dataKey="LSTM" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.06} strokeWidth={1.5} />
              <Radar name="GNN" dataKey="GNN" stroke="#10b981" fill="#10b981" fillOpacity={0.06} strokeWidth={1.5} />
              <Radar name="RF" dataKey="RF" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.08} strokeWidth={2} />
              <Legend iconType="circle" iconSize={6} wrapperStyle={{ fontSize: 10 }} />
              <Tooltip contentStyle={{ background: '#151d35', border: '1px solid rgba(255,255,255,0.07)', borderRadius: 10, fontSize: 11 }} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Pipeline formula */}
      <div className="chart-panel" style={{ textAlign: 'center', padding: '28px 20px' }}>
        <h3 style={{ justifyContent: 'center' }}><Cpu size={15} /> Weighted Score Formula</h3>
        <div style={{ fontFamily: 'JetBrains Mono', fontSize: 14, color: 'var(--text-secondary)', padding: '14px 0', position: 'relative', zIndex: 1 }}>
          <span style={{ color: '#ef4444' }}>0.10</span> × IF + <span style={{ color: '#f59e0b' }}>0.25</span> × LSTM + <span style={{ color: '#10b981' }}>0.30</span> × GNN + <span style={{ color: '#3b82f6' }}>0.35</span> × RF = <span style={{ color: '#8b5cf6', fontWeight: 700 }}>Final Score</span>
        </div>
        <div style={{ fontSize: 12, color: 'var(--text-muted)', position: 'relative', zIndex: 1 }}>Score ≥ 0.5 → <span style={{ color: 'var(--accent-red)', fontWeight: 600 }}>ATTACK</span> · Score &lt; 0.5 → <span style={{ color: 'var(--accent-green)', fontWeight: 600 }}>NORMAL</span></div>
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// MODELS VIEW
// ═══════════════════════════════════════════
function ModelsView() {
  return (
    <>
      <div className="page-header">
        <div>
          <h2>Model Architecture</h2>
          <div className="subtitle">Performance metrics and architecture details for each detection pass</div>
        </div>
      </div>

      <div className="models-grid">
        {MODELS.map(m => (
          <div className="model-card" key={m.pass}>
            <div className="pass">Pass {m.pass}</div>
            <div className="name" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <m.icon size={15} color={m.color} /> {m.name}
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 14, position: 'relative', zIndex: 1 }}>{m.desc}</div>
            <div className="metric"><span className="k">Type</span><span className="v">{m.type}</span></div>
            <div className="metric"><span className="k">Accuracy</span><span className="v" style={{ color: m.color }}>{m.accuracy}%</span></div>
            <div className="metric"><span className="k">FPR</span><span className="v">{m.fpr}%</span></div>
            {m.auc && <div className="metric"><span className="k">ROC-AUC</span><span className="v">{m.auc}</span></div>}
            <div className="metric"><span className="k">Weight</span><span className="v">{m.weight}%</span></div>
            <div className="weight-bar">
              <div className="fill" style={{ width: `${m.weight * 2.8}%`, background: m.color }} />
            </div>
          </div>
        ))}
      </div>

      {/* Confusion Matrix */}
      <div className="chart-panel">
        <h3><Shield size={15} /> Pipeline Confusion Matrix <span style={{ fontSize: 11, color: 'var(--text-ghost)', fontWeight: 400, marginLeft: 8 }}>50,000 test flows</span></h3>
        <div style={{ display: 'grid', gridTemplateColumns: '130px 1fr 1fr', gap: 3, maxWidth: 520, margin: '24px auto', position: 'relative', zIndex: 1 }}>
          <div></div>
          <div style={{ textAlign: 'center', fontSize: 11, color: 'var(--text-muted)', padding: 8, fontWeight: 600 }}>Pred. Normal</div>
          <div style={{ textAlign: 'center', fontSize: 11, color: 'var(--text-muted)', padding: 8, fontWeight: 600 }}>Pred. Attack</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', padding: 10, display: 'flex', alignItems: 'center', fontWeight: 600 }}>Actual Normal</div>
          <div style={{ background: 'rgba(16,185,129,0.1)', padding: 18, textAlign: 'center', borderRadius: 10, fontWeight: 800, fontSize: 20, border: '1px solid rgba(16,185,129,0.12)' }}>41,488</div>
          <div style={{ background: 'rgba(239,68,68,0.05)', padding: 18, textAlign: 'center', borderRadius: 10, fontWeight: 600, color: 'var(--text-muted)', fontSize: 16, border: '1px solid rgba(239,68,68,0.08)' }}>57</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', padding: 10, display: 'flex', alignItems: 'center', fontWeight: 600 }}>Actual Attack</div>
          <div style={{ background: 'rgba(239,68,68,0.05)', padding: 18, textAlign: 'center', borderRadius: 10, fontWeight: 600, color: 'var(--text-muted)', fontSize: 16, border: '1px solid rgba(239,68,68,0.08)' }}>73</div>
          <div style={{ background: 'rgba(59,130,246,0.1)', padding: 18, textAlign: 'center', borderRadius: 10, fontWeight: 800, fontSize: 20, color: 'var(--accent-blue)', border: '1px solid rgba(59,130,246,0.15)' }}>8,382</div>
        </div>
        <div style={{ textAlign: 'center', fontSize: 11, color: 'var(--text-ghost)', marginTop: 8, position: 'relative', zIndex: 1 }}>
          Precision: 99.32% · Recall: 99.14% · F1: 0.9923 · FPR: 0.14%
        </div>
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// LIVE FEED VIEW
// ═══════════════════════════════════════════
function LiveFeedView({ flows }) {
  return (
    <>
      <div className="page-header">
        <div>
          <h2>Live Detection Feed</h2>
          <div className="subtitle">Real-time flow analysis · {flows.length} flows in memory</div>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <span className="dot" style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--accent-green)', display: 'inline-block', animation: 'pulse-glow 2s infinite', boxShadow: '0 0 6px rgba(16,185,129,0.5)' }}></span>
          <span style={{ fontSize: 12, color: 'var(--accent-green)', fontWeight: 600 }}>Live</span>
        </div>
      </div>
      <div className="feed-panel">
        {flows.length > 0
          ? <FlowTable flows={flows} />
          : <div className="empty-state"><Activity size={28} /><div>Waiting for detection events</div></div>
        }
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// THREATS VIEW
// ═══════════════════════════════════════════
function ThreatsView({ flows }) {
  const threats = flows.filter(f => f.isAttack)
  const avgConf = threats.length ? (threats.reduce((a, t) => a + t.confidence, 0) / threats.length * 100).toFixed(1) : 0
  const typeCounts = {}
  threats.forEach(t => { typeCounts[t.attackType] = (typeCounts[t.attackType] || 0) + 1 })
  const topType = Object.entries(typeCounts).sort((a,b) => b[1]-a[1])[0]

  return (
    <>
      <div className="page-header">
        <div>
          <h2>Threat Intelligence</h2>
          <div className="subtitle">{threats.length} active threats detected across {Object.keys(typeCounts).length} categories</div>
        </div>
      </div>

      <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(3,1fr)' }}>
        <div className="stat-card red">
          <div className="icon-wrap"><Crosshair size={18} /></div>
          <div className="label">Active Threats</div>
          <div className="value">{threats.length}</div>
        </div>
        <div className="stat-card purple">
          <div className="icon-wrap"><Shield size={18} /></div>
          <div className="label">Avg Confidence</div>
          <div className="value">{avgConf}%</div>
        </div>
        <div className="stat-card blue">
          <div className="icon-wrap"><Target size={18} /></div>
          <div className="label">Top Threat</div>
          <div className="value" style={{ fontSize: 17 }}>{topType ? topType[0] : '—'}</div>
        </div>
      </div>

      <div className="feed-panel" style={{ marginTop: 16 }}>
        <h3 style={{ color: 'var(--accent-red)' }}><AlertTriangle size={15} /> Threat Details</h3>
        {threats.length > 0
          ? <FlowTable flows={threats} />
          : <div className="empty-state"><Lock size={28} /><div>No threats detected — network is clean</div></div>
        }
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// CAPTURE VIEW (Live Sniffer)
// ═══════════════════════════════════════════
function CaptureView({ simData, flows, polling }) {
  const captureFlows = flows.filter(f => f.scenario === 'Live Capture')
  const liveScenarios = (simData?.scenarios || []).filter(s => s.scenario === 'Live Capture')
  const totalFlows = liveScenarios.reduce((a, s) => a + s.total_flows, 0)
  const totalAttacks = liveScenarios.reduce((a, s) => a + s.attacks_detected, 0)

  // Also show simulation scenario results
  const simScenarios = (simData?.scenarios || []).filter(s => s.scenario !== 'Live Capture')

  return (
    <>
      <div className="page-header">
        <div>
          <h2>Network Sniffer</h2>
          <div className="subtitle">
            {totalFlows > 0 ? `${totalFlows} flows captured · ${totalAttacks} attacks detected` : 'Real-time packet capture and analysis'}
          </div>
        </div>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <button className="run-action-btn demo" onClick={() => {
            fetch(`${API_BASE}/simulate/clear`, { method: 'POST' })
            fetch(`${API_BASE}/run/script`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ script: 'simulate' }) }).catch(() => {})
          }}>
            <Play size={14} /> Run Simulation
          </button>
          <button className="run-action-btn capture" onClick={() => {
            fetch(`${API_BASE}/run/script`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ script: 'capture' }) }).catch(() => {})
          }}>
            <Wifi size={14} /> Start Sniffer
          </button>
          {polling && (
            <>
              <span className="dot" style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--accent-green)', display: 'inline-block', animation: 'pulse-glow 2s infinite', boxShadow: '0 0 6px rgba(16,185,129,0.5)' }}></span>
              <span style={{ fontSize: 11, color: 'var(--accent-green)', fontWeight: 600 }}>Polling</span>
            </>
          )}
        </div>
      </div>

      {totalFlows > 0 && (
        <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
          <div className="stat-card blue">
            <div className="icon-wrap"><Wifi size={18} /></div>
            <div className="label">Flows Captured</div>
            <div className="value">{totalFlows}</div>
          </div>
          <div className="stat-card red">
            <div className="icon-wrap"><AlertTriangle size={18} /></div>
            <div className="label">Attacks Found</div>
            <div className="value">{totalAttacks}</div>
          </div>
          <div className="stat-card green">
            <div className="icon-wrap"><Shield size={18} /></div>
            <div className="label">Detection Rate</div>
            <div className="value">{totalFlows > 0 ? ((totalAttacks / totalFlows) * 100).toFixed(1) : 0}%</div>
          </div>
        </div>
      )}

      {/* Simulation scenario results */}
      {simScenarios.length > 0 && (
        <div className="sim-scenarios">
          <h3><Radio size={15} /> Simulation Scenarios</h3>
          <div className="scenario-grid">
            {simScenarios.map((s, i) => (
              <div className="scenario-card" key={i}>
                <div className="scenario-header">
                  <span className="scenario-icon">{s.scenario.includes('Normal') ? '🟢' : s.scenario.includes('DDoS') ? '🔴' : s.scenario.includes('Port') ? '🟡' : s.scenario.includes('SSH') ? '🟠' : '🔵'}</span>
                  <span className="scenario-name">{s.scenario}</span>
                </div>
                <div className="scenario-stats">
                  <div className="scenario-stat"><span className="k">Flows</span><span className="v">{s.total_flows}</span></div>
                  <div className="scenario-stat"><span className="k">Attacks</span><span className="v" style={{ color: s.attacks_detected > 0 ? 'var(--accent-red)' : 'var(--accent-green)' }}>{s.attacks_detected}</span></div>
                  <div className="scenario-stat"><span className="k">Time</span><span className="v">{s.processing_time_ms?.toFixed(0) || 0}ms</span></div>
                  <div className="scenario-stat"><span className="k">Rate</span><span className="v" style={{ color: 'var(--accent-cyan)' }}>{s.total_flows > 0 ? ((s.attacks_detected/s.total_flows)*100).toFixed(0) : 0}%</span></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="feed-panel">
        <h3><Activity size={15} /> Detection Stream</h3>
        {(captureFlows.length > 0 || flows.filter(f => f.scenario).length > 0)
          ? <FlowTable flows={[...captureFlows, ...flows.filter(f => f.scenario && f.scenario !== 'Live Capture')].slice(0, 30)} />
          : <div className="empty-state"><Wifi size={28} /><div>No packets captured yet</div><div style={{ fontSize: 11, marginTop: 4 }}>Click "Start Sniffer" or "Run Simulation"</div></div>
        }
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// ATTACKS VIEW
// ═══════════════════════════════════════════
function AttacksView() {
  return (
    <>
      <div className="page-header">
        <div>
          <h2>Attack Launcher</h2>
          <div className="subtitle">Execute network attack simulations against a target device</div>
        </div>
      </div>

      <div className="sim-instructions">
        <div style={{ marginBottom: 24, position: 'relative', zIndex: 1 }}>
          <label style={{ fontSize: 12, fontWeight: 700, display: 'block', marginBottom: 8, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.8px' }}>Target IP Address</label>
          <input id="target-ip" type="text" defaultValue="127.0.0.1" placeholder="e.g. 192.168.43.1" className="target-ip-input" style={{ width: '280px' }} />
          <div style={{ fontSize: 11, color: 'var(--text-ghost)', marginTop: 6 }}>Enter the target device IP on your private hotspot network</div>
        </div>

        <div className="attack-btn-grid" style={{ gridTemplateColumns: 'repeat(2, 1fr)', gap: 14 }}>
          {[
            { key: 'syn_flood', label: 'SYN Flood (DDoS)', icon: Zap, color: 'red', desc: 'Sends rapid TCP SYN packets to overwhelm the target — classic volumetric DDoS' },
            { key: 'port_scan', label: 'Port Scanner', icon: Eye, color: 'amber', desc: 'Probes ports sequentially to discover open services — network reconnaissance' },
            { key: 'ssh_brute', label: 'SSH Brute Force', icon: Lock, color: 'orange', desc: 'Attempts multiple SSH login credentials — automated credential stuffing' },
            { key: 'normal_traffic', label: 'Normal Traffic', icon: CheckCircle, color: 'green', desc: 'Generates benign HTTP/DNS requests — baseline comparison traffic', noIP: true },
          ].map(atk => (
            <div className="attack-card" key={atk.key}>
              <button className={`run-action-btn attack ${atk.color}`} style={{ width: '100%' }} onClick={() => {
                const ip = document.getElementById('target-ip')?.value || '127.0.0.1'
                const body = atk.noIP ? { script: atk.key } : { script: atk.key, target_ip: ip }
                fetch(`${API_BASE}/run/script`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).catch(() => {})
              }}>
                <atk.icon size={15} /> {atk.label}
              </button>
              <div style={{ fontSize: 11, color: 'var(--text-ghost)', marginTop: 8, lineHeight: 1.5 }}>{atk.desc}</div>
            </div>
          ))}
        </div>

        <div style={{ marginTop: 20, padding: '12px 16px', background: 'rgba(245, 158, 11, 0.06)', border: '1px solid rgba(245, 158, 11, 0.12)', borderRadius: 'var(--radius-sm)', fontSize: 11, color: 'var(--accent-amber)', position: 'relative', zIndex: 1, lineHeight: 1.5 }}>
          ⚠️ Attack scripts require Administrator privileges and Npcap. Only use on your own isolated private network.
        </div>
      </div>
    </>
  )
}


// ═══════════════════════════════════════════
// CROSS-DATASET VIEW
// ═══════════════════════════════════════════
function CrossDatasetView() {
  const metrics2017 = { accuracy: 99.74, precision: 99.32, recall: 99.14, f1: 99.23, auc: 99.99, fpr: 0.14 }
  const metrics2018 = { accuracy: 77.50, precision: 96.09, recall: 14.31, f1: 24.92, auc: 77.86, fpr: 0.21 }
  const perModel2018 = { 'Isolation Forest': 70.22, 'LSTM+Attention': 77.87, 'GNN (GAT)': 76.92, 'Random Forest': 73.77, 'Pipeline': 77.50 }

  const attackBreakdown = [
    { type: 'DoS-SlowHTTPTest', detected: 761, total: 761, rate: 100 },
    { type: 'FTP-BruteForce', detected: 1004, total: 1004, rate: 100 },
    { type: 'DoS-Slowloris', detected: 38, total: 61, rate: 62.3 },
    { type: 'DoS-GoldenEye', detected: 42, total: 229, rate: 18.3 },
    { type: 'Infilteration', detected: 21, total: 2260, rate: 0.9 },
    { type: 'DoS-Hulk', detected: 1, total: 2454, rate: 0 },
    { type: 'Bot', detected: 0, total: 1495, rate: 0 },
    { type: 'DDOS-HOIC', detected: 0, total: 3773, rate: 0 },
    { type: 'SSH-Bruteforce', detected: 0, total: 996, rate: 0 },
  ]

  const comparisonData = ['Accuracy', 'Precision', 'Recall', 'F1', 'AUC'].map(m => ({
    metric: m,
    '2017': metrics2017[m.toLowerCase()],
    '2018': metrics2018[m.toLowerCase()],
  }))

  return (
    <>
      <div className="page-header">
        <div>
          <h2>Cross-Dataset Generalization</h2>
          <div className="subtitle">Trained on CIC-IDS2017 → Tested on CSE-CIC-IDS2018 · 50,000 flows</div>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center', padding: '6px 14px', background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.15)', borderRadius: 'var(--radius-sm)', fontSize: 11, color: 'var(--accent-amber)' }}>
          <FlaskConical size={13} /> Cross-validation test
        </div>
      </div>

      <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(4, 1fr)' }}>
        <div className="stat-card blue">
          <div className="icon-wrap"><Shield size={18} /></div>
          <div className="label">2018 Accuracy</div>
          <div className="value">{metrics2018.accuracy}%</div>
          <div className="change down">-22.24% vs 2017</div>
        </div>
        <div className="stat-card green">
          <div className="icon-wrap"><CheckCircle size={18} /></div>
          <div className="label">2018 Precision</div>
          <div className="value">{metrics2018.precision}%</div>
          <div className="change up">96% of flags are real attacks</div>
        </div>
        <div className="stat-card red">
          <div className="icon-wrap"><Target size={18} /></div>
          <div className="label">2018 Recall</div>
          <div className="value">{metrics2018.recall}%</div>
          <div className="change down">Conservative — new attack variants</div>
        </div>
        <div className="stat-card purple">
          <div className="icon-wrap"><TrendingUp size={18} /></div>
          <div className="label">2018 ROC-AUC</div>
          <div className="value">{(metrics2018.auc / 100).toFixed(4)}</div>
          <div className="change up">Model separates normal from attack</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-panel">
          <h3><BarChart3 size={15} /> CIC-IDS2017 vs CSE-CIC-IDS2018</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: 10, bottom: 5 }}>
              <XAxis dataKey="metric" stroke="#64748b" fontSize={11} tickLine={false} axisLine={false} />
              <YAxis domain={[0, 105]} stroke="#334155" fontSize={10} tickLine={false} axisLine={false} />
              <Tooltip contentStyle={{ background: '#151d35', border: '1px solid rgba(255,255,255,0.07)', borderRadius: 10, fontSize: 12 }} formatter={v => `${v}%`} />
              <Legend iconType="circle" iconSize={7} wrapperStyle={{ fontSize: 11 }} />
              <Bar dataKey="2017" name="CIC-IDS2017 (Train)" fill="#3b82f6" radius={[6, 6, 0, 0]} barSize={30} />
              <Bar dataKey="2018" name="CSE-CIC-IDS2018 (Cross)" fill="#ef4444" radius={[6, 6, 0, 0]} barSize={30} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel">
          <h3><Target size={15} /> Per-Model Accuracy (2018)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={Object.entries(perModel2018).map(([name, val]) => ({ name: name.length > 10 ? name.substring(0, 10) + '…' : name, fullName: name, accuracy: val }))} margin={{ top: 10 }}>
              <XAxis dataKey="name" stroke="#64748b" fontSize={10} tickLine={false} axisLine={false} />
              <YAxis domain={[0, 100]} stroke="#334155" fontSize={10} tickLine={false} axisLine={false} />
              <Tooltip contentStyle={{ background: '#151d35', border: '1px solid rgba(255,255,255,0.07)', borderRadius: 10, fontSize: 12 }} formatter={v => `${v}%`} labelFormatter={(_, p) => p?.[0]?.payload?.fullName || ''} />
              <Bar dataKey="accuracy" radius={[6, 6, 0, 0]} barSize={36}>
                {['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6'].map((c, i) => <Cell key={i} fill={c} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Attack Type Breakdown */}
      <div className="chart-panel">
        <h3><AlertTriangle size={15} /> Per-Attack-Type Detection on CIC-IDS2018</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: 6, padding: '16px 0', position: 'relative', zIndex: 1 }}>
          {attackBreakdown.map(a => (
            <div key={a.type} style={{ display: 'grid', gridTemplateColumns: '160px 1fr 80px', alignItems: 'center', gap: 12, padding: '6px 0' }}>
              <span style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', textAlign: 'right' }}>{a.type}</span>
              <div style={{ height: 22, background: 'rgba(255,255,255,0.03)', borderRadius: 6, overflow: 'hidden', position: 'relative' }}>
                <div style={{
                  height: '100%', borderRadius: 6, transition: 'width 0.8s ease',
                  width: `${Math.max(a.rate, 1)}%`,
                  background: a.rate >= 80 ? 'linear-gradient(90deg, #10b981, #34d399)' : a.rate >= 30 ? 'linear-gradient(90deg, #f59e0b, #fbbf24)' : a.rate > 0 ? 'linear-gradient(90deg, #ef4444, #f87171)' : 'rgba(100,116,139,0.2)',
                }} />
                <span style={{ position: 'absolute', right: 8, top: '50%', transform: 'translateY(-50%)', fontSize: 10, fontWeight: 700, color: a.rate > 50 ? '#fff' : 'var(--text-muted)' }}>{a.rate}%</span>
              </div>
              <span style={{ fontSize: 10, color: 'var(--text-ghost)', fontFamily: 'JetBrains Mono' }}>{a.detected}/{a.total}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Confusion Matrix */}
      <div className="chart-panel" style={{ maxWidth: 600, margin: '0 auto' }}>
        <h3><Shield size={15} /> Confusion Matrix (CIC-IDS2018) <span style={{ fontSize: 11, fontWeight: 400, color: 'var(--text-ghost)', marginLeft: 8 }}>50,000 flows</span></h3>
        <div style={{ display: 'grid', gridTemplateColumns: '130px 1fr 1fr', gap: 3, maxWidth: 480, margin: '20px auto', position: 'relative', zIndex: 1 }}>
          <div></div>
          <div style={{ textAlign: 'center', fontSize: 11, color: 'var(--text-muted)', padding: 8, fontWeight: 600 }}>Pred. Normal</div>
          <div style={{ textAlign: 'center', fontSize: 11, color: 'var(--text-muted)', padding: 8, fontWeight: 600 }}>Pred. Attack</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', padding: 10, display: 'flex', alignItems: 'center', fontWeight: 600 }}>Actual Normal</div>
          <div style={{ background: 'rgba(16,185,129,0.1)', padding: 16, textAlign: 'center', borderRadius: 10, fontWeight: 800, fontSize: 18, border: '1px solid rgba(16,185,129,0.12)' }}>36,881</div>
          <div style={{ background: 'rgba(239,68,68,0.05)', padding: 16, textAlign: 'center', borderRadius: 10, fontWeight: 600, color: 'var(--text-muted)', fontSize: 15, border: '1px solid rgba(239,68,68,0.08)' }}>76</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', padding: 10, display: 'flex', alignItems: 'center', fontWeight: 600 }}>Actual Attack</div>
          <div style={{ background: 'rgba(239,68,68,0.08)', padding: 16, textAlign: 'center', borderRadius: 10, fontWeight: 600, color: 'var(--accent-red)', fontSize: 15, border: '1px solid rgba(239,68,68,0.1)' }}>11,176</div>
          <div style={{ background: 'rgba(59,130,246,0.1)', padding: 16, textAlign: 'center', borderRadius: 10, fontWeight: 800, fontSize: 18, color: 'var(--accent-blue)', border: '1px solid rgba(59,130,246,0.15)' }}>1,867</div>
        </div>
        <div style={{ textAlign: 'center', fontSize: 11, color: 'var(--text-ghost)', position: 'relative', zIndex: 1, lineHeight: 1.8 }}>
          Precision: 96.09% · Recall: 14.31% · F1: 0.2492 · FPR: 0.21%
        </div>
      </div>

      {/* Key Findings */}
      <div className="chart-panel" style={{ padding: '22px 24px' }}>
        <h3><Eye size={15} /> Key Findings</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, fontSize: 12, color: 'var(--text-secondary)', position: 'relative', zIndex: 1, lineHeight: 1.7 }}>
          <div>
            <div style={{ fontWeight: 700, color: 'var(--accent-green)', marginBottom: 6 }}>✅ Strengths</div>
            <div>• <strong>96.1% precision</strong> — almost zero false alarms</div>
            <div>• <strong>100% detection</strong> on SlowHTTPTest &amp; FTP-BruteForce</div>
            <div>• <strong>0.21% FPR</strong> — only 76 false positives out of 36,957 normal flows</div>
            <div>• Attacks with similar signatures to 2017 are well-detected</div>
          </div>
          <div>
            <div style={{ fontWeight: 700, color: 'var(--accent-amber)', marginBottom: 6 }}>⚠️ Expected Gaps</div>
            <div>• New attack tools (HOIC, LOIC) not seen during training</div>
            <div>• Different attack labels: SSH-Bruteforce ≠ SSH-Patator</div>
            <div>• Model is <strong>conservative</strong> — needs retraining for new variants</div>
            <div>• Threshold tuning (0.5 → 0.3) would improve recall significantly</div>
          </div>
        </div>
      </div>
    </>
  )
}





// ═══════════════════════════════════════════
// FLOW TABLE — Shared component
// ═══════════════════════════════════════════
function FlowTable({ flows }) {
  const hasScenario = flows.some(f => f.scenario)
  return (
    <table className="feed-table">
      <thead>
        <tr>
          <th>Time</th>
          <th>Source</th>
          <th>Port</th>
          <th>Verdict</th>
          <th>Classification</th>
          <th>Confidence</th>
          {hasScenario && <th>Source</th>}
        </tr>
      </thead>
      <tbody>
        {flows.map((f, i) => (
          <tr key={`${f.id}-${i}`}>
            <td style={{ fontFamily: 'JetBrains Mono', fontSize: 11, fontWeight: 500 }}>{f.time}</td>
            <td style={{ fontFamily: 'JetBrains Mono', fontSize: 11 }}>{f.srcIP}</td>
            <td style={{ fontFamily: 'JetBrains Mono', fontSize: 11, fontWeight: 600 }}>{f.dstPort}</td>
            <td><span className={`tag ${f.isAttack ? 'attack' : 'normal'}`}>{f.isAttack ? 'ATTACK' : 'NORMAL'}</span></td>
            <td><span className={`tag ${f.isAttack ? 'type' : ''}`}>{f.attackType}</span></td>
            <td>
              <div className="confidence-bar">
                <div className="fill" style={{
                  width: `${f.confidence * 100}%`,
                  background: f.confidence > 0.7 ? '#ef4444' : f.confidence > 0.4 ? '#f59e0b' : '#10b981'
                }} />
              </div>
              <span className="confidence-value">{(f.confidence * 100).toFixed(0)}%</span>
            </td>
            {hasScenario && <td><span className="tag type">{f.scenario}</span></td>}
          </tr>
        ))}
      </tbody>
    </table>
  )
}
