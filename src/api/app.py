"""FastAPI application for Frontier Insurance AI Platform.

This API exposes the insurance workflows as RESTful endpoints
for integration with Copilot Studio and M365 Copilot.
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request

# Load environment variables from .env file
load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from azure.identity import (
    AzureCliCredential,
    AzureDeveloperCliCredential,
    ManagedIdentityCredential,
    ChainedTokenCredential
)

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.api.cosmos_client import get_cosmos_client
from src.api.foundry_client import FoundryAgentClient
from src.api.foundry_agents import (
    claims_intake_foundry,
    fraud_detection_foundry,
    claims_adjuster_foundry,
    billing_payment_foundry,
    quote_agent_foundry,
    underwriting_agent_foundry,
    pricing_agent_foundry,
    policy_admin_foundry,
    billing_agent_foundry,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# AI Foundry authentication
# ChainedTokenCredential tries credentials in order:
# 1. ManagedIdentityCredential (for Azure deployment)
# 2. AzureCliCredential (for local development with 'az login')
# 3. AzureDeveloperCliCredential (for local development with 'azd auth login')
ai_foundry_credential = ChainedTokenCredential(
    ManagedIdentityCredential(),
    AzureCliCredential(),
    AzureDeveloperCliCredential()
)

# Initialize FastAPI
app = FastAPI(
    title="Frontier Insurance AI Platform",
    description="AI-Agent Native Insurance Platform APIs",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Workflow Execution Helpers
# ============================================================================

async def execute_claims_workflow(
    workflow_id: str,
    description: str,
    policy_number: Optional[str] = None,
    customer_name: Optional[str] = None
) -> Dict[str, Any]:
    """Execute the claims workflow and track agent steps.
    
    Args:
        workflow_id: Unique workflow execution ID
        description: Claim description
        policy_number: Optional policy number
        customer_name: Optional customer name
        
    Returns:
        Dictionary with workflow results
    """
    cosmos = get_cosmos_client()
    step_number = 0
    workflow_result = {}
    
    try:
        # Import data models only
        from frontier_insurance.models import ClaimIntake, FraudAssessment, ClaimSettlement, PaymentConfirmation
        
        # Create AI Foundry client
        foundry_base_url = os.getenv("AI_FOUNDRY_BASE_URL")
        if not foundry_base_url:
            raise ValueError("AI_FOUNDRY_BASE_URL environment variable not set")
        
        foundry_client = FoundryAgentClient(foundry_base_url, ai_foundry_credential)
        
        # Prepare FNOL input
        fnol_input = f"""FIRST NOTICE OF LOSS (FNOL)

Policy Number: {policy_number or 'UNKNOWN'}
Customer: {customer_name or 'UNKNOWN'}
Description: {description}
Date of Loss: {datetime.utcnow().strftime('%Y-%m-%d')}
"""
        
        # Step 1: Claims Intake Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Claims Intake Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        intake_data = await claims_intake_foundry(fnol_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Claims Intake Agent",
            "agent_type": "intake",
            "input_summary": description[:200],
            "output_data": intake_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["intake"] = {
            "claim_number": intake_data.claim_number,
            "claim_type": intake_data.claim_type,
            "severity": intake_data.severity,
            "routing_decision": intake_data.routing_decision
        }
        
        # Step 2: Fraud Detection Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Fraud Detection Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        fraud_input = f"{fnol_input}\n\nClaim Number: {intake_data.claim_number}\nInitial Assessment: {intake_data.severity}"
        fraud_data = await fraud_detection_foundry(fraud_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Fraud Detection Agent",
            "agent_type": "fraud_detection",
            "input_summary": f"Claim {intake_data.claim_number}",
            "output_data": fraud_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["fraud"] = {
            "fraud_risk_score": fraud_data.fraud_risk_score,
            "risk_level": fraud_data.risk_level,
            "investigation_required": fraud_data.investigation_required
        }
        
        # Step 3: Claims Adjuster Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Claims Adjuster Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        adjuster_input = f"""{fnol_input}

Intake Assessment:
- Claim Number: {intake_data.claim_number}
- Type: {intake_data.claim_type}
- Severity: {intake_data.severity}

