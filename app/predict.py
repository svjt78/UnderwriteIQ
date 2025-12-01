"""
Risk prediction endpoint
"""
from fastapi import APIRouter, HTTPException
from schemas import SubmissionFeatures, PredictionResponse, FeatureDriver, Priority, RiskBand
from utils import (
    model_manager,
    loss_ratio_to_risk_score,
    loss_ratio_to_band,
    calculate_priority,
    generate_risk_tags,
    calculate_frequency_severity_buckets
)
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/predict", response_model=PredictionResponse)
async def predict_risk(submission: SubmissionFeatures):
    """
    Predict risk score and expected loss ratio for a submission

    Args:
        submission: Submission features

    Returns:
        Risk prediction with score, LR, drivers, and tags
    """
    try:
        # Check if model is loaded
        if not model_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Model not loaded. Please run model training notebook first."
            )

        # Prepare features
        features = model_manager.prepare_features(submission.model_dump())

        # Predict loss ratio
        predicted_lr = model_manager.predict_loss_ratio(features)

        # Calculate risk score
        risk_score = loss_ratio_to_risk_score(predicted_lr)

        # Get risk band from loss ratio (not risk score)
        risk_band = loss_ratio_to_band(predicted_lr)

        # Calculate priority
        priority = calculate_priority(risk_score, submission.base_premium)

        # Get feature drivers
        drivers_raw = model_manager.get_feature_contributions(features)
        drivers = [FeatureDriver(**d) for d in drivers_raw]

        # Generate risk tags
        tags = generate_risk_tags(submission.model_dump(), risk_score)

        # Calculate frequency/severity buckets
        frequency, severity = calculate_frequency_severity_buckets(
            submission.prior_losses_count,
            submission.prior_losses_incurred
        )

        logger.info(f"Prediction for {submission.submission_id}: Risk Score={risk_score}, LR={predicted_lr:.3f}")

        return PredictionResponse(
            submission_id=submission.submission_id,
            risk_score=risk_score,
            expected_loss_ratio=round(predicted_lr, 3),
            frequency_bucket=frequency,
            severity_bucket=severity,
            priority=Priority(priority),
            tags=tags,
            drivers=drivers,
            risk_band=RiskBand(risk_band)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error predicting risk: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@router.post("/predict/batch")
async def predict_batch(submissions: list[SubmissionFeatures]):
    """
    Batch predict risk scores for multiple submissions

    Args:
        submissions: List of submission features

    Returns:
        List of risk predictions
    """
    try:
        results = []
        for submission in submissions:
            prediction = await predict_risk(submission)
            results.append(prediction)

        logger.info(f"Batch prediction completed for {len(submissions)} submissions")
        return results

    except Exception as e:
        logger.error(f"Error in batch prediction: {e}")
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")
