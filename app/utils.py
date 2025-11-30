"""
Utility functions for data loading, model operations, and helper methods
"""
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelManager:
    """Manages model loading and predictions"""

    def __init__(self, model_path: str = "model.pkl"):
        self.model_path = Path(__file__).parent / model_path
        self.model_artifacts = None
        self.model = None
        self.feature_cols = None
        self.label_encoders = None
        self.feature_importance = None

    def load_model(self):
        """Load trained model and artifacts"""
        try:
            with open(self.model_path, 'rb') as f:
                self.model_artifacts = pickle.load(f)

            self.model = self.model_artifacts['model']
            self.feature_cols = self.model_artifacts['feature_cols']
            self.label_encoders = self.model_artifacts['label_encoders']
            self.feature_importance = self.model_artifacts['feature_importance']

            logger.info(f"Model loaded successfully from {self.model_path}")
            return True
        except FileNotFoundError:
            logger.warning(f"Model file not found at {self.model_path}. Run model training notebook first.")
            return False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False

    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.model is not None

    def prepare_features(self, submission: Dict[str, Any]) -> pd.DataFrame:
        """
        Prepare features for prediction from submission data

        Args:
            submission: Dictionary containing submission data

        Returns:
            DataFrame with engineered features
        """
        # Create base dataframe
        df = pd.DataFrame([submission])

        # Engineer features
        df['log_payroll'] = np.log1p(df['payroll'])
        df['log_revenue'] = np.log1p(df['revenue'])
        df['log_employees'] = np.log1p(df['employees'])
        df['payroll_per_employee'] = df['payroll'] / (df['employees'] + 1)
        df['revenue_per_employee'] = df['revenue'] / (df['employees'] + 1)
        df['prior_loss_severity'] = df['prior_losses_incurred'] / (df['prior_losses_count'] + 1)
        df['loss_frequency'] = df['prior_losses_count'] / 5  # Assuming 5-year history
        df['limit_deductible_ratio'] = df['desired_limit'] / df['desired_deductible']

        # Encode categorical variables
        for col, encoder in self.label_encoders.items():
            try:
                df[f'{col}_encoded'] = encoder.transform(df[col])
            except ValueError:
                # Handle unseen categories - use most common class
                logger.warning(f"Unseen category in {col}: {df[col].iloc[0]}, using default")
                df[f'{col}_encoded'] = 0

        # Select model features
        X = df[self.feature_cols]

        return X

    def predict_loss_ratio(self, features: pd.DataFrame) -> float:
        """Predict loss ratio from features"""
        if not self.is_loaded():
            raise RuntimeError("Model not loaded")

        prediction = self.model.predict(features)[0]
        return float(prediction)

    def get_feature_contributions(self, features: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Get top contributing features for a prediction

        Calculates actual feature contributions by comparing submission values
        to dataset median and weighting by feature importance.
        """
        if not self.is_loaded():
            return []

        # Load full dataset to calculate proper medians
        from utils import data_manager
        if not data_manager.is_loaded():
            # Fallback to simple top-3 if data not available
            return self._get_simple_top_features(features)

        # Get all submissions to calculate medians
        all_data = data_manager.get_all_submissions()

        # Prepare features for all submissions to get proper statistics
        all_features_list = []
        for _, submission in all_data.iterrows():
            try:
                sub_features = self.prepare_features(submission.to_dict())
                all_features_list.append(sub_features)
            except:
                continue

        if not all_features_list:
            return self._get_simple_top_features(features)

        all_features_df = pd.concat(all_features_list, ignore_index=True)

        # Calculate contribution for each feature
        contributions = []
        for _, row in self.feature_importance.iterrows():
            feature_name = row['feature']
            importance = row['importance']

            # Get submission's feature value
            feature_value = features[feature_name].iloc[0]

            # Get median across all submissions
            median_value = all_features_df[feature_name].median()

            # Calculate contribution: (value - median) * importance
            # Higher value and higher importance = larger positive contribution
            deviation = feature_value - median_value
            contribution_score = abs(deviation) * importance

            # Determine impact level based on contribution magnitude
            if contribution_score > 100:
                impact = "high_positive"
            elif contribution_score > 50:
                impact = "moderate_positive"
            elif contribution_score > 20:
                impact = "low_positive"
            else:
                impact = "minimal"

            contributions.append({
                "feature": feature_name.replace('_encoded', '').replace('_', ' ').title(),
                "impact": impact,
                "value": float(feature_value),
                "contribution": float(contribution_score),
                "importance": float(importance),
                "deviation": float(deviation)
            })

        # Sort by contribution score (descending) and return top 3
        contributions.sort(key=lambda x: x['contribution'], reverse=True)

        # Return top 3 actual contributors
        return contributions[:3]

    def _get_simple_top_features(self, features: pd.DataFrame) -> List[Dict[str, Any]]:
        """Fallback method that returns top 3 by global importance"""
        top_features = self.feature_importance.head(3)
        drivers = []
        for _, row in top_features.iterrows():
            feature_name = row['feature']
            feature_value = features[feature_name].iloc[0]
            importance = row['importance']

            drivers.append({
                "feature": feature_name.replace('_encoded', '').replace('_', ' ').title(),
                "impact": "high_positive" if importance > 70 else "moderate_positive",
                "value": float(feature_value),
                "contribution": float(importance)
            })
        return drivers


class DataManager:
    """Manages submission data loading and operations"""

    def __init__(self, data_path: str = "data/submissions_with_predictions.csv"):
        self.data_path = Path(__file__).parent / data_path
        self.df = None

    def load_data(self):
        """Load submissions data"""
        try:
            self.df = pd.read_csv(self.data_path)
            logger.info(f"Loaded {len(self.df)} submissions from {self.data_path}")
            return True
        except FileNotFoundError:
            logger.warning(f"Data file not found at {self.data_path}. Run data generation notebook first.")
            return False
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False

    def is_loaded(self) -> bool:
        """Check if data is loaded"""
        return self.df is not None and len(self.df) > 0

    def get_submission(self, submission_id: str) -> Dict[str, Any]:
        """Get submission by ID"""
        if not self.is_loaded():
            raise RuntimeError("Data not loaded")

        submission = self.df[self.df['submission_id'] == submission_id]
        if len(submission) == 0:
            raise ValueError(f"Submission {submission_id} not found")

        return submission.iloc[0].to_dict()

    def get_all_submissions(self) -> pd.DataFrame:
        """Get all submissions"""
        if not self.is_loaded():
            raise RuntimeError("Data not loaded")
        return self.df.copy()


def loss_ratio_to_risk_score(lr: float) -> int:
    """
    Convert loss ratio to risk score (0-100)

    LR < 0.50 -> Low risk (0-40)
    LR 0.50-0.75 -> Medium risk (41-70)
    LR > 0.75 -> High risk (71-100)
    """
    if lr < 0.50:
        return int((lr / 0.50) * 40)
    elif lr < 0.75:
        return int(40 + ((lr - 0.50) / 0.25) * 30)
    else:
        return int(min(70 + ((lr - 0.75) / 0.75) * 30, 100))


def risk_score_to_band(score: int) -> str:
    """Convert risk score to band"""
    if score <= 40:
        return "Low"
    elif score <= 70:
        return "Medium"
    else:
        return "High"


def calculate_priority(risk_score: int, premium: float) -> str:
    """
    Calculate priority based on risk score and premium

    High priority: High risk OR high premium
    Medium priority: Medium risk and medium premium
    Low priority: Low risk and low premium
    """
    is_high_risk = risk_score > 70
    is_high_premium = premium > 100000

    if is_high_risk or is_high_premium:
        return "High"
    elif risk_score > 40 or premium > 50000:
        return "Medium"
    else:
        return "Low"


def generate_risk_tags(submission: Dict[str, Any], risk_score: int) -> List[str]:
    """Generate risk tags based on submission characteristics"""
    tags = []

    # High loss history
    if submission.get('prior_losses_count', 0) > 3:
        tags.append("High loss history")

    # High risk industry
    high_risk_industries = ["23", "48-49", "72"]  # Construction, Transportation, Food Services
    if submission.get('industry_code') in high_risk_industries:
        tags.append("High-risk industry")

    # CAT-exposed regions
    cat_regions = ["Southeast", "Southwest"]  # Hurricane/tornado zones
    if submission.get('region') in cat_regions:
        tags.append("CAT-exposed region")

    # High employee count
    if submission.get('employees', 0) > 500:
        tags.append("Large workforce")

    # High severity losses
    if submission.get('prior_losses_incurred', 0) > 200000:
        tags.append("High severity losses")

    # Overall high risk
    if risk_score > 80:
        tags.append("Critical risk level")

    return tags


def calculate_frequency_severity_buckets(prior_losses_count: int, prior_losses_incurred: float) -> Tuple[str, str]:
    """Calculate frequency and severity buckets"""
    # Frequency
    if prior_losses_count == 0:
        frequency = "Low"
    elif prior_losses_count <= 2:
        frequency = "Medium"
    else:
        frequency = "High"

    # Severity
    avg_severity = prior_losses_incurred / (prior_losses_count + 1)
    if avg_severity < 25000:
        severity = "Low"
    elif avg_severity < 75000:
        severity = "Medium"
    else:
        severity = "High"

    return frequency, severity


# Global instances
model_manager = ModelManager()
data_manager = DataManager()
