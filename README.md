# QBI Analytics & Risk Scoring

A comprehensive AI-enabled analytics platform for commercial insurance underwriting and portfolio risk management with configurable business rules.

## Overview

This platform demonstrates a production-ready implementation of Liberty Mutual's Quote-Bind-Issue (QBI) workflow, providing:

- **ML-driven risk scoring** with LightGBM model for commercial submissions
- **Configurable risk thresholds** for real-time underwriting rule adjustments
- **Business risk flags** with customizable categorical indicators
- **Intelligent prioritization** for underwriter efficiency
- **What-if pricing simulator** for actuaries
- **Portfolio analytics** for leadership oversight
- **GenAI explanations** powered by GPT-3.5-turbo
- **Model transparency** with feature importance and calibration analysis

## Features

### Core Underwriting Tabs

#### 1. Submissions Queue
View and intelligently prioritize 500+ synthetic commercial submissions with advanced filtering capabilities.

**Key Capabilities:**
- Multiple prioritization strategies:
  - High Risk First
  - High Premium First
  - Risk × Premium (balanced approach)
  - Fast Quote (low risk first)
  - Model Uncertainty
- Advanced filtering by industry, region, coverage type, and risk band
- Color-coded risk indicators (Low/Medium/High based on Loss Ratio)
- One-click navigation to detailed risk assessment

**Documentation:** [SUBMISSIONS_TAB_DOCUMENTATION.md](SUBMISSIONS_TAB_DOCUMENTATION.md)

#### 2. Submission Details & Risk Assessment
Deep dive into individual submissions with comprehensive risk analysis and interactive pricing simulation.

**Key Capabilities:**
- Business overview: Industry, region, financials, loss history
- ML risk predictions: Risk score (0-100) and expected loss ratio
- Top risk drivers with feature importance analysis
- Business risk flags (rule-based categorical indicators)
- What-if pricing simulator with real-time recalculation
- AI assistant for natural language explanations
- Underwriting recommendations (Approve/Decline/Modify Terms)

**Documentation:** [DETAILS_TAB_DOCUMENTATION.md](DETAILS_TAB_DOCUMENTATION.md)

#### 3. Portfolio Dashboard
Portfolio-level analytics and KPIs for actuarial analysis and leadership oversight.

**Key Capabilities:**
- Aggregate KPIs: Total premium, weighted avg loss ratio, high-risk ratio
- Risk vs Premium scatter plot with interactive filtering
- Loss ratio by industry with target comparisons
- Concentration analysis by region and coverage type
- AI-powered portfolio insights and recommendations
- Drill-down to individual submission details

**Documentation:** [PORTFOLIO_TAB_DOCUMENTATION.md](PORTFOLIO_TAB_DOCUMENTATION.md)

#### 4. Model Insights
ML model transparency with feature importance, calibration analysis, and performance metrics.

**Key Capabilities:**
- Feature importance rankings (15 engineered features)
- Model calibration plot (predicted vs actual loss ratios)
- Risk band performance analysis (Low/Medium/High)
- Model metadata and documentation
- Transparency for regulatory compliance

**Documentation:** [MODELINSIGHTS_TAB_DOCUMENTATION.md](MODELINSIGHTS_TAB_DOCUMENTATION.md)

### Configuration & Rules Management

#### 5. Risk Configuration
**NEW:** Configure risk scoring thresholds and pricing parameters through an intuitive UI without code changes.

**Configurable Parameters:**
- **Loss Ratio Boundaries:** Low/Medium (default: 0.50), Medium/High (default: 0.75)
- **Risk Score Boundaries:** Low/Medium (default: 40), Medium/High (default: 70)
- **Pricing Thresholds:** Target LR (0.70), Decline LR (0.85), Decline Risk Score (85), Modify Terms Score (70), Tolerance % (5%)

**Key Features:**
- Real-time preview of Loss Ratio → Risk Score mapping
- Interactive visualization with boundary lines
- Example mappings table showing impact
- Validate, Save, Reset, and Reload functionality
- Immediate effect on new predictions (no backend restart required)
- Configuration persistence across restarts