Fraud Assessment:
- Risk Score: {fraud_data.fraud_risk_score}
- Risk Level: {fraud_data.risk_level}
"""
        
        settlement_data = await claims_adjuster_foundry(adjuster_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Claims Adjuster Agent",
            "agent_type": "adjudication",
            "input_summary": f"Review claim {intake_data.claim_number}",
            "output_data": settlement_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["settlement"] = {
            "decision": settlement_data.decision,
            "settlement_amount": settlement_data.settlement_amount,
            "payment_method": settlement_data.payment_method
        }
        
        # Step 4: Billing & Payment Agent (if approved)
        if settlement_data.decision in ["APPROVE", "PARTIAL_APPROVE"]:
            step_number += 1
            logger.info(f"[{workflow_id}] Step {step_number}: Billing & Payment Agent (AI Foundry)")
            step_start = datetime.utcnow()
            
            payment_input = f"""PAYMENT REQUEST

Claim Number: {intake_data.claim_number}
Customer: {customer_name or 'UNKNOWN'}
Settlement Amount: {settlement_data.settlement_amount}
Payment Method: {settlement_data.payment_method}
"""
            
            payment_data = await billing_payment_foundry(payment_input, foundry_client)
            
            await cosmos.create_workflow_step({
                "execution_id": workflow_id,
                "step_number": step_number,
                "agent_name": "Billing & Payment Agent",
                "agent_type": "payment",
                "input_summary": f"Payment for {intake_data.claim_number}",
                "output_data": payment_data.model_dump(),
                "status": "completed",
                "started_at": step_start.isoformat(),
                "completed_at": datetime.utcnow().isoformat(),
                "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
            })
            
            workflow_result["payment"] = {
                "payment_id": payment_data.payment_id,
                "amount_paid": payment_data.amount_paid,
                "status": payment_data.status
            }
        
        workflow_result["status"] = "completed"
        workflow_result["total_steps"] = step_number
        
        return workflow_result
        
    except Exception as e:
        logger.error(f"Error in claims workflow execution: {str(e)}", exc_info=True)
        
        # Log failed step
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "ERROR",
            "agent_type": "error",
            "input_summary": description[:200],
            "output_data": {"error": str(e)},
            "status": "failed",
            "started_at": datetime.utcnow().isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": 0
        })
        
        raise


async def execute_quote_workflow(
    workflow_id: str,
    customer_info: Dict[str, Any],
    coverage_type: str,
    coverage_amount: Optional[float] = None
) -> Dict[str, Any]:
    """Execute the quote/new business workflow and track agent steps.
    
    Args:
        workflow_id: Unique workflow execution ID
        customer_info: Customer information
        coverage_type: Type of coverage requested
        coverage_amount: Optional coverage amount
        
    Returns:
        Dictionary with workflow results
    """
    cosmos = get_cosmos_client()
    step_number = 0
    workflow_result = {}
    
    try:
        # Import data models only
        from frontier_insurance.models import (
            Quote,
            FraudAssessment,
            UnderwritingDecision,
            PricingDecision,
            PolicyDocument,
            Invoice
        )
        
        # Create AI Foundry client
        foundry_base_url = os.getenv("AI_FOUNDRY_BASE_URL")
        if not foundry_base_url:
            raise ValueError("AI_FOUNDRY_BASE_URL environment variable not set")
        
        foundry_client = FoundryAgentClient(foundry_base_url, ai_foundry_credential)
        
        # Prepare quote request input
        quote_input = f"""NEW INSURANCE APPLICATION

Customer: {customer_info.get('name', 'Unknown')}
Age: {customer_info.get('age', 'Unknown')}
Coverage Type: {coverage_type}
Requested Coverage: ${coverage_amount or 100000:,.0f}
Credit Score: {customer_info.get('credit_score', 'Unknown')}
"""
        
        # Step 1: Quote Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Lead & Quote Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        quote_data = await quote_agent_foundry(quote_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Lead & Quote Agent",
            "agent_type": "quote",
            "input_summary": f"Quote for {customer_info.get('name', 'Unknown')}",
            "output_data": quote_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["quote"] = {
            "quote_id": quote_data.quote_id,
            "coverage_type": quote_data.coverage_type,
            "annual_premium": quote_data.annual_premium,
            "risk_classification": quote_data.risk_classification
        }
        
        # Check if quote was declined
        if quote_data.risk_classification == "Declined":
            workflow_result["status"] = "declined_at_quote"
            workflow_result["total_steps"] = step_number
            return workflow_result
        
        # Step 2: Fraud Detection Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Fraud Detection Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        fraud_input = f"{quote_input}\n\nQuote: {quote_data.coverage_type} - {quote_data.annual_premium}"
        fraud_data = await fraud_detection_foundry(fraud_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Fraud Detection Agent",
            "agent_type": "fraud_detection",
            "input_summary": f"Application for {customer_info.get('name')}",
            "output_data": fraud_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["fraud_assessment"] = {
            "fraud_risk_score": fraud_data.fraud_risk_score,
            "risk_level": fraud_data.risk_level
        }
        
        # Check fraud score
        if fraud_data.fraud_risk_score >= 80:
            workflow_result["status"] = "declined_fraud"
            workflow_result["total_steps"] = step_number
            return workflow_result
        
        # Step 3: Underwriting Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Underwriting Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        underwriting_input = f"""{quote_input}

