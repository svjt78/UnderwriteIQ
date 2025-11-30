# Architecture: QBI Analytics & Risk Scoring

## System Overview

The QBI Analytics & Risk Scoring platform is a modern, containerized application built with a clean separation between frontend, backend, and ML/AI layers.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Browser                         │
└────────────────────────────┬────────────────────────────────┘
                             │
                             │ HTTP/WebSocket
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   Streamlit Frontend (Port 8501)            │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────┐ │
│  │ Submissions  │  │ Submission   │  │   Portfolio       │ │
│  │    Queue     │  │   Details    │  │   Dashboard       │ │
│  └──────────────┘  └──────────────┘  └───────────────────┘ │
│  ┌──────────────────────────────────────────────────────┐  │
│  │             Model Insights                           │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────┘
                             │
                             │ REST API (JSON)
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (Port 8002)               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────┐ │
│  │ /predict │  │ /pricing │  │/portfolio│  │  /explain  │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────┬──────┘ │
│       │             │              │               │        │
│       └─────────────┴──────────────┴───────────────┘        │
│                             │                                │
│  ┌──────────────────────────▼──────────────────────────┐   │
│  │              Business Logic Layer                    │   │
│  │  ┌───────────┐  ┌──────────────┐  ┌─────────────┐  │   │
│  │  │  Model    │  │     Data     │  │   Schemas   │  │   │
│  │  │  Manager  │  │   Manager    │  │ (Pydantic)  │  │   │
│  │  └───────────┘  └──────────────┘  └─────────────┘  │   │
│  └───────────────────────────────────────────────────────┘ │
└────────────────────────────┬────────────────────────────────┘
                             │
                             │
         ┌───────────────────┼────────────────────┐
         │                   │                    │
         ▼                   ▼                    ▼
┌──────────────────┐  ┌──────────────┐  ┌──────────────────┐
│   LightGBM       │  │   Synthetic  │  │  OpenAI API      │
│   ML Model       │  │     Data     │  │  (GPT-3.5-turbo) │
│   (model.pkl)    │  │   (CSV)      │  │                  │
└──────────────────┘  └──────────────┘  └──────────────────┘
```

## Component Architecture

### 1. Frontend Layer (Streamlit)

**Purpose**: User interface for underwriters, actuaries, and leadership

#### Pages
- **app.py**: Landing page, navigation, system status
- **1_Submissions.py**: Queue management and filtering
- **2_Details.py**: Deep dive risk assessment and pricing simulator
- **3_Portfolio.py**: Aggregate analytics and insights
- **4_ModelInsights.py**: ML model transparency

#### Key Technologies
- **Streamlit 1.29.0**: Web framework
- **Plotly 5.18.0**: Interactive visualizations
- **Pandas 2.1.3**: Data manipulation
- **Requests**: HTTP client for API calls

#### Design Patterns
- **Session State**: Maintains user selections across pages
- **Caching**: `@st.cache_data` reduces API calls
- **Lazy Loading**: Data fetched on-demand
- **Component Isolation**: Each page is self-contained

### 2. Backend Layer (FastAPI)

**Purpose**: Business logic, ML inference, and data access

#### API Structure

```python
app/
├── main.py          # FastAPI application, middleware, lifecycle
├── predict.py       # Risk prediction endpoints
├── pricing.py       # What-if pricing simulator
├── portfolio.py     # Portfolio analytics
├── explain.py       # GenAI explanations
├── schemas.py       # Pydantic request/response models
└── utils.py         # Shared utilities and managers
```

#### Core Managers

**ModelManager** (`utils.py`)
- Loads trained LightGBM model
- Prepares features for prediction
- Executes ML inference
- Extracts feature contributions

**DataManager** (`utils.py`)
- Loads submission data from CSV
- Provides data access methods
- Caches data in memory for performance

#### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check and status |
| `/api/predict` | POST | Predict risk for submission |
| `/api/predict/batch` | POST | Batch predictions |
| `/api/pricing` | POST | What-if pricing simulation |
| `/api/pricing/limits` | GET | Available limits/deductibles |
| `/api/portfolio` | GET | Portfolio analytics |
| `/api/portfolio/submissions` | GET | All submissions |
| `/api/portfolio/submission/{id}` | GET | Single submission |
| `/api/explain` | POST | AI explanation generation |
| `/api/explain/prompts` | GET | Predefined prompts |

#### Design Patterns
- **Dependency Injection**: Shared model and data managers
- **Async/Await**: Non-blocking I/O for scalability
- **Pydantic Validation**: Type-safe request/response
- **CORS Middleware**: Cross-origin requests enabled
- **Lifespan Events**: Model/data loaded at startup

### 3. ML/AI Layer

#### LightGBM Model

**Training Pipeline** (`notebooks/02_model_training.ipynb`)

```
Raw Submissions
      ↓
