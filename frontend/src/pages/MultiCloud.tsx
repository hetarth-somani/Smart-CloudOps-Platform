import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Tooltip, Cell } from 'recharts';
import { motion } from 'framer-motion';
import { Cloud } from 'lucide-react';

const API = 'http://localhost:8000/api';
const PROVIDER_COLORS: Record<string, string> = { AWS: '#ff9900', Azure: '#00a4ef', GCP: '#4285f4' };

interface Finding {
    id: string; resource_id: string; description: string;
    monthly_saving: number; risk_level: string; confidence: number;
}
interface ProviderStat { provider: string; count: number; savings: number }

const MultiCloud: React.FC = () => {
    const [stats, setStats] = useState<{ by_provider: ProviderStat[] } | null>(null);
    const [selectedProvider, setSelectedProvider] = useState<string | null>(null);
    const [providerFindings, setProviderFindings] = useState<Finding[]>([]);

    useEffect(() => {
        fetch(`${API}/findings/stats`).then(r => r.json()).then(setStats);
    }, []);

    useEffect(() => {
        if (selectedProvider) {
            fetch(`${API}/findings/by-provider/${selectedProvider}`).then(r => r.json()).then(setProviderFindings);
        }
    }, [selectedProvider]);

    const providers = stats?.by_provider || [];

    return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', height: '100%' }}>
            {/* Provider Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: `repeat(${Math.max(providers.length, 1)}, 1fr)`, gap: '1.5rem' }}>
                {providers.map((p, i) => (
                    <motion.div key={p.provider} className="bento-card" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: i * 0.1 }} onClick={() => setSelectedProvider(p.provider)}
                        style={{
                            cursor: 'pointer', borderColor: selectedProvider === p.provider ? PROVIDER_COLORS[p.provider] : undefined,
                            boxShadow: selectedProvider === p.provider ? `0 0 20px ${PROVIDER_COLORS[p.provider]}33` : undefined
                        }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                            <div className="tactical-label" style={{ margin: 0, color: PROVIDER_COLORS[p.provider] }}>{p.provider}</div>
                            <Cloud size={24} color={PROVIDER_COLORS[p.provider]} />
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                            <div>
                                <div style={{ fontSize: '0.7rem', color: '#8b949e' }}>RESOURCES</div>
                                <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{p.count}</div>
                            </div>
                            <div>
                                <div style={{ fontSize: '0.7rem', color: '#8b949e' }}>SAVINGS</div>
                                <div style={{ fontSize: '1.5rem', fontWeight: 700, color: '#05e777' }}>${p.savings.toLocaleString()}</div>
                            </div>
                        </div>
                    </motion.div>
                ))}
            </div>

            {/* Comparison Chart */}
            <div className="bento-card" style={{ height: '250px' }}>
                <div className="tactical-label">CLOUD_SAVINGS_COMPARISON</div>
                <ResponsiveContainer width="100%" height="85%">
                    <BarChart data={providers}>
                        <XAxis dataKey="provider" tick={{ fill: '#8b949e', fontSize: 12 }} />
                        <YAxis tick={{ fill: '#8b949e', fontSize: 12 }} />
                        <Tooltip contentStyle={{ background: '#1c1f23', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '0.5rem' }} />
                        <Bar dataKey="savings" radius={[8, 8, 0, 0]}>
                            {providers.map((p, i) => <Cell key={i} fill={PROVIDER_COLORS[p.provider] || '#888'} />)}
                        </Bar>
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* Provider Findings */}
            <div className="bento-card" style={{ flex: 1, overflowY: 'auto' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                    <div className="tactical-label" style={{ margin: 0 }}>
                        {selectedProvider ? `${selectedProvider}_FINDINGS` : 'SELECT_A_PROVIDER'}
                    </div>
                    {selectedProvider && (
                        <button onClick={() => setSelectedProvider(null)}
                            style={{
                                background: 'transparent', border: '1px solid rgba(255,255,255,0.08)', color: '#8b949e',
                                padding: '4px 12px', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem'
                            }}>CLEAR</button>
                    )}
                </div>
                {selectedProvider ? (
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                        <thead>
                            <tr style={{ color: '#8b949e', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
                                <th style={{ padding: '0.75rem 0', textAlign: 'left' }}>RESOURCE</th>
                                <th style={{ textAlign: 'left' }}>DESCRIPTION</th>
                                <th style={{ textAlign: 'left' }}>SAVING</th>
                                <th style={{ textAlign: 'left' }}>RISK</th>
                            </tr>
                        </thead>
                        <tbody>
                            {providerFindings.map((f, i) => (
                                <motion.tr key={f.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}
                                    style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                    <td style={{ padding: '0.75rem 0', fontFamily: 'var(--font-mono)', color: PROVIDER_COLORS[selectedProvider] }}>{f.resource_id}</td>
                                    <td>{f.description}</td>
                                    <td style={{ color: '#05e777', fontWeight: 700 }}>+${f.monthly_saving.toFixed(2)}</td>
                                    <td><span className={`status-pill status-${f.risk_level.toLowerCase()}`}>{f.risk_level}</span></td>
                                </motion.tr>
                            ))}
                        </tbody>
                    </table>
                ) : (
                    <div style={{ textAlign: 'center', color: '#8b949e', padding: '3rem' }}>
                        <Cloud size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
                        <p>Click a cloud provider card above to drill into its findings.</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default MultiCloud;
