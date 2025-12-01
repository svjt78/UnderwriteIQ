"""
Portfolio analytics endpoint
"""
from fastapi import APIRouter, HTTPException
from schemas import (
    PortfolioResponse,
    PortfolioKPIs,
    IndustryLR,
    ConcentrationData,
    SubmissionDetailsResponse,
    SubmissionFeatures
)
from utils import data_manager, model_manager
from config_manager import config_manager
import logging
import pandas as pd

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/portfolio", response_model=PortfolioResponse)
async def get_portfolio_analytics():
    """
    Get portfolio-level analytics

    Returns comprehensive portfolio metrics including:
    - KPIs (total premium, portfolio LR, submission count, high-risk ratio)
    - Risk vs Premium data for scatterplot
    - Loss ratio by industry
    - Concentration analysis by region and coverage type

    Returns:
        Portfolio analytics data
    """
    try:
        # Check if data is loaded
        if not data_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Data not loaded. Please run data generation notebook first."
            )

        df = data_manager.get_all_submissions()

        # Recalculate risk scores and bands using current config
        from utils import loss_ratio_to_risk_score, loss_ratio_to_band
        config = config_manager.get_config()

        for idx in df.index:
            predicted_lr = df.loc[idx, 'predicted_lr']
            # Recalculate risk score from loss ratio
            new_risk_score = loss_ratio_to_risk_score(predicted_lr, config)
            df.loc[idx, 'risk_score'] = new_risk_score
            # Determine risk band directly from loss ratio (not risk score)
            new_risk_band = loss_ratio_to_band(predicted_lr, config)
            df.loc[idx, 'risk_band'] = new_risk_band

        # Calculate KPIs
        kpis = calculate_kpis(df)

        # Risk vs Premium data
        risk_premium_data = df[[
            'submission_id',
            'business_name',
            'risk_score',
            'base_premium',
            'predicted_lr',
            'risk_band'
        ]].to_dict('records')

        # Loss ratio by industry
        lr_by_industry = calculate_lr_by_industry(df)

        # Concentration analysis
        concentration = calculate_concentration(df)

        logger.info(f"Portfolio analytics generated for {len(df)} submissions")

        return PortfolioResponse(
            kpis=kpis,
            risk_premium_data=risk_premium_data,
            lr_by_industry=lr_by_industry,
            concentration=concentration
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating portfolio analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Portfolio analytics error: {str(e)}")


def calculate_kpis(df: pd.DataFrame) -> PortfolioKPIs:
    """Calculate portfolio-level KPIs"""

    # Total premium
    total_premium = float(df['base_premium'].sum())

    # Portfolio expected LR (premium-weighted average)
    portfolio_lr = float(
        (df['predicted_lr'] * df['base_premium']).sum() / total_premium
    )

    # Total submissions
    total_submissions = len(df)

    # High-risk ratio (based on risk_band which is determined by loss ratio)
    high_risk_count = (df['risk_band'] == 'High').sum()
    high_risk_ratio = float(high_risk_count / total_submissions)

    # Top industries by premium
    top_industries = df.groupby('industry_name')['base_premium'].sum()\
        .sort_values(ascending=False)\
        .head(3)\
        .reset_index()

    top_industries_list = [
        {
            "industry": row['industry_name'],
            "premium": float(row['base_premium'])
        }
        for _, row in top_industries.iterrows()
    ]

    return PortfolioKPIs(
        total_premium=round(total_premium, 2),
        portfolio_expected_lr=round(portfolio_lr, 3),
        total_submissions=total_submissions,
        high_risk_ratio=round(high_risk_ratio, 3),
        top_industries=top_industries_list
    )


def calculate_lr_by_industry(df: pd.DataFrame) -> list[IndustryLR]:
    """Calculate loss ratio metrics by industry"""

    industry_stats = df.groupby('industry_name').agg({
        'predicted_lr': 'mean',
        'submission_id': 'count',
        'base_premium': 'sum'
    }).reset_index()

    industry_stats.columns = ['industry', 'avg_lr', 'count', 'total_premium']

    # Sort by total premium (descending)
    industry_stats = industry_stats.sort_values('total_premium', ascending=False)

    result = []
    for _, row in industry_stats.iterrows():
        result.append(
            IndustryLR(
                industry=row['industry'],
                avg_lr=round(float(row['avg_lr']), 3),
                target_lr=0.70,
                count=int(row['count']),
                total_premium=round(float(row['total_premium']), 2)
            )
        )

    return result


def calculate_concentration(df: pd.DataFrame) -> ConcentrationData:
    """Calculate concentration metrics"""

    # Premium by region
    region_premium = df.groupby('region')['base_premium'].sum().reset_index()
    total_premium = df['base_premium'].sum()

    by_region = []
    for _, row in region_premium.iterrows():
        percentage = (row['base_premium'] / total_premium) * 100
        by_region.append({
            "region": row['region'],
            "premium": round(float(row['base_premium']), 2),
            "percentage": round(float(percentage), 2)
        })

    # Premium by coverage type
    coverage_premium = df.groupby('coverage_type')['base_premium'].sum().reset_index()

    by_coverage = []
    for _, row in coverage_premium.iterrows():
        percentage = (row['base_premium'] / total_premium) * 100
        by_coverage.append({
            "coverage_type": row['coverage_type'],
            "premium": round(float(row['base_premium']), 2),
            "percentage": round(float(percentage), 2)
        })

    return ConcentrationData(
        by_region=by_region,
        by_coverage=by_coverage
    )


@router.get("/portfolio/submissions")
async def get_all_submissions():
    """
    Get all submissions with predictions

    Recalculates risk scores and risk bands using current configuration
    to ensure displayed values reflect any config changes.

    Returns:
        List of all submissions with risk scores and predictions
    """
    try:
        if not data_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Data not loaded"
            )

        df = data_manager.get_all_submissions()

        # Recalculate risk scores and risk bands using current config
        from utils import loss_ratio_to_risk_score, loss_ratio_to_band, calculate_priority, generate_risk_tags

        # Get current config
        config = config_manager.get_config()

        # Recalculate for each submission
        for idx in df.index:
            predicted_lr = df.loc[idx, 'predicted_lr']

            # Recalculate risk score using current config
            new_risk_score = loss_ratio_to_risk_score(predicted_lr, config)
            df.loc[idx, 'risk_score'] = new_risk_score

            # Determine risk band from loss ratio (not risk score)
            new_risk_band = loss_ratio_to_band(predicted_lr, config)
            df.loc[idx, 'risk_band'] = new_risk_band

            # Recalculate priority using current config
            base_premium = df.loc[idx, 'base_premium']
            new_priority = calculate_priority(new_risk_score, base_premium, config)
            df.loc[idx, 'priority'] = new_priority

        # Convert to list of dicts
        submissions = df.to_dict('records')

        logger.info(f"Retrieved {len(submissions)} submissions with recalculated risk scores")

        return {"submissions": submissions, "count": len(submissions)}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving submissions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/portfolio/submission/{submission_id}")
