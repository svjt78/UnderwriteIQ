# Implementation Plan: Configurable Risk Scoring System

## Overview

Transform the QBI Risk Analytics platform's hardcoded risk scoring thresholds into a user-configurable system. This allows underwriters to adjust loss ratio boundaries, risk score ranges, and pricing thresholds through a dedicated UI page with immediate effect on new predictions.

## Requirements Summary

- **Scope:** Global configuration (applies to all submissions)
- **Fixed Structure:** 3 risk bands (Low/Medium/High) with configurable boundaries
- **Storage:** JSON file for version control and simplicity
- **UI Location:** New dedicated "5_Configuration.py" Streamlit page
- **Access Control:** No restrictions (any user can modify)
- **Effect:** Immediate for new predictions only (historical data unchanged)

### Configurable Parameters

1. **Loss Ratio Boundaries**
   - Low/Medium threshold (currently: 0.50)
   - Medium/High threshold (currently: 0.75)

2. **Risk Score Boundaries**
   - Low/Medium threshold (currently: 40)
   - Medium/High threshold (currently: 70)

3. **Pricing Thresholds**
   - Target Loss Ratio (currently: 0.70)
   - Decline LR threshold (currently: 0.85)
   - Decline Risk Score threshold (currently: 85)
   - Modify Terms Risk Score threshold (currently: 70)
   - Tolerance percentage (currently: 0.05 = 5%)

## Implementation Phases

### Phase 1: Backend Foundation (~2-3 hours)
1. Create `/app/config/` directory
2. Create `/app/config_manager.py` with ConfigManager class
3. Add Pydantic schemas to `/app/schemas.py`
4. Create default `risk_scoring_config.json`
5. Update `/app/utils.py` functions to accept config parameter

### Phase 2: Backend API (~2 hours)
1. Create `/app/config.py` router with 4 endpoints
2. Update `/app/main.py` to load config at startup
3. Update `/app/pricing.py` and `/app/portfolio.py` to use config

### Phase 3: Frontend Configuration Page (~3-4 hours)
1. Create `/ui/pages/5_Configuration.py`
2. Implement form with validation
3. Create preview visualizations

### Phase 4: Frontend Dynamic Updates (~2-3 hours)
1. Update all 4 existing UI pages to use dynamic config

### Phase 5: Testing & Documentation (~2 hours)
1. End-to-end testing
2. Update documentation

See full plan details in original file: `~/.claude/plans/starry-squishing-lerdorf.md`
