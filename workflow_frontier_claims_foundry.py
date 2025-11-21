# Copyright (c) Microsoft. All rights reserved.

"""Frontier Insurance - Claims Processing Workflow (AI Foundry Published Agents Version).

This workflow uses AI Foundry published agents via REST API instead of local execution.
Complete claims process from FNOL to payment:
1. Claims Intake: Process First Notice of Loss (FNOL)
2. Fraud Detection: Screen claim for fraud indicators
3. Claims Adjuster: Review and settle claim
4. Billing: Process payment to customer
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
    ClaimIntake,
    ClaimSettlement,
    FraudAssessment,
    PaymentConfirmation,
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


# ============================================================================
# AI Foundry Agent Client
# ============================================================================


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
            agent_name: Name of the published agent (e.g., 'frontier-claims-intake')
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
            
            # Debug output
            if response.status_code != 200:
                print(f"\n❌ API Error:")
                print(f"   Status: {response.status_code}")
                print(f"   URL: {endpoint}")
                print(f"   Response: {response.text[:500]}")
            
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


async def claims_intake_foundry(fnol_data: str) -> ClaimIntake:
    """Call frontier-claims-intake to process FNOL."""
    print("📋 Calling Claims Intake Agent (AI Foundry)...")
    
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
    print(f"   ✅ Claim registered: {intake.claim_number}")
    return intake


async def fraud_detection_foundry(claim_data: str) -> FraudAssessment:
    """Call frontier-fraud-detection to screen for fraud."""
    print("🔍 Calling Fraud Detection Agent (AI Foundry)...")
    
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
    print(f"   ✅ Fraud score: {fraud.fraud_risk_score} - {fraud.risk_level}")
    return fraud


async def claims_adjuster_foundry(claim_review: str) -> ClaimSettlement:
    """Call frontier-claims-adjuster to settle claim."""
    print("⚖️ Calling Claims Adjuster Agent (AI Foundry)...")
    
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
    print(f"   ✅ Settlement: {settlement.decision} - {settlement.settlement_amount}")
    return settlement


async def billing_payment_foundry(payment_request: str) -> PaymentConfirmation:
    """Call frontier-billing to process payment."""
    print("💰 Calling Billing Agent (AI Foundry)...")
    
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
    print(f"   ✅ Payment: {payment.payment_id} - {payment.amount_paid}")
    return payment


# ============================================================================
# Workflow Orchestration
# ============================================================================


async def process_claim(claim_number: Optional[str] = None) -> dict:
    """Process complete claim using AI Foundry agents.

    Args:
        claim_number: Number of claim to process (uses first claim if None)

    Returns:
        Dictionary with complete claim processing results
    """
    print(f"\n{'='*80}")
    print("FRONTIER INSURANCE - CLAIMS PROCESSING WORKFLOW (AI Foundry)")
    print(f"{'='*80}\n")

    # Load claim data
    claims_file = Path(__file__).parent / "frontier_insurance" / "data" / "claims.csv"
    if not claims_file.exists():
        raise FileNotFoundError(f"Claims database not found at {claims_file}")

    claim_data = None
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_rows = list(reader)
        for row in all_rows:
            if claim_number and claim_number in row.get("claim_number", ""):
                claim_data = row
                break
        if not claim_data and all_rows:
            # Use first claim
            claim_data = all_rows[0]

    if not claim_data:
        raise ValueError("No claims found in database")

    # Get customer name from policy
    policies_file = Path(__file__).parent / "frontier_insurance" / "data" / "policies.csv"
    customer_name = "Unknown Customer"
    if policies_file.exists():
        with open(policies_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["policy_number"] == claim_data["policy_number"]:
                    # Get customer name from customers.csv
                    customers_file = Path(__file__).parent / "frontier_insurance" / "data" / "customers.csv"
                    with open(customers_file, "r", encoding="utf-8") as cf:
                        creader = csv.DictReader(cf)
                        for crow in creader:
                            if crow["customer_id"] == row["customer_id"]:
                                customer_name = crow["name"]
                                break
                    break

    print(f"Claim Number: {claim_data['claim_number']}")
    print(f"Policy: {claim_data['policy_number']}")
    print(f"Customer: {customer_name}")
    print(f"Type: {claim_data['claim_type']}\n")
    print(f"{'='*80}\n")

    # Step 1: Claims Intake (FNOL)
    fnol_data = f"""FIRST NOTICE OF LOSS (FNOL)

CLAIM DETAILS:
- Claim Number: {claim_data['claim_number']}
- Customer Name: {customer_name}
- Policy Number: {claim_data['policy_number']}
- Date of Loss: {claim_data['claim_date']}
- Type of Loss: {claim_data['claim_type']}
- Loss Amount (Claimed): ${claim_data['claimed_amount']}

DESCRIPTION:
Customer reported a {claim_data['claim_type']} claim for ${claim_data['claimed_amount']}.

Please process this First Notice of Loss and create a claim record.
"""

    intake = await claims_intake_foundry(fnol_data)

    # Step 2: Fraud Detection
    fraud_check_request = f"""FRAUD SCREENING REQUEST

CLAIM INFORMATION:
{fnol_data}

