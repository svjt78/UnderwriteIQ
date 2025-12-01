# Implementation Plan: Configurable Business Risk Flags

## Overview

Make the 4 numeric thresholds in Business Risk Flags configurable by underwriters through a dedicated UI page, following the same architectural pattern as the risk scoring configuration.

**Scope:** Only the numeric thresholds will be configurable. Industry codes and regions remain hardcoded in the code.

**Storage:** Separate JSON config file (`business_risk_flags_config.json`)

**UI:** New dedicated page (`6_Business_Rules.py`)

**Effect:** Immediate for new predictions (no backend restart required)

---

## Current State Analysis

### Hardcoded Thresholds (app/utils.py:318-348)

The `generate_risk_tags()` function contains 4 hardcoded numeric thresholds:

```python
# Line 323: High loss history
if submission.get('prior_losses_count', 0) > 3:
    tags.append("High loss history")

# Line 337: Large workforce
if submission.get('employees', 0) > 500:
    tags.append("Large workforce")

# Line 341: High severity losses
if submission.get('prior_losses_incurred', 0) > 200000:
    tags.append("High severity losses")

# Line 345: Critical risk level
if risk_score > 80:
    tags.append("Critical risk level")
```

### Hardcoded Non-Numeric Rules (Remain Hardcoded)

```python
# Line 327: High risk industries (STAYS HARDCODED)
high_risk_industries = ["23", "48-49", "72"]
if submission.get('industry_code') in high_risk_industries:
    tags.append("High-risk industry")

# Line 332: CAT-exposed regions (STAYS HARDCODED)
cat_regions = ["Southeast", "Southwest"]
if submission.get('region') in cat_regions:
    tags.append("CAT-exposed region")
```

---

## Implementation Architecture

### 1. Configuration Storage

**File:** `/app/config/business_risk_flags_config.json`

```json
{
  "business_risk_flags": {
    "high_loss_count": 3,
    "large_workforce": 500,
    "high_severity_amount": 200000,
    "critical_risk_score": 80
  },
  "metadata": {
    "last_updated": "2025-11-30T12:00:00Z",
    "version": "1.0"
  }
}
```

**Rationale for Structure:**
- `business_risk_flags`: Contains all 4 numeric thresholds
- `metadata`: Tracks version and last update (same as risk scoring config)
- Simple flat structure (no nested objects needed)

---

### 2. Backend Configuration Manager Extension

**File:** `/app/config_manager.py` (MODIFY)

Extend the existing `ConfigManager` singleton to manage business risk flags config.

**New Methods:**

```python
class ConfigManager:
    def __init__(self):
        # Existing risk scoring config
        self.config_path = Path(__file__).parent / "config" / "risk_scoring_config.json"
        self.config = None

        # NEW: Business risk flags config
        self.flags_config_path = Path(__file__).parent / "config" / "business_risk_flags_config.json"
        self.flags_config = None

        self._lock = threading.Lock()

    def load_flags_config(self) -> bool:
        """Load business risk flags configuration"""
        # Similar to load_config(), with validation

    def get_flags_config(self) -> dict:
        """Get current business risk flags configuration"""
        # Thread-safe getter with lazy loading

    def update_flags_config(self, config_dict: dict) -> Tuple[bool, Optional[str]]:
        """Update and persist business risk flags configuration"""
        # Validate, update in-memory, write to file atomically

    def reset_flags_to_defaults(self) -> bool:
        """Reset flags configuration to default values"""

    def _validate_flags_config_dict(self, config_dict: dict, check_metadata: bool = True) -> Tuple[bool, List[str]]:
        """Validate business risk flags configuration structure and values"""
        # Validation rules:
        # - high_loss_count: int > 0
        # - large_workforce: int > 0
        # - high_severity_amount: float > 0
        # - critical_risk_score: int, 0-100
```

**Default Configuration:**

