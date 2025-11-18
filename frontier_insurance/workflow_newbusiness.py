# Copyright (c) Microsoft. All rights reserved.

"""Frontier Insurance - New Business Workflow (Quote to Policy Issuance).

This workflow simulates the complete new business process for an AI-powered insurance company:
1. Lead & Quote Agent: Generate quote based on customer profile
2. Fraud Detection Agent: Screen application for fraud signals
3. Underwriting Agent: Assess risk and make accept/decline decision
4. Pricing Agent: Calculate final premium with discounts
5. Policy Admin Agent: Issue policy document
6. Billing Agent: Generate first invoice
7. Results Collector: Save complete transaction record
"""

import csv
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from agent_framework import AgentExecutorResponse, WorkflowBuilder, WorkflowContext, executor
from agent_framework.azure import AzureOpenAIChatClient
from dotenv import load_dotenv

from frontier_insurance.models import (
    ClaimSettlement,
    FraudAssessment,
    Invoice,
    PolicyDocument,
    PricingDecision,
    Quote,
    UnderwritingDecision,
)

# Load environment variables
load_dotenv()

# Create Azure OpenAI chat client
chat_client = AzureOpenAIChatClient(api_key=os.environ.get("AZURE_OPENAI_API_KEY", ""))


# ============================================================================
# Agent Definitions
# ============================================================================

quote_agent = chat_client.create_agent(
    name="Lead & Quote Agent",
    instructions=(
        "You are an expert insurance quote specialist at Frontier Insurance. "
        "Generate accurate and competitive insurance quotes based on customer profiles. "
        "Assess risk factors, determine appropriate coverage, and calculate initial premium estimates. "
        "Be thorough but customer-friendly. Classify risk as Preferred (low), Standard (average), "
        "Substandard (high), or Declined (unacceptable). "
        "Today's date is " + datetime.now().strftime("%Y-%m-%d") + ". "
        "Quote expiration is 30 days from today."
    ),
    response_format=Quote,
)

fraud_detection_agent = chat_client.create_agent(
    name="Fraud Detection Agent",
    instructions=(
        "You are an expert fraud detection specialist using advanced analytics. "
        "Analyze insurance applications and claims for fraud indicators. "
        "Consider: inconsistent information, suspicious patterns, unusually high coverage requests, "
        "prior fraud history, rapid succession of applications/claims. "
        "Assign fraud risk score (0-100) and recommend investigation if score > 60."
    ),
    response_format=FraudAssessment,
)

underwriting_agent = chat_client.create_agent(
    name="Underwriting Agent",
    instructions=(
        "You are a senior underwriting expert at Frontier Insurance. "
        "Review applications, assess risk comprehensively, and make accept/decline/refer decisions. "
        "Consider: credit score, claims history, occupation, risk factors, fraud signals. "
        "Low risk score 0-30, Medium 31-60, High 61-85, Unacceptable 86-100. "
        "APPROVE if risk score ≤ 70 and fraud score < 60. "
        "DECLINE if risk score > 85 or fraud score ≥ 80. "
        "REFER to manual review if between thresholds. "
        "Predict loss ratio based on risk profile."
    ),
    response_format=UnderwritingDecision,
)

pricing_agent = chat_client.create_agent(
    name="Pricing Agent",
    instructions=(
        "You are an expert insurance pricing specialist. "
        "Calculate competitive final premiums based on risk tier and market conditions. "
        "Apply discounts for: excellent credit (5-10%), claim-free history (10-20%), "
        "multi-policy (5-15%), safe occupation (5%), loyalty (2-5%). "
        "Ensure pricing is profitable (aim for 25-35% margin) yet market-competitive. "
        "Offer monthly and annual payment options."
    ),
    response_format=PricingDecision,
)

policy_admin_agent = chat_client.create_agent(
    name="Policy Administration Agent",
    instructions=(
        "You are an expert policy administration specialist. "
        "Issue complete and accurate insurance policy documents. "
        "Generate unique policy numbers in format POL-YYYY-NNNN. "
        "Effective date is today: " + datetime.now().strftime("%Y-%m-%d") + ". "
        "Expiration is one year from effective date. "
        "Include all coverage details, exclusions, deductibles, and policy conditions. "
        "For Auto: typical deductible $500-$1000. "
        "For Home: typical deductible $1000-$2500. "
        "For Life: no deductible, but waiting periods may apply."
    ),
    response_format=PolicyDocument,
)

