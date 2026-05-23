# FinAI Rule-Based Expert System for Financial Advisory

FinAI is a full-stack, production-grade AI Financial Rule-Based Expert System that automates investment planning and portfolio construction. Using a robust **forward-chaining inference engine** implemented in Python (FastAPI) and a modern **fintech dashboard** (React + Tailwind CSS), the platform evaluates complex financial facts, triggers customized advisory templates, and blends portfolio suggestions using weighted conflict resolution.

Inspired by premium fintech dashboards like Stripe, Groww, and TradingView, FinAI delivers complete decision transparency (Explainable AI / XAI) by visualizing every rule execution round in an interactive step-by-step timeline.

---

## Key Features

1. **User Financial Profiling**: Collects age, recurring monthly cash flows (income, expenses, savings), total liquid capital, outstanding debts, risk appetites, and investment horizons via an interactive multi-step wizard.
2. **Forward-Chaining Rules Engine**:
   - Executes dynamic logical comparison rules stored in the database.
   - Utilizes a **secure Python Abstract Syntax Tree (AST) evaluator** to evaluate mathematical comparison strings (e.g. `savings < expenses * 6`) without raw `eval()` security risks.
   - Deduces intermediate logic facts (e.g. `has_adequate_emergency_fund`) which cascade into subsequent portfolio recommendations.
3. **Conflict Resolution & Blended Allocation**: Resolves conflicting advice (e.g., age-based capital preservation vs. high risk appetite) using a weighted average system (`priority * confidence`), normalizing results into a clean diversified allocation (Equity, Debt, Gold, Cash).
4. **Explainable AI (XAI) Timeline**: Provides absolute transparency. Users can view the exact reasoning trail showing which rules fired, the exact facts evaluated, priority weights, and financial reasoning logic.
5. **Admin Portal**: Allows administrators to CRUD rule trees, set execution priorities, monitor global trigger counters, and view system audit trails.
6. **High-Fidelity PDF Export**: Automatically compiles a clean, professional financial advisory dossier for clients using native `ReportLab` PDF styling.

---

## System Architecture

```mermaid
graph TD
    A[Client Profiler Form] -->|REST API| B[FastAPI Endpoint]
    B -->|User Facts| C[Forward Chaining Engine]
    D[(Active Rules Database)] -->|Dynamic Rules| C
    C -->|AST safe_eval| E[Fact Matching Rounds]
    E -->|Cascades facts| E
    E -->|Asset recommendations| F[Conflict Resolution Blender]
    F -->|Weighted Scoring| G[Consolidated Portfolio]
    G -->|SQL database| H[(Recommendation History)]
    G -->|Timeline Logs| I[XAI Explanation Timeline]
    G -->|ReportLab| J[Export PDF Report]
    D -.->|CRUD Gated Management| K[Admin Console]
```

---

## Tech Stack

- **Backend**: Python 3.10+, FastAPI (high-performance async framework), SQLAlchemy (ORM), SQLite (database), ReportLab (PDF compiler), pytest (test runner).
- **Frontend**: React 18 (Vite-based build), Tailwind CSS v3 (custom glassmorphism fintech design system), Recharts (charts), Lucide React (vector icons).
- **Deployment**: Docker, Docker Compose.

---

## Quick Start Setup

### Prerequisites
- Python 3.10+ installed
- Node.js 18+ and `npm` installed

---

### Step 1: Run the Backend API

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   *The SQLite database (`financial_advisory.db`) is automatically initialized and seeded with default rules and admin credentials on startup.*
   - API Docs will be available at: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Step 2: Run the React Frontend

1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Launch the Vite dev server:
   ```bash
   npm run dev
   ```
   - The dashboard interface will open at: [http://localhost:3000](http://localhost:3000)

---

## Default Seed Credentials

For rapid testing, the database automatically includes a default administrative account and 10 realistic rule templates.

- **Admin Email**: `admin@finai.com`
- **Admin Password**: `AdminPass123!`

---

## Docker Deployment (Compose)

Deploy the entire stack with single-command orchestration:

1. Run Compose from the root folder:
   ```bash
   docker-compose up --build
   ```
2. Access the stack:
   - Frontend Portal: [http://localhost:3000](http://localhost:3000)
   - Backend OpenAPI: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Testing & Verifying

Run the automated Pytest suite to confirm rules engine accuracy, AST parser safety, and scoring math:

1. Activate your virtual environment and run from the root:
   ```bash
   pytest backend/tests/
   ```