```python
DEFAULT_FLAGS_CONFIG = {
    "business_risk_flags": {
        "high_loss_count": 3,
        "large_workforce": 500,
        "high_severity_amount": 200000,
        "critical_risk_score": 80
    },
    "metadata": {
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "version": "1.0"
    }
}
```

**Validation Rules:**
- `high_loss_count`: Must be positive integer (min: 1, max: 20)
- `large_workforce`: Must be positive integer (min: 1, max: 10000)
- `high_severity_amount`: Must be positive number (min: 1, max: 10000000)
- `critical_risk_score`: Must be integer 0-100

---

### 3. Backend Pydantic Schemas

**File:** `/app/schemas.py` (MODIFY)

Add new schemas for business risk flags configuration.

```python
class BusinessRiskFlagsRules(BaseModel):
    """Business risk flags thresholds"""
    high_loss_count: int = Field(gt=0, le=20, description="Threshold for high loss history flag")
    large_workforce: int = Field(gt=0, le=10000, description="Threshold for large workforce flag")
    high_severity_amount: float = Field(gt=0.0, le=10000000.0, description="Threshold for high severity losses flag ($)")
    critical_risk_score: int = Field(ge=0, le=100, description="Threshold for critical risk level flag")


class BusinessRiskFlagsConfig(BaseModel):
    """Complete business risk flags configuration"""
    business_risk_flags: BusinessRiskFlagsRules
    metadata: ConfigMetadata


class BusinessRiskFlagsConfigUpdate(BaseModel):
    """Configuration update request (no metadata)"""
    business_risk_flags: BusinessRiskFlagsRules


class FlagsConfigResponse(BaseModel):
    """Response from GET /api/flags-config"""
    config: BusinessRiskFlagsConfig
    message: str = "Business risk flags configuration retrieved successfully"


class FlagsConfigUpdateResponse(BaseModel):
    """Response from PUT /api/flags-config"""
    success: bool
    message: str
    config: Optional[BusinessRiskFlagsConfig] = None
    errors: Optional[List[str]] = None
```

---

### 4. Backend REST API Endpoints

**File:** `/app/flags_config.py` (NEW)

Create a new router module for business risk flags configuration.

**Endpoints:**

1. **GET /api/flags-config** - Get current configuration
   - Response: `FlagsConfigResponse`
   - Returns current flags config from config_manager

2. **PUT /api/flags-config** - Update configuration
   - Request: `BusinessRiskFlagsConfigUpdate`
   - Response: `FlagsConfigUpdateResponse`
   - Validates, updates, and persists configuration

3. **POST /api/flags-config/validate** - Validate without saving
   - Request: `BusinessRiskFlagsConfigUpdate`
   - Response: `FlagsConfigUpdateResponse`
   - Validates configuration and returns errors if any

4. **POST /api/flags-config/reset** - Reset to defaults
   - Response: `FlagsConfigUpdateResponse`
   - Resets to default values and persists

**Example Implementation:**

```python
"""
Business Risk Flags Configuration API router
"""
import logging
from fastapi import APIRouter, HTTPException
from config_manager import config_manager
from schemas import (
    FlagsConfigResponse,
    FlagsConfigUpdateResponse,
    BusinessRiskFlagsConfigUpdate
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/flags-config", tags=["Business Risk Flags Configuration"])


@router.get("", response_model=FlagsConfigResponse)
def get_flags_config():
    """Get current business risk flags configuration"""
    try:
        if not config_manager.is_flags_loaded():
            raise HTTPException(status_code=500, detail="Flags configuration not loaded")

        config = config_manager.get_flags_config()
        return FlagsConfigResponse(config=config)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving flags config: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving configuration: {str(e)}")


@router.put("", response_model=FlagsConfigUpdateResponse)
def update_flags_config(config_update: BusinessRiskFlagsConfigUpdate):
    """Update business risk flags configuration"""
    # Similar to risk scoring config update
    # ...


@router.post("/validate", response_model=FlagsConfigUpdateResponse)
def validate_flags_config(config_update: BusinessRiskFlagsConfigUpdate):
    """Validate configuration without saving"""
    # ...


@router.post("/reset", response_model=FlagsConfigUpdateResponse)
def reset_flags_config():
    """Reset configuration to default values"""
    # ...
```

