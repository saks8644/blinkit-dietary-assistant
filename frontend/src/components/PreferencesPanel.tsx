// frontend/src/components/PreferencesPanel.tsx
import React from 'react';
import { Settings, ShieldAlert } from 'lucide-react';

interface PreferencesPanelProps {
  healthCondition: string;
  onHealthConditionChange: (val: string) => void;
  smartOptimize: boolean;
  onSmartOptimizeChange: (val: boolean) => void;
  fallbackPolicy: string;
  onFallbackPolicyChange: (val: string) => void;
  dietaryChecks: boolean;
  onDietaryChecksChange: (val: boolean) => void;
}

const HEALTH_TAGS = [
  { label: "Diabetes (Sugar)", value: "Diabetes" },
  { label: "Hypertension (Salt)", value: "Hypertension" },
  { label: "Celiac (Gluten)", value: "Celiac Disease" },
  { label: "Lactose Intolerant", value: "Lactose Intolerance" },
  { label: "Nut Allergy", value: "Nut Allergy" },
  { label: "Rheumatoid Arthritis", value: "Rheumatoid Arthritis" },
  { label: "Gout (Uric Acid)", value: "Gout" }
];

export const PreferencesPanel: React.FC<PreferencesPanelProps> = ({
  healthCondition,
  onHealthConditionChange,
  smartOptimize,
  onSmartOptimizeChange,
  fallbackPolicy,
  onFallbackPolicyChange,
  dietaryChecks,
  onDietaryChecksChange
}) => {
  return (
    <div className="glass-panel fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
        <Settings size={18} style={{ color: '#10b981' }} />
        2. Dietary Constraints & Settings
      </h3>
      
      {/* Health Conditions */}
      <div>
        <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 500, color: '#e2e8f0', marginBottom: '0.5rem' }}>
          Enter Health Issue / Disease
        </label>
        
        <input
          type="text"
          className="custom-input"
          placeholder="e.g. Diabetes, Celiac, Hypertension, Kidney Disease..."
          value={healthCondition}
          onChange={(e) => onHealthConditionChange(e.target.value)}
        />
        
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginTop: '0.5rem' }}>
          {HEALTH_TAGS.map((tag, idx) => (
            <button
              key={idx}
              type="button"
              className="btn-secondary"
              style={{ 
                padding: '0.25rem 0.5rem', 
                fontSize: '0.75rem',
                background: healthCondition.toLowerCase() === tag.value.toLowerCase() ? 'rgba(16, 185, 129, 0.15)' : 'rgba(255, 255, 255, 0.02)',
                borderColor: healthCondition.toLowerCase() === tag.value.toLowerCase() ? 'rgba(16, 185, 129, 0.4)' : 'rgba(255, 255, 255, 0.08)'
              }}
              onClick={() => onHealthConditionChange(tag.value)}
            >
              {tag.label}
            </button>
          ))}
        </div>
        
        <p style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.75rem', color: '#64748b', marginTop: '0.5rem' }}>
          <ShieldAlert size={12} style={{ color: '#fbbf24' }} />
          LLM compiles custom avoid-lists based on condition.
        </p>
      </div>

      <hr style={{ border: 'none', borderBottom: '1px solid rgba(255, 255, 255, 0.06)' }} />

      {/* Switches & Selectors */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        
        {/* Dietary Restrictions Toggle */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 500, color: '#e2e8f0' }}>
              Dietary Restrictions & Safety Scan
            </label>
            <span style={{ fontSize: '0.75rem', color: '#64748b' }}>
              Enable scanning & blocking of unsafe ingredients
            </span>
          </div>
          <label style={{ position: 'relative', display: 'inline-block', width: '44px', height: '24px', cursor: 'pointer' }}>
            <input 
              type="checkbox" 
              style={{ opacity: 0, width: 0, height: 0 }}
              checked={dietaryChecks}
              onChange={(e) => onDietaryChecksChange(e.target.checked)}
            />
            <span style={{
              position: 'absolute',
              top: 0, left: 0, right: 0, bottom: 0,
              background: dietaryChecks ? '#10b981' : '#334155',
              borderRadius: '24px',
              transition: '0.3s',
            }}>
              <span style={{
                position: 'absolute',
                content: '""',
                height: '18px', width: '18px',
                left: dietaryChecks ? '22px' : '3px',
                bottom: '3px',
                background: 'white',
                borderRadius: '50%',
                transition: '0.3s'
              }} />
            </span>
          </label>
        </div>

        {/* Smart Optimize Toggle */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 500, color: '#e2e8f0' }}>
              Smart Optimization
            </label>
            <span style={{ fontSize: '0.75rem', color: '#64748b' }}>
              Sort by ratings & price value index
            </span>
          </div>
          <label style={{ position: 'relative', display: 'inline-block', width: '44px', height: '24px', cursor: 'pointer' }}>
            <input 
              type="checkbox" 
              style={{ opacity: 0, width: 0, height: 0 }}
              checked={smartOptimize}
              onChange={(e) => onSmartOptimizeChange(e.target.checked)}
            />
            <span style={{
              position: 'absolute',
              top: 0, left: 0, right: 0, bottom: 0,
              background: smartOptimize ? '#10b981' : '#334155',
              borderRadius: '24px',
              transition: '0.3s',
            }}>
              <span style={{
                position: 'absolute',
                content: '""',
                height: '18px', width: '18px',
                left: smartOptimize ? '22px' : '3px',
                bottom: '3px',
                background: 'white',
                borderRadius: '50%',
                transition: '0.3s'
              }} />
            </span>
          </label>
        </div>

        {/* Fallback Registry Select */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <label style={{ fontSize: '0.85rem', fontWeight: 500, color: '#e2e8f0' }}>
              Inventory Fallback Policy
            </label>
            <select
              style={{
                background: 'rgba(15, 23, 42, 0.8)',
                border: '1px solid rgba(255, 255, 255, 0.08)',
                borderRadius: '6px',
                padding: '0.25rem 0.5rem',
                fontSize: '0.8rem',
                color: '#e2e8f0',
                outline: 'none'
              }}
              value={fallbackPolicy}
              onChange={(e) => onFallbackPolicyChange(e.target.value)}
            >
              <option value="substitute">Substitute Brand (Rec.)</option>
              <option value="skip">Skip Out-of-Stock</option>
            </select>
          </div>
          <span style={{ fontSize: '0.75rem', color: '#64748b' }}>
            If preferred brand is out-of-stock, grab next best safe item.
          </span>
        </div>

      </div>
    </div>
  );
};