**Documentation:** [CONFIGURABLE_RISK_SCORING_PLAN.md](CONFIGURABLE_RISK_SCORING_PLAN.md)

**Note:** This tab exists but is not yet listed in the sidebar navigation.

#### 6. Actuarial Rules (Business Risk Flags)
**NEW:** Configure numeric thresholds for business risk flag rules with real-time preview.

**Configurable Thresholds:**
- High Loss Count: Prior losses to trigger "High loss history" flag (default: 3)
- Large Workforce: Employees to trigger "Large workforce" flag (default: 500)
- High Severity Amount: Total incurred to trigger "High severity losses" flag (default: $200,000)
- Critical Risk Score: Score to trigger "Critical risk level" flag (default: 80)

**Hardcoded Rules (Not Configurable):**
- High-risk industries: Construction (23), Transportation (48-49), Food Services (72)
- CAT-exposed regions: Southeast (hurricanes), Southwest (tornadoes)

**Key Features:**
- Real-time preview with 8 example submissions
- Interactive table showing which flags trigger
- Separate configuration from risk scoring for modular management
- Validate, Save, Reset, and Reload functionality
- Immediate effect on new predictions

**Documentation:** [CONFIGURABLE_BUSINESS_FLAGS_PLAN.md](CONFIGURABLE_BUSINESS_FLAGS_PLAN.md), [BUSINESS_RISK_FLAGS.md](BUSINESS_RISK_FLAGS.md)

**Note:** This tab exists but is not yet listed in the sidebar navigation.

### Additional Features

#### Underwriting Playbook
Comprehensive guidance document for underwriters accessible via sidebar link.

**Contents:**
- Underwriting guidelines and best practices
- Risk assessment frameworks
- Decision-making criteria
- Workflow procedures

**Access:** Click "Open playbook" in the sidebar or navigate to `?playbook=1`

## Technology Stack

### Frontend
- **Streamlit** 1.29.0 - Interactive multi-page web application
- **Plotly** 5.18.0 - Interactive data visualizations
- **Requests** - API communication

### Backend
- **FastAPI** 0.104.1 - REST API framework with OpenAPI documentation
- **Uvicorn** 0.24.0 - ASGI server
- **Pydantic** - Request/response validation and configuration management

### ML & Data
- **LightGBM** 4.1.0 - Gradient boosting regression model
- **Pandas** 2.1.3 - Data manipulation and analysis
- **NumPy** 1.26.2 - Numerical computing
- **scikit-learn** 1.3.2 - Feature engineering and ML utilities

### AI
- **OpenAI** 1.3.7 - GPT-3.5-turbo for natural language explanations

### Infrastructure
- **Docker** & **Docker Compose** - Containerization and orchestration
- **Python** 3.11 - Programming language

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenAI API key (for GenAI explanation features)
- Jupyter (for initial data generation and model training)

### Initial Setup (REQUIRED)

**CRITICAL:** Before running the application, you MUST generate synthetic data and train the model. The app will fail without these artifacts.

#### Step 1: Generate Data and Train Model

```bash
# Install Jupyter if needed
pip install jupyter

# Method 1: Run notebooks programmatically (recommended)
jupyter nbconvert --to notebook --execute notebooks/01_synthetic_data_prep.ipynb
jupyter nbconvert --to notebook --execute notebooks/02_model_training.ipynb

# Method 2: Run notebooks interactively
jupyter notebook  # Then run 01_synthetic_data_prep.ipynb, then 02_model_training.ipynb
```

This creates:
- `data/submissions.csv` - 500 synthetic commercial submissions
- `data/submissions_with_predictions.csv` - Submissions with ML predictions
- `app/model.pkl` - Trained LightGBM model with feature encoders and importance

#### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and set your OpenAI API key
# OPENAI_API_KEY=your_key_here
```

#### Step 3: Start Application

**Using Docker (Recommended):**

```bash
docker-compose up --build
```

**Using Local Development (Two Terminals):**

```bash
# Terminal 1 - Backend
cd app
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8002

