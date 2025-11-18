# Copyright (c) Microsoft. All rights reserved.

"""Frontier Insurance - Claims Processing Workflow.

This workflow simulates the complete claims processing for an AI-powered insurance company:
1. Claims Intake Agent: Receive and validate FNOL (First Notice of Loss)
2. Fraud Detection Agent: Screen claim for fraud indicators
3. Claims Adjuster Agent: Investigate, evaluate, and settle claim
4. Billing Agent: Process payment (if approved)
5. Results Collector: Save complete claim record
"""

import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_framework import AgentExecutorResponse, WorkflowBuilder, WorkflowContext, executor
from agent_framework.azure import AzureOpenAIChatClient
from dotenv import load_dotenv

from frontier_insurance.models import ClaimIntake, ClaimSettlement, FraudAssessment, PaymentConfirmation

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
    "total_claims": 0,
    "processed_claims": [],
    "intake_data": {},
    "fraud_data": {},
    "settlement_data": {},
    "payment_data": {},
    "policy_number": "",
    "customer_name": "",
}


# ============================================================================
# Condition Functions
# ============================================================================


def claim_is_valid(message: Any) -> bool:
    """Check if claim is valid and complete."""
    if isinstance(message, AgentExecutorResponse):
        try:
            intake = ClaimIntake.model_validate_json(message.agent_run_response.text)
            return intake.is_valid and intake.completeness_score >= 70
        except Exception:
            return False
    return False


def fraud_acceptable(message: Any) -> bool:
    """Check if fraud risk is acceptable (< 80)."""
    if isinstance(message, AgentExecutorResponse):
        try:
            fraud = FraudAssessment.model_validate_json(message.agent_run_response.text)
            return fraud.fraud_risk_score < 80
        except Exception:
            return False
    return True


def claim_approved(message: Any) -> bool:
    """Check if claim was approved or partially approved."""
    if isinstance(message, AgentExecutorResponse):
        try:
            settlement = ClaimSettlement.model_validate_json(message.agent_run_response.text)
            return settlement.decision in ["APPROVE", "PARTIAL_APPROVE"]
        except Exception:
            return False
    return False


# ============================================================================
# Executor Functions
# ============================================================================


