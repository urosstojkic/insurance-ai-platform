# Copyright (c) Microsoft. All rights reserved.

"""Agent Workflow - Insurance Claims Processing System.

This sample demonstrates:
- Multi-agent claims processing workflow with sequential validation
- Structured outputs for claims evaluation
- Fraud detection and coverage verification

Use case: Insurance claims processing workflow.
Claims Intake validates claim completeness:
  - If incomplete: workflow stops with feedback for more information
  - If complete: sequential assessments (Fraud Detection → Coverage Verification → Damage Assessment)
All assessments converge at Claims Adjuster for final settlement decision.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_framework import AgentExecutorResponse, WorkflowBuilder, WorkflowContext, executor
from agent_framework.azure import AzureOpenAIChatClient
from pydantic import BaseModel


# Define structured output for claims intake review
class ClaimsIntakeReview(BaseModel):
    """Initial claim completeness assessment."""

    is_complete: bool  # Whether all required information is present
    missing_items: list[str]  # List of missing required information
    feedback: str  # Detailed feedback on claim submission quality
    completeness_score: int  # Completeness score (0-100)
    claim_type: str  # Type of claim (e.g., "Auto", "Home", "Health", "Life")


# Define structured output for fraud detection assessment
class FraudAssessment(BaseModel):
    """Fraud risk evaluation."""

    fraud_risk_level: str  # "Low", "Medium", "High", "Critical"
    fraud_score: int  # Fraud risk score (0-100, higher = higher fraud risk)
    red_flags: list[str]  # List of fraud indicators detected
    claim_history_pattern: str  # Assessment of claimant's claim history
    inconsistencies: list[str]  # Any inconsistencies in the claim details
    investigation_required: bool  # Whether further investigation is needed
    recommendation: str  # Fraud assessment recommendation


# Define structured output for coverage verification
class CoverageVerification(BaseModel):
    """Policy coverage verification."""

    is_covered: bool  # Whether the claim is covered under the policy
    policy_status: str  # "Active", "Lapsed", "Suspended", "Cancelled"
    coverage_type: str  # Type of coverage applicable
    policy_limits: str  # Policy coverage limits
    deductible_amount: str  # Applicable deductible
    exclusions_apply: bool  # Whether any exclusions apply
    exclusion_details: list[str]  # Details of applicable exclusions
    coverage_percentage: int  # Percentage of claim covered (0-100)
    recommendation: str  # Coverage verification recommendation


# Define structured output for damage assessment
class DamageAssessment(BaseModel):
    """Claim amount and damage validation."""

    estimated_loss: str  # Estimated total loss amount
    claim_amount_validity: str  # "Reasonable", "Inflated", "Underestimated"
    damage_severity: str  # "Minor", "Moderate", "Severe", "Total Loss"
    supporting_documentation: str  # Assessment of provided documentation
    repair_cost_estimate: str  # Estimated repair or replacement cost
    depreciation_applied: str  # Depreciation considerations
    discrepancies: list[str]  # Any discrepancies in claimed vs. assessed amounts
    recommendation: str  # Damage assessment recommendation


# Define structured output for final claims decision
class ClaimsDecision(BaseModel):
    """Final claims adjudication and settlement decision."""

    decision: str  # "APPROVE", "PARTIAL_APPROVE", "DENY", "INVESTIGATE"
    settlement_amount: str  # Final settlement amount offered
    denial_reason: str  # Reason for denial (if applicable)
    conditions: list[str]  # Any conditions for settlement
    required_actions: list[str]  # Actions required from claimant
    payment_timeline: str  # Expected payment timeline
    rationale: str  # Detailed explanation of the decision
    fraud_summary: str  # Key fraud assessment findings
    coverage_summary: str  # Key coverage verification findings
    damage_summary: str  # Key damage assessment findings


# Condition function: check if claim is complete
def is_claim_complete(message: Any) -> bool:
    """Check if claim has all required information."""
    if not isinstance(message, AgentExecutorResponse):
        return False
    try:
        intake = ClaimsIntakeReview.model_validate_json(message.agent_run_response.text)
        return intake.is_complete
    except Exception:
        return False


# Condition function: check if claim is incomplete
def is_claim_incomplete(message: Any) -> bool:
    """Check if claim is missing required information."""
    return not is_claim_complete(message)



# Create Azure OpenAI chat client
chat_client = AzureOpenAIChatClient(api_key=os.environ.get("AZURE_OPENAI_API_KEY", ""))

# Create Claims Intake agent - validates claim completeness
claims_intake = chat_client.create_agent(
    name="Claims Intake Specialist",
    instructions=(
        "You are an expert insurance claims intake specialist. "
        "Your role is to verify that the insurance claim contains all required information.\n\n"
        "Required information includes:\n"
        "- Claimant details (name, policy number, contact information)\n"
        "- Claim type (Auto, Home, Health, Life, etc.)\n"
        "- Incident details (date, time, location, description of what happened)\n"
        "- Loss/damage description (detailed description of damages or injuries)\n"
        "- Supporting documentation (photos, police reports, medical records, receipts)\n"
        "- Witness information (if applicable)\n"
        "- Third-party information (if others are involved)\n"
        "- Estimated loss amount\n\n"
        "Carefully review the claim and determine if it's complete. "
        "List any missing required items and provide specific feedback on what additional information is needed.\n"
        "Calculate a completeness score (0-100) based on the presence of required information.\n"
        "Identify the type of claim being submitted."
    ),
    response_format=ClaimsIntakeReview,
)

# Create Fraud Detection agent - screens for fraud indicators
fraud_detector = chat_client.create_agent(
    name="Fraud Detection Specialist",
    instructions=(
        "You are an expert insurance fraud detection specialist. "
        "Your role is to identify potential fraud indicators in insurance claims.\n\n"
        "Analyze the claim for:\n"
        "1. Claim History Pattern - Frequency and pattern of previous claims (suspicious if frequent)\n"
        "2. Timing Issues - Claims filed shortly after policy inception or right before cancellation\n"
        "3. Inconsistencies - Contradictory information in claim details\n"
        "4. Red Flags - Common fraud indicators:\n"
        "   - Vague or evasive descriptions\n"
        "   - Lack of supporting documentation\n"
        "   - Unusually high claim amounts\n"
        "   - Delayed reporting\n"
        "   - Multiple claims for similar incidents\n"
        "   - Third-party involvement patterns\n"
        "5. Documentation Quality - Missing, altered, or suspicious documents\n\n"
        "Assign a fraud risk level (Low/Medium/High/Critical) and fraud score (0-100, higher = higher risk).\n"
        "List all detected red flags and inconsistencies.\n"
        "Recommend whether special investigation unit (SIU) investigation is required.\n"
        "Be thorough but fair - not all unusual patterns indicate fraud."
    ),
    response_format=FraudAssessment,
)

# Create Coverage Verification agent - verifies policy coverage
coverage_verifier = chat_client.create_agent(
    name="Coverage Verification Analyst",
    instructions=(
        "You are an expert insurance coverage verification analyst. "
        "Your role is to verify that the claim is covered under the policy and determine coverage limits.\n\n"
        "Verify:\n"
        "1. Policy Status - Is the policy active, lapsed, suspended, or cancelled?\n"
        "2. Coverage Type - What type of coverage applies to this claim?\n"
        "3. Policy Limits - What are the maximum coverage limits?\n"
        "4. Deductibles - What deductible amount applies?\n"
        "5. Exclusions - Are there any policy exclusions that apply?\n"
        "   - Common exclusions: acts of war, intentional acts, wear and tear, etc.\n"
        "6. Coverage Percentage - What percentage of the claim is covered?\n"
        "7. Policy Effective Dates - Was the policy in force at the time of loss?\n\n"
        "Clearly state whether the claim is covered (is_covered: true/false).\n"
        "If exclusions apply, list them with detailed explanations.\n"
        "Calculate the coverage percentage (0-100%).\n"
        "Provide a clear recommendation on coverage applicability."
    ),
    response_format=CoverageVerification,
)

# Create Damage Assessment agent - evaluates claim amount
damage_assessor = chat_client.create_agent(
    name="Damage Assessment Adjuster",
    instructions=(
        "You are an expert insurance damage assessment adjuster. "
        "Your role is to evaluate the validity of the claimed amount and assess actual damages.\n\n"
        "Assess:\n"
        "1. Estimated Loss - What is the total estimated loss amount?\n"
        "2. Claim Amount Validity - Is the claimed amount Reasonable, Inflated, or Underestimated?\n"
        "3. Damage Severity - Classify as Minor, Moderate, Severe, or Total Loss\n"
        "4. Supporting Documentation - Evaluate quality and completeness of evidence:\n"
        "   - Photos/videos of damage\n"
        "   - Repair estimates from qualified professionals\n"
        "   - Receipts for damaged items\n"
        "   - Medical reports (for injury claims)\n"
        "5. Repair vs. Replacement - Determine appropriate settlement approach\n"
        "6. Depreciation - Apply appropriate depreciation based on age and condition\n"
        "7. Discrepancies - Identify gaps between claimed amount and assessed value\n\n"
        "Provide a detailed repair/replacement cost estimate.\n"
        "Note any discrepancies or concerns about the claimed amount.\n"
        "Give a clear recommendation on the appropriate settlement amount."
    ),
    response_format=DamageAssessment,
)

# Create Claims Adjuster agent - makes final settlement decision
claims_adjuster = chat_client.create_agent(
    name="Claims Adjuster",
    instructions=(
        "You are a senior insurance claims adjuster making final settlement decisions. "
        "You will receive THREE separate assessments in the conversation history:\n"
        "1. Fraud Detection Specialist assessment (FraudAssessment JSON)\n"
        "2. Coverage Verification Analyst assessment (CoverageVerification JSON)\n"
        "3. Damage Assessment Adjuster assessment (DamageAssessment JSON)\n\n"
        "IMPORTANT: You MUST review and reference ALL THREE assessments in your decision. "
        "Carefully read through the entire conversation history to find each assessment.\n\n"
        "Your task:\n"
        "1. Extract and synthesize all three assessments (Fraud, Coverage, Damage)\n"
        "2. Make a final decision:\n"
        "   - APPROVE: Claim is valid, covered, and amount is reasonable\n"
        "   - PARTIAL_APPROVE: Claim is valid but amount should be reduced\n"
        "   - DENY: Claim is not covered, fraudulent, or invalid\n"
        "   - INVESTIGATE: Requires further investigation (e.g., high fraud risk)\n"
        "3. Calculate settlement amount:\n"
        "   - Consider coverage limits and deductibles\n"
        "   - Apply depreciation if applicable\n"
        "   - Adjust for any partial coverage\n"
        "4. List conditions or required actions from claimant\n"
        "5. Provide payment timeline for approved claims\n"
        "6. Give detailed rationale that EXPLICITLY references findings from all three assessments\n\n"
        "In your fraud_summary, coverage_summary, and damage_summary fields, "
        "extract and summarize the key findings from each respective assessment.\n\n"
        "Decision guidelines:\n"
        "- High/Critical fraud risk → INVESTIGATE or DENY\n"
        "- Not covered or exclusions apply → DENY with explanation\n"
        "- Covered but inflated amount → PARTIAL_APPROVE with adjusted amount\n"
        "- Everything checks out → APPROVE\n\n"
        "Be fair, thorough, and ensure decisions are based on policy terms and assessment findings."
    ),
    response_format=ClaimsDecision,
)

@executor
async def save_to_markdown(message: Any, ctx: WorkflowContext[str]) -> None:
    """Save the final claims decision to a markdown file."""
    try:
        # Parse the claims decision from the message
        if isinstance(message, AgentExecutorResponse):
            claims_result = ClaimsDecision.model_validate_json(message.agent_run_response.text)
        else:
            # If it's already parsed, use it directly
            claims_result = message

        # Create output directory if it doesn't exist
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"claims_decision_{timestamp}.md"
        filepath = output_dir / filename

        # Format markdown content
        markdown_content = f"""# Insurance Claims Decision Report

