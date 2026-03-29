import React, { useState, useEffect, useCallback } from 'react';
import {
    Activity, Terminal, Cpu, Zap, TrendingUp,
    ShieldAlert, Database, Cloud, PieChart as PieIcon
} from 'lucide-react';
import {
    AreaChart, Area, ResponsiveContainer, Tooltip, PieChart, Pie, Cell
} from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';

import RiskControl from './pages/RiskControl';
import NexusData from './pages/NexusData';
import MultiCloud from './pages/MultiCloud';
import Financials from './pages/Financials';

const API = 'http://localhost:8000/api';
const COLORS = ['#00d1ff', '#05e777', '#f2b700', '#ff4d4d'];

interface Finding {
    id: string; resource_id: string; description: string;
    monthly_saving: number; risk_level: string; confidence: number;
    proposed_action: string;
}
interface Stats {
    total_savings: number; total_count: number; avg_confidence: number;
    by_risk: { risk: string; count: number; savings: number }[];
    by_provider: { provider: string; count: number; savings: number }[];
}

type Page = 'overview' | 'risk' | 'nexus' | 'multicloud' | 'financials';

const App: React.FC = () => {
    const [page, setPage] = useState<Page>('overview');
    const [findings, setFindings] = useState<Finding[]>([]);
    const [stats, setStats] = useState<Stats | null>(null);
    const [isScanning, setIsScanning] = useState(false);
    const [logs, setLogs] = useState<string[]>([
        `[${ts()}] CloudOps Kernel v2.1.0 initialized`,
        `[${ts()}] SQLite backend connected`,
        `[${ts()}] Awaiting operator command...`
    ]);

    const addLog = useCallback((msg: string) => {
        setLogs(prev => [...prev, `[${ts()}] ${msg}`]);
    }, []);

    const fetchAll = useCallback(async () => {
        try {
            const [fRes, sRes] = await Promise.all([
                fetch(`${API}/findings/`), fetch(`${API}/findings/stats`)
            ]);
            const fData = await fRes.json();
            const sData = await sRes.json();
            setFindings(Array.isArray(fData) ? fData : []);
            setStats(sData);
        } catch (e) { addLog('ERROR: Backend unreachable'); }
    }, [addLog]);

    useEffect(() => { fetchAll(); const i = setInterval(fetchAll, 15000); return () => clearInterval(i); }, [fetchAll]);

    const handleScan = async () => {
        setIsScanning(true);
        addLog('[Agent] Initiating tactical multi-cloud sweep...');
        addLog('[Agent] Probing AWS, Azure, GCP endpoints...');
        try {
            const res = await fetch(`${API}/findings/scan`, { method: 'POST' });
            const data = await res.json();
            addLog(`[Agent] ${data.message}`);
            addLog(`[Agent] New savings discovered: $${data.new_savings}`);
            data.findings?.forEach((f: any) => addLog(`  → ${f.description} (+$${f.monthly_saving})`));
            await fetchAll();
        } catch { addLog('[Agent] ERROR: Scan failed'); }
        setIsScanning(false);
    };

    const handleExecute = async (findingId: string, desc: string) => {
        addLog(`[Action] Executing: ${desc}...`);
        try {
            const res = await fetch(`${API}/actions/execute/${findingId}`, { method: 'POST' });
            const data = await res.json();
            if (data.error) { addLog(`[Action] BLOCKED: ${data.error}`); }
            else { addLog(`[Action] APPROVED → Saving $${data.saving}/mo`); }
        } catch { addLog('[Action] ERROR: Execution failed'); }
    };

    const riskData = stats?.by_risk || [];

    return (
        <div className="bento-container">
            <div className="scanline" />

            {/* Sidebar */}
            <aside className="bento-sidebar">
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '3rem' }}>
                    <div className="bento-card" style={{ padding: '0.5rem', borderRadius: '0.75rem', borderColor: 'var(--primary)' }}>
                        <Zap size={24} color="var(--primary)" />
                    </div>
                    <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.4rem' }} className="glowing-text">CLOUDOPS</h2>
                </div>

                <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    <SidebarLink icon={<Activity size={20} />} label="Operational HUD" active={page === 'overview'} onClick={() => setPage('overview')} />
                    <SidebarLink icon={<ShieldAlert size={20} />} label="Risk Control" active={page === 'risk'} onClick={() => setPage('risk')} />
                    <SidebarLink icon={<Database size={20} />} label="Nexus Data" active={page === 'nexus'} onClick={() => setPage('nexus')} />
                    <SidebarLink icon={<Cloud size={20} />} label="Multi-Cloud" active={page === 'multicloud'} onClick={() => setPage('multicloud')} />
                    <SidebarLink icon={<TrendingUp size={20} />} label="Financials" active={page === 'financials'} onClick={() => setPage('financials')} />
                </nav>

                <div style={{ marginTop: 'auto' }} className="bento-card">
                    <div className="tactical-label">SYSTEM_STATUS</div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--secondary)' }}>
                        <div style={{ width: 8, height: 8, background: 'var(--secondary)', borderRadius: '50%', boxShadow: '0 0 10px var(--secondary)' }} />
                        <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>LIVE · {stats?.total_count || 0} NODES</span>
                    </div>
                </div>
            </aside>

            {/* Main Content — switches based on page */}
            <main style={{ overflowY: 'auto', padding: '0.5rem' }}>
                <AnimatePresence mode="wait">
                    <motion.div key={page} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                        transition={{ duration: 0.2 }} style={{ height: '100%' }}>
                        {page === 'overview' && (
                            <OverviewPage findings={findings} stats={stats} riskData={riskData} isScanning={isScanning}
                                onScan={handleScan} onExecute={handleExecute} />
                        )}
                        {page === 'risk' && <RiskControl />}
                        {page === 'nexus' && <NexusData />}
                        {page === 'multicloud' && <MultiCloud />}
                        {page === 'financials' && <Financials />}
                    </motion.div>
                </AnimatePresence>
            </main>

            {/* Agent Console */}
            <aside style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div className="bento-card" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '1rem' }}>
                        <Terminal size={18} color="var(--primary)" />
                        <span className="tactical-label" style={{ margin: 0 }}>AGENT_CONSOLE</span>
                    </div>
                    <div style={{ flex: 1, fontSize: '0.72rem', color: 'var(--primary)', fontFamily: 'var(--font-mono)', overflowY: 'auto' }}>
                        {logs.map((log, i) => (
                            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} key={i} style={{ marginBottom: '0.35rem' }}>{log}</motion.div>
                        ))}
                        {isScanning && <motion.div animate={{ opacity: [0, 1] }} transition={{ repeat: Infinity }}>_</motion.div>}
                    </div>
                </div>
                <div className="bento-card">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '0.75rem' }}>
                        <Cpu size={16} color="var(--primary)" />
                        <span className="tactical-label" style={{ margin: 0 }}>SENTINEL_CORE</span>
                    </div>
                    <p style={{ fontSize: '0.78rem', color: 'var(--text-dim)', lineHeight: 1.5 }}>
                        Model: Ollama/llama3 · Latency: 42ms · {stats?.total_count || 0} nodes under surveillance.
                    </p>
                </div>
            </aside>
        </div>
    );
};

