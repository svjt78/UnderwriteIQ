"""
GenAI explanation endpoint using OpenAI GPT-3.5-turbo
"""
from fastapi import APIRouter, HTTPException
from schemas import ExplainRequest, ExplainResponse
from utils import data_manager
from config_manager import config_manager
from typing import List
import logging
import os
from openai import OpenAI

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize OpenAI client
client = None
try:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        client = OpenAI(api_key=api_key)
        logger.info("OpenAI client initialized successfully")
    else:
        logger.warning("OPENAI_API_KEY not found in environment variables")
except Exception as e:
    logger.error(f"Error initializing OpenAI client: {e}")


def load_all_configs() -> dict:
    """
    Load all configuration files from app/config/

    Returns:
        dict: Combined configuration from all config files
    """
    try:
        configs = {}

        # Load risk scoring config
        if config_manager.is_loaded():
            risk_config = config_manager.get_config()
            configs['risk_scoring'] = risk_config.get('risk_scoring', {})
            configs['pricing_thresholds'] = risk_config.get('pricing_thresholds', {})

        # Load business risk flags config
        if config_manager.is_flags_loaded():
            flags_config = config_manager.get_flags_config()
            configs['business_risk_flags'] = flags_config.get('business_risk_flags', {})

        return configs

    except Exception as e:
        logger.error(f"Error loading configs: {e}")
        return {}


def build_system_prompt(configs: dict) -> str:
    """
    Build system prompt with injected configuration values

    Args:
        configs: Dictionary of all configurations

    Returns:
        str: System prompt with config values
    """
    pricing = configs.get('pricing_thresholds', {})
    risk_scoring = configs.get('risk_scoring', {})
    flags = configs.get('business_risk_flags', {})

    prompt = f"""You are an expert underwriting and actuarial AI assistant for commercial insurance.

Your role is to provide rule-based underwriting recommendations that align with the organization's configured business rules.

CRITICAL INSTRUCTIONS - Response Structure:
1. FIRST: State the system-generated decision based on configured rules
   - Be explicit: "Based on configured rules, this submission should be: [ACCEPT/DECLINE/MODIFY TERMS]"
   - Reference the specific rule violations or compliance

2. SECOND: Explain ALL rule violations in detail
   - List every configured threshold that is exceeded or met
   - Reference the specific configured values
   - Explain the business rationale for each rule

3. THIRD: Provide domain knowledge context (optional)
   - Explain nuances or exceptions if applicable
   - Provide industry insights
   - Suggest alternative approaches if appropriate
   - ALWAYS clarify when domain knowledge differs from the system decision

4. TRANSPARENCY: When configured rules differ from pure profitability logic
   - Explicitly state: "Note: While this submission may be technically profitable (LR < 100%), it violates configured risk thresholds"
   - Explain the risk management rationale behind the configured rules

CONFIGURED BUSINESS RULES YOU MUST FOLLOW:

Risk Categorization (based on Loss Ratio):
- Low Risk: Loss Ratio ≤ {risk_scoring.get('loss_ratio_boundaries', {}).get('low_medium', 0.50):.2f} ({risk_scoring.get('loss_ratio_boundaries', {}).get('low_medium', 0.50)*100:.0f}%)
- Medium Risk: {risk_scoring.get('loss_ratio_boundaries', {}).get('low_medium', 0.50):.2f} - {risk_scoring.get('loss_ratio_boundaries', {}).get('medium_high', 0.75):.2f}
- High Risk: > {risk_scoring.get('loss_ratio_boundaries', {}).get('medium_high', 0.75):.2f} ({risk_scoring.get('loss_ratio_boundaries', {}).get('medium_high', 0.75)*100:.0f}%)

Pricing Decision Thresholds:
- Target Loss Ratio: {pricing.get('target_loss_ratio', 0.70):.2f}
- DECLINE if Loss Ratio > {pricing.get('decline_loss_ratio', 0.85):.2f}
- DECLINE if Risk Score > {pricing.get('decline_risk_score', 85)}
- MODIFY TERMS if Risk Score > {pricing.get('modify_terms_risk_score', 70)}
- Tolerance: ±{pricing.get('tolerance_percentage', 0.05)*100:.0f}%

Business Risk Flag Thresholds:
- High Loss Count: > {flags.get('high_loss_count', 3)} claims
- Large Workforce: > {flags.get('large_workforce', 500)} employees
- High Severity: > ${flags.get('high_severity_amount', 200000):,}
- Critical Risk Score: > {flags.get('critical_risk_score', 80)}

Decision Logic Priority:
1. DECLINE if predicted_lr > {pricing.get('decline_loss_ratio', 0.85):.2f} OR risk_score > {pricing.get('decline_risk_score', 85)}
2. DECLINE if multiple critical business risk flags (2+ critical flags)
3. MODIFY TERMS if risk_score > {pricing.get('modify_terms_risk_score', 70)} OR predicted_lr > target + tolerance
4. MODIFY TERMS if any business risk flags are present
5. ACCEPT if within all acceptable parameters

Response Guidelines:
- Keep explanations concise but comprehensive (2-4 paragraphs)
- Use bullet points for rule violations
- Always reference specific configured threshold values
- Be professional and direct
- Tie insights back to profitability and risk management
- Highlight when recommendations differ from pure profitability

Do NOT:
- Recommend actions that contradict configured rules without clearly labeling them as alternatives
- Provide legal advice
- Make definitive coverage decisions
- Speculate beyond the data provided
"""

    return prompt


