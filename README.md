# QBI Analytics & Risk Scoring MVP

A comprehensive AI-enabled analytics platform for commercial insurance underwriting and portfolio risk management.

## Overview

This MVP demonstrates a micro-slice of Liberty Mutual's Quote-Bind-Issue (QBI) workflow, providing:
- **ML-driven risk scoring** for commercial submissions
- **Intelligent prioritization** for underwriters
- **What-if pricing simulator** for actuaries
- **Portfolio analytics** for leadership
- **GenAI explanations** powered by GPT-3.5-turbo

## Features

### 1. Submissions Queue
- View and filter 500+ synthetic commercial submissions
- Multiple prioritization strategies (High Risk, High Premium, Risk × Premium, Fast Quote, Model Uncertainty)
- Advanced filtering by industry, region, coverage type, and risk band
- Color-coded risk indicators

### 2. Submission Details & Risk Assessment
- Comprehensive business and financial metrics
- ML-predicted risk scores (0-100) and expected loss ratios
- Top risk drivers with feature importance
- What-if pricing simulator with real-time recalculation
- AI assistant for natural language explanations

### 3. Portfolio Dashboard
- Portfolio-level KPIs (total premium, expected LR, high-risk ratio)
- Risk vs Premium scatter plot analysis
- Loss ratio by industry with target comparisons
- Concentration analysis by region and coverage type
- AI-powered portfolio insights

### 4. Model Insights
- Feature importance visualization
- Model calibration plots
- Risk band performance analysis
- Model metadata and documentation

## Technology Stack

### Frontend
- **Streamlit** 1.29.0 - Interactive web interface
- **Plotly** 5.18.0 - Data visualizations

### Backend
- **FastAPI** 0.104.1 - REST API framework
- **Uvicorn** 0.24.0 - ASGI server

### ML & Data
- **LightGBM** 4.1.0 - Gradient boosting model
- **Pandas** 2.1.3 - Data manipulation
- **NumPy** 1.26.2 - Numerical computing
- **scikit-learn** 1.3.2 - ML utilities

### AI
- **OpenAI** 1.3.7 - GPT-3.5-turbo for explanations

### Infrastructure
- **Docker** & **Docker Compose** - Containerization
- **Python** 3.11 - Programming language

## Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API key

### Setup

1. **Clone or navigate to the repository**
   ```bash
   cd qbi-risk-analytics
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

3. **Generate synthetic data and train model**

   Run the Jupyter notebooks in order:
   ```bash
   # Install Jupyter if needed
   pip install jupyter

   # Run data generation
   jupyter notebook notebooks/01_synthetic_data_prep.ipynb

   # Run model training
   jupyter notebook notebooks/02_model_training.ipynb
   ```

   Or run them programmatically:
   ```bash
   jupyter nbconvert --to notebook --execute notebooks/01_synthetic_data_prep.ipynb
   jupyter nbconvert --to notebook --execute notebooks/02_model_training.ipynb
   ```

4. **Start the application with Docker**
   ```bash
   docker-compose up --build
   ```

5. **Access the application**
   - **Streamlit UI**: [http://localhost:8501](http://localhost:8501)
   - **FastAPI Docs**: [http://localhost:8002/docs](http://localhost:8002/docs)
   - **Health Check**: [http://localhost:8002/health](http://localhost:8002/health)

### Alternative: Local Development (Without Docker)

1. **Backend setup**
   ```bash
   cd app
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8002
   ```

2. **Frontend setup** (in a new terminal)
   ```bash
   cd ui
   pip install -r requirements.txt
   streamlit run app.py
   ```

## Project Structure

```
qbi-risk-analytics/
├── README.md                 # This file
├── VISION.md                 # Business context and vision
├── ARCHITECTURE.md           # Technical architecture
├── docker-compose.yml        # Docker orchestration
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
│
├── app/                      # FastAPI Backend
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py              # API application
│   ├── predict.py           # Risk prediction endpoint
│   ├── pricing.py           # Pricing simulator endpoint
│   ├── portfolio.py         # Portfolio analytics endpoint
│   ├── explain.py           # GenAI explanation endpoint
│   ├── schemas.py           # Pydantic models
│   ├── utils.py             # Utilities and helpers
│   └── model.pkl            # Trained ML model (generated)
│
├── ui/                       # Streamlit Frontend
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py               # Main landing page
│   └── pages/
│       ├── 1_Submissions.py      # Queue interface
│       ├── 2_Details.py          # Risk assessment
│       ├── 3_Portfolio.py        # Dashboard
│       └── 4_ModelInsights.py    # Model transparency
│
├── data/                     # Data files
│   ├── submissions.csv               # Synthetic submissions (generated)
│   └── submissions_with_predictions.csv  # With ML predictions (generated)
│
└── notebooks/                # Jupyter notebooks
    ├── 01_synthetic_data_prep.ipynb   # Data generation
    └── 02_model_training.ipynb        # Model training
```

## API Endpoints

### Health
- `GET /health` - API health check

### Predictions
- `POST /api/predict` - Predict risk score for a submission
- `POST /api/predict/batch` - Batch predictions

### Pricing
- `POST /api/pricing` - What-if pricing simulation
- `GET /api/pricing/limits` - Available limit/deductible options

### Portfolio
- `GET /api/portfolio` - Portfolio analytics
- `GET /api/portfolio/submissions` - All submissions
- `GET /api/portfolio/submission/{id}` - Single submission

### Explanations
- `POST /api/explain` - AI-powered explanations
- `GET /api/explain/prompts` - Predefined prompts

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-3.5-turbo | Yes |
| `API_BASE_URL` | Backend API URL | No (default: http://localhost:8002) |

### Docker Configuration

The application uses Docker Compose with:
- Hot reload enabled for development
- Volume mounts for live code updates
- Shared network for inter-service communication
- Automatic restarts

## Development

### Adding New Features

1. **Backend**: Add endpoints in `app/` directory
2. **Frontend**: Add pages in `ui/pages/` directory
3. **Data**: Update notebooks in `notebooks/` directory

### Running Tests

```bash
# Backend tests
cd app
pytest

# Frontend tests
cd ui
streamlit run app.py
```

## Troubleshooting

### Model not loaded
- Ensure you've run both notebooks (`01_synthetic_data_prep.ipynb` and `02_model_training.ipynb`)
- Check that `app/model.pkl` exists
- Verify `data/submissions_with_predictions.csv` exists

### API connection error
- Ensure FastAPI backend is running on port 8002
- Check Docker containers are running: `docker-compose ps`
- View logs: `docker-compose logs api`

### OpenAI API errors
- Verify `OPENAI_API_KEY` is set in `.env`
- Check API key is valid
- Ensure you have credits in your OpenAI account

## Demo Scenarios

1. **Underwriter Workflow**: Submissions Queue → Select high-risk submission → Review details → Run pricing simulator → Ask AI for recommendations

2. **Actuary Analysis**: Portfolio Dashboard → Analyze LR by industry → Check concentration risks → Ask AI about portfolio performance

3. **Model Transparency**: Model Insights → Review feature importance → Check calibration → Validate risk bands

## Future Enhancements

- Real-time data integration
- Advanced ML models (neural networks, ensemble methods)
- More sophisticated pricing algorithms
- Integration with policy administration systems
- Mobile-responsive design
- Multi-user authentication and authorization
- Audit logging and compliance features

## License

This is a demonstration project for educational purposes.

## Contact

For questions or feedback, please contact the development team.

---

**Built with Python, FastAPI, Streamlit, LightGBM, and OpenAI GPT-3.5-turbo**
