"""
GenAI explanation endpoint using OpenAI GPT-3.5-turbo
"""
from fastapi import APIRouter, HTTPException
from schemas import ExplainRequest, ExplainResponse
from utils import data_manager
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


SYSTEM_PROMPT = """You are an expert underwriting and actuarial AI assistant for commercial insurance.

Your role is to:
- Explain risk drivers and loss ratio patterns clearly and concisely
- Provide actionable underwriting recommendations
- Summarize portfolio patterns and concentration risks
- Use insurance industry terminology appropriately (loss ratio, frequency, severity, exposure, etc.)
- Be professional, precise, and focused on profitability and risk management

Guidelines:
- Keep explanations concise (2-4 sentences for simple questions, 1-2 paragraphs for complex ones)
- Use bullet points for lists of recommendations
- Always tie insights back to profitability and risk appetite
- Reference specific data points when available
- Be direct and avoid unnecessary qualifiers

Do NOT:
- Provide legal advice
- Make definitive coverage decisions (use "consider" or "recommend" instead)
- Speculate beyond the data provided
- Use overly technical jargon without context
"""


@router.post("/explain", response_model=ExplainResponse)
async def explain_with_ai(request: ExplainRequest):
    """
    Generate AI explanation for submission or portfolio

    Uses OpenAI GPT-3.5-turbo to provide natural language explanations of:
    - Risk drivers for specific submissions
    - Portfolio patterns and trends
    - Underwriting recommendations
    - Loss ratio analysis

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

        # Gather context data
        context_data, sources = gather_context(request)

        # Build user message
        user_message = build_user_message(request, context_data)

        # Call OpenAI API
        logger.info(f"Calling OpenAI API for explanation: {request.question[:50]}...")

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            max_tokens=500,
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

    if request.context_type == "submission" and request.submission_id:
        # Get specific submission
        try:
            submission = data_manager.get_submission(request.submission_id)
            sources.append(f"Submission {request.submission_id}")

            context_data = {
                "type": "submission",
                "submission_id": submission['submission_id'],
                "business_name": submission['business_name'],
                "industry": submission['industry_name'],
                "region": submission['region'],
                "coverage": submission['coverage_type'],
                "employees": submission['employees'],
                "payroll": submission['payroll'],
                "revenue": submission['revenue'],
                "prior_losses_count": submission['prior_losses_count'],
                "prior_losses_incurred": submission['prior_losses_incurred'],
                "base_premium": submission['base_premium'],
                "risk_score": submission.get('risk_score', 'N/A'),
                "predicted_lr": submission.get('predicted_lr', 'N/A')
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
            "region_distribution": df['region'].value_counts().to_dict()
        }

    return context_data, sources


def build_user_message(request: ExplainRequest, context_data: dict) -> str:
    """
    Build user message for OpenAI with context

    Args:
        request: Explanation request
        context_data: Gathered context data

    Returns:
        Formatted user message
    """
    if context_data["type"] == "submission":
        message = f"""Analyze this commercial insurance submission and answer the question.

Submission Details:
- Business: {context_data['business_name']}
- Industry: {context_data['industry']}
- Region: {context_data['region']}
- Coverage: {context_data['coverage']}
- Employees: {context_data['employees']:,}
- Payroll: ${context_data['payroll']:,}
- Revenue: ${context_data['revenue']:,}
- Prior Losses (5 years): {context_data['prior_losses_count']} claims totaling ${context_data['prior_losses_incurred']:,}
- Base Premium: ${context_data['base_premium']:,}
- Risk Score: {context_data['risk_score']}
- Expected Loss Ratio: {context_data['predicted_lr']}

Question: {request.question}

Provide a concise, professional answer focused on underwriting and actuarial insights."""

    else:  # Portfolio
        message = f"""Analyze this commercial insurance portfolio and answer the question.

Portfolio Summary:
- Total Submissions: {context_data['total_submissions']:,}
- Total Premium: ${context_data['total_premium']:,.0f}
- Average Risk Score: {context_data['avg_risk_score']:.1f}
- High-Risk Submissions (>70): {context_data['high_risk_count']} ({context_data['high_risk_count']/context_data['total_submissions']*100:.1f}%)
- Portfolio Expected Loss Ratio: {context_data['portfolio_lr']:.3f}

Top Industries by Premium:
"""
        for industry, premium in list(context_data['top_industries'].items())[:3]:
            message += f"- {industry}: ${premium:,.0f}\n"

        message += f"\nQuestion: {request.question}\n\n"
        message += "Provide a concise, professional answer focused on portfolio risk management and profitability."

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
