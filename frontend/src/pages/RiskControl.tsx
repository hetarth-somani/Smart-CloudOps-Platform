import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis } from 'recharts';
import { motion } from 'framer-motion';
import { ShieldAlert, Filter } from 'lucide-react';

const COLORS = { High: '#ff4d4d', Medium: '#f2b700', Low: '#05e777' };
const API = 'http://localhost:8000/api';

interface Finding {
    id: string; resource_id: string; description: string;
    monthly_saving: number; risk_level: string; confidence: number;
}

interface Stats {
    by_risk: { risk: string; count: number; savings: number }[];
    total_count: number; total_savings: number;
}

const RiskControl: React.FC = () => {
    const [stats, setStats] = useState<Stats | null>(null);
    const [selectedRisk, setSelectedRisk] = useState<string | null>(null);
    const [filtered, setFiltered] = useState<Finding[]>([]);

    useEffect(() => {
        fetch(`${API}/findings/stats`).then(r => r.json()).then(setStats);
    }, []);

    useEffect(() => {
        if (selectedRisk) {
            fetch(`${API}/findings/by-risk/${selectedRisk}`).then(r => r.json()).then(setFiltered);
        }
    }, [selectedRisk]);

    const pieData = stats?.by_risk || [];

    return (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', height: '100%' }}>
            {/* Risk Distribution */}
            <div className="bento-card">
                <div className="tactical-label">RISK_DISTRIBUTION</div>
                <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                        <Pie data={pieData} dataKey="count" nameKey="risk" innerRadius={50} outerRadius={90}
                            paddingAngle={5} onClick={(d) => setSelectedRisk(d.risk)}>
                            {pieData.map((entry, i) => (
                                <Cell key={i} fill={COLORS[entry.risk as keyof typeof COLORS] || '#888'}
                                    stroke={selectedRisk === entry.risk ? '#fff' : 'transparent'} strokeWidth={2} cursor="pointer" />
                            ))}
                        </Pie>
                        <Tooltip contentStyle={{ background: '#1c1f23', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem' }} />
                    </PieChart>
                </ResponsiveContainer>
                <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginTop: '1rem' }}>
                    {pieData.map(d => (
                        <div key={d.risk} onClick={() => setSelectedRisk(d.risk)}
                            style={{
                                cursor: 'pointer', padding: '0.5rem 1rem', borderRadius: '0.5rem',
                                border: selectedRisk === d.risk ? `1px solid ${COLORS[d.risk as keyof typeof COLORS]}` : '1px solid transparent',
                                background: selectedRisk === d.risk ? 'rgba(255,255,255,0.05)' : 'transparent'
                            }}>
                            <div style={{ fontSize: '0.7rem', color: COLORS[d.risk as keyof typeof COLORS] }}>{d.risk}</div>
                            <div style={{ fontSize: '1.2rem', fontWeight: 700 }}>{d.count}</div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Risk Savings Comparison */}
            <div className="bento-card">
                <div className="tactical-label">SAVINGS_BY_RISK_TIER</div>
                <ResponsiveContainer width="100%" height={250}>
                    <BarChart data={pieData} layout="vertical">
                        <XAxis type="number" hide />
                        <YAxis type="category" dataKey="risk" width={60} tick={{ fill: '#8b949e', fontSize: 12 }} />
                        <Tooltip contentStyle={{ background: '#1c1f23', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem' }} />
                        <Bar dataKey="savings" radius={[0, 8, 8, 0]}>
                            {pieData.map((entry, i) => (
                                <Cell key={i} fill={COLORS[entry.risk as keyof typeof COLORS] || '#888'} />
                            ))}
                        </Bar>
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* Filtered Findings */}
            <div className="bento-card" style={{ gridColumn: 'span 2', overflowY: 'auto', maxHeight: '400px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                    <div className="tactical-label">
                        {selectedRisk ? `FILTERED: ${selectedRisk.toUpperCase()} RISK` : 'CLICK A RISK TIER TO FILTER'}
                    </div>
                    {selectedRisk && (
                        <button onClick={() => setSelectedRisk(null)}
                            style={{
                                background: 'transparent', border: '1px solid rgba(255,255,255,0.08)', color: '#8b949e',
                                padding: '4px 12px', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem'
                            }}>
                            CLEAR FILTER
                        </button>
                    )}
                </div>
                {selectedRisk ? (
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                        <thead>
                            <tr style={{ color: '#8b949e', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
                                <th style={{ padding: '0.75rem 0', textAlign: 'left' }}>RESOURCE</th>
                                <th style={{ textAlign: 'left' }}>DESCRIPTION</th>
                                <th style={{ textAlign: 'left' }}>SAVING</th>
                                <th style={{ textAlign: 'left' }}>CONFIDENCE</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filtered.map((f, i) => (
                                <motion.tr key={f.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.03 }}
                                    style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                    <td style={{ padding: '0.75rem 0', fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{f.resource_id}</td>
                                    <td>{f.description}</td>
                                    <td style={{ color: '#05e777', fontWeight: 700 }}>+${f.monthly_saving.toFixed(2)}</td>
                                    <td style={{ fontFamily: 'var(--font-mono)' }}>{f.confidence}%</td>
                                </motion.tr>
                            ))}
                        </tbody>
                    </table>
                ) : (
                    <div style={{ textAlign: 'center', color: '#8b949e', padding: '3rem' }}>
                        <ShieldAlert size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
                        <p>Select a risk tier from the chart above to view detailed findings.</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default RiskControl;
