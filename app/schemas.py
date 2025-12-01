"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class CoverageType(str, Enum):
    """Coverage type options"""
    WORKERS_COMP = "Workers Comp"
    GENERAL_LIABILITY = "General Liability"
    PROPERTY = "Property"
    AUTO = "Auto"
    UMBRELLA = "Umbrella"


class RiskBand(str, Enum):
    """Risk band categories"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Priority(str, Enum):
    """Priority levels"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Recommendation(str, Enum):
    """Underwriting recommendations"""
    PROCEED = "Proceed"
    MODIFY_TERMS = "Modify Terms"
    DECLINE = "Decline"


# Request Models

class SubmissionFeatures(BaseModel):
    """Input features for a submission"""
    submission_id: str
    business_name: str
    industry_code: str
    industry_name: str
    state: str
    region: str
    coverage_type: str
    payroll: float
    revenue: float
    employees: int
    prior_losses_count: int
    prior_losses_incurred: float
    base_premium: float
    desired_limit: int
    desired_deductible: int
    class_code: str
    status: str = "New"

    class Config:
        json_schema_extra = {
            "example": {
                "submission_id": "QBI-2025-00001",
                "business_name": "Acme Manufacturing Inc",
                "industry_code": "31-33",
                "industry_name": "Manufacturing",
                "state": "CA",
                "region": "West",
                "coverage_type": "Workers Comp",
                "payroll": 2500000,
                "revenue": 10000000,
                "employees": 50,
                "prior_losses_count": 2,
                "prior_losses_incurred": 85000,
                "base_premium": 125000,
                "desired_limit": 1000000,
                "desired_deductible": 5000,
                "class_code": "31-33-456",
                "status": "New"
            }
        }


class PricingRequest(BaseModel):
    """Request for what-if pricing simulation"""
    submission_id: str
    rate_multiplier: float = Field(ge=0.8, le=1.2, description="Rate adjustment multiplier (0.8-1.2)")
    deductible: int = Field(gt=0, description="New deductible amount")
    limit: int = Field(gt=0, description="New coverage limit")

    class Config:
        json_schema_extra = {
            "example": {
                "submission_id": "QBI-2025-00001",
                "rate_multiplier": 1.1,
                "deductible": 10000,
                "limit": 2000000
            }
        }


class ExplainRequest(BaseModel):
    """Request for GenAI explanation"""
    submission_id: Optional[str] = None
    context_type: str = Field(default="submission", description="Either 'submission' or 'portfolio'")
    question: str = Field(description="Question to ask the AI assistant")

    class Config:
        json_schema_extra = {
            "example": {
                "submission_id": "QBI-2025-00001",
                "context_type": "submission",
                "question": "Why is this submission's risk score high?"
            }
        }


# Response Models

class FeatureDriver(BaseModel):
    """Individual feature driver"""
    feature: str
    impact: str  # "high_positive", "moderate_positive", etc.
    value: Any
    contribution: float


class PredictionResponse(BaseModel):
    """Response from /predict endpoint"""
    submission_id: str
    risk_score: int = Field(ge=0, le=100, description="Risk score 0-100")
    expected_loss_ratio: float = Field(ge=0, description="Expected loss ratio")
    frequency_bucket: str
    severity_bucket: str
    priority: Priority
    tags: List[str]
    drivers: List[FeatureDriver]
    risk_band: RiskBand


class PricingResponse(BaseModel):
    """Response from /pricing endpoint"""
    submission_id: str
    original_premium: float
    adjusted_premium: float
    expected_loss_ratio: float
    risk_score: int
    recommendation: Recommendation
    rationale: str


class PortfolioKPIs(BaseModel):
    """Portfolio-level KPIs"""
    total_premium: float
    portfolio_expected_lr: float
    total_submissions: int
    high_risk_ratio: float
    top_industries: List[Dict[str, Any]]


class IndustryLR(BaseModel):
    """Loss ratio by industry"""
    industry: str
    avg_lr: float
    target_lr: float = 0.70
    count: int
    total_premium: float