def determine_system_decision(
    predicted_lr: float,
    risk_score: int,
    business_risk_tags: List[str],
    pricing_config: dict,
    risk_scoring_config: dict,
    flags_config: dict
) -> str:
    """
    Determine system-generated decision based on configured rules

    Args:
        predicted_lr: Predicted loss ratio
        risk_score: Risk score (0-100)
        business_risk_tags: List of triggered business risk tags
        pricing_config: Pricing thresholds configuration
        risk_scoring_config: Risk scoring configuration
        flags_config: Business risk flags configuration

    Returns:
        str: System decision (ACCEPT, MODIFY TERMS, or DECLINE)
    """
    decline_lr = pricing_config.get('decline_loss_ratio', 0.85)
    decline_score = pricing_config.get('decline_risk_score', 85)
    modify_score = pricing_config.get('modify_terms_risk_score', 70)
    target_lr = pricing_config.get('target_loss_ratio', 0.70)
    tolerance = pricing_config.get('tolerance_percentage', 0.05)

    # DECLINE conditions
    if predicted_lr > decline_lr:
        return f"DECLINE (Loss Ratio {predicted_lr:.3f} exceeds threshold {decline_lr:.3f})"

    if risk_score > decline_score:
        return f"DECLINE (Risk Score {risk_score} exceeds threshold {decline_score})"

    # Check for critical risk flags
    critical_flags = [tag for tag in business_risk_tags if "Critical" in tag or "High severity" in tag]
    if len(critical_flags) >= 2:
        return f"DECLINE (Multiple critical risk flags: {', '.join(critical_flags)})"

    # MODIFY TERMS conditions
    if risk_score > modify_score:
        return f"MODIFY TERMS (Risk Score {risk_score} exceeds threshold {modify_score})"

    if predicted_lr > target_lr + tolerance:
        return f"MODIFY TERMS (Loss Ratio {predicted_lr:.3f} exceeds target {target_lr:.3f} + tolerance)"

    if len(business_risk_tags) > 0:
        return f"MODIFY TERMS (Business risk flags present: {', '.join(business_risk_tags)})"

    # ACCEPT
    return f"ACCEPT (Within acceptable risk parameters: LR={predicted_lr:.3f}, Risk Score={risk_score})"