---

### 5. Backend Utilities Update

**File:** `/app/utils.py` (MODIFY)

Update `generate_risk_tags()` to use dynamic thresholds from config.

**Current Implementation (lines 318-348):**
```python
def generate_risk_tags(submission: Dict[str, Any], risk_score: int) -> List[str]:
    """Generate risk tags based on submission characteristics"""
    tags = []

    # High loss history
    if submission.get('prior_losses_count', 0) > 3:  # HARDCODED
        tags.append("High loss history")

    # ... other rules
```

**New Implementation:**
```python
def generate_risk_tags(submission: Dict[str, Any], risk_score: int, flags_config: dict = None) -> List[str]:
    """
    Generate risk tags based on submission characteristics

    Args:
        submission: Submission data
        risk_score: ML-predicted risk score
        flags_config: Optional flags config dict. If None, loads from config_manager

    Returns:
        List of applicable risk tag labels
    """
    if flags_config is None:
        from config_manager import config_manager
        flags_config = config_manager.get_flags_config()

    thresholds = flags_config["business_risk_flags"]
    tags = []

    # High loss history (CONFIGURABLE)
    if submission.get('prior_losses_count', 0) > thresholds["high_loss_count"]:
        tags.append("High loss history")

    # High risk industry (STAYS HARDCODED)
    high_risk_industries = ["23", "48-49", "72"]
    if submission.get('industry_code') in high_risk_industries:
        tags.append("High-risk industry")

    # CAT-exposed regions (STAYS HARDCODED)
    cat_regions = ["Southeast", "Southwest"]
    if submission.get('region') in cat_regions:
        tags.append("CAT-exposed region")

    # Large workforce (CONFIGURABLE)
    if submission.get('employees', 0) > thresholds["large_workforce"]:
        tags.append("Large workforce")

    # High severity losses (CONFIGURABLE)
    if submission.get('prior_losses_incurred', 0) > thresholds["high_severity_amount"]:
        tags.append("High severity losses")

    # Critical risk level (CONFIGURABLE)
    if risk_score > thresholds["critical_risk_score"]:
        tags.append("Critical risk level")

    return tags
```

**Impact Analysis:**
- Function signature adds optional `flags_config` parameter (backward compatible)
- Lazy loading from config_manager if not provided
- All callers will automatically use config (no changes needed to calling code)

---

### 6. Backend Main App Initialization

**File:** `/app/main.py` (MODIFY)

Register the new router and load flags config at startup.

**Changes Required:**

1. Import the new router:
```python
import flags_config
```

2. Load flags config in lifespan startup:
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting QBI Analytics API...")

    # Load configuration
    config_loaded = config_manager.load_config()
    if not config_loaded:
        logger.warning("Config not loaded - using defaults")

    # NEW: Load business risk flags config
    flags_config_loaded = config_manager.load_flags_config()
    if not flags_config_loaded:
        logger.warning("Flags config not loaded - using defaults")

    # ... rest of startup
```

3. Register router:
```python
app.include_router(flags_config.router, tags=["Business Risk Flags Configuration"])
```

4. Update health endpoint:
```python
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        model_loaded=model_manager.is_loaded(),
        data_loaded=data_manager.is_loaded(),
        config_loaded=config_manager.is_loaded(),
        flags_config_loaded=config_manager.is_flags_loaded()  # NEW
    )
```

5. Update HealthResponse schema in schemas.py:
```python
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str = "1.0.0"
    model_loaded: bool
    data_loaded: bool
    config_loaded: bool = True
    flags_config_loaded: bool = True  # NEW