# Terminal 2 - Frontend
cd ui
pip install -r requirements.txt
streamlit run app.py --server.port=8501
```

#### Step 4: Access the Application

- **Frontend UI:** [http://localhost:8501](http://localhost:8501)
- **Backend API Docs:** [http://localhost:8002/docs](http://localhost:8002/docs)
- **Health Check:** [http://localhost:8002/health](http://localhost:8002/health)

## Project Structure

```
qbi-risk-analytics/
├── README.md                          # This file
├── CLAUDE.md                          # Claude Code project instructions
├── VISION.md                          # Business context and vision
├── ARCHITECTURE.md                    # Technical architecture
├── BUSINESS_RISK_FLAGS.md            # Business risk flags documentation
├── CONFIGURABLE_RISK_SCORING_PLAN.md # Risk configuration implementation
├── CONFIGURABLE_BUSINESS_FLAGS_PLAN.md # Business flags configuration
├── docker-compose.yml                 # Docker orchestration
├── .env.example                       # Environment variables template
├── .gitignore                         # Git ignore rules
│
├── app/                               # FastAPI Backend
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                       # API application entry point
│   ├── predict.py                    # Risk prediction endpoints
│   ├── pricing.py                    # Pricing simulator endpoints
│   ├── portfolio.py                  # Portfolio analytics endpoints
│   ├── explain.py                    # GenAI explanation endpoints
│   ├── config.py                     # Risk scoring configuration endpoints
│   ├── flags_config.py               # Business flags configuration endpoints
│   ├── schemas.py                    # Pydantic request/response models
│   ├── utils.py                      # ModelManager, DataManager, helpers
│   ├── config_manager.py             # Configuration management singleton
│   ├── model.pkl                     # Trained ML model (generated)
│   └── config/                       # Configuration storage
│       ├── risk_scoring_config.json       # Risk thresholds (rule base)
│       └── business_risk_flags_config.json # Business flags thresholds
│
├── ui/                                # Streamlit Frontend
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py                        # Landing page and system status
│   ├── UNDERWRITING_PLAYBOOK.md      # Underwriting guidance
│   └── pages/
│       ├── 1_Submissions.py          # Submissions queue
│       ├── 2_Details.py              # Risk assessment and pricing simulator
│       ├── 3_Portfolio.py            # Portfolio dashboard
│       ├── 4_ModelInsights.py        # Model transparency
│       ├── 5_Risk_Configuration.py   # Risk scoring configuration UI
│       └── 6_Actuarial_Rules.py      # Business risk flags configuration UI
│
├── data/                              # Data files
│   ├── submissions.csv                    # Synthetic submissions (generated)
│   └── submissions_with_predictions.csv   # With ML predictions (generated)
│
└── notebooks/                         # Jupyter notebooks
    ├── 01_synthetic_data_prep.ipynb   # Data generation (500 submissions)
    └── 02_model_training.ipynb        # Model training and evaluation
```

## API Endpoints

### Core Endpoints

#### Health & Status
- `GET /health` - API health check with component status
- `GET /` - Root endpoint with API information

#### Predictions
- `POST /api/predict` - Predict risk score for a single submission
- `POST /api/predict/batch` - Batch predictions for multiple submissions

#### Pricing Simulation
- `POST /api/pricing` - What-if pricing simulation with custom limits/deductibles
- `GET /api/pricing/limits` - Available limit and deductible options

#### Portfolio Analytics
- `GET /api/portfolio` - Portfolio-level analytics and KPIs
- `GET /api/portfolio/submissions` - All submissions with predictions
- `GET /api/portfolio/submission/{id}` - Single submission details

#### GenAI Explanations
- `POST /api/explain` - AI-powered explanations for submissions or portfolio
- `GET /api/explain/prompts` - Predefined explanation prompts

### Configuration Endpoints

#### Risk Scoring Configuration
- `GET /api/config` - Get current risk scoring configuration
- `PUT /api/config` - Update risk scoring configuration
- `POST /api/config/validate` - Validate configuration without saving
- `POST /api/config/reset` - Reset configuration to default values

#### Business Risk Flags Configuration
- `GET /api/flags-config` - Get current business risk flags configuration
- `PUT /api/flags-config` - Update business risk flags configuration
- `POST /api/flags-config/validate` - Validate flags configuration without saving
- `POST /api/flags-config/reset` - Reset flags configuration to default values

**Interactive API Documentation:** Available at [http://localhost:8002/docs](http://localhost:8002/docs) (Swagger UI)

## Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-3.5-turbo explanations | **Yes** | None |
| `API_BASE_URL` | Backend API URL for frontend | No | `http://localhost:8002` |
| `MODEL_PATH` | Path to trained model file | No | `model.pkl` |
| `DATA_PATH` | Path to submissions data file | No | `../data/submissions_with_predictions.csv` |

