import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Search, ChevronDown, ChevronRight, Database } from 'lucide-react';

const API = 'http://localhost:8000/api';

interface ResourceItem {
    id: string; provider: string; resource_type: string; name: string;
    findings_count: number; total_savings: number;
}
interface ResourceDetail {
    id: string; provider: string; resource_type: string; name: string;
    findings: { id: string; description: string; monthly_saving: number; risk_level: string; confidence: number; proposed_action: string }[];
}
interface ResourceStats {
    by_provider: { provider: string; count: number }[];
    by_type: { type: string; count: number }[];
    total: number;
}

const NexusData: React.FC = () => {
    const [resources, setResources] = useState<ResourceItem[]>([]);
    const [stats, setStats] = useState<ResourceStats | null>(null);
    const [search, setSearch] = useState('');
    const [expanded, setExpanded] = useState<string | null>(null);
    const [detail, setDetail] = useState<ResourceDetail | null>(null);

    useEffect(() => {
        fetch(`${API}/resources/`).then(r => r.json()).then(setResources);
        fetch(`${API}/resources/stats`).then(r => r.json()).then(setStats);
    }, []);

    const toggleExpand = async (id: string) => {
        if (expanded === id) { setExpanded(null); setDetail(null); return; }
        setExpanded(id);
        const res = await fetch(`${API}/resources/${id}`);
        setDetail(await res.json());
    };

    const filtered = resources.filter(r =>
        r.name?.toLowerCase().includes(search.toLowerCase()) ||
        r.id.toLowerCase().includes(search.toLowerCase()) ||
        r.provider.toLowerCase().includes(search.toLowerCase())
    );

    const providerColors: Record<string, string> = { AWS: '#ff9900', Azure: '#00a4ef', GCP: '#4285f4' };

    return (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: '1.5rem', height: '100%' }}>
            {/* Resource Table */}
            <div className="bento-card" style={{ overflowY: 'auto' }}>
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', marginBottom: '1.5rem' }}>
                    <div className="tactical-label" style={{ margin: 0 }}>RESOURCE_NEXUS</div>
                    <div style={{
                        flex: 1, display: 'flex', alignItems: 'center', gap: '8px', padding: '0.5rem 1rem',
                        background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem'
                    }}>
                        <Search size={14} color="#8b949e" />
                        <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search resources..."
                            style={{ background: 'transparent', border: 'none', color: '#f0f2f5', outline: 'none', width: '100%', fontSize: '0.85rem' }} />
                    </div>
                </div>

                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                    <thead>
                        <tr style={{ color: '#8b949e', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
                            <th style={{ padding: '0.75rem 0', textAlign: 'left', width: 30 }}></th>
                            <th style={{ textAlign: 'left' }}>NAME</th>
                            <th style={{ textAlign: 'left' }}>PROVIDER</th>
                            <th style={{ textAlign: 'left' }}>TYPE</th>
                            <th style={{ textAlign: 'left' }}>FINDINGS</th>
                            <th style={{ textAlign: 'left' }}>SAVINGS</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filtered.slice(0, 50).map((r, i) => (
                            <React.Fragment key={r.id}>
                                <motion.tr initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}
                                    onClick={() => toggleExpand(r.id)}
                                    style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', cursor: 'pointer' }}>
                                    <td style={{ padding: '0.75rem 0' }}>
                                        {expanded === r.id ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                                    </td>
                                    <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{r.name || r.id}</td>
                                    <td><span style={{ color: providerColors[r.provider] || '#fff' }}>{r.provider}</span></td>
                                    <td>{r.resource_type}</td>
                                    <td>{r.findings_count}</td>
                                    <td style={{ color: '#05e777', fontWeight: 700 }}>${r.total_savings.toFixed(2)}</td>
                                </motion.tr>
                                {expanded === r.id && detail && (
                                    <tr>
                                        <td colSpan={6} style={{ padding: '1rem', background: 'rgba(0,209,255,0.03)' }}>
                                            <div className="tactical-label">FINDINGS FOR {detail.name || detail.id}</div>
                                            {detail.findings.length === 0 ? <p style={{ color: '#8b949e' }}>No findings for this resource.</p> : null}
                                            {detail.findings.map(f => (
                                                <div key={f.id} style={{
                                                    display: 'flex', justifyContent: 'space-between', padding: '0.5rem 0',
                                                    borderBottom: '1px solid rgba(255,255,255,0.05)', fontSize: '0.8rem'
                                                }}>
                                                    <span>{f.description}</span>
                                                    <span style={{ color: '#05e777', fontWeight: 700 }}>+${f.monthly_saving.toFixed(2)}</span>
                                                </div>
                                            ))}
                                        </td>
                                    </tr>
                                )}
                            </React.Fragment>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Stats Sidebar */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div className="bento-card">
                    <div className="tactical-label">TOTAL_RESOURCES</div>
                    <div className="metric-value">{stats?.total || 0}</div>
                </div>
                <div className="bento-card">
                    <div className="tactical-label">BY_PROVIDER</div>
                    {stats?.by_provider.map(p => (
                        <div key={p.provider} style={{
                            display: 'flex', justifyContent: 'space-between', padding: '0.5rem 0',
                            borderBottom: '1px solid rgba(255,255,255,0.05)'
                        }}>
                            <span style={{ color: providerColors[p.provider] || '#fff' }}>{p.provider}</span>
                            <span style={{ fontWeight: 700 }}>{p.count}</span>
                        </div>
                    ))}
                </div>
                <div className="bento-card" style={{ flex: 1 }}>
                    <div className="tactical-label">TOP_RESOURCE_TYPES</div>
                    {stats?.by_type.slice(0, 8).map(t => (
                        <div key={t.type} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.4rem 0' }}>
                            <span style={{ fontSize: '0.8rem' }}>{t.type}</span>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <div style={{ width: `${Math.min(t.count * 3, 80)}px`, height: 4, background: 'var(--primary)', borderRadius: 2 }} />
                                <span style={{ fontSize: '0.75rem', color: '#8b949e' }}>{t.count}</span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default NexusData;