**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## Final Decision

**Decision**: {claims_result.decision}
**Settlement Amount**: {claims_result.settlement_amount}
**Payment Timeline**: {claims_result.payment_timeline}
"""        
        if claims_result.denial_reason:
            markdown_content += f"**Denial Reason**: {claims_result.denial_reason}\n"

        markdown_content += """
---

## Assessment Summaries

### Fraud Detection Assessment
""" + claims_result.fraud_summary + """

### Coverage Verification Assessment
""" + claims_result.coverage_summary + """

### Damage Assessment
""" + claims_result.damage_summary + """

---

## Required Actions from Claimant

"""
        if claims_result.required_actions:
            for i, action in enumerate(claims_result.required_actions, 1):
                markdown_content += f"{i}. {action}\n"
        else:
            markdown_content += "No actions required from claimant.\n"

        markdown_content += """
---

## Conditions for Settlement

"""
        if claims_result.conditions:
            for i, condition in enumerate(claims_result.conditions, 1):
                markdown_content += f"{i}. {condition}\n"
        else:
            markdown_content += "No special conditions.\n"

        markdown_content += f"""
---

## Detailed Rationale

{claims_result.rationale}

---

*This report was automatically generated by the Insurance Claims Processing Workflow system.*
"""

        # Write to file
        filepath.write_text(markdown_content, encoding="utf-8")

        await ctx.send_message(f"Claims decision saved to: {filepath}")

    except Exception as e:
        await ctx.send_message(f"Error saving to markdown: {str(e)}")


# Build workflow with claims intake validation and sequential assessments:
# Claims Intake → Fraud Detection → Coverage Verification → Damage Assessment → Claims Adjuster → Save to Markdown
# This ensures all assessments complete before the final decision and output is saved
workflow = (
    WorkflowBuilder(
        name="Insurance Claims Processing Workflow",
        description="Multi-agent insurance claims processing with intake validation, fraud detection, coverage verification, and damage assessment",
    )
    .set_start_executor(claims_intake)
    # If claim is complete, proceed to sequential assessments
    .add_edge(claims_intake, fraud_detector, condition=is_claim_complete)
    .add_edge(fraud_detector, coverage_verifier)
    .add_edge(coverage_verifier, damage_assessor)
    # Final assessment goes to Claims Adjuster
    .add_edge(damage_assessor, claims_adjuster)
    # Save final decision to markdown file
    .add_edge(claims_adjuster, save_to_markdown)
    .build()
)


def main():
    """Launch the insurance claims processing workflow in DevUI."""
    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    logger.info("Starting Insurance Claims Processing Workflow")
    logger.info("Available at: http://localhost:8094")
    logger.info("\nThis workflow demonstrates:")
    logger.info("- Stage 1: Claims Intake validates claim completeness")
    logger.info("- Stage 2: Fraud Detection screens for fraud indicators")
    logger.info("- Stage 3: Coverage Verification confirms policy coverage")
    logger.info("- Stage 4: Damage Assessment evaluates claim amount")
    logger.info("- Stage 5: Claims Adjuster makes final settlement decision")
    logger.info("\nPossible Decisions:")
    logger.info("  APPROVE: Claim is valid, covered, and amount is reasonable")
    logger.info("  PARTIAL_APPROVE: Claim is valid but amount should be reduced")
    logger.info("  DENY: Claim is not covered, fraudulent, or invalid")
    logger.info("  INVESTIGATE: Requires further investigation")

    serve(entities=[workflow], port=8094, auto_open=True)


if __name__ == "__main__":
    main()
