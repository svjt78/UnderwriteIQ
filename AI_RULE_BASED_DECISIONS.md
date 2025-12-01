# AI Rule-Based Decision System

## Overview

This document describes the rule-based AI assistant enhancement for the QBI Risk Analytics platform. The AI assistant in the `/api/explain` endpoint now makes underwriting recommendations based on **configured business rules** rather than relying solely on generic insurance domain knowledge.

## Problem Statement

### Previous Behavior
- AI used generic insurance domain knowledge
- Could recommend acceptance if loss ratio < 100% (technically profitable)
- Ignored configured business rules and thresholds
- No transparency about rule-based vs. profitability-based decisions

### Current Behavior
- AI **first states** system-generated decision based on configured rules
- Explains **ALL** rule violations with specific threshold values
- Transparently explains when configured rules override pure profitability logic
- Can then provide domain knowledge context and nuances

## Architecture

### Configuration Files

The AI assistant reads business rules from JSON configuration files in `app/config/`:

#### 1. Risk Scoring Configuration (`risk_scoring_config.json`)
```json
{
  "risk_scoring": {
    "loss_ratio_boundaries": {
      "low_medium": 0.5,
      "medium_high": 0.75
    },
    "risk_score_boundaries": {
      "low_medium": 50,
      "medium_high": 99
    }
  },
  "pricing_thresholds": {
    "target_loss_ratio": 0.8,
    "decline_loss_ratio": 1.15,
    "decline_risk_score": 85,
    "modify_terms_risk_score": 70,
    "tolerance_percentage": 0.05
  }
}
```

#### 2. Business Risk Flags Configuration (`business_risk_flags_config.json`)
```json
{
  "business_risk_flags": {
    "high_loss_count": 3,
    "large_workforce": 500,
    "high_severity_amount": 200000,
    "critical_risk_score": 80
  }
}
```

### Decision Logic

The AI follows this strict decision hierarchy:

#### 1. DECLINE Conditions
- **Predicted Loss Ratio** > `decline_loss_ratio` threshold
- **Risk Score** > `decline_risk_score` threshold
- **Multiple critical risk flags** (2+ critical flags triggered)

#### 2. MODIFY TERMS Conditions
- **Risk Score** > `modify_terms_risk_score` threshold
- **Predicted Loss Ratio** > `target_loss_ratio` + `tolerance_percentage`
- **Any business risk flags** are present

#### 3. ACCEPT Conditions
- All metrics within acceptable parameters
- No critical risk flags triggered

## Response Structure

The AI assistant structures every response as follows:

### 1. System Decision (Required)
States the rule-based decision explicitly:
```
Based on configured rules, this submission should be: [ACCEPT/DECLINE/MODIFY TERMS]
```

### 2. Rule Analysis (Required)
Explains ALL rule violations or compliance:
- Lists every threshold exceeded or met
- References specific configured values
- Explains business rationale

### 3. Domain Knowledge Context (Optional)
Provides industry insights and nuances:
- Explains exceptions or alternative approaches
- ALWAYS clarifies when this differs from system decision
- Suggests modifications or considerations

### 4. Transparency Note (When Applicable)
When configured rules override profitability logic:
```
Note: While this submission may be technically profitable (LR < 100%),
it violates configured risk thresholds due to [explanation].
```

## Example Scenarios

### Scenario 1: High Loss Ratio - DECLINE

**Submission Data:**
- Predicted Loss Ratio: 0.90 (90%)
- Risk Score: 65
- Configured `decline_loss_ratio`: 0.85 (85%)

**AI Response:**
```
Based on configured rules, this submission should be: DECLINE

Rule Violations:
• Expected Loss Ratio: 0.900 (90%) EXCEEDS the configured decline threshold
  of 0.850 (85%)
• This represents a 5.9% violation of the decline threshold

Explanation:
While this submission shows a loss ratio below 100% (technically profitable
on a pure underwriting basis), our organization's configured risk thresholds
require declining submissions with loss ratios above 85%. This conservative
approach protects the portfolio from high-volatility accounts that, despite
being marginally profitable, expose the company to unacceptable risk levels.

The 85% threshold was set to maintain a target portfolio loss ratio of 70%
with adequate margin for adverse development and reserve uncertainty.
Accepting this submission would compromise that objective.

Domain Knowledge Note:
Some insurers might consider this account acceptable with significant rate
increases or coverage modifications. However, given the configured rules,
the systematic decision is to decline unless these thresholds are adjusted
by management.
```

### Scenario 2: Above Target - MODIFY TERMS

