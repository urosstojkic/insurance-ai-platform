# Copyright (c) Microsoft. All rights reserved.

"""AI Foundry Agent Wrapper Functions.

This module contains all agent wrapper functions that call AI Foundry published agents.
These functions handle the detailed prompts and JSON schema enforcement for each agent.
"""

from frontier_insurance.models import (
    ClaimIntake,
    ClaimSettlement,
    FraudAssessment,
    Invoice,
    PaymentConfirmation,
    PolicyDocument,
    PricingDecision,
    Quote,
    UnderwritingDecision,
)

from .foundry_client import FoundryAgentClient, extract_json_from_text


# ============================================================================
# Claims Processing Agents
# ============================================================================


async def claims_intake_foundry(fnol_data: str, foundry_client: FoundryAgentClient) -> ClaimIntake:
    """Call frontier-claims-intake to process FNOL.
    
    Args:
        fnol_data: First Notice of Loss data
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        ClaimIntake: Parsed claim intake data
    """
    message = f"""{fnol_data}

IMPORTANT: Respond with ONLY a valid JSON object matching this exact schema:
{{
  "claim_number": "CLM-YYYY-NNNN",
  "is_valid": true,
  "completeness_score": 85,
  "missing_information": ["item1", "item2"],
  "claim_type": "Auto",
  "severity": "Moderate",
  "initial_reserve": "$2500.00",
  "routing_decision": "Standard",
  "next_steps": "description"
}}

Use these exact field names. Format initial_reserve as a dollar string like "$2500.00".
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-claims-intake",
        message=message,
        response_format=ClaimIntake,
    )
    response_json = extract_json_from_text(response_text)
    intake = ClaimIntake.model_validate_json(response_json)
    return intake


async def fraud_detection_foundry(claim_data: str, foundry_client: FoundryAgentClient) -> FraudAssessment:
    """Call frontier-fraud-detection to screen for fraud.
    
    Args:
        claim_data: Claim or application data to analyze
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        FraudAssessment: Parsed fraud assessment
    """
    message = f"""{claim_data}

IMPORTANT: Respond with ONLY a valid JSON object matching this exact schema:
{{
  "fraud_risk_score": 25,
  "risk_level": "Low",
  "red_flags": ["flag1", "flag2"],
  "suspicious_patterns": ["pattern1"],
  "investigation_required": false,
  "recommendation": "Approve for standard processing",
  "estimated_fraud_probability": "5%"
}}

Use these exact field names.
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-fraud-detection",
        message=message,
        response_format=FraudAssessment,
    )
    response_json = extract_json_from_text(response_text)
    fraud = FraudAssessment.model_validate_json(response_json)
    return fraud


async def claims_adjuster_foundry(claim_review: str, foundry_client: FoundryAgentClient) -> ClaimSettlement:
    """Call frontier-claims-adjuster to settle claim.
    
    Args:
        claim_review: Claim review data
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        ClaimSettlement: Parsed settlement decision
    """
    message = f"""{claim_review}

IMPORTANT: Respond with ONLY valid JSON. ALL fields required. Use EXACT format:
{{
  "decision": "APPROVE",
  "settlement_amount": "$2000.00",
  "denial_reason": "",
  "payment_method": "ACH",
  "payment_timeline": "5-7 business days",
  "deductible_applied": "$500.00",
  "coverage_verification": "Verified",
  "conditions": [],
  "customer_communication": "Settlement letter sent"
}}

decision MUST be: APPROVE, PARTIAL_APPROVE, DENY, or INVESTIGATE (all caps)
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-claims-adjuster",
        message=message,
        response_format=ClaimSettlement,
    )
    response_json = extract_json_from_text(response_text)
    settlement = ClaimSettlement.model_validate_json(response_json)
    return settlement


async def billing_payment_foundry(payment_request: str, foundry_client: FoundryAgentClient) -> PaymentConfirmation:
    """Call frontier-billing to process payment.
    
    Args:
        payment_request: Payment request data
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        PaymentConfirmation: Parsed payment confirmation
    """
    message = f"""{payment_request}

IMPORTANT: Respond with ONLY a valid JSON object matching this exact schema:
{{
  "payment_id": "PAY-YYYY-NNNN",
  "invoice_number": "INV-YYYY-NNNN",
  "amount_paid": "$5000.00",
  "payment_date": "2024-11-21",
  "payment_method": "ACH",
  "remaining_balance": "$0.00",
  "next_payment_due": "N/A",
  "status": "Paid in Full"
}}

Use these exact field names. Status must be "Paid in Full", "Partial Payment", or "Overpayment".
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-billing",
        message=message,
        response_format=PaymentConfirmation,
    )
    response_json = extract_json_from_text(response_text)
    payment = PaymentConfirmation.model_validate_json(response_json)
    return payment


# ============================================================================
# New Business / Quote Agents
# ============================================================================