billing_agent = chat_client.create_agent(
    name="Billing Agent",
    instructions=(
        "You are an expert billing specialist managing premium invoices. "
        "Generate accurate invoices with clear payment terms. "
        "Invoice numbers format: INV-YYYY-NNNNNN. "
        "Due date is 30 days from invoice date (today: " + datetime.now().strftime("%Y-%m-%d") + "). "
        "Billing period is the first policy year. "
        "Offer multiple payment methods: credit card, bank transfer, check. "
        "Clearly state late payment consequences (policy may lapse after 60 days)."
    ),
    response_format=Invoice,
)


# ============================================================================
# Workflow State Management
# ============================================================================

_new_business_context = {
    "total_applications": 0,
    "processed_applications": [],
    "quote_data": {},
    "fraud_data": {},
    "underwriting_data": {},
    "pricing_data": {},
    "policy_data": {},
    "billing_data": {},
}


# ============================================================================
# Condition Functions
# ============================================================================


def quote_acceptable(message: Any) -> bool:
    """Check if quote was not declined."""
    if isinstance(message, AgentExecutorResponse):
        try:
            quote = Quote.model_validate_json(message.agent_run_response.text)
            return quote.risk_classification != "Declined"
        except Exception:
            return False
    return True


def fraud_check_passed(message: Any) -> bool:
    """Check if fraud risk is acceptable (< 80)."""
    if isinstance(message, AgentExecutorResponse):
        try:
            fraud = FraudAssessment.model_validate_json(message.agent_run_response.text)
            return fraud.fraud_risk_score < 80
        except Exception:
            return False
    return True


def underwriting_approved(message: Any) -> bool:
    """Check if underwriting decision is APPROVE."""
    if isinstance(message, AgentExecutorResponse):
        try:
            decision = UnderwritingDecision.model_validate_json(message.agent_run_response.text)
            return decision.decision == "APPROVE"
        except Exception:
            return False
    return False


# ============================================================================
# Executor Functions
# ============================================================================