### Configuration Files (Rule Bases)

The system uses JSON configuration files for managing business rules:

#### Risk Scoring Configuration
**Location:** `app/config/risk_scoring_config.json`

```json
{
  "risk_scoring": {
    "loss_ratio_boundaries": {
      "low_medium": 0.50,
      "medium_high": 0.75
    },
    "risk_score_boundaries": {
      "low_medium": 40,
      "medium_high": 70
    }
  },
  "pricing_thresholds": {
    "target_loss_ratio": 0.70,
    "decline_loss_ratio": 0.85,
    "decline_risk_score": 85,
    "modify_terms_risk_score": 70,
    "tolerance_percentage": 0.05
  }
}
```

#### Business Risk Flags Configuration
**Location:** `app/config/business_risk_flags_config.json`

```json
{
  "business_risk_flags": {
    "high_loss_count": 3,
    "large_workforce": 500,
    "high_severity_amount": 200000,
    "critical_risk_score": 80
  }
}
```

**Note:** Configuration files are auto-created with default values if missing. They are version-controlled as rule bases and can be modified via the UI (tabs 5 & 6) or directly edited.

### Docker Configuration

The application uses Docker Compose with:
- **Hot reload** enabled for development (volume mounts)
- **Shared network** (`qbi-network`) for inter-service communication
- **Port mappings:** 8002 (API), 8501 (UI)
- **Automatic restarts** on failure
- **Volume mounts** for live code updates and config persistence

## ML Model Architecture

### Feature Engineering (15 Features)

**Categorical Encodings (3):**
- `industry_code_encoded` - Label-encoded industry NAICS code
- `region_encoded` - Label-encoded geographic region
- `coverage_type_encoded` - Label-encoded coverage type

**Log Transformations (3):**
- `log_payroll` - Log of annual payroll
- `log_revenue` - Log of annual revenue
- `log_employees` - Log of employee count

**Derived Ratios (3):**
- `payroll_per_employee` - Annual payroll / employees
- `revenue_per_employee` - Annual revenue / employees
- `limit_deductible_ratio` - Desired limit / desired deductible

**Loss Metrics (2):**
- `prior_loss_severity` - Average loss severity (incurred / count)
- `loss_frequency` - Prior losses count / 5 years

**Raw Values (4):**
- `prior_losses_count` - Number of prior losses
- `desired_limit` - Requested coverage limit
- `desired_deductible` - Requested deductible
- `base_premium` - Base premium amount

### Risk Scoring Logic

**Loss Ratio to Risk Score Mapping:**
- **Low Risk (0-40):** Loss Ratio < 0.50 (configurable)
- **Medium Risk (41-70):** Loss Ratio 0.50-0.75 (configurable)
- **High Risk (71-100):** Loss Ratio > 0.75 (configurable)

**Note:** Risk categories are now determined by Loss Ratio thresholds (not Risk Score thresholds) as configured in Tab 5.

### Model Artifacts

Saved in `app/model.pkl` as a pickled dictionary:

```python
{
    'model': LightGBM regressor,
    'feature_cols': List of 15 feature column names,
    'label_encoders': Dict of LabelEncoders for categorical features,
    'feature_importance': DataFrame with feature importance rankings
}
```

### Prediction Flow

1. **Input:** Submission data (business info, financials, loss history)
2. **Feature Engineering:** `ModelManager.prepare_features()` → 15 engineered features
3. **Prediction:** LightGBM model → Predicted Loss Ratio
4. **Risk Scoring:** `loss_ratio_to_risk_score()` → Risk Score (0-100)
5. **Risk Drivers:** `get_feature_contributions()` → Top 3 risk drivers
6. **Business Flags:** `generate_risk_tags()` → Categorical risk flags

