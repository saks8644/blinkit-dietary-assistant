// frontend/src/components/ConnectWhatsappModal.tsx
import React, { useState } from 'react';
import { X, MessageSquare, Sparkles, CheckCircle2 } from 'lucide-react';

interface ConnectWhatsappModalProps {
  isOpen: boolean;
  onClose: () => void;
  userToken: string;
  onConnectSuccess: () => void;
}

export const ConnectWhatsappModal: React.FC<ConnectWhatsappModalProps> = ({
  isOpen,
  onClose,
  userToken,
  onConnectSuccess
}) => {
  const [phone, setPhone] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/auth/connect-whatsapp/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Token ${userToken}`
        },
        body: JSON.stringify({ whatsapp_number: phone })
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Failed to link WhatsApp number');
      }

      setSuccess(true);
      onConnectSuccess();
      setTimeout(() => {
        onClose();
        setSuccess(false);
        setPhone('');
      }, 2000);
    } catch (err: any) {
      setError(err.message || 'Something went wrong');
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
        maxWidth: '440px',
        width: '100%',
        padding: '2.25rem',
        position: 'relative',
        border: '1px solid rgba(255, 255, 255, 0.08)'
      }}>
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

        {success ? (
          <div style={{ textAlign: 'center', padding: '1rem 0' }} className="fade-in">
            <div style={{
              display: 'inline-flex',
              padding: '0.75rem',
              background: 'rgba(16, 185, 129, 0.1)',
              borderRadius: '50%',
              color: '#10b981',
              marginBottom: '1rem'
            }}>
              <CheckCircle2 size={40} />
            </div>
            <h4 style={{ fontSize: '1.25rem', color: '#f8fafc', margin: '0 0 0.5rem 0', fontFamily: 'Outfit' }}>
              WhatsApp Connected!
            </h4>
            <p style={{ fontSize: '0.85rem', color: '#94a3b8', lineHeight: '1.5', margin: 0 }}>
              We sent a welcome message to your WhatsApp. Send your grocery lists there anytime!
            </p>
          </div>
        ) : (
          <div>
            <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
              <div style={{
                display: 'inline-flex',
                padding: '0.75rem',
                background: 'rgba(16, 185, 129, 0.1)',
                borderRadius: '12px',
                color: '#10b981',
                marginBottom: '0.75rem'
              }}>
                <MessageSquare size={28} />
              </div>
              <h3 style={{ fontSize: '1.4rem', color: '#f8fafc', margin: 0, fontFamily: 'Outfit' }}>
                Connect Your WhatsApp
              </h3>
              <p style={{ fontSize: '0.85rem', color: '#64748b', marginTop: '0.25rem' }}>
                DM shopping lists to our agent, and get instant safety scans & checkout links back on your phone!
              </p>
            </div>

            {error && (
              <div style={{
                padding: '0.75rem',
                background: 'rgba(239, 68, 68, 0.1)',
                border: '1px solid rgba(239, 68, 68, 0.2)',
                borderRadius: '8px',
                color: '#f87171',
                fontSize: '0.8rem',
                marginBottom: '1rem',
                textAlign: 'center'
              }}>
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', color: '#cbd5e1', marginBottom: '0.35rem' }}>
                  WhatsApp Phone Number (with Country Code)
                </label>
                <input 
                  type="tel" 
                  required
                  className="custom-input"
                  placeholder="+91 99999 99999"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                />
                <p style={{ fontSize: '0.68rem', color: '#64748b', marginTop: '0.25rem' }}>
                  Include your country prefix (e.g. <strong>+91</strong> for India).
                </p>
              </div>

              <div style={{
                background: 'rgba(255,255,255,0.01)',
                border: '1px solid rgba(255,255,255,0.04)',
                borderRadius: '8px',
                padding: '0.75rem',
                fontSize: '0.72rem',
                color: '#94a3b8',
                lineHeight: '1.4',
                display: 'flex',
                gap: '0.5rem'
              }}>
                <Sparkles size={16} style={{ color: '#10b981', flexShrink: 0 }} />
                <span>
                  <strong>How it works:</strong> Text items like *"bread, milk, and magic masala chips"* to our number. 
                  The agent scans ingredients using your profile and messages you back the payment link!
                </span>
              </div>

              <button 
                type="submit" 
                disabled={isLoading}
                className="btn-primary"
                style={{ width: '100%', padding: '0.85rem', marginTop: '0.5rem' }}
              >
                {isLoading ? 'Connecting Agent...' : 'Link WhatsApp & Verify'}
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};
