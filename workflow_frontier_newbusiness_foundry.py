# Copyright (c) Microsoft. All rights reserved.

"""Frontier Insurance - New Business Workflow (AI Foundry Published Agents Version).

This workflow uses AI Foundry published agents via REST API instead of local execution.
Complete new business process from quote to policy issuance:
1. Quote Agent: Generate quote based on customer profile
2. Fraud Detection Agent: Screen application for fraud signals
3. Underwriting Agent: Assess risk and make accept/decline decision
4. Pricing Agent: Calculate final premium with discounts
5. Policy Admin Agent: Issue policy document
6. Billing Agent: Generate first invoice
"""

import asyncio
import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import httpx
from azure.identity import AzureCliCredential, AzureDeveloperCliCredential, ChainedTokenCredential
from dotenv import load_dotenv
from pydantic import BaseModel

from frontier_insurance.models import (
    FraudAssessment,
    Invoice,
    PolicyDocument,
    PricingDecision,
    Quote,
    UnderwritingDecision,
)

# Load environment variables
load_dotenv()

# AI Foundry configuration (Sweden Region)
AI_FOUNDRY_BASE_URL = "https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo"

# Use ChainedTokenCredential for authentication (AzureCli -> AzureDeveloperCli)
# This matches the pattern used in the official Azure AI Foundry sample
credential = ChainedTokenCredential(
    AzureCliCredential(),
    AzureDeveloperCliCredential()
)


class FoundryAgentClient:
    """Client for calling AI Foundry published agents via Responses API."""

    def __init__(self, base_url: str, credential: ChainedTokenCredential):
        self.base_url = base_url
        self.credential = credential
        self.timeout = 120.0  # 2 minutes timeout for agent calls

    async def call_agent(
        self, agent_name: str, message: str, response_format: type[BaseModel]
    ) -> str:
        """Call a published AI Foundry agent and get structured response.

        Args:
            agent_name: Name of the published agent (e.g., 'frontier-quote-agent')
            message: User message to send to the agent
            response_format: Pydantic model for structured output

        Returns:
            JSON string of the structured response
        """
        endpoint = f"{self.base_url}/applications/{agent_name}/protocols/openai/responses"
        params = {"api-version": "2025-11-15-preview"}

        # Get Azure AD access token with AI Foundry scope
        token = self.credential.get_token("https://ai.azure.com/.default")
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token.token}",
        }

        # Build request body (Responses API format uses 'input' not 'messages')
        request_body = {
            "input": [{"role": "user", "content": message}],
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                endpoint, params=params, headers=headers, json=request_body
            )
            response.raise_for_status()

            result = response.json()
            
            # Extract content from the Responses API format
            # Response structure: {"output": [{"type": "message", "content": [{"type": "output_text", "text": "..."}]}]}
            if "output" in result and len(result["output"]) > 0:
                message = result["output"][0]
                if "content" in message and len(message["content"]) > 0:
                    content = message["content"][0].get("text", "")
                else:
                    content = json.dumps(message)
            elif "choices" in result:
                # Fallback to OpenAI format if present
                content = result["choices"][0]["message"]["content"]
            else:
                # Unknown format, return full result
                content = json.dumps(result)
            return content


# Initialize Foundry client
foundry_client = FoundryAgentClient(AI_FOUNDRY_BASE_URL, credential)


# ============================================================================
# Helper Functions
# ============================================================================


def extract_json_from_text(text: str) -> str:
    """Extract JSON from text response (handles markdown code blocks and plain JSON)."""
    import re
    
    # Try to find JSON in markdown code block
    json_match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
    if json_match:
        return json_match.group(1)
    
    # Try to find JSON in plain code block
    json_match = re.search(r'```\s*(\{.*?\})\s*```', text, re.DOTALL)
    if json_match:
        return json_match.group(1)
    
    # Check if already JSON
    if text.strip().startswith('{'):
        return text.strip()
    
    # Try to extract JSON from anywhere in the text
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        return json_match.group(0)
    
    raise ValueError(f"Could not extract JSON from response: {text[:200]}")


# ============================================================================
# Agent Wrapper Functions (calling AI Foundry published agents)
# ============================================================================


async def quote_agent_foundry(customer_message: str) -> Quote:
    """Call frontier-quote-agent to generate insurance quote."""
    print(">> Calling Quote Agent (AI Foundry)...")
    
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
    print(f"   ✅ Quote: {quote.customer_name} - {quote.risk_classification}")
    return quote