Feature Engineering
  - Log transformations (payroll, revenue, employees)
  - Ratios (payroll per employee, limit/deductible)
  - Prior loss metrics (frequency, severity)
  - Categorical encoding (industry, region, coverage)
      ↓
LightGBM Regression
  - Target: Loss Ratio (0.0-2.0)
  - 80/20 train/test split
  - Hyperparameter tuning
  - Feature importance extraction
      ↓
Risk Score Calculation
  - LR < 0.50 → Score 0-40 (Low Risk)
  - LR 0.50-0.75 → Score 41-70 (Medium Risk)
  - LR > 0.75 → Score 71-100 (High Risk)
      ↓
Model Serialization (model.pkl)
```

**Features Used** (15 total)
1. Industry code (encoded)
2. Region (encoded)
3. Coverage type (encoded)
4. Log(payroll)
5. Log(revenue)
6. Log(employees)
7. Payroll per employee
8. Revenue per employee
9. Prior losses count
10. Prior loss severity
11. Loss frequency
12. Desired limit
13. Desired deductible
14. Limit/deductible ratio
15. Base premium

**Model Performance**
- R² Score: ~0.85
- RMSE: ~0.12
- MAE: ~0.09

#### GenAI Integration (OpenAI)

**System Prompt**
```
You are an expert underwriting and actuarial AI assistant.
Explain risk drivers, loss ratios, and provide actionable recommendations.
Use insurance terminology appropriately and be concise.
```

**Context Building**
- Submission-level: Business details, financials, loss history, risk score
- Portfolio-level: Aggregates, top industries, concentration metrics

**Response Format**
- Markdown-formatted text
- 2-4 sentences for simple questions
- 1-2 paragraphs for complex analysis
- Bullet points for recommendations

### 4. Data Layer

#### Synthetic Data Generation (`notebooks/01_synthetic_data_prep.ipynb`)

**Process**:
1. Generate 500 commercial submissions
2. Realistic distributions:
   - Industries: 10 NAICS codes with varying hazards
   - Geography: 50 states across 5 regions
   - Financials: Lognormal distributions for payroll, revenue
   - Losses: Pareto distribution (few high-loss accounts)
3. Correlated features:
   - Employees → Payroll → Premium
   - Industry → Loss frequency
   - Region → CAT exposure

**Output**: `data/submissions.csv`

#### Data Schema

```python
{
  "submission_id": str,           # QBI-2025-00001
  "business_name": str,           # "Acme Manufacturing Inc"
  "industry_code": str,           # "31-33"
  "industry_name": str,           # "Manufacturing"
  "state": str,                   # "CA"
  "region": str,                  # "West"
  "coverage_type": str,           # "Workers Comp"
  "payroll": float,               # 2500000.0
  "revenue": float,               # 10000000.0
  "employees": int,               # 50
  "prior_losses_count": int,      # 2
  "prior_losses_incurred": float, # 85000.0
  "base_premium": float,          # 125000.0
  "desired_limit": int,           # 1000000
  "desired_deductible": int,      # 5000
  "class_code": str,              # "31-33-456"
  "status": str,                  # "New"
  "loss_ratio": float,            # 0.68 (actual, for training)
  "predicted_lr": float,          # 0.65 (model prediction)
  "risk_score": int               # 62 (derived from predicted_lr)
}
```

## Infrastructure

### Docker Configuration

**Services**:
- **api**: FastAPI backend (port 8002)
- **ui**: Streamlit frontend (port 8501)

**Volumes**:
- `./app:/app` - Backend hot reload
- `./ui:/app` - Frontend hot reload
- `./data:/app/data` - Shared data access

**Network**:
- `qbi-network` (bridge) - Inter-service communication

**Environment Variables**:
- `OPENAI_API_KEY`: Required for GenAI
- `API_BASE_URL`: Backend URL for frontend

### Deployment Flow

```
Developer
    ↓
  Code Change
    ↓