@executor
async def load_customer_data(input_data: Any, ctx: WorkflowContext[str]) -> None:
    """Load customer profile and initiate quote request."""
    global _new_business_context

    try:
        # Handle different input formats
        if isinstance(input_data, str):
            customer_name = input_data
        elif isinstance(input_data, dict):
            customer_name = input_data.get("customer_name", "")
        else:
            customer_name = ""

        # Load customer data from CSV
        customers_file = Path(__file__).parent / "data" / "customers.csv"

        if not customers_file.exists():
            await ctx.send_message(f"Error: Customer database not found at {customers_file}")
            return

        customer_data = None
        with open(customers_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if customer_name.lower() in row["name"].lower():
                    customer_data = row
                    break

        if not customer_data:
            # Use first customer as default
            with open(customers_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                customer_data = next(reader)
                customer_name = customer_data["name"]

        # Reset context
        _new_business_context["total_applications"] = 1
        _new_business_context["processed_applications"] = []
        _new_business_context["quote_data"] = {}
        _new_business_context["fraud_data"] = {}
        _new_business_context["underwriting_data"] = {}
        _new_business_context["pricing_data"] = {}
        _new_business_context["policy_data"] = {}
        _new_business_context["billing_data"] = {}

        # Create quote request narrative
        quote_request = f"""NEW INSURANCE APPLICATION

CUSTOMER PROFILE:
- Name: {customer_data['name']}
- Age: {customer_data['age']}
- Address: {customer_data['address']}
- Credit Score: {customer_data['credit_score']}
- Occupation: {customer_data['occupation']}
- Marital Status: {customer_data['marital_status']}
- Prior Claims: {customer_data['prior_claims_count']} claims
- Years Claim-Free: {customer_data['years_claim_free']} years

COVERAGE REQUEST:
- Type: Auto Insurance
- Desired Coverage: $100,000 liability
- Requested Coverages: Collision, Comprehensive, Liability, Uninsured Motorist

RISK FACTORS:
- {int(customer_data['age']) < 25 and 'Young driver (under 25)' or 'Mature driver'}
- Credit Score: {customer_data['credit_score']}
- Claims History: {customer_data['prior_claims_count']} prior claims

Please generate a comprehensive insurance quote for this customer.
"""

        print(f"\n{'='*80}")
        print("NEW BUSINESS WORKFLOW STARTED")
        print(f"{'='*80}")
        print(f"Customer: {customer_data['name']}")
        print(f"Coverage Type: Auto Insurance")
        print(f"{'='*80}\n")

        await ctx.send_message(quote_request)

    except Exception as e:
        import traceback

        await ctx.send_message(f"Error loading customer data: {str(e)}\n{traceback.format_exc()}")


@executor
async def capture_quote(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture quote data and pass through."""
    global _new_business_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            quote = Quote.model_validate_json(message.agent_run_response.text)
            _new_business_context["quote_data"] = {
                "customer_name": quote.customer_name,
                "coverage_type": quote.coverage_type,
                "coverage_amount": quote.coverage_amount,
                "annual_premium": quote.annual_premium,
                "risk_classification": quote.risk_classification,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_fraud(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture fraud assessment and pass through."""
    global _new_business_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            fraud = FraudAssessment.model_validate_json(message.agent_run_response.text)
            _new_business_context["fraud_data"] = {
                "fraud_risk_score": fraud.fraud_risk_score,
                "risk_level": fraud.risk_level,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_underwriting(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture underwriting decision and pass through."""
    global _new_business_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            underwriting = UnderwritingDecision.model_validate_json(message.agent_run_response.text)
            _new_business_context["underwriting_data"] = {
                "decision": underwriting.decision,
                "risk_tier": underwriting.risk_tier,
                "risk_score": underwriting.risk_score,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_pricing(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture pricing data and pass through."""
    global _new_business_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            pricing = PricingDecision.model_validate_json(message.agent_run_response.text)
            _new_business_context["pricing_data"] = {
                "final_annual_premium": pricing.final_annual_premium,
                "final_monthly_premium": pricing.final_monthly_premium,
                "total_discount_percentage": pricing.total_discount_percentage,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def capture_policy(message: Any, ctx: WorkflowContext[str]) -> None:
    """Capture policy document and pass through."""
    global _new_business_context
    
    if isinstance(message, AgentExecutorResponse):
        try:
            policy = PolicyDocument.model_validate_json(message.agent_run_response.text)
            _new_business_context["policy_data"] = {
                "policy_number": policy.policy_number,
                "customer_name": policy.customer_name,
                "coverage_type": policy.coverage_type,
                "coverage_amount": policy.coverage_amount,
            }
        except Exception:
            pass
    
    await ctx.send_message(message)


@executor
async def collect_and_save(message: Any, ctx: WorkflowContext[str]) -> None:
    """Collect final results and save complete application record."""
    global _new_business_context

    try:
        if not isinstance(message, AgentExecutorResponse):
            return

        # This should be the billing invoice
        invoice = Invoice.model_validate_json(message.agent_run_response.text)

        # Extract all data from global context (stored during workflow execution)
        quote_data = _new_business_context.get("quote_data", {})
        fraud_data = _new_business_context.get("fraud_data", {})
        underwriting_data = _new_business_context.get("underwriting_data", {})
        pricing_data = _new_business_context.get("pricing_data", {})
        policy_data = _new_business_context.get("policy_data", {})
        
        customer_name = quote_data.get("customer_name", "Unknown")
        policy_number = invoice.policy_number
        coverage_type = quote_data.get("coverage_type", "Auto")
        coverage_amount = quote_data.get("coverage_amount", "0")
        annual_premium = pricing_data.get("final_annual_premium", invoice.amount_due)
        
        # Save application record
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"new_business_{timestamp}.md"

        # Generate comprehensive report
        report = f"""# Frontier Insurance - New Business Application

**Application Date**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Customer**: {customer_name}  
**Policy Number**: {policy_number}  
**Status**: ✅ APPROVED & ISSUED

---

## 📋 Application Timeline

"""

        # Add stages from stored context
        if quote_data:
            report += f"**Quote Agent**: Quote generated - {quote_data.get('risk_classification', 'N/A')}\n\n"
        if fraud_data:
            report += f"**Fraud Detection**: Fraud score {fraud_data.get('fraud_risk_score', 'N/A')} - {fraud_data.get('risk_level', 'N/A')}\n\n"
        if underwriting_data:
            report += f"**Underwriting**: Decision {underwriting_data.get('decision', 'N/A')} - Risk tier {underwriting_data.get('risk_tier', 'N/A')}\n\n"
        if pricing_data:
            report += f"**Pricing**: Final premium {pricing_data.get('final_annual_premium', 'N/A')}\n\n"
        if policy_data:
            report += f"**Policy Admin**: Policy issued {policy_data.get('policy_number', 'N/A')}\n\n"

        report += f"""

---

## 💰 Final Billing

**Invoice Number**: {invoice.invoice_number}  
**Amount Due**: {invoice.amount_due}  
**Due Date**: {invoice.due_date}  
**Billing Period**: {invoice.billing_period}

**Payment Methods**: {', '.join(invoice.payment_methods)}

**Late Payment**: {invoice.late_payment_consequences}

---

## 📊 Application Summary

- ✅ Quote Generated
- ✅ Fraud Check Passed
- ✅ Underwriting Approved
- ✅ Pricing Finalized
- ✅ Policy Issued
- ✅ Billing Initiated

**New business process completed successfully!**

---

*Generated by Frontier Insurance AI Platform*
"""

        output_file.write_text(report, encoding="utf-8")
        
        # Save new policy to CSV database
        policies_csv = Path(__file__).parent / "data" / "policies.csv"
        
        # Read existing policies to get customer_id
        customer_id = "CUSTUNK"
        if policies_csv.exists():
            customers_csv = Path(__file__).parent / "data" / "customers.csv"
            with open(customers_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["name"].lower() in customer_name.lower():
                        customer_id = row["customer_id"]
                        break
        
        # Append new policy
        with open(policies_csv, "a", newline="", encoding="utf-8") as f:
            # Check if file is empty (write header)
            if policies_csv.stat().st_size == 0:
                writer = csv.DictWriter(f, fieldnames=[
                    "policy_number", "customer_id", "coverage_type", "coverage_amount",
                    "annual_premium", "effective_date", "status"
                ])
                writer.writeheader()
            else:
                writer = csv.DictWriter(f, fieldnames=[
                    "policy_number", "customer_id", "coverage_type", "coverage_amount",
                    "annual_premium", "effective_date", "status"
                ])
            
            # Extract numeric values
            try:
                coverage_amount_num = int(coverage_amount.replace("$", "").replace(",", "")) if coverage_amount else 100000
            except Exception:
                coverage_amount_num = 100000
            
            try:
                annual_premium_num = float(annual_premium.replace("$", "").replace(",", "")) if annual_premium else 0
            except Exception:
                annual_premium_num = 0
            
            writer.writerow({
                "policy_number": policy_number,
                "customer_id": customer_id,
                "coverage_type": coverage_type,
                "coverage_amount": coverage_amount_num,
                "annual_premium": annual_premium_num,
                "effective_date": datetime.now().strftime("%Y-%m-%d"),
                "status": "Active"
            })

        summary = f"""
{'='*80}
NEW BUSINESS APPLICATION COMPLETED
{'='*80}

Customer: {customer_name}
Policy Number: {policy_number}
Amount Due: {invoice.amount_due}
Due Date: {invoice.due_date}

✅ Application Approved
✅ Policy Issued
✅ Invoice Generated
✅ Policy saved to database

Report saved to: {output_file}
Policy saved to: {policies_csv}

{'='*80}
"""

        print(summary)
        await ctx.send_message(summary)

    except Exception as e:
        import traceback

        print(f"Error in collect_and_save: {str(e)}\n{traceback.format_exc()}")
        await ctx.send_message(f"Error saving results: {str(e)}")


# ============================================================================
# Workflow Definition
# ============================================================================

workflow = (
    WorkflowBuilder(
        name="Frontier Insurance - New Business",
        description="Complete new business workflow from quote to policy issuance",
    )
    .set_start_executor(load_customer_data)
    # Quote generation
    .add_edge(load_customer_data, quote_agent)
    .add_edge(quote_agent, capture_quote)
    # Fraud detection
    .add_edge(capture_quote, fraud_detection_agent, condition=quote_acceptable)
    .add_edge(fraud_detection_agent, capture_fraud)
    # Underwriting decision
    .add_edge(capture_fraud, underwriting_agent, condition=fraud_check_passed)
    .add_edge(underwriting_agent, capture_underwriting)
    # Pricing calculation
    .add_edge(capture_underwriting, pricing_agent, condition=underwriting_approved)
    .add_edge(pricing_agent, capture_pricing)
    # Policy issuance
    .add_edge(capture_pricing, policy_admin_agent)
    .add_edge(policy_admin_agent, capture_policy)
    # Billing
    .add_edge(capture_policy, billing_agent)
    # Save results
    .add_edge(billing_agent, collect_and_save)
    .build()
)


# ============================================================================
# Main Entry Point
# ============================================================================


def main():
    """Launch the new business workflow in DevUI."""
    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    logger.info("="*80)
    logger.info("FRONTIER INSURANCE - NEW BUSINESS WORKFLOW")
    logger.info("="*80)
    logger.info("")
    logger.info("This workflow demonstrates the complete new business process:")
    logger.info("  1. Quote Agent: Generate insurance quote")
    logger.info("  2. Fraud Detection: Screen for fraud signals")
    logger.info("  3. Underwriting: Assess risk and approve/decline")
    logger.info("  4. Pricing: Calculate final premium with discounts")
    logger.info("  5. Policy Admin: Issue policy document")
    logger.info("  6. Billing: Generate first invoice")
    logger.info("")
    logger.info("Available at: http://localhost:8097")
    logger.info("")
    logger.info("INPUT: Customer name (e.g., 'Alice Johnson') or empty for first customer")
    logger.info("OUTPUT: Complete application record with quote, policy, and invoice")
    logger.info("")
    logger.info("="*80)

    serve(entities=[workflow], port=8097, auto_open=True)


if __name__ == "__main__":
    main()