async def fraud_detection_foundry(application_data: str) -> FraudAssessment:
    """Call frontier-fraud-detection to screen for fraud."""
    print("-- Calling Fraud Detection Agent (AI Foundry)...")
    
    message = f"""{application_data}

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
    print(f"   ✅ Fraud Score: {fraud.fraud_risk_score} - {fraud.risk_level}")
    return fraud


async def underwriting_agent_foundry(application_review: str) -> UnderwritingDecision:
    """Call frontier-underwriting to make underwriting decision."""
    print("-- Calling Underwriting Agent (AI Foundry)...")
    
    message = f"""{application_review}

IMPORTANT: Respond with ONLY valid JSON. ALL fields required. Use EXACT format:
{{
  "decision": "APPROVE",
  "risk_tier": "Low",
  "risk_score": 35,
  "risk_factors": [],
  "conditions": [],
  "rationale": "Application approved",
  "loss_ratio_prediction": "Below average",
  "recommended_action": "Issue policy"
}}

decision MUST be: APPROVE, DECLINE, or REFER (all caps)
risk_tier MUST be: Low, Medium, High, or Unacceptable

CRITICAL: If decision is REFER, the "conditions" array MUST contain specific items of missing information.
Example: If credit score is missing, conditions should be: ["Provide applicant's credit score"]
Example: If driving record is missing, conditions should be: ["Submit complete driving history for past 3 years"]
DO NOT leave conditions empty for REFER decisions - list what information is needed!
"""
    
    response_text = await foundry_client.call_agent(
        agent_name="frontier-underwriting",
        message=message,
        response_format=UnderwritingDecision,
    )
    response_json = extract_json_from_text(response_text)
    decision = UnderwritingDecision.model_validate_json(response_json)
    print(f"   ✅ Decision: {decision.decision} - Risk Tier: {decision.risk_tier}")
    return decision


async def pricing_agent_foundry(pricing_request: str) -> PricingDecision:
    """Call frontier-pricing to calculate final premium."""
    print("-- Calling Pricing Agent (AI Foundry)...")
    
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
    print(f"   ✅ Final Premium: {pricing.final_annual_premium}")
    return pricing


async def policy_admin_foundry(policy_request: str) -> PolicyDocument:
    """Call frontier-policy-admin to issue policy document."""
    print("-- Calling Policy Admin Agent (AI Foundry)...")
    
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
    print(f"   ✅ Policy Issued: {policy.policy_number}")
    return policy


async def billing_agent_foundry(billing_request: str) -> Invoice:
    """Call frontier-billing to generate first invoice."""
    print("-- Calling Billing Agent (AI Foundry)...")
    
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
    print(f"   ✅ Invoice: {invoice.invoice_number} - {invoice.amount_due}")
    return invoice


# ============================================================================
# Workflow Orchestration
# ============================================================================


async def process_new_business_application(customer_name: Optional[str] = None) -> dict:
    """Process complete new business application using AI Foundry agents.

    Args:
        customer_name: Name of customer to process (uses first customer if None)

    Returns:
        Dictionary with complete application results
    """
    print(f"\n{'='*80}")
    print("FRONTIER INSURANCE - NEW BUSINESS WORKFLOW (AI Foundry)")
    print(f"{'='*80}\n")

    # Load customer data
    customers_file = Path(__file__).parent / "frontier_insurance" / "data" / "customers.csv"
    if not customers_file.exists():
        raise FileNotFoundError(f"Customer database not found at {customers_file}")

    customer_data = None
    with open(customers_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_customers = list(reader)
        for row in all_customers:
            if customer_name and customer_name.lower() in row.get("customer_name", row.get("name", "")).lower():
                customer_data = row
                break
        if not customer_data and all_customers:
            # Use first customer
            customer_data = all_customers[0]

    if not customer_data:
        raise ValueError("No customers found in database")
    
    # Get customer name from either 'customer_name' or 'name' field
    cust_name = customer_data.get('customer_name', customer_data.get('name', 'Unknown'))
    print(f"Customer: {cust_name}")
    print(f"Coverage Type: Auto Insurance")
    print(f"{'='*80}")
    print()

    # Step 1: Generate Quote
    quote_request = f"""NEW INSURANCE APPLICATION

