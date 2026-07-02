# 🛒 Blinkit Shopping & Dietary Health Guard Assistant

An intelligent, proactive e-commerce companion that protects users from purchasing groceries that conflict with their medical constraints or drug prescriptions. Built with a decoupled **Django REST API backend** and **React (Vite) frontend**, it integrates **Playwright browser automation** to automatically populate real Blinkit carts, support **Progressive Web App (PWA)** smartphone installs, and accept shopping lists via **WhatsApp DM webhook** to reply with secure payment checkout links.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[React Web UI / PWA Mobile] -->|POST /api/optimize-cart/| B[Django REST API]
    C[WhatsApp User DM] -->|Webhook /api/whatsapp/webhook/| B
    B -->|Generate rules| D[Gemini AI / Predefined Rules]
    B -->|Scrape listings| E[Blinkit Live Scraper]
    B -->|Scan Ingredients| F[Two-Tier Scanner]
    B -->|Standardize & Sort| G[Price & Quality Engine]
    B -->|Automate Cart| H[Playwright Browser Builder]
    H -->|Goes to payment screen| I[Blinkit Checkout URL]
    B -->|Send payment link| J[WhatsApp Reply]
```

---

## 🌟 Core Features

### 1. 🔒 Persistent AI Medical History Book
- **Interactive Questionnaire**: Prompts users on account registration to checklist four major health sections:
  1. **Absolute Exclusions**: Severe allergies, Celiac Disease, Lactose Intolerance.
  2. **Chronic Metabolic**: Diabetes, Hypertension, Hyperlipidemia.
  3. **Advanced Internal**: Chronic Kidney Disease (CKD), GI/IBS disorders, Gout.
  4. **Food-Drug Interactions**: Blood Thinners (Warfarin/Vitamin K checks), Statins (Grapefruit blocks), ACE Inhibitors (Potassium limits).
- **Medical History Book Compiler**: Gemini AI translates diagnoses into custom ingredients avoid-lists and explanation badges saved directly in the user profile.

### 2. 🔍 Layout-Agnostic Live Scraper & Two-Tier Scan
- **Live Scrape**: Climbs generic DOM trees to locate grid items and `"ADD"` buttons, scraping item names, pricing, and sizes in real-time.
- **Two-Tier Scanner**:
  - **Tier 1 (FOP Badges)**: Prioritizes verified certifications (e.g. Certified Gluten-Free, Organic, Certified Vegan).
  - **Tier 2 (Ingredients Check)**: Analyzes ingredient strings against user profile boundaries (e.g. flagging refined maida flour, sugar, or MSG).

### 3. 🤖 Playwright Cart Builder (Headed & Headless)
- Spawns a background Playwright worker that searches for matched products on Blinkit, automatically clicks `ADD` on the correct variants (or falls back to safe alternatives if out of stock), navigates to the payment checkout screen, and captures the URL.

### 💬 4. WhatsApp Webhook Companion
- Users link their WhatsApp number on their profile.
- Texting a shopping list (e.g., *"1L milk, oats, and lays potato chips"*) to the WhatsApp webhook triggers automatic safety checks, populates the cart in headless mode, and replies with a direct **Blinkit payment checkout link**.

### 📱 5. Progressive Web App (PWA) Mobile Friendly
- Installable on Android and iOS home screens as a standalone app.
- Collapsible responsive tabbed layout for small screen viewports.
- Simulated direct Android APK downloader.

---

## 📂 Project Directory Structure

```text
agentic_ai/
│
├── backend/                       # Django Backend
│   ├── api/
│   │   ├── services/
│   │   │   ├── blinkit_scraper.py   # Live layout-agnostic scraper
│   │   │   ├── dietary_scanner.py   # Ingredient scanning & AI rules compiler
│   │   │   ├── optimizer.py         # Value Index & brand priority ranking
│   │   │   ├── run_automation.py    # Playwright headed/headless cart automation
│   │   │   └── whatsapp_service.py  # Twilio & Meta Cloud API WhatsApp Client
│   │   ├── models.py                # UserProfile model (answers & history book)
│   │   ├── views.py                 # REST API & Webhook views
│   │   └── urls.py                  # API endpoints routing
│   └── blinkit_assistant/           # Project settings & root routing
│
├── frontend/                      # React Frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── AuthModal.tsx        # Login/Registration modal
│   │   │   ├── ConnectWhatsappModal.tsx  # WhatsApp linking wizard
│   │   │   ├── QuestionnaireDrawer.tsx   # Medical questionnaire screening
│   │   │   ├── CartReview.tsx       # Optimization summary & skipped items
│   │   │   └── PreferencesPanel.tsx # Settings & safety bypass toggle
│   │   └── App.tsx                  # Main responsive single-page layout
│   └── public/
│       ├── manifest.json            # PWA web manifest
│       └── sw.js                    # PWA Service worker caching
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- Google Chrome browser (or Chromium)

### 1. Backend (Django) Setup

1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   # Ensure requests, twilio, djangorestframework, django-cors-headers, and playwright are installed
   ```
4. Install Playwright browser binaries:
   ```bash
   playwright install chromium
   ```
5. Apply database migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
6. Run the backend development server:
   ```bash
   python manage.py runserver
   ```
   The backend will be running at `http://127.0.0.1:8000/`.

---

### 2. Frontend (React) Setup

1. Open a new terminal and navigate to the `frontend/` directory:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   Open your browser and navigate to `http://localhost:5173/` (or the URL displayed in your terminal).

---

## ⚙️ Environment Variables Config

Create a `.env` file inside the `backend/` folder to run live services:

```env
# Gemini API Key (Required for live AI Medical History compilation)
GEMINI_API_KEY=your_gemini_api_key_here

# Meta WhatsApp Cloud API (Option A - Official Direct free-tier)
META_WHATSAPP_TOKEN=your_meta_graph_api_token
META_PHONE_NUMBER_ID=your_meta_phone_number_id

# Twilio WhatsApp API (Option B - Sandbox fallback)
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

---

## 🧪 Running Verification Tests

To verify that the database schemas, rules compilers, scraper fallback heuristics, and webhook view compile and run correctly, execute the test suite:

```bash
# Run django tests
cd backend
venv\Scripts\python manage.py test api

# Run local WhatsApp webhook simulation
venv\Scripts\python -m scratch.test_whatsapp_webhook
```
