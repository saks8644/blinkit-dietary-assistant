// frontend/src/components/CartReview.tsx
import React, { useState, useEffect } from 'react';
import { ShoppingCart, ShieldAlert, Award, ArrowRight, Ban, CheckCircle } from 'lucide-react';

interface CartItem {
  original_request: string;
  product_id: string;
  name: string;
  brand: string;
  price: number;
  size_str: string;
  safety_tier: string;
  safety_reason: string;
  unit_price_info: string;
  quality_score: number;
  quantity: number;
}

interface SkippedItem {
  item: string;
  reason: string;
}

interface HealthRules {
  avoid_ingredients?: string[];
  explanation?: string;
  tier_b_rules?: string;
}

interface CartReviewProps {
  cart: CartItem[];
  skippedItems: SkippedItem[];
  totalCost: number;
  savings: number;
  healthRules: HealthRules;
  onCheckout: () => void;
}

export const CartReview: React.FC<CartReviewProps> = ({
  cart,
  skippedItems,
  totalCost,
  savings,
  healthRules,
  onCheckout
}) => {
  const [isCheckoutFinished, setIsCheckoutFinished] = useState(false);
  const [checkoutMsg, setCheckoutMsg] = useState('');

  useEffect(() => {
    setIsCheckoutFinished(false);
    setCheckoutMsg('');
  }, [cart]);

  const handleConfirmCart = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/checkout/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart })
      });
      const data = await response.json();
      if (data.success) {
        setCheckoutMsg(data.message);
        setIsCheckoutFinished(true);
        onCheckout();
      }
    } catch (e) {
      alert("Error checking out cart: " + e);
    }
  };

  const getTierBadge = (tier: string) => {
    switch (tier) {
      case 'A':
        return <span className="badge badge-emerald"><Award size={12} /> Tier A: Safe</span>;
      case 'B':
        return <span className="badge badge-yellow"><ShieldAlert size={12} /> Tier B: Compromise</span>;
      case 'C':
        return <span className="badge badge-rose"><Ban size={12} /> Tier C: Blocked</span>;
      default:
        return null;
    }
  };

  return (
    <div className="glass-panel fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', gridColumn: 'span 2' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
          <ShoppingCart size={18} style={{ color: '#10b981' }} />
          3. Cart Compilation & Safety Check
        </h3>
        
        {savings > 0 && (
          <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.3)', padding: '0.35rem 0.75rem', borderRadius: '8px', fontSize: '0.8rem', color: '#34d399' }}>
            🎉 Smart Optimization saved you <strong>₹{savings}</strong>!
          </div>
        )}
      </div>

      {/* LLM Health Advisory rules banner */}
      {healthRules && healthRules.explanation && healthRules.explanation !== "No specific restrictions." && (
        <div style={{ background: 'rgba(30, 41, 59, 0.6)', borderLeft: '4px solid #10b981', padding: '1rem', borderRadius: '0 8px 8px 0' }}>
          <h4 style={{ fontSize: '0.9rem', color: '#e2e8f0', marginBottom: '0.25rem', fontWeight: 600 }}>
            🧠 LLM Health Guardrail Rules Applied:
          </h4>
          <p style={{ fontSize: '0.8rem', color: '#94a3b8', lineHeight: 1.5 }}>
            {healthRules.explanation}
          </p>
          {healthRules.avoid_ingredients && healthRules.avoid_ingredients.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginTop: '0.5rem' }}>
              <span style={{ fontSize: '0.75rem', color: '#64748b', alignSelf: 'center' }}>Avoid:</span>
              {healthRules.avoid_ingredients.map((ing, idx) => (
                <span key={idx} style={{ background: 'rgba(244, 63, 94, 0.1)', border: '1px solid rgba(244, 63, 94, 0.15)', padding: '0.1rem 0.4rem', borderRadius: '4px', fontSize: '0.7rem', color: '#fb7185' }}>
                  {ing}
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {cart.length === 0 && skippedItems.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '2rem', color: '#64748b' }}>
          No items compiled yet. Add shopping list and click Optimize.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          
          {/* Approved Cart Table */}
          {cart.length > 0 && (
            <div>
              <h4 style={{ fontSize: '0.9rem', color: '#e2e8f0', marginBottom: '0.75rem' }}>Approved Items Added to Cart</h4>
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.85rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)', color: '#94a3b8' }}>
                      <th style={{ padding: '0.75rem 0.5rem' }}>Requested Item</th>
                      <th style={{ padding: '0.75rem 0.5rem' }}>Blinkit Optimized Brand</th>
                      <th style={{ padding: '0.75rem 0.5rem' }}>Safety Status</th>
                      <th style={{ padding: '0.75rem 0.5rem' }}>Scan Breakdown & Rationale</th>
                      <th style={{ padding: '0.75rem 0.5rem', textAlign: 'right' }}>Unit Price</th>
                      <th style={{ padding: '0.75rem 0.5rem', textAlign: 'right' }}>Price</th>
                    </tr>
                  </thead>
                  <tbody>
                    {cart.map((item, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.04)', color: '#cbd5e1' }}>
                        <td style={{ padding: '0.75rem 0.5rem', fontWeight: 500, color: '#f8fafc' }}>
                          {item.original_request}
                        </td>
                        <td style={{ padding: '0.75rem 0.5rem' }}>
                          <span style={{ fontWeight: 600, color: '#10b981' }}>{item.brand}</span> {item.name}
                          <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.1rem' }}>
                            Pack size: {item.size_str} | Rating: ⭐{bestMatchRating(item.quality_score)}
                          </div>
                        </td>
                        <td style={{ padding: '0.75rem 0.5rem' }}>
                          {getTierBadge(item.safety_tier)}
                        </td>
                        <td style={{ padding: '0.75rem 0.5rem', fontSize: '0.8rem', color: '#94a3b8', maxWidth: '300px' }}>
                          {item.safety_reason}
                        </td>
                        <td style={{ padding: '0.75rem 0.5rem', textAlign: 'right', fontFamily: 'monospace' }}>
                          {item.unit_price_info}
                        </td>
                        <td style={{ padding: '0.75rem 0.5rem', textAlign: 'right', fontWeight: 600, color: '#f8fafc' }}>
                          ₹{item.price}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Skipped / Warning Items Banner */}
          {skippedItems.length > 0 && (
            <div style={{ background: 'rgba(244, 63, 94, 0.05)', border: '1px solid rgba(244, 63, 94, 0.15)', padding: '1rem', borderRadius: '8px' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.9rem', color: '#fb7185', marginBottom: '0.5rem' }}>
                <Ban size={16} />
                Skipped / Unsafe Items ({skippedItems.length})
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {skippedItems.map((item, idx) => (
                  <div key={idx} style={{ fontSize: '0.8rem', color: '#e2e8f0', display: 'flex', justifyContent: 'space-between' }}>
                    <span>🔴 <strong>{item.item}</strong></span>
                    <span style={{ color: '#fb7185' }}>{item.reason}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Checkout Confirm Overlay */}
          {isCheckoutFinished && (
            <div style={{
              background: 'rgba(16, 185, 129, 0.06)',
              border: '1px solid rgba(16, 185, 129, 0.25)',
              padding: '1.25rem',
              borderRadius: '12px',
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: '0.5rem',
              animation: 'fadeIn 0.3s ease-out'
            }}>
              <CheckCircle size={32} style={{ color: '#10b981' }} />
              <h4 style={{ color: '#f8fafc', fontSize: '1.05rem', fontWeight: 600 }}>Cart Finalized & Transferring!</h4>
              <p style={{ color: '#cbd5e1', fontSize: '0.85rem' }}>{checkoutMsg}</p>
            </div>
          )}

          {/* Cart totals & final button */}
          {!isCheckoutFinished && cart.length > 0 && (
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid rgba(255, 255, 255, 0.08)', paddingTop: '1.25rem' }}>
              <div>
                <span style={{ fontSize: '0.8rem', color: '#64748b' }}>Total Cart Amount</span>
                <div style={{ fontSize: '1.8rem', fontWeight: 700, fontFamily: 'var(--font-display)', color: '#f8fafc' }}>
                  ₹{totalCost}
                </div>
              </div>
              
              <button 
                type="button" 
                className="btn-primary" 
                style={{ padding: '0.85rem 2rem', fontSize: '1rem' }}
                onClick={handleConfirmCart}
              >
                Confirm Cart & Secure Checkout
                <ArrowRight size={18} />
              </button>
            </div>
          )}

        </div>
      )}
    </div>
  );
};

// Simple helper to calculate approximate rating from quality score
const bestMatchRating = (qualityScore: number) => {
  // QS = R*15 + speed + bestseller
  // We can approximate rating by dividing the score appropriately, but mock data rating is fine
  if (qualityScore >= 90) return '4.8';
  if (qualityScore >= 80) return '4.6';
  if (qualityScore >= 70) return '4.4';
  return '4.2';
};
