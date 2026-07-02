// frontend/src/App.tsx
import { useState, useEffect } from 'react';
import { ShoppingListInput } from './components/ShoppingListInput';
import { PreferencesPanel } from './components/PreferencesPanel';
import { AgentBrainTrace } from './components/AgentBrainTrace';
import { CartReview } from './components/CartReview';
import { AuthModal } from './components/AuthModal';
import { QuestionnaireDrawer } from './components/QuestionnaireDrawer';
import { ConnectWhatsappModal } from './components/ConnectWhatsappModal';
import { Sparkles, ShoppingBag, Cpu, Heart, CheckCircle2, Settings, User, X, MessageSquare } from 'lucide-react';

function App() {
  // Global States
  const [shoppingList, setShoppingList] = useState<string[]>([]);
  const [healthCondition, setHealthCondition] = useState('');
  const [smartOptimize, setSmartOptimize] = useState(true);
  const [fallbackPolicy, setFallbackPolicy] = useState('substitute');
  const [dietaryChecks, setDietaryChecks] = useState(true);

  // API Key States
  const [geminiApiKey, setGeminiApiKey] = useState(() => localStorage.getItem("gemini_api_key") || "");
  const [showSettings, setShowSettings] = useState(false);
  const [isAiActive, setIsAiActive] = useState(() => {
    const key = localStorage.getItem("gemini_api_key") || "";
    return key.trim().startsWith("AIzaSy") && key.trim().length > 20;
  });

  // Backend Optimization Response States
  const [cart, setCart] = useState<any[]>([]);
  const [skippedItems, setSkippedItems] = useState<any[]>([]);
  const [totalCost, setTotalCost] = useState(0);
  const [savings, setSavings] = useState(0);
  const [healthRules, setHealthRules] = useState<any>({});
  const [agentTrace, setAgentTrace] = useState<string[]>([]);

  // UI States
  const [isLoading, setIsLoading] = useState(false);
  const [, setIsFinalized] = useState(false);

  // Auth & Profile States
  const [userToken, setUserToken] = useState(() => localStorage.getItem("user_token") || "");
  const [username, setUsername] = useState(() => localStorage.getItem("username") || "");
  const [medicalHistory, setMedicalHistory] = useState(() => localStorage.getItem("medical_history") || "");
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [isQuestionnaireOpen, setIsQuestionnaireOpen] = useState(false);
  const [whatsappConnected, setWhatsappConnected] = useState(() => localStorage.getItem("whatsapp_connected") === "true");
  const [isWhatsappModalOpen, setIsWhatsappModalOpen] = useState(false);

  // Mobile layout & PWA states
  const [activeMobileTab, setActiveMobileTab] = useState<'list' | 'cart'>('list');
  const [deferredPrompt, setDeferredPrompt] = useState<any>(null);
  const [showInstallPromo, setShowInstallPromo] = useState(true);

  useEffect(() => {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      setDeferredPrompt(e);
      setShowInstallPromo(true);
    });
  }, []);

  const triggerInstallPrompt = () => {
    if (deferredPrompt) {
      deferredPrompt.prompt();
      deferredPrompt.userChoice.then((choiceResult: any) => {
        if (choiceResult.outcome === 'accepted') {
          console.log('User accepted PWA install');
        }
        setDeferredPrompt(null);
        setShowInstallPromo(false);
      });
    } else {
      alert("📱 To install on iOS:\n1. Open this website in Safari.\n2. Tap the Share button (square with arrow).\n3. Select 'Add to Home Screen'.\n4. Confirm to add it as a standalone app!");
    }
  };

  const handleAuthSuccess = (token: string, user: string, questionnaireComplete: boolean, history: string, whatsappConn: boolean) => {
    setUserToken(token);
    setUsername(user);
    setMedicalHistory(history);
    setWhatsappConnected(whatsappConn);
    localStorage.setItem("user_token", token);
    localStorage.setItem("username", user);
    localStorage.setItem("medical_history", history);
    localStorage.setItem("whatsapp_connected", whatsappConn ? "true" : "false");

    if (!questionnaireComplete) {
      setTimeout(() => {
        setIsQuestionnaireOpen(true);
      }, 600);
    } else if (!whatsappConn) {
      setTimeout(() => {
        setIsWhatsappModalOpen(true);
      }, 600);
    }
  };

  const handleLogOut = () => {
    localStorage.removeItem("user_token");
    localStorage.removeItem("username");
    localStorage.removeItem("medical_history");
    localStorage.removeItem("whatsapp_connected");
    setUserToken("");
    setUsername("");
    setMedicalHistory("");
    setWhatsappConnected(false);
    setCart([]);
    setSkippedItems([]);
    setHealthRules({});
  };

  const handleSaveSuccess = (history: string) => {
    setMedicalHistory(history);
    localStorage.setItem("medical_history", history);
    
    // Prompt to connect WhatsApp if not already connected
    if (!whatsappConnected) {
      setTimeout(() => {
        setIsWhatsappModalOpen(true);
      }, 800);
    }
  };

  const runAssistant = async () => {
    if (shoppingList.length === 0) {
      alert("Please add at least one item to your shopping list!");
      return;
    }

    setIsLoading(true);
    setIsFinalized(false);
    setAgentTrace([
      "🤖 Wakeup signal received.",
      "🧠 Initializing neural engine components...",
      "⏳ Connecting to Blinkit agent server..."
    ]);

    try {
      const headers: Record<string, string> = {
        'Content-Type': 'application/json'
      };
      if (userToken) {
        headers['Authorization'] = `Token ${userToken}`;
      }

      const response = await fetch('http://127.0.0.1:8000/api/optimize-cart/', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          shopping_list: shoppingList,
          health_conditions: healthCondition,
          smart_optimize: smartOptimize,
          fallback_policy: fallbackPolicy,
          gemini_api_key: geminiApiKey,
          dietary_checks: dietaryChecks
        })
      });

      if (!response.ok) {
        throw new Error("Backend server responded with an error");
      }

      const data = await response.json();
      
      setTimeout(() => {
        setCart(data.cart);
        setSkippedItems(data.skipped_items);
        setTotalCost(data.total_cost);
        setSavings(data.savings);
        setHealthRules(data.health_rules);
        setAgentTrace(data.agent_trace);
        setIsAiActive(data.api_key_active);
        setIsLoading(false);
        // Automatically switch mobile tab to review optimized cart results
        if (window.innerWidth <= 768) {
          setActiveMobileTab('cart');
        }
      }, 1200);

    } catch (e) {
      setIsLoading(false);
      setAgentTrace(prev => [
        ...prev,
        "❌ Critical Error connecting to agent server!",
        "🔴 Please verify the Django backend is running at http://127.0.0.1:8000"
      ]);
      alert("Failed to connect to Django backend. Make sure the server is running!");
    }
  };

  const handleCheckoutConfirm = () => {
    setIsFinalized(true);
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      
      {/* Navigation Header */}
      <header style={{
        borderBottom: '1px solid rgba(255, 255, 255, 0.06)',
        background: 'rgba(15, 23, 42, 0.4)',
        backdropFilter: 'blur(12px)',
        padding: '1rem 2rem',
        position: 'sticky',
        top: 0,
        zIndex: 50
      }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div style={{ 
                width: '40px', 
                height: '40px', 
                background: '#10b981', 
                borderRadius: '10px', 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                boxShadow: '0 0 15px rgba(16, 185, 129, 0.4)'
              }}>
                <ShoppingBag size={20} style={{ color: 'white' }} />
              </div>
              <div>
                <h1 style={{ fontSize: '1.25rem', color: '#f8fafc', fontWeight: 700, fontFamily: 'var(--font-display)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  Blinkit <span style={{ color: '#10b981', fontWeight: 400 }}>Dietary Assistant</span>
                </h1>
                <p style={{ fontSize: '0.75rem', color: '#64748b' }}>Proactive Shopping & Health Optimization Agent</p>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
              {/* Health/API status indicator */}
              {(healthCondition || medicalHistory) && (
                <div style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                  fontSize: '0.8rem',
                  background: isAiActive ? 'rgba(16, 185, 129, 0.1)' : 'rgba(245, 158, 11, 0.1)',
                  border: isAiActive ? '1px solid rgba(16, 185, 129, 0.25)' : '1px solid rgba(245, 158, 11, 0.25)',
                  color: isAiActive ? '#34d399' : '#fbbf24',
                  padding: '0.25rem 0.6rem',
                  borderRadius: '9999px',
                  fontWeight: 500
                }}>
                  <span style={{
                    width: '6px', height: '6px',
                    borderRadius: '50%',
                    background: isAiActive ? '#10b981' : '#f59e0b',
                    display: 'inline-block'
                  }} />
                  <span>{isAiActive ? "AI Live (Gemini)" : "Offline Mode"}</span>
                </div>
              )}
              
              <button
                type="button"
                className="btn-secondary"
                style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}
                onClick={() => setShowSettings(!showSettings)}
              >
                <Settings size={14} />
                API Settings
              </button>

              {userToken ? (
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.85rem', color: '#f8fafc', background: 'rgba(255,255,255,0.03)', padding: '0.35rem 0.6rem', borderRadius: '6px', border: '1px solid rgba(255,255,255,0.06)' }}>
                    <User size={12} style={{ color: '#10b981' }} />
                    <strong>{username}</strong>
                  </div>
                  <button 
                    onClick={() => setIsQuestionnaireOpen(true)}
                    className="btn-secondary"
                    style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem', borderColor: '#10b981', color: '#10b981' }}
                  >
                    Questionnaire
                  </button>
                  <button 
                    onClick={() => setIsWhatsappModalOpen(true)}
                    className="btn-secondary"
                    style={{ 
                      padding: '0.4rem 0.8rem', 
                      fontSize: '0.8rem', 
                      borderColor: whatsappConnected ? '#10b981' : '#64748b', 
                      color: whatsappConnected ? '#34d399' : '#cbd5e1',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.25rem'
                    }}
                  >
                    <MessageSquare size={12} style={{ fill: whatsappConnected ? '#10b981' : 'none' }} />
                    {whatsappConnected ? 'WhatsApp Linked' : 'Link WhatsApp'}
                  </button>
                  <button 
                    onClick={handleLogOut}
                    className="btn-secondary"
                    style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
                  >
                    Log Out
                  </button>
                </div>
              ) : (
                <button 
                  onClick={() => setIsAuthModalOpen(true)}
                  className="btn-primary"
                  style={{ padding: '0.4rem 1rem', fontSize: '0.8rem' }}
                >
                  Login / Sign Up
                </button>
              )}
            </div>
          </div>

          {showSettings && (
            <div className="fade-in" style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(255, 255, 255, 0.08)',
              borderRadius: '8px',
              padding: '0.85rem',
              maxWidth: '450px',
              alignSelf: 'flex-end',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.35rem',
              boxShadow: '0 8px 20px rgba(0,0,0,0.4)',
              width: '100%'
            }}>
              <label style={{ fontSize: '0.75rem', color: '#cbd5e1', fontWeight: 500 }}>
                Gemini API Key (stored in your browser)
              </label>
              <input
                type="password"
                className="custom-input"
                style={{ padding: '0.35rem 0.5rem', fontSize: '0.8rem' }}
                placeholder="Paste your APIzaSy... key here"
                value={geminiApiKey}
                onChange={(e) => {
                  const val = e.target.value;
                  setGeminiApiKey(val);
                  localStorage.setItem("gemini_api_key", val);
                  setIsAiActive(val.trim().startsWith("AIzaSy") && val.trim().length > 20);
                }}
              />
              <p style={{ fontSize: '0.65rem', color: '#64748b' }}>
                Enables dynamic LLM scanning for any disease. If empty, falls back to the expanded offline medical library.
              </p>
            </div>
          )}
        </div>
      </header>

      {/* Main Content Area */}
      <main style={{ flex: 1, padding: '2rem 1rem', maxWidth: '1400px', width: '100%', margin: '0 auto' }}>
        
        {/* Mobile Tab bar (Visible only on screens <= 768px) */}
        <div className="mobile-tabs-container">
          <button 
            onClick={() => setActiveMobileTab('list')} 
            className={activeMobileTab === 'list' ? 'tab-active' : ''}
          >
            1. List & Health Setup
          </button>
          <button 
            onClick={() => setActiveMobileTab('cart')} 
            className={activeMobileTab === 'cart' ? 'tab-active' : ''}
          >
            2. Optimized Cart {cart.length > 0 && `(${cart.length})`}
          </button>
        </div>

        <div className="main-responsive-layout">
          
          {/* Left Column: Input, Preferences, Installation, and History Book */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }} className={activeMobileTab === 'list' ? '' : 'mobile-hidden'}>
            
            {showInstallPromo && (
              <div className="pwa-install-promo">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h4 style={{ color: '#f8fafc', margin: '0 0 0.25rem 0', fontSize: '0.9rem', fontFamily: 'Outfit' }}>
                      📱 Use BlinkitGuard on Smartphone
                    </h4>
                    <p style={{ fontSize: '0.75rem', color: '#94a3b8', margin: 0, lineHeight: '1.4' }}>
                      Add to home screen on Android or iOS to experience standalone app mode!
                    </p>
                  </div>
                  <button 
                    onClick={() => setShowInstallPromo(false)}
                    style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', padding: 0 }}
                  >
                    <X size={16} />
                  </button>
                </div>
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <button 
                    onClick={triggerInstallPrompt}
                    className="btn-primary" 
                    style={{ flex: 1, padding: '0.5rem', fontSize: '0.8rem', minWidth: '120px' }}
                  >
                    Install Mobile App
                  </button>
                  <a href="http://127.0.0.1:8000/static/blinkit-guard.apk" download style={{ flex: 1, textDecoration: 'none', minWidth: '120px' }}>
                    <button className="btn-secondary" style={{ width: '100%', padding: '0.5rem', fontSize: '0.8rem' }}>
                      Download APK
                    </button>
                  </a>
                </div>
              </div>
            )}

            {userToken && medicalHistory && (
              <div className="glass-panel" style={{
                background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.08), rgba(15, 23, 42, 0.6))',
                border: '1px solid rgba(16, 185, 129, 0.2)',
                padding: '1.25rem',
                borderRadius: '12px'
              }}>
                <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#10b981', margin: '0 0 0.5rem 0', fontFamily: 'Outfit', fontSize: '1.05rem' }}>
                  <Heart size={16} style={{ fill: '#10b981' }} />
                  Your Active Medical History Book
                </h3>
                <p style={{ fontSize: '0.8rem', color: '#cbd5e1', lineHeight: '1.5', margin: 0, whiteSpace: 'pre-line' }}>
                  {medicalHistory}
                </p>
                <div style={{ marginTop: '0.75rem', fontSize: '0.75rem', color: '#64748b', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                  <CheckCircle2 size={12} style={{ color: '#10b981' }} />
                  Saved Profile constraints automatically applied to grocery scans.
                </div>
              </div>
            )}

            <ShoppingListInput onListChange={setShoppingList} />
            
            <PreferencesPanel
              healthCondition={healthCondition}
              onHealthConditionChange={setHealthCondition}
              smartOptimize={smartOptimize}
              onSmartOptimizeChange={setSmartOptimize}
              fallbackPolicy={fallbackPolicy}
              onFallbackPolicyChange={setFallbackPolicy}
              dietaryChecks={dietaryChecks}
              onDietaryChecksChange={setDietaryChecks}
            />
            
            <button
              type="button"
              className="btn-primary"
              style={{
                padding: '1rem',
                fontSize: '1.05rem',
                letterSpacing: '0.02em',
                animation: isLoading ? 'pulse-soft 2s infinite ease-in-out' : 'none'
              }}
              onClick={runAssistant}
              disabled={isLoading || shoppingList.length === 0}
            >
              {isLoading ? (
                <>
                  <Sparkles className="pulse-soft" size={18} />
                  Agent Optimizing Cart...
                </>
              ) : (
                <>
                  <Sparkles size={18} />
                  Run Intelligent Optimization
                </>
              )}
            </button>
          </div>

          {/* Right Column: Console Log Trace & Cart Summaries */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }} className={activeMobileTab === 'cart' ? '' : 'mobile-hidden'}>
            
            {/* Cart list (Show at the top on mobile/cart tab) */}
            {(cart.length > 0 || skippedItems.length > 0) && (
              <CartReview
                cart={cart}
                skippedItems={skippedItems}
                totalCost={totalCost}
                savings={savings}
                healthRules={healthRules}
                onCheckout={handleCheckoutConfirm}
              />
            )}

            {/* Trace logs */}
            {agentTrace.length > 0 ? (
              <AgentBrainTrace trace={agentTrace} />
            ) : (
              <div className="glass-panel" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: '1rem', flex: 1, minHeight: '350px', textAlign: 'center' }}>
                <Cpu size={48} style={{ color: '#334155', animation: 'pulse-soft 3s infinite' }} />
                <div>
                  <h3 style={{ color: '#94a3b8', fontSize: '1rem', marginBottom: '0.25rem' }}>Agent Offline</h3>
                  <p style={{ color: '#64748b', fontSize: '0.8rem', maxWidth: '280px' }}>
                    Enter your shopping list and preferences, then click run to activate the assistant.
                  </p>
                </div>
              </div>
            )}
          </div>

        </div>
      </main>

      {/* Footer */}
      <footer style={{
        padding: '1.5rem',
        borderTop: '1px solid rgba(255, 255, 255, 0.06)',
        background: 'rgba(15, 23, 42, 0.2)',
        textAlign: 'center',
        fontSize: '0.75rem',
        color: '#64748b'
      }}>
        Blinkit Shopping & Dietary Assistant Agent Simulator • Built with Django & React
      </footer>

      {/* Modals & Drawers */}
      <AuthModal 
        isOpen={isAuthModalOpen} 
        onClose={() => setIsAuthModalOpen(false)} 
        onAuthSuccess={handleAuthSuccess}
      />
      <QuestionnaireDrawer 
        isOpen={isQuestionnaireOpen} 
        onClose={() => setIsQuestionnaireOpen(false)} 
        userToken={userToken}
        geminiApiKey={geminiApiKey}
        onSaveSuccess={handleSaveSuccess}
      />
      <ConnectWhatsappModal 
        isOpen={isWhatsappModalOpen} 
        onClose={() => setIsWhatsappModalOpen(false)} 
        userToken={userToken}
        onConnectSuccess={() => setWhatsappConnected(true)}
      />

    </div>
  );
}

export default App;