Quote Details:
- Coverage: {quote_data.coverage_type}
- Amount: {quote_data.coverage_amount}
- Premium: {quote_data.annual_premium}

Fraud Assessment:
- Risk Score: {fraud_data.fraud_risk_score}
- Level: {fraud_data.risk_level}
"""
        
        underwriting_data = await underwriting_agent_foundry(underwriting_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Underwriting Agent",
            "agent_type": "underwriting",
            "input_summary": f"Underwrite {customer_info.get('name')}",
            "output_data": underwriting_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["underwriting"] = {
            "decision": underwriting_data.decision,
            "risk_tier": underwriting_data.risk_tier,
            "risk_score": underwriting_data.risk_score
        }
        
        # Check underwriting decision
        if underwriting_data.decision != "APPROVE":
            workflow_result["status"] = f"declined_underwriting_{underwriting_data.decision.lower()}"
            workflow_result["total_steps"] = step_number
            return workflow_result
        
        # Step 4: Pricing Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Pricing Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        pricing_input = f"""PRICING REQUEST

Customer: {customer_info.get('name')}
Quote Premium: {quote_data.annual_premium}
Risk Tier: {underwriting_data.risk_tier}
Coverage: {quote_data.coverage_type}
"""
        
        pricing_data = await pricing_agent_foundry(pricing_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Pricing Agent",
            "agent_type": "pricing",
            "input_summary": f"Price for {customer_info.get('name')}",
            "output_data": pricing_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["pricing"] = {
            "base_premium": pricing_data.base_premium,
            "final_annual_premium": pricing_data.final_annual_premium,
            "discount_percentage": pricing_data.total_discount_percentage
        }
        
        # Step 5: Policy Admin Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Policy Admin Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        policy_input = f"""POLICY ISSUANCE REQUEST

Customer: {customer_info.get('name')}
Coverage: {quote_data.coverage_type}
Amount: {quote_data.coverage_amount}
Premium: {pricing_data.final_annual_premium}
Effective: {datetime.utcnow().strftime('%Y-%m-%d')}
"""
        
        policy_data = await policy_admin_foundry(policy_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Policy Admin Agent",
            "agent_type": "policy_admin",
            "input_summary": f"Issue policy for {customer_info.get('name')}",
            "output_data": policy_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["policy"] = {
            "policy_number": policy_data.policy_number,
            "effective_date": policy_data.effective_date,
            "expiration_date": policy_data.expiration_date
        }
        
        # Step 6: Billing Agent
        step_number += 1
        logger.info(f"[{workflow_id}] Step {step_number}: Billing Agent (AI Foundry)")
        step_start = datetime.utcnow()
        
        billing_input = f"""Generate invoice:

