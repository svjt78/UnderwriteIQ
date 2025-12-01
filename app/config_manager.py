"""
Configuration Manager for Risk Scoring System

Manages loading, validating, and updating the risk scoring configuration.
"""
import json
import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple, List
from threading import Lock

logger = logging.getLogger(__name__)


class ConfigManager:
    """
    Singleton configuration manager for risk scoring settings.

    Handles loading configuration from JSON file, validation,
    updates, and provides thread-safe access to config values.
    """

    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config_path: str = "config/risk_scoring_config.json"):
        # Only initialize once
        if hasattr(self, '_initialized'):
            return

        self.config_path = config_path
        self._config = None
        self._loaded = False

        # Business risk flags configuration
        self.flags_config_path = "config/business_risk_flags_config.json"
        self._flags_config = None
        self._flags_loaded = False

        self._initialized = True

    def load_config(self) -> bool:
        """
        Load configuration from JSON file.
        Creates default config if file doesn't exist.

        Returns:
            bool: True if config loaded successfully, False otherwise
        """
        try:
            # Check if config file exists
            if not os.path.exists(self.config_path):
                logger.warning(f"Config file not found at {self.config_path}, creating default")
                self._create_default_config()
                return True

            # Load config from file
            with open(self.config_path, 'r') as f:
                config_dict = json.load(f)

            # Validate config structure
            is_valid, errors = self._validate_config_dict(config_dict)
            if not is_valid:
                logger.error(f"Invalid config file: {errors}")
                logger.warning("Creating default config")
                self._create_default_config()
                return True

            self._config = config_dict
            self._loaded = True
            logger.info(f"Configuration loaded successfully from {self.config_path}")
            return True

        except Exception as e:
            logger.error(f"Error loading config: {e}")
            logger.warning("Using default configuration")
            self._create_default_config()
            return True

    def get_config(self) -> dict:
        """
        Get current configuration.

        Returns:
            dict: Current configuration dictionary

        Raises:
            RuntimeError: If config not loaded
        """
        if not self._loaded:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")
        return self._config

    def update_config(self, new_config: dict) -> Tuple[bool, Optional[str]]:
        """
        Update configuration with new values.

        Args:
            new_config: Dictionary with new configuration values

        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        try:
            # Validate new config
            is_valid, errors = self._validate_config_dict(new_config, check_metadata=False)
            if not is_valid:
                return False, f"Invalid configuration: {', '.join(errors)}"

            # Add metadata
            full_config = {
                **new_config,
                "metadata": {
                    "last_updated": datetime.utcnow().isoformat() + "Z",
                    "version": "1.0"
                }
            }

            # Save to file atomically
            temp_path = self.config_path + ".tmp"
            with open(temp_path, 'w') as f:
                json.dump(full_config, f, indent=2)

            # Atomic replace
            os.replace(temp_path, self.config_path)

            # Update in-memory config
            self._config = full_config
            logger.info("Configuration updated successfully")
            return True, None

        except Exception as e:
            logger.error(f"Error updating config: {e}")
            return False, str(e)

    def reset_to_defaults(self) -> bool:
        """
        Reset configuration to default values.

        Returns:
            bool: True if reset successful
        """
        try:
            self._create_default_config()
            logger.info("Configuration reset to defaults")
            return True
        except Exception as e:
            logger.error(f"Error resetting config: {e}")
            return False

    def is_loaded(self) -> bool:
        """Check if configuration is loaded"""
        return self._loaded

    def _create_default_config(self):
        """Create default configuration file and load it"""
        default_config = {
            "risk_scoring": {
                "loss_ratio_boundaries": {
                    "low_medium": 0.50,
                    "medium_high": 0.75
                },
                "risk_score_boundaries": {
                    "low_medium": 40,
                    "medium_high": 70
                },
                "band_labels": {
                    "low": "Low",
                    "medium": "Medium",
                    "high": "High"
                }
            },
            "pricing_thresholds": {
                "target_loss_ratio": 0.70,
                "decline_loss_ratio": 0.85,
                "decline_risk_score": 85,
                "modify_terms_risk_score": 70,
                "tolerance_percentage": 0.05
            },
            "metadata": {
                "last_updated": datetime.utcnow().isoformat() + "Z",
                "version": "1.0"
            }
        }

        # Ensure directory exists
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)

        # Write config
        with open(self.config_path, 'w') as f:
            json.dump(default_config, f, indent=2)

        self._config = default_config
        self._loaded = True

    def _validate_config_dict(self, config: dict, check_metadata: bool = True) -> Tuple[bool, List[str]]:
        """
        Validate configuration dictionary structure and values.

        Args:
            config: Configuration dictionary to validate
            check_metadata: Whether to validate metadata section

        Returns:
            Tuple of (is_valid: bool, errors: List[str])
        """
        errors = []

        # Check top-level keys
        required_keys = ["risk_scoring", "pricing_thresholds"]
        if check_metadata:
            required_keys.append("metadata")

        for key in required_keys:
            if key not in config:
                errors.append(f"Missing required key: {key}")

        if errors:
            return False, errors

        # Validate risk_scoring
        risk_scoring = config.get("risk_scoring", {})

        # Loss ratio boundaries
        lr_bounds = risk_scoring.get("loss_ratio_boundaries", {})
        if "low_medium" not in lr_bounds or "medium_high" not in lr_bounds:
            errors.append("Missing loss_ratio_boundaries")
        else:
            low_med = lr_bounds["low_medium"]
            med_high = lr_bounds["medium_high"]

            if not (0.0 < low_med < 2.0):
                errors.append(f"loss_ratio_boundaries.low_medium must be between 0 and 2, got {low_med}")
            if not (0.0 < med_high < 2.0):
                errors.append(f"loss_ratio_boundaries.medium_high must be between 0 and 2, got {med_high}")
            if low_med >= med_high:
                errors.append(f"loss_ratio_boundaries.low_medium ({low_med}) must be < medium_high ({med_high})")

        # Risk score boundaries
        score_bounds = risk_scoring.get("risk_score_boundaries", {})
        if "low_medium" not in score_bounds or "medium_high" not in score_bounds:
            errors.append("Missing risk_score_boundaries")
        else:
            low_med = score_bounds["low_medium"]
            med_high = score_bounds["medium_high"]

            if not (0 < low_med < 100):
                errors.append(f"risk_score_boundaries.low_medium must be between 0 and 100, got {low_med}")
            if not (0 < med_high < 100):
                errors.append(f"risk_score_boundaries.medium_high must be between 0 and 100, got {med_high}")
            if low_med >= med_high:
                errors.append(f"risk_score_boundaries.low_medium ({low_med}) must be < medium_high ({med_high})")

        # Band labels
        labels = risk_scoring.get("band_labels", {})
        required_labels = ["low", "medium", "high"]
        for label in required_labels:
            if label not in labels:
                errors.append(f"Missing band_label: {label}")

        # Validate pricing_thresholds
        pricing = config.get("pricing_thresholds", {})
        required_pricing = ["target_loss_ratio", "decline_loss_ratio", "decline_risk_score",
                           "modify_terms_risk_score", "tolerance_percentage"]

        for key in required_pricing:
            if key not in pricing:
                errors.append(f"Missing pricing_threshold: {key}")

        if "target_loss_ratio" in pricing and "decline_loss_ratio" in pricing:
            if pricing["target_loss_ratio"] >= pricing["decline_loss_ratio"]:
                errors.append("target_loss_ratio must be < decline_loss_ratio")

        if "modify_terms_risk_score" in pricing and "decline_risk_score" in pricing:
            if pricing["modify_terms_risk_score"] >= pricing["decline_risk_score"]:
                errors.append("modify_terms_risk_score must be < decline_risk_score")

        if "tolerance_percentage" in pricing:
            if not (0.0 <= pricing["tolerance_percentage"] <= 1.0):
                errors.append(f"tolerance_percentage must be between 0 and 1, got {pricing['tolerance_percentage']}")

        return len(errors) == 0, errors

    # Business Risk Flags Configuration Methods

    def load_flags_config(self) -> bool:
        """
        Load business risk flags configuration from JSON file.
        Creates default config if file doesn't exist.

        Returns:
            bool: True if config loaded successfully, False otherwise
        """
        try:
            # Check if config file exists
            if not os.path.exists(self.flags_config_path):
                logger.warning(f"Flags config file not found at {self.flags_config_path}, creating default")
                self._create_default_flags_config()
                return True

            # Load config from file
            with open(self.flags_config_path, 'r') as f:
                config_dict = json.load(f)

            # Validate config structure
            is_valid, errors = self._validate_flags_config_dict(config_dict)
            if not is_valid:
                logger.error(f"Invalid flags config file: {errors}")
                logger.warning("Creating default flags config")
                self._create_default_flags_config()
                return True

            self._flags_config = config_dict
            self._flags_loaded = True
            logger.info(f"Business risk flags configuration loaded successfully from {self.flags_config_path}")
            return True

        except Exception as e:
            logger.error(f"Error loading flags config: {e}")
            logger.warning("Using default flags configuration")
            self._create_default_flags_config()
            return True

    def get_flags_config(self) -> dict:
        """
        Get current business risk flags configuration.

        Returns:
            dict: Current flags configuration dictionary

        Raises:
            RuntimeError: If flags config not loaded
        """
        if not self._flags_loaded:
            # Lazy loading
            logger.info("Flags config not loaded, attempting to load now")
            self.load_flags_config()

        if not self._flags_loaded:
            raise RuntimeError("Business risk flags configuration not loaded.")

        return self._flags_config

    def update_flags_config(self, new_config: dict) -> Tuple[bool, Optional[str]]:
        """
        Update business risk flags configuration with new values.

        Args:
            new_config: Dictionary with new configuration values

        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        try:
            # Validate new config
            is_valid, errors = self._validate_flags_config_dict(new_config, check_metadata=False)
            if not is_valid:
                return False, f"Invalid configuration: {', '.join(errors)}"

            # Add metadata
            full_config = {
                **new_config,
                "metadata": {
                    "last_updated": datetime.utcnow().isoformat() + "Z",
                    "version": "1.0"
                }
            }

            # Save to file atomically
            temp_path = self.flags_config_path + ".tmp"
            with open(temp_path, 'w') as f:
                json.dump(full_config, f, indent=2)

            # Atomic replace
            os.replace(temp_path, self.flags_config_path)

            # Update in-memory config
            self._flags_config = full_config
            logger.info("Business risk flags configuration updated successfully")
            return True, None

        except Exception as e:
            logger.error(f"Error updating flags config: {e}")
            return False, str(e)

    def reset_flags_to_defaults(self) -> bool:
        """
        Reset business risk flags configuration to default values.

        Returns:
            bool: True if reset successful
        """
        try:
            self._create_default_flags_config()
            logger.info("Business risk flags configuration reset to defaults")
            return True
        except Exception as e:
            logger.error(f"Error resetting flags config: {e}")
            return False

    def is_flags_loaded(self) -> bool:
        """Check if business risk flags configuration is loaded"""
        return self._flags_loaded

    def _create_default_flags_config(self):
        """Create default business risk flags configuration file and load it"""
        default_config = {
            "business_risk_flags": {
                "high_loss_count": 3,
                "large_workforce": 500,
                "high_severity_amount": 200000,
                "critical_risk_score": 80
            },
            "metadata": {
                "last_updated": datetime.utcnow().isoformat() + "Z",
                "version": "1.0"
            }
        }

        # Ensure directory exists
        os.makedirs(os.path.dirname(self.flags_config_path), exist_ok=True)

        # Write config
        with open(self.flags_config_path, 'w') as f:
            json.dump(default_config, f, indent=2)

        self._flags_config = default_config
        self._flags_loaded = True

    def _validate_flags_config_dict(self, config: dict, check_metadata: bool = True) -> Tuple[bool, List[str]]:
        """
        Validate business risk flags configuration dictionary structure and values.

        Args:
            config: Configuration dictionary to validate
            check_metadata: Whether to validate metadata section

        Returns:
            Tuple of (is_valid: bool, errors: List[str])
        """
        errors = []

        # Check top-level keys
        required_keys = ["business_risk_flags"]
        if check_metadata:
            required_keys.append("metadata")

        for key in required_keys:
            if key not in config:
                errors.append(f"Missing required key: {key}")

        if errors:
            return False, errors

        # Validate business_risk_flags
        flags = config.get("business_risk_flags", {})

        # Required thresholds
        required_thresholds = {
            "high_loss_count": (int, 1, 20, "Number of prior losses threshold"),
            "large_workforce": (int, 1, 10000, "Number of employees threshold"),
            "high_severity_amount": ((int, float), 1, 10000000, "Prior losses incurred threshold"),
            "critical_risk_score": (int, 0, 100, "Risk score threshold")
        }

        for threshold, (type_check, min_val, max_val, description) in required_thresholds.items():
            if threshold not in flags:
                errors.append(f"Missing threshold: {threshold}")
            else:
                value = flags[threshold]

                # Type check
                if isinstance(type_check, tuple):
                    if not isinstance(value, type_check):
                        errors.append(f"{threshold} must be numeric, got {type(value).__name__}")
                else:
                    if not isinstance(value, type_check):
                        errors.append(f"{threshold} must be {type_check.__name__}, got {type(value).__name__}")

                # Range check
                if isinstance(value, (int, float)):
                    if not (min_val <= value <= max_val):
                        errors.append(f"{threshold} must be between {min_val} and {max_val}, got {value}")

        return len(errors) == 0, errors


# Global singleton instance
config_manager = ConfigManager()
