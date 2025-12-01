"""
Configuration API router

Endpoints for managing risk scoring configuration
"""
import logging
from fastapi import APIRouter, HTTPException
from config_manager import config_manager
from schemas import (
    ConfigResponse,
    ConfigUpdateResponse,
    RiskScoringConfig,
    RiskScoringConfigUpdate
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/config", tags=["Configuration"])


@router.get("", response_model=ConfigResponse)
def get_config():
    """
    Get current risk scoring configuration

    Returns:
        ConfigResponse: Current configuration
    """
    try:
        if not config_manager.is_loaded():
            raise HTTPException(status_code=500, detail="Configuration not loaded")

        config = config_manager.get_config()
        return ConfigResponse(config=config)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving config: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving configuration: {str(e)}")


@router.put("", response_model=ConfigUpdateResponse)
def update_config(config_update: RiskScoringConfigUpdate):
    """
    Update risk scoring configuration

    Args:
        config_update: New configuration values

    Returns:
        ConfigUpdateResponse: Update status and new configuration
    """
    try:
        # Convert Pydantic model to dict
        config_dict = {
            "risk_scoring": config_update.risk_scoring.model_dump(),
            "pricing_thresholds": config_update.pricing_thresholds.model_dump()
        }

        # Update configuration
        success, error = config_manager.update_config(config_dict)

        if not success:
            return ConfigUpdateResponse(
                success=False,
                message="Configuration update failed",
                errors=[error] if error else []
            )

        # Get updated config
        new_config = config_manager.get_config()

        return ConfigUpdateResponse(
            success=True,
            message="Configuration updated successfully",
            config=new_config
        )

    except Exception as e:
        logger.error(f"Error updating config: {e}")
        return ConfigUpdateResponse(
            success=False,
            message="Configuration update failed",
            errors=[str(e)]
        )


@router.post("/validate", response_model=ConfigUpdateResponse)
def validate_config(config_update: RiskScoringConfigUpdate):
    """
    Validate configuration without saving

    Args:
        config_update: Configuration to validate

    Returns:
        ConfigUpdateResponse: Validation result
    """
    try:
        # Convert Pydantic model to dict
        config_dict = {
            "risk_scoring": config_update.risk_scoring.model_dump(),
            "pricing_thresholds": config_update.pricing_thresholds.model_dump()
        }

        # Validate configuration
        is_valid, errors = config_manager._validate_config_dict(config_dict, check_metadata=False)

        if not is_valid:
            return ConfigUpdateResponse(
                success=False,
                message="Configuration validation failed",
                errors=errors
            )

        return ConfigUpdateResponse(
            success=True,
            message="Configuration is valid"
        )

    except Exception as e:
        logger.error(f"Error validating config: {e}")
        return ConfigUpdateResponse(
            success=False,
            message="Configuration validation failed",
            errors=[str(e)]
        )


@router.post("/reset", response_model=ConfigUpdateResponse)
def reset_config():
    """
    Reset configuration to default values

    Returns:
        ConfigUpdateResponse: Reset status and default configuration
    """
    try:
        success = config_manager.reset_to_defaults()

        if not success:
            return ConfigUpdateResponse(
                success=False,
                message="Failed to reset configuration",
                errors=["Unknown error during reset"]
            )

        # Get default config
        default_config = config_manager.get_config()

        return ConfigUpdateResponse(
            success=True,
            message="Configuration reset to defaults successfully",
            config=default_config
        )

    except Exception as e:
        logger.error(f"Error resetting config: {e}")
        return ConfigUpdateResponse(
            success=False,
            message="Failed to reset configuration",
            errors=[str(e)]
        )