Docker Compose
    ↓
  ┌─────────────┬──────────────┐
  │             │              │
 API          UI            Data
Container   Container      Volume
  │             │              │
  └─────────────┴──────────────┘
              ↓
      Running Application
```

## Security Considerations

### Current (MVP)
- API key stored in environment variables
- CORS enabled for local development
- No authentication (demo mode)

### Production Requirements
- API gateway with rate limiting
- OAuth 2.0 / SAML authentication
- Role-based access control (RBAC)
- Encrypted secrets management (AWS Secrets Manager, Vault)
- Audit logging for all predictions
- PII data encryption at rest and in transit

## Scalability

### Current Architecture
- Single-instance deployment
- In-memory data caching
- Synchronous request processing

### Production Scaling Strategy

**Horizontal Scaling**:
- Load balancer distributing across multiple API instances
- Stateless design enables easy scaling
- Session state stored in Redis

**Data Layer**:
- Replace CSV with PostgreSQL or MongoDB
- Implement connection pooling
- Add caching layer (Redis, Memcached)

**ML Inference**:
- Model serving via TensorFlow Serving or Seldon
- GPU acceleration for large models
- Batch prediction queue for high volume

**Monitoring**:
- Prometheus metrics collection
- Grafana dashboards
- Sentry error tracking
- CloudWatch / DataDog APM

## Performance Optimization

### Current Performance
- API response time: <500ms (prediction)
- UI page load: 1-2 seconds
- Data loading: <1 second (500 submissions)

### Optimization Opportunities
- **Frontend**: Lazy loading, virtual scrolling for large tables
- **Backend**: Async database queries, connection pooling
- **ML**: Model quantization, ONNX conversion
- **Caching**: Redis for frequently accessed data
- **CDN**: Static assets served from edge locations

## Monitoring & Observability

### Metrics to Track

**Application**:
- API request latency (p50, p95, p99)
- Error rates by endpoint
- Concurrent users

**Business**:
- Predictions per day
- Average risk score
- Portfolio expected LR trend
- User engagement (page views, features used)

**ML**:
- Model prediction distribution
- Feature drift detection
- Accuracy over time
- Retraining frequency

### Logging Strategy

**Levels**:
- INFO: Normal operations, predictions made
- WARNING: Unusual patterns, missing data
- ERROR: API failures, model errors
- DEBUG: Detailed trace (dev only)

**Structure**:
```json
{
  "timestamp": "2025-01-15T10:30:00Z",
  "level": "INFO",
  "service": "api",
  "endpoint": "/api/predict",
  "submission_id": "QBI-2025-00123",
  "risk_score": 75,
  "response_time_ms": 234
}
```

## API Design Principles

1. **RESTful**: Standard HTTP methods and status codes
2. **Versioned**: `/api/v1/...` for future compatibility
3. **Consistent**: Uniform naming and structure
4. **Documented**: OpenAPI (Swagger) auto-generated
5. **Validated**: Pydantic schemas enforce types
6. **Resilient**: Graceful error handling and fallbacks

## Future Architecture Enhancements

### Microservices Evolution
- **Auth Service**: User management and authentication
- **Data Service**: Real-time data ingestion and storage
- **ML Service**: Model training and serving
- **Notification Service**: Alerts and reports
- **Integration Service**: External system connectors

### Event-Driven Architecture
- Kafka/RabbitMQ message bus
- Event sourcing for audit trail
- CQRS (Command Query Responsibility Segregation)
- Webhooks for real-time updates

### Advanced ML
- A/B testing framework for model variants
- Automated retraining pipeline
- Model registry (MLflow)
- Feature store (Feast)
- Explainability toolkit (SHAP, LIME)

---

**This architecture balances MVP speed with production readiness.**