## Development

### Common Development Commands

**Run backend only:**
```bash
cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8002
```

**Run frontend only:**
```bash
cd ui
streamlit run app.py --server.port=8501
```

**Docker operations:**
```bash
docker-compose up --build      # Build and start all services
docker-compose down            # Stop and remove containers
docker-compose logs api        # View backend logs
docker-compose logs ui         # View frontend logs
docker-compose ps              # Check container status
docker-compose restart api     # Restart backend only
```

**Regenerate data or retrain model:**
```bash
# Re-run Jupyter notebooks in order
jupyter nbconvert --to notebook --execute notebooks/01_synthetic_data_prep.ipynb
jupyter nbconvert --to notebook --execute notebooks/02_model_training.ipynb

# Restart backend to reload new model
docker-compose restart api   # If using Docker
# OR kill and restart uvicorn if running locally
```

### Adding New Features

**Backend - Add API Endpoint:**
1. Create or modify router in `app/` (e.g., `predict.py`, `pricing.py`)
2. Define Pydantic schemas in `app/schemas.py`
3. Register router in `app/main.py` with `app.include_router()`
4. Test at [http://localhost:8002/docs](http://localhost:8002/docs)

**Frontend - Add Streamlit Page:**
1. Create `ui/pages/N_PageName.py` (N = sort order)
2. Streamlit auto-discovers and adds to navigation
3. Use `st.session_state` to share data between pages
4. Use `@st.cache_data` to reduce API calls

**ML - Add New Feature:**
1. Add feature engineering in `ModelManager.prepare_features()` (`app/utils.py`)
2. Update `feature_cols` list in model training notebook
3. Retrain model: Run `notebooks/02_model_training.ipynb`
4. Restart backend to load new model

**Configuration - Modify Thresholds:**
- Use UI: Navigate to Tab 5 (Risk Configuration) or Tab 6 (Actuarial Rules)
- Or edit JSON files directly: `app/config/*.json`
- Changes take effect immediately (no restart required)

## Troubleshooting

### Model Not Loaded

**Symptoms:** API health check shows `model_loaded: false`, predictions fail

**Solution:**
```bash
# Run both notebooks in order
jupyter nbconvert --to notebook --execute notebooks/01_synthetic_data_prep.ipynb
jupyter nbconvert --to notebook --execute notebooks/02_model_training.ipynb

# Verify model.pkl exists
ls -lh app/model.pkl

# Restart backend
docker-compose restart api
```

### Data Not Loaded

**Symptoms:** API health check shows `data_loaded: false`, portfolio endpoints fail

**Solution:**
```bash
# Run both notebooks in order (same as above)
jupyter nbconvert --to notebook --execute notebooks/01_synthetic_data_prep.ipynb
jupyter nbconvert --to notebook --execute notebooks/02_model_training.ipynb

# Verify data files exist
ls -lh data/submissions.csv
ls -lh data/submissions_with_predictions.csv

# Restart backend
docker-compose restart api
```

### OpenAI API Errors

**Symptoms:** GenAI explanations fail, 401/429 errors

**Solution:**
1. Verify `OPENAI_API_KEY` is set in `.env`
2. Check API key validity at [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
3. Ensure you have credits in your OpenAI account
4. Review backend logs: `docker-compose logs api | grep -i openai`

### Port Conflicts

**Symptoms:** "Address already in use" errors

**Solution:**
```bash
# Check what's using the ports
lsof -i :8002   # Backend port
lsof -i :8501   # Frontend port

# Kill conflicting processes
kill -9 <PID>

# Or change ports in docker-compose.yml
```

### Frontend Can't Reach Backend

**Symptoms:** Connection errors, "Failed to load data" messages

**Solution:**

**Docker:**
- Ensure both services are on same network: `docker network inspect qbi-network`
- Frontend should use `http://api:8002` (container name)
- Check `docker-compose logs api` for startup errors

**Local:**
- Ensure backend is running on `http://localhost:8002`
- Check CORS configuration in `app/main.py` (should allow `*` for dev)
- Verify `API_BASE_URL` in frontend: Check sidebar → API Configuration

### Configuration Not Persisting

**Symptoms:** Configuration changes lost after restart

**Solution:**
```bash
# Check config files exist
ls -lh app/config/*.json

# Verify volume mounts in docker-compose.yml
docker-compose config | grep -A 5 volumes

# Ensure config directory has write permissions
chmod -R 755 app/config

# Check backend logs for config save errors
docker-compose logs api | grep -i config
```

## Demo Scenarios

### 1. Underwriter Workflow
**Objective:** Process a high-risk submission from queue to decision

**Steps:**
1. Navigate to **Submissions Queue**
2. Select "High Risk First" prioritization
3. Click on a high-risk submission (red indicator)
4. Review risk score, loss ratio, and top risk drivers in **Details** tab
5. Check Business Risk Flags for categorical indicators
6. Run pricing simulator with higher deductible to reduce premium
7. Ask AI: "Why is this submission high risk?"
8. Make decision: Approve with modified terms / Decline

### 2. Actuary Analysis
**Objective:** Analyze portfolio performance and concentration risks

**Steps:**
1. Navigate to **Portfolio Dashboard**
2. Review aggregate KPIs (total premium, weighted LR, high-risk ratio)
3. Analyze Loss Ratio by Industry chart
4. Identify industries above target LR (0.70)
5. Check concentration in CAT-exposed regions (Southeast, Southwest)
6. Ask AI: "Which industries are performing below expectations?"
7. Drill down to specific submissions with concerning metrics

### 3. Configuration Management
**Objective:** Adjust risk thresholds to align with portfolio strategy

**Steps:**
1. Navigate to **Risk Configuration** (Tab 5)
2. Current state: LR boundaries 0.50/0.75, target LR 0.70
3. Business decision: Tighten risk appetite
4. Adjust LR boundaries to 0.45/0.70 (more conservative)
5. Adjust target LR to 0.65
6. Review preview chart showing impact
7. Validate configuration
8. Save and observe immediate effect on new predictions
9. Navigate to **Submissions** to verify risk categorization changes

### 4. Business Rules Tuning
**Objective:** Adjust business risk flag thresholds based on portfolio trends

**Steps:**
1. Navigate to **Actuarial Rules** (Tab 6)
2. Current high loss count threshold: 3
3. Business decision: Flag more loss-frequency submissions
4. Adjust high loss count to 2
5. Adjust critical risk score from 80 to 75
6. Review preview table showing more submissions flagged
7. Validate and save configuration
8. Navigate to **Details** for a submission with 2-3 losses
9. Verify "High loss history" flag now appears

### 5. Model Transparency & Compliance
**Objective:** Demonstrate model explainability for regulatory audit

**Steps:**
1. Navigate to **Model Insights**
2. Review feature importance chart (top 3: prior losses, loss severity, log payroll)
3. Check model calibration plot (predicted vs actual LR)
4. Examine risk band performance (Low/Medium/High accuracy)
5. Navigate to **Details** for a specific submission
6. Show top risk drivers with contribution percentages
7. Use AI to explain: "Explain how the model calculated this risk score"
8. Document model transparency for compliance

## Architecture Highlights

### Backend Architecture (FastAPI)

**Lifespan Management:**
- Uses `@asynccontextmanager` for startup/shutdown events
- Loads model, data, and configurations at startup (singleton pattern)
- Global manager instances shared across all routers

**Global Singletons:**
- `model_manager` - ModelManager instance (loads `model.pkl`)
- `data_manager` - DataManager instance (loads submissions CSV)
- `config_manager` - ConfigManager instance (loads JSON configs)

**Router Organization:**
- `main.py` - App setup, CORS, lifespan, health endpoint
- `predict.py` - Risk prediction endpoints
- `pricing.py` - Pricing simulation endpoints
- `portfolio.py` - Portfolio analytics endpoints
- `explain.py` - GenAI explanation endpoints
- `config.py` - Risk scoring configuration endpoints
- `flags_config.py` - Business flags configuration endpoints
- `schemas.py` - Pydantic models for all endpoints
- `utils.py` - Business logic, model inference, helpers
- `config_manager.py` - Configuration management with validation

**Design Patterns:**
- Dependency injection via global manager instances
- Pydantic validation for all API inputs/outputs
- CORS enabled for development (`allow_origins=["*"]`)
- Async/await for I/O operations (OpenAI API calls)
- Thread-safe configuration updates with atomic file writes

### Frontend Architecture (Streamlit)

**Multi-Page App Structure:**
- `app.py` - Landing page, system status, navigation
- `pages/1_Submissions.py` - Submissions queue
- `pages/2_Details.py` - Risk assessment and pricing
- `pages/3_Portfolio.py` - Portfolio analytics
- `pages/4_ModelInsights.py` - Model transparency
- `pages/5_Risk_Configuration.py` - Risk scoring config UI
- `pages/6_Actuarial_Rules.py` - Business flags config UI

**State Management:**
- `st.session_state` for cross-page data sharing (e.g., selected submission_id)
- `@st.cache_data(ttl=60)` for API response caching
- Session state persists during navigation between pages

**API Communication:**
- Uses `requests` library for REST API calls
- `API_BASE_URL` from environment (localhost:8002 or api:8002 in Docker)
- Error handling with user-friendly Streamlit messages

## Key Technical Concepts

### Data Generation Pipeline

**Must run notebooks in order (dependencies exist):**

1. **01_synthetic_data_prep.ipynb:**
   - Generates 500 synthetic commercial insurance submissions
   - Realistic distributions: industries (NAICS), regions, financials, loss history
   - Outputs: `data/submissions.csv`

2. **02_model_training.ipynb:**
   - Reads `data/submissions.csv`
   - Engineers 15 features (log transforms, ratios, encodings)
   - Trains LightGBM regressor to predict loss_ratio
   - Generates predictions for all submissions
   - Saves: `app/model.pkl`, `data/submissions_with_predictions.csv`

**Critical:** Backend loads these artifacts at startup. If missing, app fails.

### Port Configuration

**IMPORTANT:** This application uses **port 8002** for the backend (not 8000).

- Backend: `http://localhost:8002` (or `http://api:8002` in Docker)
- Frontend: `http://localhost:8501`
- Configured in: `docker-compose.yml`, `app/main.py`, `ui/app.py`

### OpenAI Integration

**Endpoint:** `/api/explain`

**Context-Rich Prompts Include:**
- Submission context: business details, financials, loss history, risk score, top drivers
- Portfolio context: aggregate metrics, industry breakdown, concentration stats
- System prompt: Instructs GPT to act as insurance underwriting expert

**Response:** Streamed markdown-formatted explanations

**Cost:** ~$0.01-0.03 per explanation (varies by context size)

### Docker Volume Mounts

**Hot Reload Enabled:**
- `./app:/app` - Backend code changes auto-reload (uvicorn --reload)
- `./ui:/app` - Frontend code changes auto-reload (Streamlit watch)
- `./data:/app/data` - Shared data access between host and containers
- `./app/config:/app/config` - Configuration persistence

**Benefit:** Edit code locally, see changes without rebuilding containers.

### Configuration Management

**Singleton Pattern:**
- Single `ConfigManager` instance manages both risk scoring and business flags configs
- Thread-safe with locking for concurrent access
- Lazy loading: Configs loaded on first access if not already loaded

**Atomic Updates:**
- Write to temp file, then atomic rename (no partial writes)
- Validation before persistence (Pydantic + custom rules)
- Metadata tracking (last_updated, version)

**Immediate Effect:**
- Changes apply to new predictions without backend restart
- Historical data unchanged (no recalculation)

## Performance & Scalability

### Current Performance

- **Prediction Latency:** < 50ms per submission
- **Batch Predictions:** ~100 submissions/second
- **Portfolio Analytics:** < 200ms for 500 submissions
- **GenAI Explanations:** 2-5 seconds (depends on OpenAI API)
- **Configuration Updates:** < 100ms (atomic file write)

### Scalability Considerations

**For Production Deployment:**
- Replace file-based config with database (PostgreSQL, MongoDB)
- Add Redis for caching (portfolio analytics, predictions)
- Implement horizontal scaling with load balancer
- Use async workers for batch predictions (Celery, RQ)
- Implement rate limiting and authentication (OAuth2, JWT)
- Add monitoring and observability (Prometheus, Grafana)

## Future Enhancements

### Planned Features
- **Real-time data integration** with policy administration systems
- **Advanced ML models:** Neural networks, ensemble methods, AutoML
- **Multi-user authentication** with role-based access control (RBAC)
- **Audit logging** for configuration changes and decisions
- **A/B testing framework** for threshold optimization
- **Mobile-responsive design** for tablet underwriters
- **Batch upload** for CSV submissions
- **Email notifications** for high-risk submissions
- **Custom dashboards** with drag-and-drop widgets

### Configuration Enhancements
- **Industry/Region configurability:** Make hardcoded lists editable via UI
- **Rule enable/disable:** Toggle individual business risk flags
- **Custom rules engine:** Add new rules without code changes
- **Threshold recommendations:** ML-based optimal threshold suggestions
- **Configuration versioning:** Track history of threshold changes
- **User-specific configs:** Per-underwriter or per-team settings

## Documentation

### Available Documentation
- [CLAUDE.md](CLAUDE.md) - Claude Code project instructions
- [VISION.md](VISION.md) - Business context and product vision
- [ARCHITECTURE.md](ARCHITECTURE.md) - Technical architecture deep dive
- [BUSINESS_RISK_FLAGS.md](BUSINESS_RISK_FLAGS.md) - Rule base documentation
- [SUBMISSIONS_TAB_DOCUMENTATION.md](SUBMISSIONS_TAB_DOCUMENTATION.md) - Tab 1 details
- [DETAILS_TAB_DOCUMENTATION.md](DETAILS_TAB_DOCUMENTATION.md) - Tab 2 details
- [PORTFOLIO_TAB_DOCUMENTATION.md](PORTFOLIO_TAB_DOCUMENTATION.md) - Tab 3 details
- [MODELINSIGHTS_TAB_DOCUMENTATION.md](MODELINSIGHTS_TAB_DOCUMENTATION.md) - Tab 4 details
- [CONFIGURABLE_RISK_SCORING_PLAN.md](CONFIGURABLE_RISK_SCORING_PLAN.md) - Tab 5 implementation
- [CONFIGURABLE_BUSINESS_FLAGS_PLAN.md](CONFIGURABLE_BUSINESS_FLAGS_PLAN.md) - Tab 6 implementation
- [UNDERWRITING_PLAYBOOK.md](UNDERWRITING_PLAYBOOK.md) - Underwriting guidance

## Contributing

### Code Modification Guidelines

**Adding ML Features:**
1. Engineer feature in `ModelManager.prepare_features()` (`app/utils.py`)
2. Update `feature_cols` list in `notebooks/02_model_training.ipynb`
3. Retrain model to include new feature
4. Restart backend

**Adding API Endpoints:**
1. Create or modify router in `app/` directory
2. Define Pydantic schemas in `app/schemas.py`
3. Register router in `app/main.py`
4. Test at `/docs`

**Adding Streamlit Pages:**
1. Create `ui/pages/N_PageName.py` (N determines order)
2. Streamlit auto-discovers and adds to navigation
3. Use `st.session_state` for cross-page data
4. Use `@st.cache_data` for API caching

**Modifying Risk Scoring:**
- **UI Method:** Navigate to Tab 5 (Risk Configuration)
- **Code Method:** Update `loss_ratio_to_risk_score()` in `app/utils.py`
- Ensure consistency with model training notebook
- Update frontend visualization thresholds if needed

**Modifying Business Flags:**
- **UI Method:** Navigate to Tab 6 (Actuarial Rules) for numeric thresholds
- **Code Method:** Update `generate_risk_tags()` in `app/utils.py` for hardcoded lists
- Document changes in `BUSINESS_RISK_FLAGS.md`

## License

This is a demonstration project for educational and portfolio purposes.

## Contact

For questions, feedback, or collaboration inquiries, please contact the development team.

---

**Built with:** Python 3.11 • FastAPI • Streamlit • LightGBM • OpenAI GPT-3.5-turbo

**Version:** 1.0.0

**Last Updated:** 2025-11-30