/* ── Overview Page (the default HUD) ── */
const OverviewPage: React.FC<{
    findings: Finding[]; stats: Stats | null;
    riskData: { risk: string; count: number; savings: number }[];
    isScanning: boolean; onScan: () => void; onExecute: (id: string, desc: string) => void;
}> = ({ findings, stats, riskData, isScanning, onScan, onExecute }) => (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gridTemplateRows: '120px 280px 1fr', gap: '1.5rem' }}>
        {/* Metric Row */}
        <div className="bento-card"><div className="tactical-label">MONTHLY_WASTE</div>
            <div className="metric-value" style={{ color: '#05e777' }}>${(stats?.total_savings || 0).toLocaleString()}</div></div>
        <div className="bento-card"><div className="tactical-label">TOTAL_FINDINGS</div>
            <div className="metric-value">{stats?.total_count || 0}</div></div>
        <div className="bento-card"><div className="tactical-label">AVG_CONFIDENCE</div>
            <div className="metric-value" style={{ color: '#00d1ff' }}>{stats?.avg_confidence || 0}%</div></div>
        <div className="bento-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center' }}>
            <button className="btn-glowing" onClick={onScan} disabled={isScanning} style={{ width: '100%' }}>
                {isScanning ? 'SCANNING...' : 'RUN TACTICAL SCAN'}
            </button>
        </div>

        {/* Charts */}
        <div className="bento-card" style={{ gridColumn: 'span 3' }}>
            <div className="tactical-label">SAVINGS_SIGNAL</div>
            <ResponsiveContainer width="100%" height="85%">
                <AreaChart data={findings.slice(0, 30)}>
                    <defs><linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#00d1ff" stopOpacity={0.3} /><stop offset="95%" stopColor="#00d1ff" stopOpacity={0} /></linearGradient></defs>
                    <Area type="monotone" dataKey="monthly_saving" stroke="#00d1ff" fill="url(#areaGrad)" />
                    <Tooltip contentStyle={{ background: '#1c1f23', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem' }} />
                </AreaChart>
            </ResponsiveContainer>
        </div>
        <div className="bento-card">
            <div className="tactical-label">RISK_MAP</div>
            <ResponsiveContainer width="100%" height="70%">
                <PieChart><Pie data={riskData} innerRadius={35} outerRadius={55} paddingAngle={5} dataKey="count">
                    {riskData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}</Pie></PieChart>
            </ResponsiveContainer>
        </div>

        {/* Table */}
        <div className="bento-card" style={{ gridColumn: 'span 4', overflowY: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <div className="tactical-label" style={{ margin: 0 }}>OPERATIONAL_FINDINGS</div>
                <div style={{ display: 'flex', gap: '8px' }}>
                    {riskData.map(r => <div key={r.risk} className={`status-pill status-${r.risk.toLowerCase()}`}>{r.risk}: {r.count}</div>)}
                </div>
            </div>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                <thead><tr style={{ color: '#8b949e', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
                    <th style={{ padding: '0.75rem 0', textAlign: 'left' }}>RESOURCE</th>
                    <th style={{ textAlign: 'left' }}>DESCRIPTION</th><th style={{ textAlign: 'left' }}>SAVING</th>
                    <th style={{ textAlign: 'left' }}>RISK</th><th style={{ textAlign: 'left' }}>CONF</th>
                    <th style={{ textAlign: 'left' }}>ACTION</th>
                </tr></thead>
                <tbody>
                    {findings.slice(0, 20).map((f, i) => (
                        <motion.tr key={f.id} initial={{ opacity: 0, x: -5 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.03 }}
                            style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                            <td style={{ padding: '0.75rem 0', fontFamily: 'var(--font-mono)', color: 'var(--primary)', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f.resource_id}</td>
                            <td>{f.description}</td>
                            <td style={{ color: '#05e777', fontWeight: 700 }}>+${f.monthly_saving.toFixed(2)}</td>
                            <td><span className={`status-pill status-${f.risk_level.toLowerCase()}`}>{f.risk_level}</span></td>
                            <td style={{ fontFamily: 'var(--font-mono)' }}>{f.confidence}%</td>
                            <td><button onClick={() => onExecute(f.id, f.description)}
                                style={{
                                    background: 'transparent', border: '1px solid rgba(255,255,255,0.1)', color: '#f0f2f5',
                                    padding: '4px 12px', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem',
                                    transition: 'all 0.15s'
                                }}>EXECUTE</button></td>
                        </motion.tr>
                    ))}
                </tbody>
            </table>
        </div>
    </div>
);

/* ── Sidebar Link ── */
const SidebarLink = ({ icon, label, active, onClick }: { icon: any; label: string; active: boolean; onClick: () => void }) => (
    <div onClick={onClick} style={{
        display: 'flex', alignItems: 'center', gap: '1rem', padding: '0.85rem 1rem', borderRadius: '1rem', cursor: 'pointer',
        background: active ? 'var(--bg-surface-high)' : 'transparent',
        color: active ? 'var(--primary)' : 'var(--text-dim)',
        border: active ? '1px solid var(--border-bright)' : '1px solid transparent',
        transition: 'all 0.2s'
    }}>
        {icon}<span style={{ fontWeight: 600, fontSize: '0.88rem' }}>{label}</span>
    </div>
);

function ts() { return new Date().toLocaleTimeString('en-US', { hour12: false }); }

export default App;
