"""
What-if pricing simulator endpoint
"""
from fastapi import APIRouter, HTTPException
from schemas import PricingRequest, PricingResponse, Recommendation
from utils import (
    model_manager,
    data_manager,
    loss_ratio_to_risk_score
)
from config_manager import config_manager
import logging
import copy

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/pricing", response_model=PricingResponse)
async def simulate_pricing(request: PricingRequest):
    """
    What-if pricing simulator

    Adjusts premium, deductible, and limit to see impact on:
    - Adjusted premium
    - Expected loss ratio
    - Risk score
    - Recommendation

    Args:
        request: Pricing simulation parameters

    Returns:
        Pricing simulation results with recommendation
    """
    try:
        # Check if data is loaded
        if not data_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Data not loaded. Please run data generation notebook first."
            )

        # Get original submission
        try:
            submission = data_manager.get_submission(request.submission_id)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))

        # Store original premium
        original_premium = submission['base_premium']

        # Create adjusted submission
        adjusted_submission = copy.deepcopy(submission)

        # Apply rate multiplier to premium
        adjusted_premium = original_premium * request.rate_multiplier

        # Update submission with new values
        adjusted_submission['base_premium'] = adjusted_premium
        adjusted_submission['desired_deductible'] = request.deductible
        adjusted_submission['desired_limit'] = request.limit

        # Prepare features for prediction
        features = model_manager.prepare_features(adjusted_submission)

        # Predict new loss ratio
        predicted_lr = model_manager.predict_loss_ratio(features)

        # Calculate new risk score
        risk_score = loss_ratio_to_risk_score(predicted_lr)

        # Get config and target LR
        config = config_manager.get_config()
        target_lr = config["pricing_thresholds"]["target_loss_ratio"]

        # Generate recommendation
        recommendation, rationale = generate_recommendation(
            predicted_lr,
            target_lr,
            risk_score,
            adjusted_premium,
            original_premium,
            config
        )

        logger.info(
            f"Pricing simulation for {request.submission_id}: "
            f"Premium ${original_premium:,.0f} -> ${adjusted_premium:,.0f}, "
            f"LR {predicted_lr:.3f}, Recommendation: {recommendation}"
        )

        return PricingResponse(
            submission_id=request.submission_id,
            original_premium=round(original_premium, 2),
            adjusted_premium=round(adjusted_premium, 2),
            expected_loss_ratio=round(predicted_lr, 3),
            risk_score=risk_score,
            recommendation=Recommendation(recommendation),
            rationale=rationale
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in pricing simulation: {e}")
        raise HTTPException(status_code=500, detail=f"Pricing simulation error: {str(e)}")


def generate_recommendation(
    predicted_lr: float,
    target_lr: float,
    risk_score: int,
    adjusted_premium: float,
    original_premium: float,
    config: dict = None
) -> tuple[str, str]:
    """
    Generate underwriting recommendation based on pricing simulation

    Args:
        predicted_lr: Predicted loss ratio
        target_lr: Target loss ratio threshold
        risk_score: Risk score (0-100)
        adjusted_premium: Adjusted premium amount
        original_premium: Original premium amount
        config: Optional config dict. If None, loads from config_manager

    Returns:
        Tuple of (recommendation, rationale)
    """
    if config is None:
        config = config_manager.get_config()

    # Get thresholds from config
    pricing_thresholds = config["pricing_thresholds"]
    decline_lr = pricing_thresholds["decline_loss_ratio"]
    decline_risk_score = pricing_thresholds["decline_risk_score"]
    modify_terms_risk_score = pricing_thresholds["modify_terms_risk_score"]
    tolerance = pricing_thresholds["tolerance_percentage"]

    # Decline conditions
    if predicted_lr > decline_lr:
        return (
            "Decline",
            f"Expected loss ratio of {predicted_lr:.2f} significantly exceeds target of {target_lr:.2f}. "
            "Risk is too high for profitable underwriting at any premium level."
        )

    if risk_score > decline_risk_score:
        return (
            "Decline",
            f"Risk score of {risk_score} is critically high. "
            "Submission shows multiple high-risk indicators that cannot be adequately priced."
        )

    # Modify Terms conditions
    if predicted_lr > target_lr and predicted_lr <= decline_lr:
        premium_increase_needed = ((predicted_lr / target_lr) - 1) * 100
        return (
            "Modify Terms",
            f"Expected loss ratio of {predicted_lr:.2f} exceeds target of {target_lr:.2f}. "
            f"Consider increasing premium by approximately {premium_increase_needed:.1f}% "
            f"or tightening terms (higher deductible, lower limits) to achieve target profitability."
        )

    if risk_score > modify_terms_risk_score and adjusted_premium < original_premium:
        return (
            "Modify Terms",
            f"Risk score of {risk_score} is high. Reducing premium to ${adjusted_premium:,.0f} "
            f"from ${original_premium:,.0f} may result in inadequate pricing. "
            "Consider maintaining or increasing premium, or adding risk management requirements."
        )

    # Proceed conditions
    if predicted_lr <= target_lr and risk_score <= modify_terms_risk_score:
        margin = ((target_lr - predicted_lr) / target_lr) * 100
        return (
            "Proceed",
            f"Expected loss ratio of {predicted_lr:.2f} is within target of {target_lr:.2f} "
            f"with {margin:.1f}% margin. Risk profile is acceptable. "
            f"Proceed with quoting at adjusted premium of ${adjusted_premium:,.0f}."
        )

    # Conditional proceed
    if predicted_lr <= target_lr + tolerance:
        tolerance_pct = tolerance * 100
        return (
            "Proceed",
            f"Expected loss ratio of {predicted_lr:.2f} is slightly above target of {target_lr:.2f} "
            f"but within acceptable tolerance ({tolerance_pct:.0f}%). Consider proceeding with enhanced monitoring "
            f"or additional underwriting requirements."
        )

    # Default
    return (
        "Modify Terms",
        f"Expected loss ratio of {predicted_lr:.2f} and risk score of {risk_score} "
        "suggest terms should be modified to improve profitability."
    )


@router.get("/pricing/limits")
async def get_limit_options():
    """Get available limit options"""
    return {
        "limits": [500000, 1000000, 2000000, 5000000, 10000000],
        "deductibles": [1000, 2500, 5000, 10000, 25000, 50000],
        "rate_multiplier_range": {
            "min": 0.8,
            "max": 1.2,
            "step": 0.05
        }
    }