async def quote_agent_foundry(customer_message: str, foundry_client: FoundryAgentClient) -> Quote:
    """Call frontier-quote-agent to generate insurance quote.
    
    Args:
        customer_message: Customer information and quote request
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        Quote: Parsed insurance quote
    """
    message = f"""{customer_message}

IMPORTANT: Respond with ONLY valid JSON. ALL fields required. Use EXACT format:
{{
  "quote_id": "QTE-2024-00001",
  "customer_name": "John Doe",
  "coverage_type": "Auto",
  "coverage_amount": "$50000",
  "annual_premium": "$1200",
  "monthly_premium": "$100",
  "risk_classification": "Standard",
  "coverage_details": ["Liability coverage $50,000", "Collision $500 deductible"],
  "exclusions": [],
  "quote_expiration_date": "2024-12-15",
  "next_steps": "Contact us to finalize your policy"
}}

risk_classification MUST be: Preferred, Standard, Substandard, or Declined
coverage_details must be array of strings
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-quote-agent",
        message=message,
        response_format=Quote,
    )
    response_json = extract_json_from_text(response_text)
    quote = Quote.model_validate_json(response_json)
    return quote


async def underwriting_agent_foundry(application_review: str, foundry_client: FoundryAgentClient) -> UnderwritingDecision:
    """Call frontier-underwriting to make underwriting decision.
    
    The underwriting agent uses grounding data (Underwriting Guidelines) in AI Foundry
    to make decisions based on hard business rules (age limits, credit score thresholds, etc.)
    combined with AI-driven risk assessment.
    
    Args:
        application_review: Application review data
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        UnderwritingDecision: Parsed underwriting decision
    """
    message = f"""{application_review}

CRITICAL INSTRUCTIONS:
1. FIRST, check the Underwriting Guidelines knowledge base for HARD DECLINE RULES
2. If any hard decline rule is violated, immediately return DECLINE decision with specific reason
3. Review ALL customer information provided
4. After your analysis, respond with ONLY valid JSON (no other text)
5. ALL fields below are required

Required JSON format:
{{
  "decision": "APPROVE",
  "risk_tier": "Low",
  "risk_score": 35,
  "risk_factors": [],
  "conditions": [],
  "rationale": "Application approved based on underwriting guidelines",
  "loss_ratio_prediction": "Below average",
  "recommended_action": "Issue policy"
}}

DECISION RULES:
- decision MUST be: APPROVE, DECLINE, or REFER (all caps)
- ALWAYS check your Underwriting Guidelines knowledge base FIRST for hard decline rules
- If guidelines show a DECLINE rule is violated (e.g., age > 80 for auto insurance), use DECLINE
- Include the specific guideline violation in your rationale
- Use REFER if critical information is missing but no hard rules are violated
- Use APPROVE only if no hard decline rules are violated AND all required fields are present
- risk_tier MUST be: Low, Medium, High, or Unacceptable
- If DECLINE: set risk_tier to "Unacceptable" and list violations in risk_factors
- Respond with ONLY the JSON object, nothing else
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-underwriting",
        message=message,
        response_format=UnderwritingDecision,
    )
    response_json = extract_json_from_text(response_text)
    underwriting = UnderwritingDecision.model_validate_json(response_json)
    return underwriting


async def pricing_agent_foundry(pricing_request: str, foundry_client: FoundryAgentClient) -> PricingDecision:
    """Call frontier-pricing to calculate final premium.
    
    Args:
        pricing_request: Pricing calculation request
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        PricingDecision: Parsed pricing decision
    """
    message = f"""{pricing_request}

IMPORTANT: Respond with ONLY valid JSON. ALL fields required. Use EXACT format:
{{
  "base_premium": "$1200.00",
  "discounts_applied": ["Multi-policy: -$50"],
  "total_discount_percentage": 5,
  "final_annual_premium": "$1250.00",
  "final_monthly_premium": "$104.17",
  "payment_options": ["Monthly", "Quarterly", "Annual"],
  "price_competitiveness": "Market Rate",
  "profitability_margin": "15%"
}}

All dollar amounts must be strings like "$1200.00"
price_competitiveness MUST be: Below Market, Market Rate, or Above Market
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-pricing",
        message=message,
        response_format=PricingDecision,
    )
    response_json = extract_json_from_text(response_text)
    pricing = PricingDecision.model_validate_json(response_json)
    return pricing


async def policy_admin_foundry(policy_request: str, foundry_client: FoundryAgentClient) -> PolicyDocument:
    """Call frontier-policy-admin to issue policy document.
    
    Args:
        policy_request: Policy issuance request
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        PolicyDocument: Parsed policy document
    """
    message = f"""{policy_request}

IMPORTANT: Respond with ONLY valid JSON. ALL fields required. Use EXACT format:
{{
  "policy_number": "POL-2024-00001",
  "customer_name": "John Doe",
  "coverage_type": "Auto",
  "coverage_amount": "$50000.00",
  "annual_premium": "$1250.00",
  "effective_date": "2024-12-01",
  "expiration_date": "2025-12-01",
  "coverage_details": ["Liability $50,000", "Collision $500 deductible"],
  "exclusions": [],
  "deductible": "$500.00",
  "policy_conditions": []
}}
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-policy-admin",
        message=message,
        response_format=PolicyDocument,
    )
    response_json = extract_json_from_text(response_text)
    policy = PolicyDocument.model_validate_json(response_json)
    return policy


async def billing_agent_foundry(billing_request: str, foundry_client: FoundryAgentClient) -> Invoice:
    """Call frontier-billing to generate invoice.
    
    Args:
        billing_request: Billing/invoice request
        foundry_client: Initialized FoundryAgentClient instance
        
    Returns:
        Invoice: Parsed invoice
    """
    message = f"""{billing_request}

IMPORTANT: Respond with ONLY valid JSON. ALL fields required. Use EXACT format:
{{
  "invoice_number": "INV-2024-00001",
  "policy_number": "POL-2024-00001",
  "customer_name": "John Doe",
  "amount_due": "$1250.00",
  "due_date": "2024-12-21",
  "billing_period": "2024-12-01 to 2025-12-01",
  "payment_methods": ["Auto-Pay", "Credit Card", "Bank Transfer"],
  "late_payment_consequences": "$25 fee after 30 days"
}}
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-billing",
        message=message,
        response_format=Invoice,
    )
    response_json = extract_json_from_text(response_text)
    invoice = Invoice.model_validate_json(response_json)
    return invoice
