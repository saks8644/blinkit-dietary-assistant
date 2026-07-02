// frontend/src/components/AgentBrainTrace.tsx
import React, { useEffect, useRef } from 'react';
import { Terminal } from 'lucide-react';

interface AgentBrainTraceProps {
  trace: string[];
}

export const AgentBrainTrace: React.FC<AgentBrainTraceProps> = ({ trace }) => {
  const terminalEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Auto-scroll to bottom of terminal when logs update
    if (terminalEndRef.current) {
      terminalEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [trace]);

  if (trace.length === 0) {
    return null;
  }

  const getLineStyle = (line: string) => {
    if (line.includes('✅') || line.includes('Selected')) {
      return { color: '#34d399' }; // emerald
    }
    if (line.includes('❌') || line.includes('Failed') || line.includes('Skipped')) {
      return { color: '#fb7185' }; // rose
    }
    if (line.includes('⚠️') || line.includes('Warning') || line.includes('Compromise')) {
      return { color: '#fbbf24' }; // yellow/orange
    }
    if (line.includes('🔎') || line.includes('Searching')) {
      return { color: '#60a5fa' }; // blue
    }
    if (line.includes('🤖')) {
      return { color: '#a78bfa', fontWeight: 'bold' }; // purple
    }
    if (line.includes('---')) {
      return { color: '#475569', textAlign: 'center' as const };
    }
    return { color: '#cbd5e1' };
  };

  return (
    <div className="glass-panel fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', flex: 1 }}>
      <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
        <Terminal size={18} style={{ color: '#10b981' }} />
        Agent Live Brain Trace
      </h3>
      
      <div className="console-trace">
        {trace.map((line, idx) => (
          <div key={idx}>
            {line.includes('---') ? (
              <div className="console-divider" />
            ) : (
              <div className="console-line" style={getLineStyle(line)}>
                {line}
              </div>
            )}
          </div>
        ))}
        <div ref={terminalEndRef} />
      </div>
    </div>
  );
};