INTAKE ASSESSMENT:
{intake.model_dump_json(indent=2)}

Please analyze this claim for fraud indicators and assign a risk score.
"""

    fraud_assessment = await fraud_detection_foundry(fraud_check_request)

    # Check fraud score - decline if too high
    if fraud_assessment.fraud_risk_score >= 80:
        print(f"\n❌ Claim declined due to high fraud risk: {fraud_assessment.fraud_risk_score}")
        return {
            "status": "DECLINED_FRAUD",
            "claim_number": intake.claim_number,
            "intake": intake,
            "fraud_assessment": fraud_assessment,
        }

    # Step 3: Claims Adjuster Review
    adjuster_request = f"""CLAIM SETTLEMENT REQUEST

CLAIM NUMBER: {intake.claim_number}
CUSTOMER: {customer_name}
POLICY: {claim_data['policy_number']}

INTAKE DETAILS:
{intake.model_dump_json(indent=2)}

FRAUD ASSESSMENT:
{fraud_assessment.model_dump_json(indent=2)}

LOSS DETAILS:
- Type: {claim_data['claim_type']}
- Date: {claim_data['claim_date']}
- Claimed Amount: ${claim_data['claimed_amount']}

Please review this claim and make a settlement decision.
"""

    settlement = await claims_adjuster_foundry(adjuster_request)

    # Check settlement decision
    if settlement.decision == "DENY":
        print(f"\n❌ Claim denied: {settlement.notes}")
        return {
            "status": "DENIED",
            "claim_number": intake.claim_number,
            "intake": intake,
            "fraud_assessment": fraud_assessment,
            "settlement": settlement,
        }

    # Step 4: Payment Processing
    payment_request = f"""PAYMENT PROCESSING REQUEST

CLAIM NUMBER: {intake.claim_number}
CUSTOMER: {customer_name}
POLICY NUMBER: {claim_data['policy_number']}

SETTLEMENT:
- Decision: {settlement.decision}
- Amount: {settlement.settlement_amount}
- Payment Method: {settlement.payment_method}

Please process the payment to the customer.
"""

    payment = await billing_payment_foundry(payment_request)

    # Step 5: Save results
    print(f"\n💾 Saving claim results...")
    output_dir = Path(__file__).parent / "frontier_insurance" / "output"
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"claim_foundry_{timestamp}.md"

    report = f"""# Frontier Insurance - Claim Processing Report (AI Foundry)

**Processing Date**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Claim Number**: {intake.claim_number}  
**Customer**: {customer_name}  
**Policy**: {claim_data['policy_number']}  
**Status**: ✅ {settlement.decision}

---

## 📋 Claim Timeline

**Claims Intake**: Claim registered as {intake.claim_number}  
**Fraud Detection**: Risk score {fraud_assessment.fraud_risk_score} - {fraud_assessment.risk_level}  
**Claims Adjuster**: {settlement.decision} - {settlement.settlement_amount}  
**Billing**: Payment {payment.payment_id} processed

---

## 💰 Settlement Details

**Settlement Amount**: {settlement.settlement_amount}  
**Payment Method**: {settlement.payment_method}  
**Payment Status**: {payment.status}  
**Transaction ID**: {payment.payment_id}  
**Payment Date**: {payment.payment_date}

---

## 📊 Processing Summary

- ✅ FNOL Processed
- ✅ Fraud Check Passed
- ✅ Claim Reviewed
- ✅ Settlement Approved
- ✅ Payment Processed

**Claim processing completed successfully using AI Foundry agents!**

---

*Generated by Frontier Insurance AI Platform (AI Foundry)*
"""

    output_file.write_text(report, encoding="utf-8")

    # Update claims CSV with settlement
    claims_file_updated = Path(__file__).parent / "frontier_insurance" / "data" / "claims.csv"
    claims_list = []
    with open(claims_file_updated, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["claim_number"] == claim_data["claim_number"]:
                row["status"] = settlement.decision
                row["settled_amount"] = settlement.settlement_amount.replace("$", "").replace(",", "")
            claims_list.append(row)

    with open(claims_file_updated, "w", newline="", encoding="utf-8") as f:
        fieldnames = claims_list[0].keys()
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(claims_list)

    summary = f"""
{'='*80}
CLAIM PROCESSING COMPLETED (AI Foundry)
{'='*80}

Claim Number: {intake.claim_number}
Customer: {customer_name}
Settlement: {settlement.settlement_amount}
Payment: {payment.payment_id}

✅ Claim Processed
✅ Fraud Screened
✅ Settlement Approved
✅ Payment Completed

Report saved to: {output_file}
Claim updated in: {claims_file_updated}

{'='*80}
"""

    print(summary)

    return {
        "status": "APPROVED",
        "claim_number": intake.claim_number,
        "intake": intake,
        "fraud_assessment": fraud_assessment,
        "settlement": settlement,
        "payment": payment,
        "output_file": str(output_file),
    }


# ============================================================================
# Main Entry Point
# ============================================================================


async def main():
    """Run the claims processing workflow."""
    import sys

    claim_number = sys.argv[1] if len(sys.argv) > 1 else None
    result = await process_claim(claim_number)
    return result


if __name__ == "__main__":
    asyncio.run(main())
