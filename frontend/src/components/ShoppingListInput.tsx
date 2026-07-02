// frontend/src/components/ShoppingListInput.tsx
import React, { useState } from 'react';
import { Plus, X, Sparkles } from 'lucide-react';

interface ShoppingListInputProps {
  onListChange: (items: string[]) => void;
}

const PRESETS = [
  {
    name: "Standard Healthy",
    list: "1L milk, peanut butter, rolled oats, white bread"
  },
  {
    name: "Diabetic Friendly",
    list: "Amul milk, chocolate peanut butter, good day cookies, orange juice"
  },
  {
    name: "Celiac (Gluten-Free)",
    list: "1L milk, organic oats, brown bread, butter cookies"
  }
];

export const ShoppingListInput: React.FC<ShoppingListInputProps> = ({ onListChange }) => {
  const [inputText, setInputText] = useState('');
  const [chips, setChips] = useState<string[]>([]);
  const [newChip, setNewChip] = useState('');

  const parseInput = (text: string) => {
    // Replace 'and', newlines, semicolons with commas
    const parsedText = text.replace(/\band\b/ig, ',').replace(/\n/g, ',').replace(/;/g, ',');
    const parsedItems = parsedText
      .split(',')
      .map(item => item.trim())
      .filter(item => item.length > 0);
      
    if (parsedItems.length > 0) {
      const updatedChips = [...new Set([...chips, ...parsedItems])];
      setChips(updatedChips);
      onListChange(updatedChips);
      setInputText('');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      parseInput(inputText);
    }
  };

  const addSingleChip = (e: React.FormEvent) => {
    e.preventDefault();
    if (newChip.trim()) {
      const updated = [...new Set([...chips, newChip.trim()])];
      setChips(updated);
      onListChange(updated);
      setNewChip('');
    }
  };

  const removeChip = (indexToRemove: number) => {
    const updated = chips.filter((_, idx) => idx !== indexToRemove);
    setChips(updated);
    onListChange(updated);
  };

  const applyPreset = (listStr: string) => {
    setChips([]);
    const parsedText = listStr.replace(/\band\b/ig, ',').replace(/\n/g, ',').replace(/;/g, ',');
    const parsedItems = parsedText
      .split(',')
      .map(item => item.trim())
      .filter(item => item.length > 0);
    setChips(parsedItems);
    onListChange(parsedItems);
  };

  return (
    <div className="glass-panel fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
          <Sparkles size={18} style={{ color: '#10b981' }} />
          1. Natural Language Shopping List
        </h3>
      </div>
      
      <div>
        <p style={{ fontSize: '0.85rem', color: '#94a3b8', marginBottom: '0.5rem' }}>
          Type your grocery list naturally or use a preset list below. Press Enter to parse.
        </p>
        
        <textarea
          className="custom-input"
          style={{ height: '80px', resize: 'none', fontFamily: 'inherit' }}
          placeholder="e.g. 1L whole milk, peanut butter (healthy), oats, organic cookies..."
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyDown={handleKeyPress}
        />
        
        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.5rem' }}>
          <button 
            type="button" 
            className="btn-secondary" 
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => parseInput(inputText)}
            disabled={!inputText.trim()}
          >
            Parse List
          </button>
          
          <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <span style={{ fontSize: '0.75rem', color: '#64748b' }}>Presets:</span>
            {PRESETS.map((p, idx) => (
              <button
                key={idx}
                type="button"
                className="btn-secondary"
                style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem', borderColor: 'rgba(16, 185, 129, 0.15)' }}
                onClick={() => applyPreset(p.list)}
              >
                {p.name}
              </button>
            ))}
          </div>
        </div>
      </div>

      {chips.length > 0 && (
        <div>
          <h4 style={{ fontSize: '0.85rem', color: '#e2e8f0', marginBottom: '0.5rem' }}>Parsed Items ({chips.length})</h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {chips.map((item, index) => (
              <div 
                key={index} 
                className="fade-in"
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.25rem',
                  padding: '0.35rem 0.75rem',
                  background: 'rgba(255, 255, 255, 0.04)',
                  border: '1px solid rgba(255, 255, 255, 0.08)',
                  borderRadius: '9999px',
                  fontSize: '0.85rem',
                  color: '#e2e8f0'
                }}
              >
                <span>{item}</span>
                <button
                  type="button"
                  style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', display: 'flex', alignItems: 'center' }}
                  onClick={() => removeChip(index)}
                >
                  <X size={14} hover-color={10} />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      <form onSubmit={addSingleChip} style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
        <input
          type="text"
          className="custom-input"
          style={{ padding: '0.5rem 0.75rem', fontSize: '0.85rem' }}
          placeholder="Add individual item manually..."
          value={newChip}
          onChange={(e) => setNewChip(e.target.value)}
        />
        <button type="submit" className="btn-secondary" style={{ padding: '0.5rem' }}>
          <Plus size={16} />
        </button>
      </form>
    </div>
  );
};
