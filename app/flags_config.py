"""
Business Risk Flags Configuration API router

Endpoints for managing business risk flags configuration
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
    """
    Get current business risk flags configuration

    Returns:
        FlagsConfigResponse: Current flags configuration
    """
    try:
        if not config_manager.is_flags_loaded():
            # Try to load if not already loaded
            config_manager.load_flags_config()

        config = config_manager.get_flags_config()
        return FlagsConfigResponse(config=config)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving flags config: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving configuration: {str(e)}")


@router.put("", response_model=FlagsConfigUpdateResponse)
def update_flags_config(config_update: BusinessRiskFlagsConfigUpdate):
    """
    Update business risk flags configuration

    Args:
        config_update: New configuration values

    Returns:
        FlagsConfigUpdateResponse: Update status and new configuration
    """
    try:
        # Convert Pydantic model to dict
        config_dict = {
            "business_risk_flags": config_update.business_risk_flags.model_dump()
        }

        # Update configuration
        success, error = config_manager.update_flags_config(config_dict)

        if not success:
            return FlagsConfigUpdateResponse(
                success=False,
                message="Configuration update failed",
                errors=[error] if error else []
            )

        # Get updated config
        new_config = config_manager.get_flags_config()

        return FlagsConfigUpdateResponse(
            success=True,
            message="Business risk flags configuration updated successfully",
            config=new_config
        )

    except Exception as e:
        logger.error(f"Error updating flags config: {e}")
        return FlagsConfigUpdateResponse(
            success=False,
            message="Configuration update failed",
            errors=[str(e)]
        )


@router.post("/validate", response_model=FlagsConfigUpdateResponse)
def validate_flags_config(config_update: BusinessRiskFlagsConfigUpdate):
    """
    Validate business risk flags configuration without saving

    Args:
        config_update: Configuration to validate

    Returns:
        FlagsConfigUpdateResponse: Validation result
    """
    try:
        # Convert Pydantic model to dict
        config_dict = {
            "business_risk_flags": config_update.business_risk_flags.model_dump()
        }

        # Validate configuration
        is_valid, errors = config_manager._validate_flags_config_dict(config_dict, check_metadata=False)

        if not is_valid:
            return FlagsConfigUpdateResponse(
                success=False,
                message="Configuration validation failed",
                errors=errors
            )

        return FlagsConfigUpdateResponse(
            success=True,
            message="Configuration is valid"
        )

    except Exception as e:
        logger.error(f"Error validating flags config: {e}")
        return FlagsConfigUpdateResponse(
            success=False,
            message="Configuration validation failed",
            errors=[str(e)]
        )


@router.post("/reset", response_model=FlagsConfigUpdateResponse)
def reset_flags_config():
    """
    Reset business risk flags configuration to default values

    Returns:
        FlagsConfigUpdateResponse: Reset status and default configuration
    """
    try:
        success = config_manager.reset_flags_to_defaults()

        if not success:
            return FlagsConfigUpdateResponse(
                success=False,
                message="Failed to reset configuration",
                errors=["Unknown error during reset"]
            )

        # Get default config
        default_config = config_manager.get_flags_config()

        return FlagsConfigUpdateResponse(
            success=True,
            message="Business risk flags configuration reset to defaults successfully",
            config=default_config
        )

    except Exception as e:
        logger.error(f"Error resetting flags config: {e}")
        return FlagsConfigUpdateResponse(
            success=False,
            message="Failed to reset configuration",
            errors=[str(e)]
        )