@executor
async def load_claim_report(input_data: Any, ctx: WorkflowContext[str]) -> None:
    """Load claim report and initiate claims process."""
    global _claims_context

    try:
        # Handle different input formats
        if isinstance(input_data, str):
            claim_description = input_data
        elif isinstance(input_data, dict):
            claim_description = input_data.get("description", "")
        else:
            claim_description = ""

        # Load a sample policy for context
        policies_file = Path(__file__).parent / "data" / "policies.csv"
        customers_file = Path(__file__).parent / "data" / "customers.csv"

        policy_data = None
        customer_data = None

        if policies_file.exists() and customers_file.exists():
            with open(policies_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                policy_data = next(reader)  # Use first active policy

            with open(customers_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["customer_id"] == policy_data["customer_id"]:
                        customer_data = row
                        break

        if not policy_data or not customer_data:
            await ctx.send_message("Error: Could not load policy data")
            return

        # Reset context
        _claims_context["total_claims"] = 1
        _claims_context["processed_claims"] = []
        _claims_context["intake_data"] = {}
        _claims_context["fraud_data"] = {}
        _claims_context["settlement_data"] = {}
        _claims_context["payment_data"] = {}
        _claims_context["policy_number"] = policy_data['policy_number']
        _claims_context["customer_name"] = customer_data['name']

        # Create claim report if none provided
        if not claim_description:
            claim_description = "Single vehicle accident - hit guardrail on icy road causing damage to front bumper and headlight"

        # Create FNOL narrative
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

Please process this claim immediately.
"""

        print(f"\n{'='*80}")
        print("CLAIMS PROCESSING WORKFLOW STARTED")
        print(f"{'='*80}")
        print(f"Policyholder: {customer_data['name']}")
        print(f"Policy: {policy_data['policy_number']}")
        print(f"Claim Type: {policy_data['coverage_type']}")
        print(f"{'='*80}\n")

        await ctx.send_message(fnol_report)

    except Exception as e:
        import traceback

        await ctx.send_message(f"Error loading claim: {str(e)}\n{traceback.format_exc()}")


@executor
async def capture_intake(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture claim intake data and pass through."""
    global _claims_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            intake = ClaimIntake.model_validate_json(message.agent_run_response.text)
            _claims_context["intake_data"] = {
                "claim_number": intake.claim_number,
                "claim_type": intake.claim_type,
                "severity": intake.severity,
                "routing_decision": intake.routing_decision,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_fraud_claims(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture fraud assessment and pass through."""
    global _claims_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            fraud = FraudAssessment.model_validate_json(message.agent_run_response.text)
            _claims_context["fraud_data"] = {
                "fraud_risk_score": fraud.fraud_risk_score,
                "risk_level": fraud.risk_level,
                "investigation_required": fraud.investigation_required,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_settlement(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture settlement decision and pass through."""
    global _claims_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            settlement = ClaimSettlement.model_validate_json(message.agent_run_response.text)
            _claims_context["settlement_data"] = {
                "decision": settlement.decision,
                "settlement_amount": settlement.settlement_amount,
                "denial_reason": settlement.denial_reason,
                "payment_timeline": settlement.payment_timeline,
                "payment_method": settlement.payment_method,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_payment(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture payment confirmation and pass through."""
    global _claims_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            payment = PaymentConfirmation.model_validate_json(message.agent_run_response.text)
            _claims_context["payment_data"] = {
                "payment_id": payment.payment_id,
                "amount_paid": payment.amount_paid,
                "payment_date": payment.payment_date,
                "payment_method": payment.payment_method,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def save_claim_result(message: Any, ctx: WorkflowContext[str]) -> None:
    """Save final claim processing results."""
    global _claims_context

    try:
        # Get all data from global context
        intake_data = _claims_context.get("intake_data", {})
        fraud_data = _claims_context.get("fraud_data", {})
        settlement_data = _claims_context.get("settlement_data", {})
        payment_data = _claims_context.get("payment_data", {})
        policy_number = _claims_context.get("policy_number", "Unknown")
        customer_name = _claims_context.get("customer_name", "Unknown")
        
        claim_number = intake_data.get("claim_number", "Unknown")
        claim_type = intake_data.get("claim_type", "Unknown")
        decision = settlement_data.get("decision", "Unknown")
        settlement_amount = settlement_data.get("settlement_amount", "$0")
        fraud_score = fraud_data.get("fraud_risk_score", 0)

        # Save claim record
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"claim_{timestamp}.md"

        # Generate claim report
        report = f"""# Frontier Insurance - Claim Processing Report

**Claim Number**: {claim_number}  
**Policy Number**: {policy_number}  
**Policyholder**: {customer_name}  
**Claim Date**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## 🔍 Claim Status

"""

        decision_str = settlement_data.get("decision", "Unknown")
        settlement_amount_str = settlement_data.get("settlement_amount", "$0")
        payment_timeline_str = settlement_data.get("payment_timeline", "N/A")
        payment_method_str = settlement_data.get("payment_method", "N/A")
        denial_reason_str = settlement_data.get("denial_reason", "")

        status_icon = "✅" if decision_str in ["APPROVE", "PARTIAL_APPROVE"] else "❌"
        report += f"""**Decision**: {status_icon} {decision_str}  
**Settlement Amount**: {settlement_amount_str}  
**Payment Timeline**: {payment_timeline_str}  
**Payment Method**: {payment_method_str}

"""

        if denial_reason_str:
            report += f"**Denial Reason**: {denial_reason_str}\n\n"

        if fraud_data:
            report += f"""### Fraud Assessment
**Fraud Score**: {fraud_data.get('fraud_risk_score', 'N/A')}  
**Risk Level**: {fraud_data.get('risk_level', 'N/A')}  
**Investigation Required**: {fraud_data.get('investigation_required', False)}

"""

        if payment_data:
            report += f"""---

## 💳 Payment Confirmation

**Payment ID**: {payment_data.get('payment_id', 'N/A')}  
**Amount Paid**: {payment_data.get('amount_paid', 'N/A')}  
**Payment Date**: {payment_data.get('payment_date', 'N/A')}  
**Payment Method**: {payment_data.get('payment_method', 'N/A')}

"""

        report += """---

## 📊 Processing Summary

- ✅ Claim Received
- ✅ Fraud Check Completed
- ✅ Adjudication Completed
"""

        if payment_data:
            report += "- ✅ Payment Processed\n"

        report += f"""
**Claim processing completed successfully!**

---

*Generated by Frontier Insurance AI Platform*
"""

        output_file.write_text(report, encoding="utf-8")
        
        # Save claim to CSV database
        claims_csv = Path(__file__).parent / "data" / "claims.csv"
        
        # Append new claim
        with open(claims_csv, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "claim_number", "policy_number", "claim_date", "claim_type",
                "claimed_amount", "settled_amount", "status", "decision",
                "fraud_score", "settlement_date"
            ])
            
            # Extract numeric values
            try:
                claimed_amount_num = 0  # Would need to extract from FNOL
            except Exception:
                claimed_amount_num = 0
            
            try:
                settled_amount_num = float(settlement_amount_str.replace("$", "").replace(",", "")) if settlement_amount_str else 0
            except Exception:
                settled_amount_num = 0
            
            # Determine status
            if decision_str in ["APPROVE", "PARTIAL_APPROVE"]:
                status = "Settled"
            elif decision_str == "DENY":
                status = "Denied"
            elif decision_str == "INVESTIGATE":
                status = "Investigating"
            else:
                status = "Open"
            
            writer.writerow({
                "claim_number": claim_number,
                "policy_number": policy_number,
                "claim_date": datetime.now().strftime("%Y-%m-%d"),
                "claim_type": claim_type,
                "claimed_amount": claimed_amount_num,
                "settled_amount": settled_amount_num,
                "status": status,
                "decision": decision_str,
                "fraud_score": fraud_score,
                "settlement_date": datetime.now().strftime("%Y-%m-%d") if status == "Settled" else ""
            })

        summary = f"""
{'='*80}
CLAIM PROCESSING COMPLETED
{'='*80}

Claim Number: {claim_number}
Policy: {policy_number}
Policyholder: {customer_name}
Decision: {decision_str}
Settlement: {settlement_amount_str}
"""

        if payment_data:
            summary += f"Payment: {payment_data.get('amount_paid', 'N/A')}\n"

        summary += f"""
✅ Claim Processed
✅ Claim saved to database

Report saved to: {output_file}
Claim saved to: {claims_csv}

{'='*80}
"""

        print(summary)
        await ctx.send_message(summary)

    except Exception as e:
        import traceback

        print(f"Error in save_claim_result: {str(e)}\n{traceback.format_exc()}")
        await ctx.send_message(f"Error saving claim: {str(e)}")


# ============================================================================
# Workflow Definition
# ============================================================================

workflow = (
    WorkflowBuilder(
        name="Frontier Insurance - Claims Processing",
        description="Complete claims workflow from FNOL to settlement and payment",
    )
    .set_start_executor(load_claim_report)
    # Claims intake
    .add_edge(load_claim_report, claims_intake_agent)
    .add_edge(claims_intake_agent, capture_intake)
    # Fraud detection
    .add_edge(capture_intake, fraud_detection_agent, condition=claim_is_valid)
    .add_edge(fraud_detection_agent, capture_fraud_claims)
    # Claims adjudication
    .add_edge(capture_fraud_claims, claims_adjuster_agent, condition=fraud_acceptable)
    .add_edge(claims_adjuster_agent, capture_settlement)
    # Payment processing (if approved)
    .add_edge(capture_settlement, billing_payment_agent, condition=claim_approved)
    .add_edge(billing_payment_agent, capture_payment)
    # Save results (both approved and denied)
    .add_edge(capture_settlement, save_claim_result)
    .add_edge(capture_payment, save_claim_result)
    .build()
)


# ============================================================================
# Main Entry Point
# ============================================================================


def main():
    """Launch the claims processing workflow in DevUI."""
    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    logger.info("="*80)
    logger.info("FRONTIER INSURANCE - CLAIMS PROCESSING WORKFLOW")
    logger.info("="*80)
    logger.info("")
    logger.info("This workflow demonstrates the complete claims process:")
    logger.info("  1. Claims Intake: Validate FNOL and register claim")
    logger.info("  2. Fraud Detection: Screen for fraud indicators")
    logger.info("  3. Claims Adjuster: Investigate and settle claim")
    logger.info("  4. Payment: Process approved settlements")
    logger.info("")
    logger.info("Available at: http://localhost:8098")
    logger.info("")
    logger.info("INPUT: Claim description or empty for sample claim")
    logger.info("OUTPUT: Complete claim record with settlement decision")
    logger.info("")
    logger.info("="*80)

    serve(entities=[workflow], port=8098, auto_open=True)


if __name__ == "__main__":
    main()