@router.post("/explain", response_model=ExplainResponse)
async def explain_with_ai(request: ExplainRequest):
    """
    Generate AI explanation for submission or portfolio

    Uses OpenAI GPT-3.5-turbo to provide natural language explanations of:
    - Risk drivers for specific submissions
    - Portfolio patterns and trends
    - Underwriting recommendations based on configured rules
    - Loss ratio analysis
    - Rule-based decision making (Accept/Decline/Modify Terms)

    Args:
        request: Explanation request with context and question

    Returns:
        AI-generated explanation with sources
    """
    try:
        # Check if OpenAI client is initialized
        if client is None:
            raise HTTPException(
                status_code=503,
                detail="OpenAI API not configured. Please set OPENAI_API_KEY environment variable."
            )

        # Check if data is loaded
        if not data_manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Data not loaded. Please run data generation notebook first."
            )

        # Load configurations
        configs = load_all_configs()

        # Build dynamic system prompt with config values
        system_prompt = build_system_prompt(configs)

        # Gather context data
        context_data, sources = gather_context(request)

        # Build user message
        user_message = build_user_message(request, context_data)

        # Call OpenAI API
        logger.info(f"Calling OpenAI API for explanation: {request.question[:50]}...")

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=800,  # Increased for detailed rule explanations
            temperature=0.7
        )

        explanation = response.choices[0].message.content

        logger.info("OpenAI explanation generated successfully")

        return ExplainResponse(
            explanation=explanation,
            sources=sources
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating explanation: {e}")
        raise HTTPException(status_code=500, detail=f"Explanation error: {str(e)}")


def gather_context(request: ExplainRequest) -> tuple[dict, list[str]]:
    """
    Gather relevant context data based on request type

    Args:
        request: Explanation request

    Returns:
        Tuple of (context_data dict, sources list)
    """
    sources = []

    # Load all configurations
    configs = load_all_configs()
    sources.append("Business Rule Configurations")

    if request.context_type == "submission" and request.submission_id:
        # Get specific submission
        try:
            submission = data_manager.get_submission(request.submission_id)
            sources.append(f"Submission {request.submission_id}")

            # Recalculate risk score using current config (to match UI behavior)
            from utils import loss_ratio_to_risk_score
            predicted_lr = submission.get('predicted_lr', 0.0)
            if configs.get('risk_scoring'):
                recalculated_risk_score = loss_ratio_to_risk_score(predicted_lr, configs)
            else:
                recalculated_risk_score = submission.get('risk_score', 'N/A')

            context_data = {
                "type": "submission",
                "submission_id": submission['submission_id'],
                "business_name": submission['business_name'],
                "industry": submission['industry_name'],
                "industry_code": submission['industry_code'],
                "region": submission['region'],
                "coverage": submission['coverage_type'],
                "employees": submission['employees'],
                "payroll": submission['payroll'],
                "revenue": submission['revenue'],
                "prior_losses_count": submission['prior_losses_count'],
                "prior_losses_incurred": submission['prior_losses_incurred'],
                "base_premium": submission['base_premium'],
                "risk_score": recalculated_risk_score,  # Use recalculated value
                "predicted_lr": predicted_lr,
                "business_risk_tags": submission.get('tags', []),
                "configs": configs
            }

        except ValueError:
            raise HTTPException(status_code=404, detail=f"Submission {request.submission_id} not found")

    else:
        # Portfolio-level context
        df = data_manager.get_all_submissions()
        sources.append("Portfolio aggregate data")

        context_data = {
            "type": "portfolio",
            "total_submissions": len(df),
            "total_premium": float(df['base_premium'].sum()),
            "avg_risk_score": float(df['risk_score'].mean()),
            "high_risk_count": int((df['risk_score'] > 70).sum()),
            "portfolio_lr": float(
                (df['predicted_lr'] * df['base_premium']).sum() / df['base_premium'].sum()
            ),
            "top_industries": df.groupby('industry_name')['base_premium'].sum()\
                .sort_values(ascending=False).head(3).to_dict(),
            "region_distribution": df['region'].value_counts().to_dict(),
            "configs": configs
        }

    return context_data, sources


def build_user_message(request: ExplainRequest, context_data: dict) -> str:
    """
    Build user message for OpenAI with context including configured rules

    Args:
        request: Explanation request
        context_data: Gathered context data including configs

    Returns:
        Formatted user message
    """
    configs = context_data.get("configs", {})

    if context_data["type"] == "submission":
        # Extract thresholds
        pricing = configs.get("pricing_thresholds", {})
        risk_scoring = configs.get("risk_scoring", {})
        flags = configs.get("business_risk_flags", {})

        # Determine system decision based on configured rules
        predicted_lr = context_data['predicted_lr']
        risk_score = context_data['risk_score']

        system_decision = determine_system_decision(
            predicted_lr,
            risk_score,
            context_data.get('business_risk_tags', []),
            pricing,
            risk_scoring,
            flags
        )

        message = f"""Analyze this commercial insurance submission and answer the question.

Submission Details:
- Business: {context_data['business_name']}
- Industry: {context_data['industry']} (Code: {context_data['industry_code']})
- Region: {context_data['region']}
- Coverage: {context_data['coverage']}
- Employees: {context_data['employees']:,}
- Payroll: ${context_data['payroll']:,}
- Revenue: ${context_data['revenue']:,}
- Prior Losses (5 years): {context_data['prior_losses_count']} claims totaling ${context_data['prior_losses_incurred']:,}
- Base Premium: ${context_data['base_premium']:,}
- Risk Score: {context_data['risk_score']}/100
- Expected Loss Ratio: {context_data['predicted_lr']:.3f} ({context_data['predicted_lr']*100:.1f}%)
- Business Risk Tags: {', '.join(context_data.get('business_risk_tags', [])) or 'None'}

Configured Business Rules (YOU MUST FOLLOW THESE):

Risk Categorization (based on Loss Ratio):
- Low Risk: Loss Ratio ≤ {risk_scoring.get('loss_ratio_boundaries', {}).get('low_medium', 0.50):.2f}
- Medium Risk: Loss Ratio {risk_scoring.get('loss_ratio_boundaries', {}).get('low_medium', 0.50):.2f} - {risk_scoring.get('loss_ratio_boundaries', {}).get('medium_high', 0.75):.2f}
- High Risk: Loss Ratio > {risk_scoring.get('loss_ratio_boundaries', {}).get('medium_high', 0.75):.2f}

Pricing Thresholds:
- Target Loss Ratio: {pricing.get('target_loss_ratio', 0.70):.2f} ({pricing.get('target_loss_ratio', 0.70)*100:.0f}%)
- Decline Loss Ratio Threshold: {pricing.get('decline_loss_ratio', 0.85):.2f} ({pricing.get('decline_loss_ratio', 0.85)*100:.0f}%)
- Decline Risk Score Threshold: {pricing.get('decline_risk_score', 85)}
- Modify Terms Risk Score Threshold: {pricing.get('modify_terms_risk_score', 70)}
- Tolerance: ±{pricing.get('tolerance_percentage', 0.05)*100:.0f}%

Business Risk Flag Thresholds:
- High Loss Count: > {flags.get('high_loss_count', 3)} claims
- Large Workforce: > {flags.get('large_workforce', 500)} employees
- High Severity: > ${flags.get('high_severity_amount', 200000):,} in prior losses
- Critical Risk Score: > {flags.get('critical_risk_score', 80)}

System-Generated Decision (based on rules): {system_decision}

Question: {request.question}

IMPORTANT: Structure your response as follows:
1. Start with the system-generated decision based on configured rules
2. Explain ALL rule violations or compliance
3. If the configured rules differ from pure profitability logic, explicitly explain why
4. Provide domain knowledge context and recommendations if appropriate

Provide a professional, concise answer focused on underwriting and actuarial insights."""

    else:  # Portfolio
        pricing = configs.get("pricing_thresholds", {})
        risk_scoring = configs.get("risk_scoring", {})

        message = f"""Analyze this commercial insurance portfolio and answer the question.

Portfolio Summary:
- Total Submissions: {context_data['total_submissions']:,}
- Total Premium: ${context_data['total_premium']:,.0f}
- Average Risk Score: {context_data['avg_risk_score']:.1f}
- High-Risk Submissions (>70): {context_data['high_risk_count']} ({context_data['high_risk_count']/context_data['total_submissions']*100:.1f}%)
- Portfolio Expected Loss Ratio: {context_data['portfolio_lr']:.3f} ({context_data['portfolio_lr']*100:.1f}%)

Configured Business Rules (For Context):

Target Loss Ratio: {pricing.get('target_loss_ratio', 0.70):.2f} ({pricing.get('target_loss_ratio', 0.70)*100:.0f}%)
Decline Thresholds:
- Loss Ratio: {pricing.get('decline_loss_ratio', 0.85):.2f} ({pricing.get('decline_loss_ratio', 0.85)*100:.0f}%)
- Risk Score: {pricing.get('decline_risk_score', 85)}

Risk Score Bands:
- Low: ≤ {risk_scoring.get('risk_score_boundaries', {}).get('low_medium', 40)}
- Medium: {risk_scoring.get('risk_score_boundaries', {}).get('low_medium', 40)} - {risk_scoring.get('risk_score_boundaries', {}).get('medium_high', 70)}
- High: > {risk_scoring.get('risk_score_boundaries', {}).get('medium_high', 70)}

Top Industries by Premium:
"""
        for industry, premium in list(context_data['top_industries'].items())[:3]:
            message += f"- {industry}: ${premium:,.0f}\n"

        message += f"\nQuestion: {request.question}\n\n"
        message += "Provide a concise, professional answer focused on portfolio risk management and profitability relative to configured thresholds."

    return message


@router.get("/explain/prompts")
async def get_prompt_templates():
    """
    Get predefined prompt templates for common questions

    Returns:
        List of prompt template options
    """
    return {
        "submission_prompts": [
            "Why is this submission's risk score high?",
            "What are the key risk drivers for this account?",
            "What underwriting actions would reduce the loss ratio?",
            "Should we proceed with this submission?",
            "How does this compare to similar accounts in the portfolio?"
        ],
        "portfolio_prompts": [
            "Summarize the portfolio's risk profile",
            "Which industries are driving portfolio loss ratio?",
            "What concentration risks exist in the portfolio?",
            "How can we improve portfolio profitability?",
            "What is the outlook for portfolio performance?"
        ]
    }
