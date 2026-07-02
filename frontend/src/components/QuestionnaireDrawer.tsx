// frontend/src/components/QuestionnaireDrawer.tsx
import React, { useState, useEffect } from 'react';
import { X, Sparkles, AlertTriangle, ShieldCheck, Heart, Info } from 'lucide-react';

interface QuestionnaireDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  userToken: string;
  geminiApiKey: string;
  onSaveSuccess: (medicalHistory: string) => void;
}

const ALLERGY_OPTIONS = ["Peanuts", "Tree Nuts", "Milk", "Eggs", "Wheat", "Soy", "Fish", "Shellfish", "Sesame"];

export const QuestionnaireDrawer: React.FC<QuestionnaireDrawerProps> = ({
  isOpen,
  onClose,
  userToken,
  geminiApiKey,
  onSaveSuccess
}) => {
  // Section 1: Absolute Exclusions
  const [allergies, setAllergies] = useState<string[]>([]);
  const [celiac, setCeliac] = useState(false);
  const [lactose, setLactose] = useState(false);

  // Section 2: Chronic Metabolic
  const [diabetes, setDiabetes] = useState(false);
  const [hypertension, setHypertension] = useState(false);
  const [hyperlipidemia, setHyperlipidemia] = useState(false);

  // Section 3: Advanced Internal
  const [kidney, setKidney] = useState(false);
  const [giDisorder, setGiDisorder] = useState(false);
  const [gout, setGout] = useState(false);

  // Section 4: Food-Drug Interactions
  const [bloodThinners, setBloodThinners] = useState(false);
  const [statins, setStatins] = useState(false);
  const [aceInhibitors, setAceInhibitors] = useState(false);

  const [isLoading, setIsLoading] = useState(false);
  const [saveStatus, setSaveStatus] = useState('');

  // Fetch current profile answers on open
  useEffect(() => {
    if (isOpen && userToken) {
      setIsLoading(true);
      fetch('http://127.0.0.1:8000/api/auth/profile/', {
        headers: { 'Authorization': `Token ${userToken}` }
      })
        .then(res => res.json())
        .then(data => {
          if (data.questionnaire_answers) {
            const ans = data.questionnaire_answers;
            setAllergies(ans.allergies || []);
            setCeliac(ans.celiac || false);
            setLactose(ans.lactose_intolerant || false);
            setDiabetes(ans.diabetes || false);
            setHypertension(ans.hypertension || false);
            setHyperlipidemia(ans.hyperlipidemia || false);
            setKidney(ans.kidney_disease || false);
            setGiDisorder(ans.gi_disorder || false);
            setGout(ans.gout || false);
            setBloodThinners(ans.blood_thinners || false);
            setStatins(ans.statins || false);
            setAceInhibitors(ans.ace_inhibitors || false);
          }
        })
        .catch(err => console.error("Error loading profile", err))
        .finally(() => setIsLoading(false));
    }
  }, [isOpen, userToken]);

  if (!isOpen) return null;

  const toggleAllergy = (allergy: string) => {
    setAllergies(prev => 
      prev.includes(allergy) 
        ? prev.filter(a => a !== allergy) 
        : [...prev, allergy]
    );
  };

  const handleSave = async () => {
    setIsLoading(true);
    setSaveStatus('AI is analyzing your questionnaire...');
    
    const questionnaire_answers = {
      allergies,
      celiac,
      lactose_intolerant: lactose,
      diabetes,
      hypertension,
      hyperlipidemia,
      kidney_disease: kidney,
      gi_disorder: giDisorder,
      gout,
      blood_thinners: bloodThinners,
      statins,
      ace_inhibitors: aceInhibitors
    };

    try {
      const response = await fetch('http://127.0.0.1:8000/api/auth/profile/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Token ${userToken}`
        },
        body: JSON.stringify({
          questionnaire_answers,
          gemini_api_key: geminiApiKey
        })
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Failed to compile profile");
      }

      setSaveStatus('Profile Saved! History Book Compiled.');
      onSaveSuccess(data.medical_history_book);
      setTimeout(() => {
        onClose();
        setSaveStatus('');
      }, 1500);
    } catch (err: any) {
      setSaveStatus(`Error: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      inset: 0,
      background: 'rgba(5, 8, 22, 0.75)',
      backdropFilter: 'blur(12px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
      padding: '1rem'
    }} className="fade-in">
      <div className="glass-panel" style={{
        maxWidth: '650px',
        width: '100%',
        maxHeight: '90vh',
        overflowY: 'auto',
        padding: '2.25rem',
        position: 'relative',
        border: '1px solid rgba(255, 255, 255, 0.08)'
      }}>
        {isLoading && saveStatus && (
          <div style={{
            position: 'absolute',
            inset: 0,
            background: 'rgba(11, 19, 41, 0.95)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 10,
            gap: '1rem',
            borderRadius: '12px'
          }}>
            <div className="badge-pulse" style={{ color: '#10b981' }}>
              <Sparkles size={48} className="animate-spin" />
            </div>
            <h4 style={{ color: '#f8fafc', margin: 0, fontFamily: 'Outfit' }}>{saveStatus}</h4>
            <p style={{ fontSize: '0.8rem', color: '#64748b' }}>Structuring guardrails & compiling Medical History Book...</p>
          </div>
        )}

        <button 
          onClick={onClose}
          style={{
            position: 'absolute',
            top: '1.25rem',
            right: '1.25rem',
            background: 'none',
            border: 'none',
            color: '#94a3b8',
            cursor: 'pointer'
          }}
        >
          <X size={20} />
        </button>

        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center', marginBottom: '1.5rem' }}>
          <div style={{
            background: 'rgba(16, 185, 129, 0.1)',
            padding: '0.5rem',
            borderRadius: '8px',
            color: '#10b981'
          }}>
            <Heart size={24} />
          </div>
          <div>
            <h3 style={{ fontSize: '1.4rem', color: '#f8fafc', margin: 0, fontFamily: 'Outfit' }}>
              Setup Health & Medical Profile
            </h3>
            <p style={{ fontSize: '0.8rem', color: '#64748b', margin: 0 }}>
              AI scans ingredients based on these configurations to prevent clinical risks.
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Section 1: Absolute Exclusions */}
          <div style={{ padding: '1rem', background: 'rgba(255, 255, 255, 0.01)', border: '1px solid rgba(255,255,255,0.04)', borderRadius: '10px' }}>
            <h4 style={{ color: '#10b981', margin: '0 0 0.5rem 0', fontSize: '0.95rem', fontFamily: 'Outfit', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <AlertTriangle size={15} style={{ color: '#ef4444' }} />
              1. Absolute Direct Exclusions (Allergies & Intolerances)
            </h4>
            <p style={{ fontSize: '0.75rem', color: '#64748b', margin: '0 0 1rem 0' }}>
              Immediate immune responses or severe digestive illnesses.
            </p>
            
            <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 500, color: '#e2e8f0', marginBottom: '0.5rem' }}>
              Select Diagnosed Food Allergies (Strict Binary Ban):
            </label>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginBottom: '1rem' }}>
              {ALLERGY_OPTIONS.map((alg, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="btn-secondary"
                  style={{
                    padding: '0.25rem 0.5rem',
                    fontSize: '0.75rem',
                    background: allergies.includes(alg) ? 'rgba(239, 68, 68, 0.15)' : 'rgba(255, 255, 255, 0.02)',
                    borderColor: allergies.includes(alg) ? 'rgba(239, 68, 68, 0.4)' : 'rgba(255, 255, 255, 0.08)',
                    color: allergies.includes(alg) ? '#f87171' : '#cbd5e1'
                  }}
                  onClick={() => toggleAllergy(alg)}
                >
                  {alg}
                </button>
              ))}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '0.5rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={celiac} onChange={(e) => setCeliac(e.target.checked)} />
                Celiac Disease (Medically mandatory Gluten-Free)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={lactose} onChange={(e) => setLactose(e.target.checked)} />
                Lactose Intolerance (Dairy sensitive)
              </label>
            </div>
          </div>

          {/* Section 2: Chronic Metabolic */}
          <div style={{ padding: '1rem', background: 'rgba(255, 255, 255, 0.01)', border: '1px solid rgba(255,255,255,0.04)', borderRadius: '10px' }}>
            <h4 style={{ color: '#10b981', margin: '0 0 0.5rem 0', fontSize: '0.95rem', fontFamily: 'Outfit', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Heart size={15} />
              2. Chronic Metabolic & Cardiovascular Conditions
            </h4>
            <p style={{ fontSize: '0.75rem', color: '#64748b', margin: '0 0 1rem 0' }}>
              Requires carbohydrate, sodium, or cholesterol restrictions.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={diabetes} onChange={(e) => setDiabetes(e.target.checked)} />
                Diabetes / Blood Sugar Management (Flags added sugar, high GI, aspartame)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={hypertension} onChange={(e) => setHypertension(e.target.checked)} />
                Hypertension (Checks for hidden sodium, MSG, baking soda)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={hyperlipidemia} onChange={(e) => setHyperlipidemia(e.target.checked)} />
                Hyperlipidemia (High Cholesterol - filters trans fats, saturated palm oil)
              </label>
            </div>
          </div>

          {/* Section 3: Advanced Internal */}
          <div style={{ padding: '1rem', background: 'rgba(255, 255, 255, 0.01)', border: '1px solid rgba(255,255,255,0.04)', borderRadius: '10px' }}>
            <h4 style={{ color: '#10b981', margin: '0 0 0.5rem 0', fontSize: '0.95rem', fontFamily: 'Outfit', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Info size={15} />
              3. Advanced Internal Health (Renal, GI, & Liver)
            </h4>
            <p style={{ fontSize: '0.75rem', color: '#64748b', margin: '0 0 1rem 0' }}>
              Dietary management for organ-specific metabolic limits.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={kidney} onChange={(e) => setKidney(e.target.checked)} />
                Chronic Kidney Disease (CKD) (Regulates Potassium, Phosphorus, excessive protein)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={giDisorder} onChange={(e) => setGiDisorder(e.target.checked)} />
                Gastrointestinal Disorders (IBS, Crohn's, Reflux - screens acid, spice triggers)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={gout} onChange={(e) => setGout(e.target.checked)} />
                Gout / High Uric Acid (Flags purines, red meat, high fructose syrup)
              </label>
            </div>
          </div>

          {/* Section 4: Food-Drug Interactions */}
          <div style={{ padding: '1rem', background: 'rgba(255, 255, 255, 0.01)', border: '1px solid rgba(255,255,255,0.04)', borderRadius: '10px' }}>
            <h4 style={{ color: '#10b981', margin: '0 0 0.5rem 0', fontSize: '0.95rem', fontFamily: 'Outfit', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <ShieldCheck size={15} />
              4. Critical Food-Drug Interactions
            </h4>
            <p style={{ fontSize: '0.75rem', color: '#64748b', margin: '0 0 1rem 0' }}>
              Chemically blocks foods that interact with daily prescription medications.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={bloodThinners} onChange={(e) => setBloodThinners(e.target.checked)} />
                Taking prescription Blood Thinners (Warfarin - flags erratic spikes in high Vitamin K foods like spinach)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={statins} onChange={(e) => setStatins(e.target.checked)} />
                Taking Cholesterol Statins (Lipitor - automatically bans grapefruit and grapefruit derivatives)
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: '#cbd5e1', cursor: 'pointer' }}>
                <input type="checkbox" checked={aceInhibitors} onChange={(e) => setAceInhibitors(e.target.checked)} />
                Taking Blood Pressure ACE Inhibitors (Flags high concentration of potassium, e.g. potassium salt substitutes)
              </label>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', justifySelf: 'flex-end', gap: '1rem', marginTop: '2rem' }}>
          <button onClick={onClose} className="btn-secondary" style={{ padding: '0.75rem 1.5rem' }}>
            Cancel
          </button>
          <button onClick={handleSave} className="btn-primary" style={{ padding: '0.75rem 2rem' }}>
            Compile & Save Profile
          </button>
        </div>
      </div>
    </div>
  );
};