**Submission Data:**
- Predicted Loss Ratio: 0.82 (82%)
- Risk Score: 68
- Configured `target_loss_ratio`: 0.70 (70%)
- Configured `decline_loss_ratio`: 0.85 (85%)
- Configured `tolerance_percentage`: 0.05 (5%)

**AI Response:**
```
Based on configured rules, this submission should be: MODIFY TERMS

Rule Compliance & Violations:
• Expected Loss Ratio: 0.820 (82%) is BELOW the decline threshold of
  0.850 (85%) ✓
• However, it EXCEEDS the target loss ratio of 0.700 (70%) + tolerance
  of 5% = 0.750 (75%)
• Risk Score: 68 is BELOW the modify terms threshold of 70 ✓

Recommendation:
This submission falls in the "modify terms" zone. While it doesn't trigger
an automatic decline, the loss ratio of 82% is significantly above our
target of 70%. Consider:

• Rate increase of 15-20% to bring expected LR closer to target
• Higher deductible to improve loss ratio
• Coverage limitations or exclusions for high-severity exposures

The configured thresholds reflect a balanced approach: this account isn't
so poor that we must decline it outright, but it requires modifications to
meet our profitability targets.
```

### Scenario 3: Within Parameters - ACCEPT

**Submission Data:**
- Predicted Loss Ratio: 0.65 (65%)
- Risk Score: 55
- No business risk flags triggered

**AI Response:**
```
Based on configured rules, this submission should be: ACCEPT

Rule Compliance:
• Expected Loss Ratio: 0.650 (65%) is BELOW the decline threshold of
  0.850 (85%) ✓
• Loss Ratio is within target of 0.700 (70%) + tolerance ✓
• Risk Score: 55 is BELOW the modify terms threshold of 70 ✓
• No critical business risk flags triggered ✓

Analysis:
This submission meets all configured acceptance criteria and represents a
profitable account within the organization's risk appetite. The expected
loss ratio of 65% is below our target of 70%, providing cushion for adverse
development. The risk score of 55 indicates medium risk, which is manageable
within the portfolio.

Recommendation:
Proceed with standard terms. This is a well-balanced submission that aligns
with the portfolio's risk and profitability objectives.
```

## Implementation Details

### Modified Files

#### 1. `app/explain.py`

**New Functions:**
- `load_all_configs()` - Loads all config files from `app/config/`
- `build_system_prompt(configs)` - Builds dynamic system prompt with config values
- `determine_system_decision()` - Programmatically determines Accept/Decline/Modify Terms

**Updated Functions:**
- `gather_context()` - Now includes configuration data
- `build_user_message()` - Formats configured rules for AI context
- `explain_with_ai()` - Uses dynamic system prompt instead of static

**Key Changes:**
- Increased `max_tokens` from 500 to 800 for detailed rule explanations
- Added `business_risk_tags` to submission context
- System prompt now includes all configured thresholds

### Configuration Loading

Configurations are loaded at two points:
1. **Startup** - `config_manager` loads configs during FastAPI lifespan
2. **Runtime** - `load_all_configs()` fetches current values for each request

This ensures:
- Config changes take effect immediately
- No backend restart required when thresholds are updated
- Each AI response uses the latest configured rules

## Configuration Management

### Viewing Current Configuration

Access the configuration via:
- **API**: `GET /api/config` (risk scoring)
- **API**: `GET /api/flags-config` (business risk flags)
- **UI**: Configuration page (port 8501, page 5)

### Updating Configuration

Update thresholds via:
- **API**: `PUT /api/config` or `PUT /api/flags-config`
- **UI**: Configuration page with validation and preview

**Important**: Configuration changes take effect immediately for new AI explanations. No backend restart required.

### Configuration Validation

All configuration updates are validated for:
- **Type checking** (int, float, correct data types)
- **Range validation** (e.g., loss ratio 0-2, risk score 0-100)
- **Logical consistency** (e.g., target_lr < decline_lr)
- **Threshold ordering** (e.g., low_medium < medium_high)

Invalid configurations are rejected with specific error messages.

## Usage Guide

### For Underwriters

**Asking Questions:**
Use the AI assistant to understand underwriting decisions:

Example questions:
- "Should we proceed with this submission?"
- "Why is this submission's risk score high?"
- "What are the key risk drivers for this account?"
- "How does this compare to our acceptance criteria?"

**Understanding Responses:**
1. **Read the system decision first** - This is the rule-based recommendation
2. **Review rule violations** - Understand which thresholds were exceeded
3. **Consider domain knowledge** - Additional context and alternative approaches
4. **Look for transparency notes** - When rules override profitability logic