```

---

### 7. Frontend Configuration UI

**File:** `/ui/pages/6_Business_Rules.py` (NEW)

Create a new Streamlit page for configuring business risk flag thresholds.

**Page Structure:**

1. **Header Section**
   - Title: "🚩 Business Risk Flags Configuration"
   - Description: "Configure thresholds for business risk flag rules"
   - Note about hardcoded industry codes and regions

2. **Main Layout: 2 Columns**

   **Left Column - Configuration Form:**
   - High Loss Count threshold (integer input, 1-20, default: 3)
   - Large Workforce threshold (integer input, 1-10000, default: 500)
   - High Severity Amount threshold (number input, $1-$10M, default: $200,000)
   - Critical Risk Score threshold (integer input, 0-100, default: 80)
   - Validation messages for each input

   **Right Column - Preview:**
   - Example submissions table showing which flags would trigger
   - Real-time preview based on current threshold values
   - Sample data: 8-10 example submissions with varying characteristics

3. **Action Buttons**
   - Validate Configuration
   - Save Configuration (primary)
   - Reset to Defaults
   - Reload from Server

4. **Footer Section**
   - Last updated timestamp and version
   - Warning: Changes take effect immediately for new predictions

**Key Features:**

```python
import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Business Rules", page_icon="🚩", layout="wide")

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")
if "api_base_url" in st.session_state:
    API_BASE_URL = st.session_state.api_base_url

st.title("🚩 Business Risk Flags Configuration")
st.markdown("Configure thresholds for business risk flag rules")
st.info("ℹ️ **Note:** Industry codes and CAT regions remain hardcoded in the system. Only numeric thresholds are configurable.")
st.markdown("---")


