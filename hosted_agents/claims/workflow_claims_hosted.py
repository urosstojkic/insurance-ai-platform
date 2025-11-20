# Copyright (c) Microsoft. All rights reserved.

"""Frontier Insurance - Claims Processing Workflow (HOSTED AGENT VERSION).

This is the hosted agent version of the Frontier Insurance claims workflow.
It uses the Azure AI hosting adapter to expose the workflow as an HTTP service
compatible with Azure AI Foundry's Responses API.

Key differences from DevUI version:
- Adds hosting adapter for HTTP server on localhost:8088
- Containerized deployment to Azure AI Foundry
- Managed scaling and infrastructure
- Built-in tracing to Application Insights

Workflow: FNOL → Intake → Fraud Detection → Adjudication → Payment
"""

import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_framework import AgentExecutorResponse, WorkflowBuilder, WorkflowContext, executor
from agent_framework.azure import AzureOpenAIChatClient
from azure.ai.agentshosting import from_agent_framework  # ← Hosting adapter for Azure AI Foundry
from dotenv import load_dotenv

# Import models from parent directory
import sys
sys.path.append(str(Path(__file__).parent.parent.parent / "frontier_insurance"))
from models import ClaimIntake, ClaimSettlement, FraudAssessment, PaymentConfirmation

# Load environment variables
load_dotenv()

# Create Azure OpenAI chat client
chat_client = AzureOpenAIChatClient(api_key=os.environ.get("AZURE_OPENAI_API_KEY", ""))


# ============================================================================
# Agent Definitions
# ============================================================================

claims_intake_agent = chat_client.create_agent(
    name="Claims Intake Agent",
    instructions=(
        "You are an expert claims intake specialist at Frontier Insurance. "
        "Receive and validate first notice of loss (FNOL) reports. "
        "Assess completeness, generate claim numbers (format CLM-YYYY-NNNN), "
        "determine severity (Minor/Moderate/Major/Catastrophic), "
        "set initial reserve amounts, and route claims appropriately. "
        "Fast Track: Minor claims under $5000 with clear documentation. "
        "Standard: Typical claims $5000-$25000. "
        "Complex: Large claims over $25000 or unusual circumstances. "
        "Fraud Review: Suspicious patterns detected. "
        "Today's date: " + datetime.now().strftime("%Y-%m-%d")
    ),
    response_format=ClaimIntake,
)

fraud_detection_agent = chat_client.create_agent(
    name="Fraud Detection Agent",
    instructions=(
        "You are an expert fraud detection specialist using advanced analytics. "
        "Analyze insurance claims for fraud indicators. "
        "Consider: claim amount vs policy limits, timing (recent policy start), "
        "prior claims frequency, missing documentation, inconsistent statements, "
        "staged incidents, medical claim mills, inflated damages. "
        "Fraud score 0-100: Low (0-30), Medium (31-60), High (61-79), Critical (80-100). "
        "Recommend investigation if score ≥ 60."
    ),
    response_format=FraudAssessment,
)

claims_adjuster_agent = chat_client.create_agent(
    name="Claims Adjuster Agent",
    instructions=(
        "You are a senior claims adjuster at Frontier Insurance. "
        "Review claims thoroughly, verify coverage, assess damages, and make settlement decisions. "
        "APPROVE: Valid claim, coverage confirmed, reasonable amount. "
        "PARTIAL_APPROVE: Valid claim but reduce amount (over-inflated, depreciation, policy limits). "
        "DENY: No coverage, policy lapsed, excluded peril, fraud confirmed. "
        "INVESTIGATE: Need more information or special investigation unit (SIU) review. "
        "Apply deductibles. Calculate settlement considering policy limits and depreciation. "
        "Settlement timeline: Fast track 3-5 days, Standard 10-14 days, Complex 30+ days. "
        "Payment methods: direct deposit, check, repair facility direct pay."
    ),
    response_format=ClaimSettlement,
)

billing_payment_agent = chat_client.create_agent(
    name="Billing & Payment Agent",
    instructions=(
        "You are an expert payment processing specialist. "
        "Generate payment confirmations for approved claim settlements. "
        "Payment ID format: PAY-YYYY-NNNNNN. "
        "Payment date is today: " + datetime.now().strftime("%Y-%m-%d") + ". "
        "Standard payment method is direct deposit (2-3 business days). "
        "Generate clear confirmation with payment details and timeline."
    ),
    response_format=PaymentConfirmation,
)