async def get_submission_by_id(submission_id: str):
    """
    Get a single submission by ID

    Recalculates risk score and risk band using current configuration.

    Args:
        submission_id: Submission ID

    Returns:
        Submission data with recalculated risk metrics
    """
    try:
        if not data_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Data not loaded"
            )

        submission = data_manager.get_submission(submission_id)

        # Recalculate risk score and band using current config
        from utils import loss_ratio_to_risk_score, loss_ratio_to_band, calculate_priority
        config = config_manager.get_config()

        predicted_lr = submission['predicted_lr']
        new_risk_score = loss_ratio_to_risk_score(predicted_lr, config)
        submission['risk_score'] = new_risk_score

        # Determine risk band from loss ratio (not risk score)
        new_risk_band = loss_ratio_to_band(predicted_lr, config)
        submission['risk_band'] = new_risk_band

        new_priority = calculate_priority(new_risk_score, submission['base_premium'], config)
        submission['priority'] = new_priority

        logger.info(f"Retrieved submission {submission_id} with recalculated risk score")

        return submission

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving submission: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/portfolio/submission/{submission_id}/details", response_model=SubmissionDetailsResponse)
async def get_submission_details(submission_id: str):
    """
    Get comprehensive submission details including risk assessment

    Combines raw submission data with ML-based risk assessment
    for display on the Details page.

    Args:
        submission_id: Submission ID

    Returns:
        Combined submission data and risk assessment
    """
    try:
        # Check if model and data are loaded
        if not data_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Data not loaded. Please run data generation notebook first."
            )

        if not model_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Model not loaded. Please run model training notebook first."
            )

        # Get submission data
        submission_data = data_manager.get_submission(submission_id)

        # Convert to SubmissionFeatures for prediction
        submission_features = SubmissionFeatures(**submission_data)

        # Get risk assessment by calling predict logic
        from predict import predict_risk
        risk_assessment = await predict_risk(submission_features)

        # Combine into single response
        return SubmissionDetailsResponse(
            # Submission fields
            submission_id=submission_data['submission_id'],
            business_name=submission_data['business_name'],
            industry_code=submission_data['industry_code'],
            industry_name=submission_data['industry_name'],
            state=submission_data['state'],
            region=submission_data['region'],
            coverage_type=submission_data['coverage_type'],
            payroll=submission_data['payroll'],
            revenue=submission_data['revenue'],
            employees=submission_data['employees'],
            prior_losses_count=submission_data['prior_losses_count'],
            prior_losses_incurred=submission_data['prior_losses_incurred'],
            base_premium=submission_data['base_premium'],
            desired_limit=submission_data['desired_limit'],
            desired_deductible=submission_data['desired_deductible'],
            class_code=submission_data['class_code'],
            status=submission_data['status'],
            # Risk assessment fields
            risk_score=risk_assessment.risk_score,
            expected_loss_ratio=risk_assessment.expected_loss_ratio,
            frequency_bucket=risk_assessment.frequency_bucket,
            severity_bucket=risk_assessment.severity_bucket,
            priority=risk_assessment.priority,
            tags=risk_assessment.tags,
            drivers=risk_assessment.drivers,
            risk_band=risk_assessment.risk_band
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=f"Submission not found: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving submission details: {e}")
        raise HTTPException(status_code=500, detail=str(e))