Policy Number: {policy_data.policy_number}
Customer: {customer_info.get('name')}
Annual Premium: {pricing_data.final_annual_premium}
"""
        
        invoice_data = await billing_agent_foundry(billing_input, foundry_client)
        
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "Billing Agent",
            "agent_type": "billing",
            "input_summary": f"Invoice for {policy_data.policy_number}",
            "output_data": invoice_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        workflow_result["invoice"] = {
            "invoice_number": invoice_data.invoice_number,
            "amount_due": invoice_data.amount_due,
            "due_date": invoice_data.due_date
        }
        
        workflow_result["status"] = "completed"
        workflow_result["total_steps"] = step_number
        
        return workflow_result
        
    except Exception as e:
        logger.error(f"Error in quote workflow execution: {str(e)}", exc_info=True)
        
        # Log failed step
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": step_number,
            "agent_name": "ERROR",
            "agent_type": "error",
            "input_summary": f"Quote for {customer_info.get('name', 'Unknown')}",
            "output_data": {"error": str(e)},
            "status": "failed",
            "started_at": datetime.utcnow().isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": 0
        })
        
        raise


# ============================================================================
# Request/Response Models
# ============================================================================

class ClaimRequest(BaseModel):
    """Request model for claims processing."""
    description: str = Field(..., description="Description of the claim/loss")
    policy_number: Optional[str] = Field(None, description="Policy number if known")
    customer_name: Optional[str] = Field(None, description="Customer name if known")
    estimated_amount: Optional[float] = Field(None, description="Estimated loss amount")


class QuoteRequest(BaseModel):
    """Request model for insurance quote."""
    customer_info: Dict[str, Any] = Field(..., description="Customer information")
    coverage_type: str = Field(..., description="Type of coverage requested")
    coverage_amount: Optional[float] = Field(None, description="Desired coverage amount")


class WorkflowResponse(BaseModel):
    """Standard response from workflow execution."""
    workflow_id: str = Field(..., description="Unique workflow execution ID")
    status: str = Field(..., description="Workflow status")
    result: Optional[Dict[str, Any]] = Field(None, description="Workflow result data")
    message: str = Field(..., description="Human-readable message")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# ============================================================================
# Health & Info Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Frontier Insurance AI Platform",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "docs": "/api/docs",
            "claims": "/api/claims/process",
            "quotes": "/api/quotes/generate"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for load balancers."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": os.getenv("ENVIRONMENT", "development")
    }


# ============================================================================
# Claims Processing Endpoints
# ============================================================================

@app.post("/api/claims/process", response_model=WorkflowResponse)
async def process_claim(request: ClaimRequest):
    """Process an insurance claim through the AI workflow.
    
    This endpoint accepts a claim description and processes it through:
    1. Claims intake and validation
    2. Fraud detection screening
    3. Claims adjudication
    4. Payment processing (if approved)
    
    Args:
        request: ClaimRequest with claim details
        
    Returns:
        WorkflowResponse with claim processing results
    """
    try:
        logger.info(f"Processing claim: {request.description[:100]}...")
        
        # Generate workflow ID
        workflow_id = f"CLM-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Prepare claim data for storage
        claim_data = {
            "id": workflow_id,
            "claim_number": workflow_id,
            "policy_id": request.policy_number or "UNKNOWN",
            "policy_number": request.policy_number,
            "customer_name": request.customer_name,
            "description": request.description,
            "estimated_amount": request.estimated_amount,
            "status": "processing",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Create workflow execution record
        workflow_execution = {
            "id": workflow_id,
            "workflow_id": workflow_id,
            "workflow_name": "claims_processing",
            "workflow_type": "claim",
            "status": "initiated",
            "input_data": claim_data,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Save initial records to Cosmos DB
        cosmos = get_cosmos_client()
        await cosmos.create_claim(claim_data)
        await cosmos.create_workflow_execution(workflow_execution)
        
        logger.info(f"Claim {workflow_id} saved to Cosmos DB")
        
        # Execute claims workflow with agent tracking
        workflow_result = await execute_claims_workflow(
            workflow_id=workflow_id,
            description=request.description,
            policy_number=request.policy_number,
            customer_name=request.customer_name
        )
        
        # Update claim with final result
        await cosmos.update_claim(workflow_id, {
            "status": workflow_result.get("status", "completed"),
            "decision": workflow_result.get("decision"),
            "settlement_amount": workflow_result.get("settlement_amount"),
            "fraud_score": workflow_result.get("fraud_score"),
            "result": workflow_result,
            "updated_at": datetime.utcnow().isoformat()
        })
        
        # Update workflow execution
        await cosmos.update_workflow_execution(workflow_id, {
            "status": "completed",
            "output_data": workflow_result,
            "completed_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        })
        
        return WorkflowResponse(
            workflow_id=workflow_id,
            status="completed",
            message=f"Claim processed: {workflow_result.get('decision', 'PROCESSED')}",
            result=workflow_result
        )
        
    except Exception as e:
        logger.error(f"Error processing claim: {str(e)}", exc_info=True)
        
        # Update workflow execution as failed
        try:
            cosmos = get_cosmos_client()
            await cosmos.update_workflow_execution(workflow_id, {
                "status": "failed",
                "error": str(e),
                "updated_at": datetime.utcnow().isoformat()
            })
        except:
            pass
        
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/claims/{claim_id}")
async def get_claim_status(claim_id: str):
    """Get the status of a claim by ID.
    
    Args:
        claim_id: The claim number/ID
        
    Returns:
        Claim status information
    """
    try:
        logger.info(f"Retrieving claim: {claim_id}")
        
        # Get claim from Cosmos DB
        cosmos = get_cosmos_client()
        claim = await cosmos.get_claim(claim_id)
        
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim not found: {claim_id}")
        
        # Return claim data
        return {
            "claim_id": claim_id,
            "claim_number": claim.get("claim_number"),
            "policy_number": claim.get("policy_number"),
            "customer_name": claim.get("customer_name"),
            "description": claim.get("description"),
            "estimated_amount": claim.get("estimated_amount"),
            "status": claim.get("status"),
            "created_at": claim.get("created_at"),
            "updated_at": claim.get("updated_at"),
            "result": claim.get("result")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving claim {claim_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Workflow Execution History Endpoints
# ============================================================================

@app.get("/api/workflows/{workflow_id}")
async def get_workflow_execution(workflow_id: str):
    """Get workflow execution details by ID.
    
    Args:
        workflow_id: The workflow execution ID (e.g., CLM-20231118120000)
        
    Returns:
        Workflow execution information
    """
    try:
        logger.info(f"Retrieving workflow execution: {workflow_id}")
        
        cosmos = get_cosmos_client()
        workflow_exec = await cosmos.get_workflow_execution(workflow_id)
        
        if not workflow_exec:
            raise HTTPException(status_code=404, detail=f"Workflow execution not found: {workflow_id}")
        
        return {
            "workflow_id": workflow_id,
            "workflow_name": workflow_exec.get("workflow_name"),
            "workflow_type": workflow_exec.get("workflow_type"),
            "status": workflow_exec.get("status"),
            "input_data": workflow_exec.get("input_data"),
            "output_data": workflow_exec.get("output_data"),
            "created_at": workflow_exec.get("created_at"),
            "updated_at": workflow_exec.get("updated_at"),
            "completed_at": workflow_exec.get("completed_at"),
            "error": workflow_exec.get("error")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving workflow {workflow_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}/steps")
async def get_workflow_steps(workflow_id: str):
    """Get all agent execution steps for a workflow.
    
    This endpoint returns the detailed step-by-step execution history,
    showing which agents ran, their inputs/outputs, and execution times.
    
    Args:
        workflow_id: The workflow execution ID (e.g., CLM-20231118120000)
        
    Returns:
        List of workflow steps with agent execution details
    """
    try:
        logger.info(f"Retrieving workflow steps for: {workflow_id}")
        
        cosmos = get_cosmos_client()
        
        # First verify the workflow exists
        workflow_exec = await cosmos.get_workflow_execution(workflow_id)
        if not workflow_exec:
            raise HTTPException(status_code=404, detail=f"Workflow execution not found: {workflow_id}")
        
        # Get all steps for this execution
        steps = await cosmos.list_workflow_steps(workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "workflow_name": workflow_exec.get("workflow_name"),
            "workflow_type": workflow_exec.get("workflow_type"),
            "status": workflow_exec.get("status"),
            "total_steps": len(steps),
            "steps": [
                {
                    "step_number": step.get("step_number"),
                    "agent_name": step.get("agent_name"),
                    "agent_type": step.get("agent_type"),
                    "status": step.get("status"),
                    "input_summary": step.get("input_summary"),
                    "output_data": step.get("output_data"),
                    "started_at": step.get("started_at"),
                    "completed_at": step.get("completed_at"),
                    "duration_ms": step.get("duration_ms")
                }
                for step in steps
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving workflow steps for {workflow_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Quote/New Business Endpoints
# ============================================================================

@app.post("/api/quotes/generate", response_model=WorkflowResponse)
async def generate_quote(request: QuoteRequest):
    """Generate an insurance quote through the AI workflow.
    
    This endpoint accepts customer information and generates a quote through:
    1. Customer information validation
    2. Risk assessment
    3. Pricing calculation
    4. Quote generation
    
    Args:
        request: QuoteRequest with customer and coverage details
        
    Returns:
        WorkflowResponse with quote details
    """
    try:
        logger.info(f"Generating quote for coverage type: {request.coverage_type}")
        
        # Generate workflow ID
        workflow_id = f"QTE-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Prepare quote/policy data for storage
        quote_data = {
            "id": workflow_id,
            "quote_id": workflow_id,
            "policy_number": workflow_id,
            "customer_id": request.customer_info.get("name", "UNKNOWN"),
            "customer_info": request.customer_info,
            "coverage_type": request.coverage_type,
            "coverage_amount": request.coverage_amount,
            "status": "pending_review",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Create workflow execution record
        workflow_execution = {
            "id": workflow_id,
            "workflow_id": workflow_id,
            "workflow_name": "quote_generation",
            "workflow_type": "quote",
            "status": "initiated",
            "input_data": quote_data,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Save initial records to Cosmos DB
        cosmos = get_cosmos_client()
        await cosmos.create_policy(quote_data)
        await cosmos.create_workflow_execution(workflow_execution)
        
        logger.info(f"Quote {workflow_id} saved to Cosmos DB")
        
        # Execute new business workflow with agent tracking
        workflow_result = await execute_quote_workflow(
            workflow_id=workflow_id,
            customer_info=request.customer_info,
            coverage_type=request.coverage_type,
            coverage_amount=request.coverage_amount
        )
        
        # Update policy with final result
        # Note: Using update_claim method as temporary workaround - should add update_policy method
        try:
            policy_container = cosmos.policies
            query = "SELECT * FROM c WHERE c.id = @policy_id"
            parameters = [{"name": "@policy_id", "value": workflow_id}]
            items = list(policy_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            if items:
                existing = items[0]
                existing.update({
                    "status": workflow_result.get("status", "completed"),
                    "decision": workflow_result.get("decision"),
                    "annual_premium": workflow_result.get("annual_premium"),
                    "policy_number": workflow_result.get("policy_number"),
                    "result": workflow_result,
                    "updated_at": datetime.utcnow().isoformat()
                })
                policy_container.replace_item(item=existing["id"], body=existing)
        except Exception as e:
            logger.warning(f"Could not update policy: {str(e)}")
        
        # Update workflow execution
        await cosmos.update_workflow_execution(workflow_id, {
            "status": "completed",
            "output_data": workflow_result,
            "completed_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        })
        
        return WorkflowResponse(
            workflow_id=workflow_id,
            status="completed",
            message=f"Quote generated: {workflow_result.get('decision', 'COMPLETED')}",
            result=workflow_result
        )
        
    except Exception as e:
        logger.error(f"Error generating quote: {str(e)}", exc_info=True)
        
        # Update workflow execution as failed
        try:
            cosmos = get_cosmos_client()
            await cosmos.update_workflow_execution(workflow_id, {
                "status": "failed",
                "error": str(e),
                "updated_at": datetime.utcnow().isoformat()
            })
        except:
            pass
        
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Copilot Studio Integration Endpoints
# ============================================================================

@app.post("/api/copilot/action")
async def copilot_action(request: Request):
    """Generic endpoint for Copilot Studio actions.
    
    This endpoint accepts Power Virtual Agents / Copilot Studio
    action requests and routes them to appropriate workflows.
    """
    try:
        body = await request.json()
        action_type = body.get("action", "")
        
        if action_type == "process_claim":
            claim_request = ClaimRequest(**body.get("parameters", {}))
            return await process_claim(claim_request)
        elif action_type == "generate_quote":
            quote_request = QuoteRequest(**body.get("parameters", {}))
            return await generate_quote(quote_request)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown action: {action_type}")
            
    except Exception as e:
        logger.error(f"Error handling Copilot action: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc) if os.getenv("ENVIRONMENT") == "development" else "An error occurred"
        }
    )


# ============================================================================
# Startup/Shutdown Events
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Application startup tasks."""
    logger.info("Starting Frontier Insurance AI Platform API")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    logger.info(f"Key Vault: {os.getenv('AZURE_KEY_VAULT_NAME', 'not configured')}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks."""
    logger.info("Shutting down Frontier Insurance AI Platform API")


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=os.getenv("ENVIRONMENT") == "development",
        log_level="info"
    )