@st.cache_data(ttl=60)
def load_flags_config():
    """Load current flags configuration from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/flags-config", timeout=10)
        if response.status_code == 200:
            return response.json()["config"]
        else:
            st.error(f"Error loading configuration: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Failed to load configuration: {e}")
        return None


def save_flags_config(config_data):
    """Save configuration to API"""
    # Similar to risk scoring config save
    # ...


def validate_flags_config(config_data):
    """Validate configuration without saving"""
    # ...


def reset_flags_config():
    """Reset configuration to defaults"""
    # ...


def preview_flags(submission, thresholds):
    """Preview which flags would trigger for a submission"""
    flags = []

    if submission['prior_losses_count'] > thresholds['high_loss_count']:
        flags.append("High loss history")

    # Hardcoded rules still apply
    high_risk_industries = ["23", "48-49", "72"]
    if submission['industry_code'] in high_risk_industries:
        flags.append("High-risk industry")

    cat_regions = ["Southeast", "Southwest"]
    if submission['region'] in cat_regions:
        flags.append("CAT-exposed region")

    if submission['employees'] > thresholds['large_workforce']:
        flags.append("Large workforce")

    if submission['prior_losses_incurred'] > thresholds['high_severity_amount']:
        flags.append("High severity losses")

    if submission['risk_score'] > thresholds['critical_risk_score']:
        flags.append("Critical risk level")

    return flags


# Load current config
config = load_flags_config()

if config is None:
    st.error("Unable to load configuration. Please ensure the API is running.")
    st.stop()

# Initialize session state for form values
if "flags_form" not in st.session_state:
    st.session_state.flags_form = {
        "high_loss_count": config["business_risk_flags"]["high_loss_count"],
        "large_workforce": config["business_risk_flags"]["large_workforce"],
        "high_severity_amount": config["business_risk_flags"]["high_severity_amount"],
        "critical_risk_score": config["business_risk_flags"]["critical_risk_score"]
    }

# Main layout: 2 columns
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📋 Configurable Thresholds")
    st.markdown("Adjust numeric thresholds for business risk flag rules")

    high_loss_count = st.number_input(
        "High Loss Count Threshold",
        min_value=1,
        max_value=20,
        value=int(st.session_state.flags_form["high_loss_count"]),
        step=1,
        help="Number of prior losses to trigger 'High loss history' flag"
    )

    large_workforce = st.number_input(
        "Large Workforce Threshold",
        min_value=1,
        max_value=10000,
        value=int(st.session_state.flags_form["large_workforce"]),
        step=50,
        help="Number of employees to trigger 'Large workforce' flag"
    )

    high_severity_amount = st.number_input(
        "High Severity Amount Threshold ($)",
        min_value=1.0,
        max_value=10000000.0,
        value=float(st.session_state.flags_form["high_severity_amount"]),
        step=10000.0,
        format="%.0f",
        help="Total prior losses incurred to trigger 'High severity losses' flag"
    )

    critical_risk_score = st.number_input(
        "Critical Risk Score Threshold",
        min_value=0,
        max_value=100,
        value=int(st.session_state.flags_form["critical_risk_score"]),
        step=1,
        help="Risk score to trigger 'Critical risk level' flag"
    )

    st.markdown("---")

    st.subheader("🔒 Hardcoded Rules (Not Configurable)")
    st.markdown("The following rules use fixed values:")

    st.markdown("""
    - **High-risk industry:** Industry codes `23`, `48-49`, `72`
      - 23: Construction
      - 48-49: Transportation & Warehousing
      - 72: Food Services & Accommodation

    - **CAT-exposed region:** Regions `Southeast`, `Southwest`
      - Southeast: Hurricane exposure zones
      - Southwest: Tornado/severe weather zones
    """)

with col2:
    st.subheader("🔍 Preview: Example Submissions")

    # Create example submissions
    example_submissions = [
        {"id": "EX-001", "prior_losses_count": 2, "employees": 300, "prior_losses_incurred": 150000, "risk_score": 65, "industry_code": "54", "region": "West"},
        {"id": "EX-002", "prior_losses_count": 5, "employees": 100, "prior_losses_incurred": 100000, "risk_score": 75, "industry_code": "31-33", "region": "Midwest"},
        {"id": "EX-003", "prior_losses_count": 1, "employees": 750, "prior_losses_incurred": 50000, "risk_score": 55, "industry_code": "23", "region": "Northeast"},
        {"id": "EX-004", "prior_losses_count": 0, "employees": 50, "prior_losses_incurred": 0, "risk_score": 35, "industry_code": "62", "region": "West"},
        {"id": "EX-005", "prior_losses_count": 4, "employees": 200, "prior_losses_incurred": 300000, "risk_score": 85, "industry_code": "48-49", "region": "Southeast"},
        {"id": "EX-006", "prior_losses_count": 3, "employees": 400, "prior_losses_incurred": 180000, "risk_score": 70, "industry_code": "72", "region": "Southwest"},
        {"id": "EX-007", "prior_losses_count": 1, "employees": 150, "prior_losses_incurred": 250000, "risk_score": 68, "industry_code": "44-45", "region": "Southeast"},
        {"id": "EX-008", "prior_losses_count": 6, "employees": 900, "prior_losses_incurred": 400000, "risk_score": 92, "industry_code": "23", "region": "Southwest"},
    ]

    # Generate preview data
    preview_data = []
    current_thresholds = {
        "high_loss_count": high_loss_count,
        "large_workforce": large_workforce,
        "high_severity_amount": high_severity_amount,
        "critical_risk_score": critical_risk_score
    }

    for sub in example_submissions:
        flags = preview_flags(sub, current_thresholds)
        preview_data.append({
            "ID": sub["id"],
            "Losses": sub["prior_losses_count"],
            "Employees": sub["employees"],
            "Incurred": f"${sub['prior_losses_incurred']:,.0f}",
            "Risk Score": sub["risk_score"],
            "Flags": len(flags),
            "Triggered Flags": ", ".join(flags) if flags else "None"
        })

    df_preview = pd.DataFrame(preview_data)
    st.dataframe(df_preview, use_container_width=True, hide_index=True)

    st.caption("🔔 Flags update in real-time as you adjust thresholds")

# Action buttons
st.markdown("---")
col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)

with col_btn1:
    if st.button("✅ Validate Configuration", use_container_width=True):
        # Validate logic
        # ...

with col_btn2:
    if st.button("💾 Save Configuration", use_container_width=True, type="primary"):
        # Save logic
        # ...

with col_btn3:
    if st.button("🔄 Reset to Defaults", use_container_width=True):
        # Reset logic
        # ...

with col_btn4:
    if st.button("🔙 Reload from Server", use_container_width=True):
        # Reload logic
        # ...

# Display current configuration metadata
st.markdown("---")
st.caption(f"Last updated: {config['metadata']['last_updated']} | Version: {config['metadata']['version']}")
st.caption("⚠️ Note: Configuration changes take effect immediately for new predictions. Historical data is not recalculated.")
```

---

### 8. Frontend UI Updates

No changes needed to existing UI pages! The `generate_risk_tags()` function will automatically use the new config.

**Why no changes needed:**
- All pages call the `/api/predict` or `/api/portfolio/submission/{id}` endpoints
- These endpoints call `generate_risk_tags()` in utils.py
- `generate_risk_tags()` now loads config automatically via lazy loading
- Tags returned in API response will reflect current config values

**Affected pages (no code changes required):**
- `1_Submissions.py` - Displays tags in submissions table
- `2_Details.py` - Displays tags in "Business Risk Flags" section
- `3_Portfolio.py` - May aggregate flags in portfolio analytics

---

## Implementation Tasks Breakdown

### Phase 1: Backend Configuration Infrastructure (60 min)

**Task 1.1:** Create default configuration file
- Create `/app/config/business_risk_flags_config.json`
- Add default values: high_loss_count=3, large_workforce=500, high_severity_amount=200000, critical_risk_score=80
- Add metadata with timestamp and version

**Task 1.2:** Extend ConfigManager class
- Add `flags_config_path`, `flags_config` attributes to `__init__`
- Implement `load_flags_config()` method
- Implement `get_flags_config()` method with lazy loading
- Implement `update_flags_config()` method with atomic writes
- Implement `reset_flags_to_defaults()` method
- Implement `_validate_flags_config_dict()` with validation rules
- Add `is_flags_loaded()` method
- Add `DEFAULT_FLAGS_CONFIG` constant

**Task 1.3:** Add Pydantic schemas
- Add `BusinessRiskFlagsRules` model to schemas.py
- Add `BusinessRiskFlagsConfig` model
- Add `BusinessRiskFlagsConfigUpdate` model
- Add `FlagsConfigResponse` model
- Add `FlagsConfigUpdateResponse` model
- Update `HealthResponse` to include `flags_config_loaded` field

---

### Phase 2: Backend API Endpoints (45 min)

**Task 2.1:** Create flags_config.py router
- Create `/app/flags_config.py` file
- Import necessary modules (FastAPI, config_manager, schemas, logging)
- Create APIRouter with prefix `/api/flags-config`

**Task 2.2:** Implement GET /api/flags-config endpoint
- Return current flags configuration
- Handle errors (config not loaded, etc.)
- Return `FlagsConfigResponse`

**Task 2.3:** Implement PUT /api/flags-config endpoint
- Accept `BusinessRiskFlagsConfigUpdate` request body
- Validate using Pydantic
- Call `config_manager.update_flags_config()`
- Return `FlagsConfigUpdateResponse` with success/error

**Task 2.4:** Implement POST /api/flags-config/validate endpoint
- Accept `BusinessRiskFlagsConfigUpdate` request body
- Validate using `_validate_flags_config_dict()`
- Return validation result without saving

**Task 2.5:** Implement POST /api/flags-config/reset endpoint
- Call `config_manager.reset_flags_to_defaults()`
- Return default configuration

---

### Phase 3: Backend Integration (30 min)

**Task 3.1:** Update utils.py generate_risk_tags()
- Add optional `flags_config` parameter to function signature
- Add lazy loading: if `flags_config is None`, load from config_manager
- Replace hardcoded `3` with `thresholds["high_loss_count"]`
- Replace hardcoded `500` with `thresholds["large_workforce"]`
- Replace hardcoded `200000` with `thresholds["high_severity_amount"]`
- Replace hardcoded `80` with `thresholds["critical_risk_score"]`
- Keep industry codes and regions hardcoded
- Add docstring explaining configurable vs. hardcoded rules

**Task 3.2:** Update main.py
- Import `flags_config` router
- Add `config_manager.load_flags_config()` to lifespan startup
- Register router with `app.include_router(flags_config.router, tags=["Business Risk Flags Configuration"])`
- Update health endpoint to include `flags_config_loaded=config_manager.is_flags_loaded()`

---

### Phase 4: Frontend Configuration UI (90 min)

**Task 4.1:** Create 6_Business_Rules.py page
- Create `/ui/pages/6_Business_Rules.py` file
- Set page config: title="Business Rules", icon="🚩", layout="wide"
- Add title, description, and info note about hardcoded rules

**Task 4.2:** Implement helper functions
- Implement `load_flags_config()` with @st.cache_data(ttl=60)
- Implement `save_flags_config(config_data)`
- Implement `validate_flags_config(config_data)`
- Implement `reset_flags_config()`
- Implement `preview_flags(submission, thresholds)` for preview table

**Task 4.3:** Implement configuration form (left column)
- Add number_input for high_loss_count (1-20, step=1)
- Add number_input for large_workforce (1-10000, step=50)
- Add number_input for high_severity_amount ($1-$10M, step=10000)
- Add number_input for critical_risk_score (0-100, step=1)
- Add hardcoded rules display section with industry codes and regions

**Task 4.4:** Implement preview panel (right column)
- Create 8 example submissions with varying characteristics
- Generate preview table showing which flags would trigger
- Update preview in real-time as thresholds change
- Display: ID, Losses, Employees, Incurred, Risk Score, Flags Count, Triggered Flags

**Task 4.5:** Implement action buttons
- Implement Validate button with API call and result display
- Implement Save button with validation, API call, session state update, cache clear
- Implement Reset button with confirmation and cache clear
- Implement Reload button with cache clear and rerun

**Task 4.6:** Add footer and metadata
- Display last_updated and version from config
- Add warning about immediate effect on new predictions

---

### Phase 5: Testing & Validation (45 min)

**Task 5.1:** Backend API testing
- Test GET /api/flags-config returns default values
- Test PUT /api/flags-config with valid values
- Test PUT /api/flags-config with invalid values (out of range)
- Test POST /api/flags-config/validate with valid/invalid values
- Test POST /api/flags-config/reset
- Verify file persistence after update

**Task 5.2:** Backend integration testing
- Test generate_risk_tags() with default config
- Test generate_risk_tags() with custom config passed as parameter
- Test generate_risk_tags() with lazy loading
- Verify flags change when thresholds are updated
- Verify hardcoded rules (industry, region) still work

**Task 5.3:** Frontend UI testing
- Test page loads successfully
- Test form inputs update session state
- Test preview table updates in real-time
- Test Validate button with valid/invalid values
- Test Save button updates config and clears cache
- Test Reset button restores defaults
- Test Reload button refreshes from server

**Task 5.4:** End-to-end testing
- Update thresholds via UI
- Navigate to Submissions page
- Verify tags reflect new thresholds
- Navigate to Details page for a submission
- Verify tags reflect new thresholds
- Reset to defaults via UI
- Verify tags revert to original values

**Task 5.5:** Docker testing
- Rebuild Docker containers
- Verify config file is accessible in container
- Verify volume mount for config persistence
- Test updates persist across container restarts

---

## Configuration Examples

### Example 1: More Conservative (Flag More Submissions)

```json
{
  "business_risk_flags": {
    "high_loss_count": 2,
    "large_workforce": 250,
    "high_severity_amount": 150000,
    "critical_risk_score": 75
  }
}
```

**Effect:** More submissions will be flagged for review

---

### Example 2: More Lenient (Flag Fewer Submissions)

```json
{
  "business_risk_flags": {
    "high_loss_count": 5,
    "large_workforce": 1000,
    "high_severity_amount": 300000,
    "critical_risk_score": 85
  }
}
```

**Effect:** Fewer submissions will be flagged, focus on extreme cases

---

### Example 3: Workers Comp Focus

```json
{
  "business_risk_flags": {
    "high_loss_count": 3,
    "large_workforce": 200,
    "high_severity_amount": 100000,
    "critical_risk_score": 80
  }
}
```

**Effect:** Lower workforce threshold to flag more WC exposures

---

## Validation Rules Summary

| Parameter | Type | Min | Max | Default | Validation |
|-----------|------|-----|-----|---------|------------|
| high_loss_count | int | 1 | 20 | 3 | Must be positive integer |
| large_workforce | int | 1 | 10000 | 500 | Must be positive integer |
| high_severity_amount | float | 1 | 10000000 | 200000 | Must be positive number |
| critical_risk_score | int | 0 | 100 | 80 | Must be 0-100 |

**Additional Validations:**
- All fields are required (no optional fields)
- Metadata is auto-generated (last_updated, version)
- Configuration file must be valid JSON
- Config updates are atomic (all or nothing)

---

## Risk Mitigation

### 1. Thread Safety
- Use `threading.Lock()` in ConfigManager for concurrent access
- Atomic file writes (write to temp, then rename)

### 2. Validation
- Pydantic schemas enforce type and range validation
- Backend validation before persisting
- UI validation with clear error messages

### 3. Backward Compatibility
- Optional `flags_config` parameter in `generate_risk_tags()`
- Lazy loading ensures existing code works without changes
- Default values match current hardcoded values

### 4. Error Handling
- Graceful fallback to defaults if config file is missing/corrupted
- API errors don't crash the application
- UI displays helpful error messages

### 5. Audit Trail
- Metadata tracks last_updated timestamp
- Version field for future schema migrations
- Git version control for configuration changes

---

## Success Criteria

1. ✅ Underwriters can update 4 numeric thresholds via UI
2. ✅ Changes take effect immediately (no backend restart)
3. ✅ Configuration persists across restarts
4. ✅ Hardcoded rules (industry codes, regions) remain unchanged
5. ✅ Validation prevents invalid threshold values
6. ✅ Preview panel shows real-time impact of threshold changes
7. ✅ Reset to defaults functionality works
8. ✅ API documentation available at /docs
9. ✅ No breaking changes to existing endpoints or UI pages
10. ✅ Docker compatibility maintained

---

## Follow-up Enhancements (Future)

1. **Audit Log:** Track who changed thresholds and when
2. **A/B Testing:** Test different thresholds on subsets of portfolio
3. **Industry/Region Configurability:** Make industry codes and regions configurable (requires more complex UI)
4. **Rule Enable/Disable:** Allow underwriters to enable/disable individual rules
5. **Custom Rules:** UI for adding new custom rules without code changes
6. **Threshold Recommendations:** ML-based suggestions for optimal thresholds based on portfolio performance

---

## Estimated Timeline

- **Phase 1:** Backend Configuration Infrastructure - 60 minutes
- **Phase 2:** Backend API Endpoints - 45 minutes
- **Phase 3:** Backend Integration - 30 minutes
- **Phase 4:** Frontend Configuration UI - 90 minutes
- **Phase 5:** Testing & Validation - 45 minutes

**Total Estimated Time:** 4.5 hours

---

## Dependencies

- Existing `ConfigManager` class (will be extended)
- Existing Pydantic schemas (will add new models)
- FastAPI router pattern (following existing convention)
- Streamlit multi-page app structure (adding new page)

---

*Last Updated: 2025-11-30*