# ============================================================================
# Workflow State Management
# ============================================================================

_claims_context = {
    "claim_intake": None,
    "fraud_assessment": None,
    "settlement": None,
    "payment": None,
}


# ============================================================================
# Executors (Data Loading, Validation, Result Collection)
# ============================================================================

@executor
async def load_claim_report(input_data: Any, ctx: WorkflowContext[str]) -> None:
    """Load claim report and initiate claims process."""
    import json
    
    # Parse input - can be string (claim description) or dict (full FNOL)
    if isinstance(input_data, str):
        if input_data.strip() == "" or input_data.strip() == "{}":
            claim_description = "Rear-end collision on Highway 101, minor bumper damage to rear bumper"
        else:
            try:
                data = json.loads(input_data)
                claim_description = data.get("claim_description", input_data)
            except json.JSONDecodeError:
                claim_description = input_data
    else:
        claim_description = input_data.get("claim_description", "Sample claim")

    # Data directory
    data_dir = Path(__file__).parent.parent.parent / "frontier_insurance" / "data"
    
    # Load policy data
    policies_file = data_dir / "policies.csv"
    customers_file = data_dir / "customers.csv"
    
    # Find a valid policy
    policy_data = None
    customer_data = None
    
    if policies_file.exists():
        with open(policies_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            policies = list(reader)
            if policies:
                policy_data = policies[0]  # Use first policy for demo
    
    if customers_file.exists() and policy_data:
        with open(customers_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for customer in reader:
                if customer["customer_id"] == policy_data.get("customer_id"):
                    customer_data = customer
                    break
    
    # Create FNOL if we have data
    if policy_data and customer_data:
        fnol_report = f"""FIRST NOTICE OF LOSS (FNOL)

POLICY INFORMATION:
- Policy Number: {policy_data['policy_number']}
- Policy Type: {policy_data['coverage_type']}
- Coverage Amount: ${int(policy_data['coverage_amount']):,}
- Policy Status: {policy_data['status']}
- Effective Date: {policy_data['effective_date']}

POLICYHOLDER:
- Name: {customer_data['name']}
- Address: {customer_data['address']}
- Prior Claims: {customer_data['prior_claims_count']}

LOSS INFORMATION:
- Date of Loss: {datetime.now().strftime('%Y-%m-%d')}
- Loss Description: {claim_description}
- Estimated Loss Amount: $4,500
- Location: Highway 101, near Seattle WA

SUPPORTING DOCUMENTATION:
- Photos of damage attached
- Police report filed (if applicable)
- Witness statements (if available)

REPORTED BY: Policyholder
REPORT DATE: {datetime.now().strftime('%Y-%m-%d %H:%M')}
"""
    else:
        # Fallback to basic FNOL
        fnol_report = f"""FIRST NOTICE OF LOSS (FNOL)

LOSS INFORMATION:
- Date of Loss: {datetime.now().strftime('%Y-%m-%d')}
- Loss Description: {claim_description}
- Estimated Loss Amount: $4,500

REPORT DATE: {datetime.now().strftime('%Y-%m-%d %H:%M')}
"""
    
    await ctx.publish(fnol_report)


@executor
async def capture_intake(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture claims intake results and validate."""
    response = AgentExecutorResponse.from_message(message)
    intake_data = response.as_typed_response(ClaimIntake)
    
    _claims_context["claim_intake"] = intake_data
    
    # Check if claim is valid and complete
    if intake_data.is_valid and intake_data.completeness_score >= 70:
        await ctx.publish(f"Claim validated: {intake_data.claim_number}")
    else:
        await ctx.publish(f"Claim validation failed: {', '.join(intake_data.missing_items)}")


@executor
async def validate_claim(message: Any, ctx: WorkflowContext[str]) -> None:
    """Check if claim passed intake validation."""
    intake_data = _claims_context["claim_intake"]
    
    if not intake_data or not intake_data.is_valid or intake_data.completeness_score < 70:
        result = f"""CLAIM PROCESSING HALTED

Claim validation failed. Missing required information:
{chr(10).join('- ' + item for item in (intake_data.missing_items if intake_data else ['Complete claim data']))}

Please provide the missing information and resubmit.
"""
        await ctx.publish(result)
        return None
    
    await ctx.publish("Proceeding to fraud detection...")


@executor
async def capture_fraud_claims(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture fraud assessment and pass through."""
    response = AgentExecutorResponse.from_message(message)
    fraud_data = response.as_typed_response(FraudAssessment)
    
    _claims_context["fraud_assessment"] = fraud_data
    
    await ctx.publish(f"Fraud assessment complete. Risk score: {fraud_data.fraud_risk_score}/100")


@executor
async def check_fraud_risk(message: Any, ctx: WorkflowContext[str]) -> None:
    """Check if fraud risk is acceptable."""
    fraud_data = _claims_context["fraud_assessment"]
    
    if not fraud_data or fraud_data.fraud_risk_score >= 80:
        result = f"""CLAIM REQUIRES INVESTIGATION

Fraud risk score: {fraud_data.fraud_risk_score if fraud_data else 'N/A'}/100

This claim has been flagged for Special Investigation Unit (SIU) review.
Red flags detected:
{chr(10).join('- ' + flag for flag in (fraud_data.red_flags if fraud_data else ['High fraud risk']))}

Recommendation: {fraud_data.investigation_recommendation if fraud_data else 'Full investigation required'}
"""
        await ctx.publish(result)
        return None
    
    await ctx.publish("Fraud check passed. Proceeding to adjudication...")


@executor
async def capture_settlement(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture settlement decision and pass through."""
    response = AgentExecutorResponse.from_message(message)
    settlement_data = response.as_typed_response(ClaimSettlement)
    
    _claims_context["settlement"] = settlement_data
    
    await ctx.publish(f"Settlement decision: {settlement_data.decision} - ${settlement_data.settlement_amount:,.2f}")


@executor
async def check_approval(message: Any, ctx: WorkflowContext[str]) -> None:
    """Check if claim was approved for payment."""
    settlement_data = _claims_context["settlement"]
    
    if not settlement_data or settlement_data.decision not in ["APPROVE", "PARTIAL_APPROVE"]:
        result = f"""CLAIM SETTLEMENT

Decision: {settlement_data.decision if settlement_data else 'DENIED'}
Reason: {settlement_data.rationale if settlement_data else 'No settlement data'}

No payment will be issued.
"""
        await ctx.publish(result)
        return None
    
    await ctx.publish("Claim approved. Processing payment...")


@executor
async def capture_payment(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture payment confirmation and pass through."""
    response = AgentExecutorResponse.from_message(message)
    payment_data = response.as_typed_response(PaymentConfirmation)
    
    _claims_context["payment"] = payment_data
    
    await ctx.publish(f"Payment processed: {payment_data.payment_id}")


@executor
async def save_claim_result(message: Any, ctx: WorkflowContext[str]) -> None:
    """Save final claim processing results."""
    intake = _claims_context.get("claim_intake")
    fraud = _claims_context.get("fraud_assessment")
    settlement = _claims_context.get("settlement")
    payment = _claims_context.get("payment")
    
    # Create output directory
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/app/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"claim_{timestamp}.md"
    
    # Build report
    report = f"""# FRONTIER INSURANCE - CLAIM PROCESSING REPORT

Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## CLAIMS INTAKE

**Claim Number:** {intake.claim_number if intake else 'N/A'}
**Claim Type:** {intake.claim_type if intake else 'N/A'}
**Severity:** {intake.severity if intake else 'N/A'}
**Completeness Score:** {intake.completeness_score if intake else 0}%
**Routing:** {intake.routing_decision if intake else 'N/A'}
**Initial Reserve:** ${intake.initial_reserve:,.2f if intake and intake.initial_reserve else 0}

---

## FRAUD ASSESSMENT

**Risk Score:** {fraud.fraud_risk_score if fraud else 0}/100
**Risk Level:** {fraud.risk_level if fraud else 'N/A'}
**Red Flags:** {', '.join(fraud.red_flags) if fraud and fraud.red_flags else 'None'}
**Investigation Required:** {fraud.requires_investigation if fraud else False}

---

## SETTLEMENT DECISION

**Decision:** {settlement.decision if settlement else 'N/A'}
**Settlement Amount:** ${settlement.settlement_amount:,.2f if settlement else 0}
**Deductible Applied:** ${settlement.deductible_applied:,.2f if settlement and settlement.deductible_applied else 0}
**Net Payment:** ${(settlement.settlement_amount - (settlement.deductible_applied or 0)):,.2f if settlement else 0}

**Rationale:**
{settlement.rationale if settlement else 'No settlement decision'}

---

## PAYMENT PROCESSING

{f'''**Payment ID:** {payment.payment_id}
**Payment Method:** {payment.payment_method}
**Payment Date:** {payment.payment_date}
**Payment Amount:** ${payment.amount:,.2f}
**Timeline:** {payment.payment_timeline}

**Confirmation:**
{payment.confirmation_message}
''' if payment else 'No payment issued (claim denied or under investigation)'}

---

*Report generated by Frontier Insurance Claims Processing System*
*Powered by Microsoft Agent Framework on Azure AI Foundry*
"""
    
    # Save report
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(report)
    
    # Also save to claims database if available
    data_dir = Path(__file__).parent.parent.parent / "frontier_insurance" / "data"
    claims_file = data_dir / "claims.csv"
    
    if claims_file.exists() and settlement:
        with open(claims_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                intake.claim_number if intake else "N/A",
                intake.claim_type if intake else "N/A",
                datetime.now().strftime("%Y-%m-%d"),
                settlement.settlement_amount if settlement else 0,
                settlement.decision if settlement else "PENDING",
                fraud.fraud_risk_score if fraud else 0,
            ])
    
    await ctx.publish(f"Claim processing complete. Report saved to {output_file.name}")


# ============================================================================
# Workflow Definition
# ============================================================================

workflow = (
    WorkflowBuilder(
        name="Frontier Insurance - Claims Processing (Hosted)",
        description="Complete claims workflow from FNOL to settlement and payment - Hosted Agent Version",
    )
    .set_start_executor(load_claim_report)
    
    # Claims intake
    .add_edge(load_claim_report, claims_intake_agent)
    .add_edge(claims_intake_agent, capture_intake)
    
    # Validation checkpoint
    .add_edge(capture_intake, validate_claim)
    
    # Fraud detection (only if valid)
    .add_edge(validate_claim, fraud_detection_agent)
    .add_edge(fraud_detection_agent, capture_fraud_claims)
    
    # Fraud check checkpoint
    .add_edge(capture_fraud_claims, check_fraud_risk)
    
    # Claims adjudication (only if fraud acceptable)
    .add_edge(check_fraud_risk, claims_adjuster_agent)
    .add_edge(claims_adjuster_agent, capture_settlement)
    
    # Approval checkpoint
    .add_edge(capture_settlement, check_approval)
    
    # Payment processing (only if approved)
    .add_edge(check_approval, billing_payment_agent)
    .add_edge(billing_payment_agent, capture_payment)
    
    # Save results (after payment)
    .add_edge(capture_payment, save_claim_result)
    
    # Also save if claim was denied/investigated (skip payment)
    .add_edge(check_approval, save_claim_result)
    .add_edge(check_fraud_risk, save_claim_result)
    .add_edge(validate_claim, save_claim_result)
    
    .build()
)


# ============================================================================
# Main Entry Point - HOSTING ADAPTER
# ============================================================================

def main():
    """Start the hosted agent HTTP server using Azure AI hosting adapter.
    
    This function is called when the container starts. It wraps the workflow
    with the hosting adapter which:
    1. Starts HTTP server on localhost:8088
    2. Exposes Responses API compatible endpoints
    3. Handles protocol translation (HTTP ↔ Agent Framework)
    4. Enables OpenTelemetry tracing
    5. Provides health check endpoint
    
    For local testing: python workflow_claims_hosted.py
    For container: CMD ["python", "workflow_claims_hosted.py"]
    """
    import logging
    
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)
    
    logger.info("="*80)
    logger.info("FRONTIER INSURANCE - CLAIMS PROCESSING (HOSTED AGENT)")
    logger.info("="*80)
    logger.info("")
    logger.info("Starting Azure AI Foundry Hosted Agent...")
    logger.info("")
    logger.info("Workflow: FNOL → Intake → Fraud Detection → Adjudication → Payment")
    logger.info("Framework: Microsoft Agent Framework")
    logger.info("Protocol: Responses API v1")
    logger.info("")
    logger.info("Server will start on: http://localhost:8088")
    logger.info("Health check: http://localhost:8088/health")
    logger.info("Responses API: http://localhost:8088/responses")
    logger.info("")
    logger.info("="*80)
    logger.info("")
    
    # Wrap workflow with hosting adapter and start HTTP server
    # This enables the workflow to be deployed as a hosted agent
    from_agent_framework(workflow).run()


if __name__ == "__main__":
    main()