### For Administrators

**Configuring Thresholds:**
1. Navigate to Configuration page (port 8501, page 5)
2. Adjust risk scoring thresholds, pricing thresholds, or business risk flags
3. Validate configuration before saving
4. Test AI responses with sample submissions
5. Monitor portfolio impact over time

**Best Practices:**
- Start with conservative thresholds and adjust based on portfolio performance
- Document the rationale for threshold changes
- Test edge cases after configuration updates
- Review AI responses periodically to ensure alignment with business objectives

## Testing

### Unit Tests
- `test_load_all_configs()` - Verifies config loading from multiple files
- `test_determine_system_decision()` - Tests decision logic with various inputs
- `test_build_system_prompt()` - Validates prompt formatting
- `test_build_user_message()` - Ensures context includes all required data

### Integration Tests
- Test `/api/explain` with submissions that should decline
- Test `/api/explain` with submissions that should modify terms
- Test `/api/explain` with submissions that should accept
- Test portfolio-level questions
- Test with missing/incomplete config files

### End-to-End Tests
1. Update configuration via Configuration page
2. Ask AI assistant about a submission
3. Verify AI uses updated thresholds in response
4. Verify response structure matches requirements

## Troubleshooting

### AI Not Using Updated Thresholds
**Cause**: Config file not saved or not loaded
**Solution**: Check `GET /api/config` to verify current values, restart backend if needed

### AI Responses Don't Follow Structure
**Cause**: System prompt not being applied correctly
**Solution**: Check logs for OpenAI API errors, verify `build_system_prompt()` is called

### Missing Config Values
**Cause**: Config files missing or invalid
**Solution**: Check `app/config/` directory, verify JSON syntax, check logs for errors

### Inconsistent Decisions
**Cause**: Config values changed between requests
**Solution**: Lock config during batch operations, document threshold changes

## Success Criteria

✅ AI states system decision FIRST in every response
✅ AI explains ALL rule violations with specific threshold values
✅ AI transparently explains when rules override profitability logic
✅ AI provides domain knowledge context AFTER stating system decision
✅ Configured rules are loaded from `app/config/*.json` files
✅ No schema changes (recommendation embedded in explanation text)
✅ Only `/api/explain` endpoint is modified
✅ Works with existing Configuration page
✅ Response is clear, professional, and actionable
✅ Edge cases handled correctly (values near thresholds)

## Future Enhancements

### Planned Features
1. **Confidence Scores** - Add probability/confidence to system decisions
2. **Historical Data** - Include similar submissions and their outcomes
3. **Configurable Strictness** - Allow adjusting how much domain knowledge to provide
4. **Audit Trail** - Track AI recommendations and their outcomes
5. **Custom Rules** - Support complex decision trees beyond standard thresholds
6. **Multi-Factor Logic** - More sophisticated rule combinations

### Potential Improvements
- A/B testing different threshold configurations
- Machine learning-based threshold recommendations
- Integration with external risk scoring services
- Real-time portfolio impact analysis
- Automated threshold optimization based on portfolio performance

## Related Documentation

- **[CLAUDE.md](CLAUDE.md)** - Project overview and development guidelines
- **[CONFIGURABLE_RISK_SCORING_PLAN.md](CONFIGURABLE_RISK_SCORING_PLAN.md)** - Risk scoring configuration system
- **[CONFIGURABLE_BUSINESS_FLAGS_PLAN.md](CONFIGURABLE_BUSINESS_FLAGS_PLAN.md)** - Business risk flags configuration
- **[BUSINESS_RISK_FLAGS.md](BUSINESS_RISK_FLAGS.md)** - Business risk flag rule base documentation

## Technical Support

### API Endpoints
- `/api/explain` - Generate AI explanation with rule-based decisions
- `/api/config` - Manage risk scoring configuration
- `/api/flags-config` - Manage business risk flags configuration
- `/docs` - Interactive API documentation (Swagger UI)

### Configuration Files
- `app/config/risk_scoring_config.json` - Risk scoring and pricing thresholds
- `app/config/business_risk_flags_config.json` - Business risk flag thresholds

### Key Files
- `app/explain.py` - AI assistant implementation
- `app/config_manager.py` - Configuration management
- `app/schemas.py` - Pydantic request/response models
- `ui/pages/5_Configuration.py` - Configuration UI page

---

**Last Updated**: 2025-11-30
**Version**: 1.0
**Implementation Status**: Ready for Deployment