CUSTOMER PROFILE:
- Name: {cust_name}
- Age: {customer_data.get('age', 'N/A')}
- Address: {customer_data.get('address', 'N/A')}
- Credit Score: {customer_data.get('credit_score', 'N/A')}
- Occupation: {customer_data.get('occupation', 'N/A')}
- Marital Status: {customer_data.get('marital_status', 'N/A')}
- Prior Claims: {customer_data.get('prior_claims_count', '0')} claims
- Years Claim-Free: {customer_data.get('years_claim_free', '0')} years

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

    quote = await quote_agent_foundry(quote_request)

    # Check if quote was declined
    if quote.risk_classification == "Declined":
        print(f"\nXX Application declined at quote stage: {quote.next_steps}")
        return {"status": "DECLINED_QUOTE", "quote": quote}

    # Step 2: Fraud Detection
    fraud_check_request = f"""FRAUD SCREENING REQUEST

APPLICATION DATA:
{quote_request}

QUOTE DETAILS:
- Coverage Amount: {quote.coverage_amount}
- Annual Premium: {quote.annual_premium}
- Risk Classification: {quote.risk_classification}

Please analyze this application for fraud indicators.
"""

    fraud_assessment = await fraud_detection_foundry(fraud_check_request)

    # Check fraud score
    if fraud_assessment.fraud_risk_score >= 80:
        print(f"\nXX Application declined due to high fraud risk: {fraud_assessment.fraud_risk_score}")
        return {
            "status": "DECLINED_FRAUD",
            "quote": quote,
            "fraud_assessment": fraud_assessment,
        }

    # Step 3: Underwriting Decision
    underwriting_request = f"""UNDERWRITING REVIEW

CUSTOMER: {customer_data['name']}

QUOTE:
{quote.model_dump_json(indent=2)}

FRAUD ASSESSMENT:
{fraud_assessment.model_dump_json(indent=2)}

Please make an underwriting decision (APPROVE/DECLINE/REFER).
"""

    underwriting_decision = await underwriting_agent_foundry(underwriting_request)

    # Check underwriting decision
    if underwriting_decision.decision != "APPROVE":
        print(f"\nXX Application not approved: {underwriting_decision.decision}")
        return {
            "status": f"UNDERWRITING_{underwriting_decision.decision}",
            "quote": quote,
            "fraud_assessment": fraud_assessment,
            "underwriting_decision": underwriting_decision,
        }

    # Step 4: Pricing Calculation
    pricing_request = f"""PRICING REQUEST

CUSTOMER: {customer_data['name']}
COVERAGE TYPE: {quote.coverage_type}
COVERAGE AMOUNT: {quote.coverage_amount}
INITIAL PREMIUM: {quote.annual_premium}

UNDERWRITING:
- Risk Tier: {underwriting_decision.risk_tier}
- Risk Score: {underwriting_decision.risk_score}

DISCOUNTS TO CONSIDER:
- Credit Score: {customer_data['credit_score']}
- Years Claim-Free: {customer_data['years_claim_free']}
- Occupation: {customer_data['occupation']}

Please calculate the final premium with applicable discounts.
"""

    pricing_decision = await pricing_agent_foundry(pricing_request)

    # Step 5: Issue Policy
    policy_request = f"""POLICY ISSUANCE REQUEST

CUSTOMER: {customer_data['name']}
ADDRESS: {customer_data['address']}

COVERAGE:
- Type: {quote.coverage_type}
- Amount: {quote.coverage_amount}
- Premium: {pricing_decision.final_annual_premium}

UNDERWRITING:
- Risk Tier: {underwriting_decision.risk_tier}
- Effective Date: {datetime.now().strftime("%Y-%m-%d")}

Please issue the policy document.
"""

    policy = await policy_admin_foundry(policy_request)

    # Step 6: Generate Invoice
    billing_request = f"""BILLING REQUEST

POLICY NUMBER: {policy.policy_number}
CUSTOMER: {policy.customer_name}

PREMIUM:
- Annual: {pricing_decision.final_annual_premium}
- Monthly: {pricing_decision.final_monthly_premium}

BILLING PERIOD: First policy year
DUE DATE: 30 days from today

Please generate the first invoice.
"""

    invoice = await billing_agent_foundry(billing_request)

    # Step 7: Save results
    print(f"\n>> Saving application results...")
    output_dir = Path(__file__).parent / "frontier_insurance" / "output"
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"new_business_foundry_{timestamp}.md"

    report = f"""# Frontier Insurance - New Business Application (AI Foundry)

**Application Date**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Customer**: {customer_data['name']}  
**Policy Number**: {policy.policy_number}  
**Status**: APPROVED & ISSUED

---

## 📋 Application Timeline

**Quote Agent**: Quote generated - {quote.risk_classification}  
**Fraud Detection**: Fraud score {fraud_assessment.fraud_risk_score} - {fraud_assessment.risk_level}  
**Underwriting**: Decision {underwriting_decision.decision} - Risk tier {underwriting_decision.risk_tier}  
**Pricing**: Final premium {pricing_decision.final_annual_premium} ({pricing_decision.total_discount_percentage}% discount)  
**Policy Admin**: Policy issued {policy.policy_number}  
**Billing**: Invoice {invoice.invoice_number} generated

---

## 💰 Final Billing

**Invoice Number**: {invoice.invoice_number}  
**Amount Due**: {invoice.amount_due}  
**Due Date**: {invoice.due_date}  
**Billing Period**: {invoice.billing_period}

**Payment Methods**: {', '.join(invoice.payment_methods)}

---

## Application Summary

- Quote Generated
- Fraud Check Passed
- Underwriting Approved
- Pricing Finalized
- Policy Issued
- Billing Initiated

**New business process completed successfully using AI Foundry agents!**

---

*Generated by Frontier Insurance AI Platform (AI Foundry)*
"""

    output_file.write_text(report, encoding="utf-8")

    # Save to policies database
    policies_csv = Path(__file__).parent / "frontier_insurance" / "data" / "policies.csv"
    customers_csv = Path(__file__).parent / "frontier_insurance" / "data" / "customers.csv"

    customer_id = "CUSTUNK"
    with open(customers_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["name"].lower() in customer_data["name"].lower():
                customer_id = row["customer_id"]
                break

    with open(policies_csv, "a", newline="", encoding="utf-8") as f:
        if policies_csv.stat().st_size == 0:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "policy_number",
                    "customer_id",
                    "coverage_type",
                    "coverage_amount",
                    "annual_premium",
                    "effective_date",
                    "status",
                ],
            )
            writer.writeheader()
        else:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "policy_number",
                    "customer_id",
                    "coverage_type",
                    "coverage_amount",
                    "annual_premium",
                    "effective_date",
                    "status",
                ],
            )

        try:
            coverage_amount_num = int(
                quote.coverage_amount.replace("$", "").replace(",", "")
            )
        except Exception:
            coverage_amount_num = 100000

        try:
            annual_premium_num = float(
                pricing_decision.final_annual_premium.replace("$", "").replace(",", "")
            )
        except Exception:
            annual_premium_num = 0

        writer.writerow(
            {
                "policy_number": policy.policy_number,
                "customer_id": customer_id,
                "coverage_type": quote.coverage_type,
                "coverage_amount": coverage_amount_num,
                "annual_premium": annual_premium_num,
                "effective_date": datetime.now().strftime("%Y-%m-%d"),
                "status": "Active",
            }
        )

    summary = f"""
{'='*80}
NEW BUSINESS APPLICATION COMPLETED (AI Foundry)
{'='*80}

Customer: {customer_data['name']}
Policy Number: {policy.policy_number}
Amount Due: {invoice.amount_due}
Due Date: {invoice.due_date}

Application Approved
Policy Issued
Invoice Generated
Policy saved to database

Report saved to: {output_file}
Policy saved to: {policies_csv}

{'='*80}
"""

    print(summary)

    return {
        "status": "APPROVED",
        "quote": quote,
        "fraud_assessment": fraud_assessment,
        "underwriting_decision": underwriting_decision,
        "pricing_decision": pricing_decision,
        "policy": policy,
        "invoice": invoice,
        "output_file": str(output_file),
    }


# ============================================================================
# Main Entry Point
# ============================================================================


async def main():
    """Run the new business workflow."""
    import sys

    customer_name = sys.argv[1] if len(sys.argv) > 1 else None
    result = await process_new_business_application(customer_name)
    return result


if __name__ == "__main__":
    asyncio.run(main())
