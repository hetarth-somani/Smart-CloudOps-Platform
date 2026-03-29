import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, ResponsiveContainer, Tooltip, PieChart, Pie, Cell } from 'recharts';
import { motion } from 'framer-motion';
import { TrendingUp, DollarSign, Target, Calculator } from 'lucide-react';

const API = 'http://localhost:8000/api';
const COLORS = ['#00d1ff', '#05e777', '#f2b700', '#ff4d4d', '#a855f7'];

interface Stats {
    total_savings: number; total_count: number; avg_confidence: number;
    by_risk: { risk: string; count: number; savings: number }[];
    by_provider: { provider: string; count: number; savings: number }[];
}

const Financials: React.FC = () => {
    const [stats, setStats] = useState<Stats | null>(null);

    useEffect(() => {
        fetch(`${API}/findings/stats`).then(r => r.json()).then(setStats);
    }, []);

    if (!stats) return <div style={{ padding: '2rem', color: '#8b949e' }}>Loading financial data...</div>;

    const monthly = stats.total_savings;
    const annual = monthly * 12;
    const roi = ((annual / (annual * 0.1)) * 100);

    // Simulated 12-month projection
    const projection = Array.from({ length: 12 }, (_, i) => ({
        month: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][i],
        savings: Math.round(monthly * (0.7 + Math.random() * 0.6)),
        cumulative: Math.round(monthly * (i + 1) * (0.85 + Math.random() * 0.3))
    }));

    return (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gridTemplateRows: '120px 300px 1fr', gap: '1.5rem', height: '100%' }}>
            {/* KPI Cards */}
            <motion.div className="bento-card" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
                    <DollarSign size={16} color="#05e777" />
                    <div className="tactical-label" style={{ margin: 0 }}>MONTHLY_SAVINGS</div>
                </div>
                <div className="metric-value" style={{ color: '#05e777' }}>${monthly.toLocaleString()}</div>
            </motion.div>

            <motion.div className="bento-card" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
                    <TrendingUp size={16} color="#00d1ff" />
                    <div className="tactical-label" style={{ margin: 0 }}>ANNUAL_PROJECTION</div>
                </div>
                <div className="metric-value" style={{ color: '#00d1ff' }}>${annual.toLocaleString()}</div>
            </motion.div>

            <motion.div className="bento-card" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
                    <Target size={16} color="#f2b700" />
                    <div className="tactical-label" style={{ margin: 0 }}>AVG_CONFIDENCE</div>
                </div>
                <div className="metric-value" style={{ color: '#f2b700' }}>{stats.avg_confidence}%</div>
            </motion.div>

            <motion.div className="bento-card" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
                    <Calculator size={16} color="#a855f7" />
                    <div className="tactical-label" style={{ margin: 0 }}>ROI_MULTIPLIER</div>
                </div>
                <div className="metric-value" style={{ color: '#a855f7' }}>{roi.toFixed(0)}x</div>
            </motion.div>

            {/* Savings Trend */}
            <div className="bento-card" style={{ gridColumn: 'span 3' }}>
                <div className="tactical-label">12_MONTH_SAVINGS_PROJECTION</div>
                <ResponsiveContainer width="100%" height="85%">
                    <AreaChart data={projection}>
                        <defs>
                            <linearGradient id="grad1" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#05e777" stopOpacity={0.3} />
                                <stop offset="95%" stopColor="#05e777" stopOpacity={0} />
                            </linearGradient>
                            <linearGradient id="grad2" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#00d1ff" stopOpacity={0.3} />
                                <stop offset="95%" stopColor="#00d1ff" stopOpacity={0} />
                            </linearGradient>
                        </defs>
                        <XAxis dataKey="month" tick={{ fill: '#8b949e', fontSize: 12 }} />
                        <YAxis tick={{ fill: '#8b949e', fontSize: 12 }} />
                        <Tooltip contentStyle={{ background: '#1c1f23', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem' }} />
                        <Area type="monotone" dataKey="savings" stroke="#05e777" fill="url(#grad1)" />
                        <Area type="monotone" dataKey="cumulative" stroke="#00d1ff" fill="url(#grad2)" />
                    </AreaChart>
                </ResponsiveContainer>
            </div>

            {/* Provider Breakdown Donut */}
            <div className="bento-card">
                <div className="tactical-label">BY_CLOUD_PROVIDER</div>
                <ResponsiveContainer width="100%" height="70%">
                    <PieChart>
                        <Pie data={stats.by_provider} dataKey="savings" nameKey="provider" innerRadius={30} outerRadius={55} paddingAngle={5}>
                            {stats.by_provider.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                        </Pie>
                        <Tooltip contentStyle={{ background: '#1c1f23', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem' }} />
                    </PieChart>
                </ResponsiveContainer>
                {stats.by_provider.map((p, i) => (
                    <div key={p.provider} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', padding: '0.25rem 0' }}>
                        <span style={{ color: COLORS[i % COLORS.length] }}>{p.provider}</span>
                        <span style={{ color: '#8b949e' }}>${p.savings.toLocaleString()}</span>
                    </div>
                ))}
            </div>

            {/* Bottom Detail */}
            <div className="bento-card" style={{ gridColumn: 'span 4', overflowY: 'auto' }}>
                <div className="tactical-label">SAVINGS_BREAKDOWN_BY_RISK_TIER</div>
                <div style={{ display: 'grid', gridTemplateColumns: `repeat(${stats.by_risk.length}, 1fr)`, gap: '1.5rem', marginTop: '1rem' }}>
                    {stats.by_risk.map((r, i) => {
                        const colors: Record<string, string> = { High: '#ff4d4d', Medium: '#f2b700', Low: '#05e777' };
                        const c = colors[r.risk] || '#888';
                        return (
                            <div key={r.risk} style={{ textAlign: 'center' }}>
                                <div style={{ fontSize: '2rem', fontWeight: 700, color: c }}>${r.savings.toLocaleString()}</div>
                                <div style={{ fontSize: '0.75rem', color: '#8b949e', marginTop: '0.25rem' }}>{r.risk} Risk ({r.count} items)</div>
                                <div style={{ width: '100%', height: 4, background: 'rgba(255,255,255,0.05)', borderRadius: 2, marginTop: '0.5rem' }}>
                                    <div style={{ width: `${(r.savings / stats.total_savings) * 100}%`, height: '100%', background: c, borderRadius: 2 }} />
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
};

export default Financials;