class ConcentrationData(BaseModel):
    """Concentration analysis"""
    by_region: List[Dict[str, Any]]
    by_coverage: List[Dict[str, Any]]


class PortfolioResponse(BaseModel):
    """Response from /portfolio endpoint"""
    kpis: PortfolioKPIs
    risk_premium_data: List[Dict[str, Any]]
    lr_by_industry: List[IndustryLR]
    concentration: ConcentrationData


class ExplainResponse(BaseModel):
    """Response from /explain endpoint"""
    explanation: str
    sources: List[str]


class SubmissionDetailsResponse(BaseModel):
    """Combined submission data and risk assessment for Details page"""
    # Submission data
    submission_id: str
    business_name: str
    industry_code: str
    industry_name: str
    state: str
    region: str
    coverage_type: str
    payroll: float
    revenue: float
    employees: int
    prior_losses_count: int
    prior_losses_incurred: float
    base_premium: float
    desired_limit: int
    desired_deductible: int
    class_code: str
    status: str

    # Risk assessment (from PredictionResponse)
    risk_score: int = Field(ge=0, le=100, description="Risk score 0-100")
    expected_loss_ratio: float
    frequency_bucket: str
    severity_bucket: str
    priority: Priority
    tags: List[str]
    drivers: List[FeatureDriver]
    risk_band: RiskBand


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str = "1.0.0"
    model_loaded: bool
    data_loaded: bool
    config_loaded: bool = True
    flags_config_loaded: bool = True


# Configuration Models

class LossRatioBoundaries(BaseModel):
    """Loss ratio boundaries for risk bands"""
    low_medium: float = Field(gt=0.0, lt=2.0, description="Low/Medium boundary")
    medium_high: float = Field(gt=0.0, lt=2.0, description="Medium/High boundary")


class RiskScoreBoundaries(BaseModel):
    """Risk score boundaries for risk bands"""
    low_medium: int = Field(gt=0, lt=100, description="Low/Medium boundary")
    medium_high: int = Field(gt=0, lt=100, description="Medium/High boundary")


class BandLabels(BaseModel):
    """Labels for risk bands"""
    low: str = "Low"
    medium: str = "Medium"
    high: str = "High"


class RiskScoringRules(BaseModel):
    """Risk scoring configuration"""
    loss_ratio_boundaries: LossRatioBoundaries
    risk_score_boundaries: RiskScoreBoundaries
    band_labels: BandLabels


class PricingThresholds(BaseModel):
    """Pricing and recommendation thresholds"""
    target_loss_ratio: float = Field(gt=0.0, lt=2.0, description="Target loss ratio for recommendations")
    decline_loss_ratio: float = Field(gt=0.0, lt=2.0, description="Loss ratio threshold for decline")
    decline_risk_score: int = Field(gt=0, le=100, description="Risk score threshold for decline")
    modify_terms_risk_score: int = Field(gt=0, le=100, description="Risk score threshold for modify terms")
    tolerance_percentage: float = Field(ge=0.0, le=1.0, description="Tolerance as decimal (e.g., 0.05 = 5%)")


class ConfigMetadata(BaseModel):
    """Configuration metadata"""
    last_updated: str
    version: str = "1.0"


class RiskScoringConfig(BaseModel):
    """Complete risk scoring configuration"""
    risk_scoring: RiskScoringRules
    pricing_thresholds: PricingThresholds
    metadata: ConfigMetadata


class RiskScoringConfigUpdate(BaseModel):
    """Configuration update request (no metadata)"""
    risk_scoring: RiskScoringRules
    pricing_thresholds: PricingThresholds


class ConfigResponse(BaseModel):
    """Response from GET /api/config"""
    config: RiskScoringConfig
    message: str = "Configuration retrieved successfully"


class ConfigUpdateResponse(BaseModel):
    """Response from PUT /api/config"""
    success: bool
    message: str
    config: Optional[RiskScoringConfig] = None
    errors: Optional[List[str]] = None


# Business Risk Flags Configuration Models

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
