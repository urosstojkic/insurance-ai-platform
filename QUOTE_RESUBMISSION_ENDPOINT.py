# Additional endpoint to add to app.py after the generate_quote endpoint

@app.patch("/api/quotes/{workflow_id}/provide-info")
async def provide_additional_quote_info(workflow_id: str, additional_data: Dict[str, Any]):
    """Provide additional information for a REFER quote decision.
    
    When underwriting returns REFER with required additional information,
    customers can use this endpoint to provide the missing data and rerun
    the underwriting and pricing steps.
    
    Args:
        workflow_id: The quote workflow ID
        additional_data: Dictionary with additional customer information
        
    Returns:
        Updated workflow with new underwriting decision
    """
    try:
        logger.info(f"Providing additional info for quote: {workflow_id}")
        
        cosmos = get_cosmos_client()
        
        # Get existing workflow
        workflow = await cosmos.get_workflow_execution(workflow_id)
        if not workflow:
            raise HTTPException(status_code=404, detail="Quote not found")
        
        # Check if workflow is in pending_additional_info state
        if workflow.get("status") != "completed":
            raise HTTPException(
                status_code=400,
                detail="Can only provide additional info for pending quotes"
            )
        
        output_data = workflow.get("output_data", {})
        if output_data.get("status") != "pending_additional_info":
            raise HTTPException(
                status_code=400,
                detail="Quote is not waiting for additional information"
            )
        
        # Merge additional data into customer_info
        input_data = workflow.get("input_data", {})
        customer_info = input_data.get("customer_info", {})
        customer_info.update(additional_data)
        
        # Re-execute workflow starting from underwriting
        logger.info(f"Re-running underwriting with additional info for {workflow_id}")
        
        # Create AI Foundry client
        from frontier_insurance.models import UnderwritingDecision, PricingDecision
        foundry_base_url = os.getenv("AI_FOUNDRY_BASE_URL")
        if not foundry_base_url:
            raise ValueError("AI_FOUNDRY_BASE_URL environment variable not set")
        
        foundry_client = FoundryAgentClient(foundry_base_url, ai_foundry_credential)
        
        # Get fraud assessment from previous workflow
        fraud_data = output_data.get("fraud_assessment", {})
        
        # Re-run underwriting with updated info
        underwriting_input = f"""NEW INSURANCE APPLICATION (RESUBMISSION)

Customer: {customer_info.get('name', 'Unknown')}
Age: {customer_info.get('age', 'Unknown')}
Coverage Type: {input_data.get('coverage_type')}
Requested Coverage: ${input_data.get('coverage_amount', 100000):,.0f}

Updated Information:
{chr(10).join(f'- {k}: {v}' for k, v in additional_data.items())}

Fraud Assessment:
- Risk Score: {fraud_data.get('fraud_risk_score', 0)}
- Level: {fraud_data.get('risk_level', 'Unknown')}
"""
        
        step_start = datetime.utcnow()
        underwriting_data = await underwriting_agent_foundry(underwriting_input, foundry_client)
        
        # Get current step number
        steps = await cosmos.list_workflow_steps(workflow_id)
        next_step_number = len(steps) + 1
        
        # Log new underwriting step
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": next_step_number,
            "agent_name": "Underwriting Agent (Resubmission)",
            "agent_type": "underwriting",
            "input_summary": f"Resubmit with additional info",
            "output_data": underwriting_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        # Update workflow output
        output_data["underwriting"] = {
            "decision": underwriting_data.decision,
            "risk_tier": underwriting_data.risk_tier,
            "risk_score": underwriting_data.risk_score,
            "risk_factors": underwriting_data.risk_factors,
            "conditions": underwriting_data.conditions,
            "rationale": underwriting_data.rationale,
            "additional_info_required": underwriting_data.additional_info_required,
            "required_fields": underwriting_data.required_fields,
            "field_descriptions": underwriting_data.field_descriptions
        }
        
        # Check new decision
        if underwriting_data.decision == "DECLINE":
            output_data["status"] = "declined_underwriting"
        elif underwriting_data.decision == "REFER":
            output_data["status"] = "pending_additional_info"
        elif underwriting_data.decision == "APPROVE":
            # Continue to pricing
            output_data["status"] = "approved"
            
            # Run pricing agent
            next_step_number += 1
            step_start = datetime.utcnow()
            
            quote_data = output_data.get("quote", {})
            pricing_input = f"""PRICING REQUEST

Customer: {customer_info.get('name')}
Quote Premium: {quote_data.get('annual_premium', '$0')}
Risk Tier: {underwriting_data.risk_tier}
Coverage: {input_data.get('coverage_type')}
"""
            
            pricing_data = await pricing_agent_foundry(pricing_input, foundry_client)
            
            await cosmos.create_workflow_step({
                "execution_id": workflow_id,
                "step_number": next_step_number,
                "agent_name": "Pricing Agent",
                "agent_type": "pricing",
                "input_summary": f"Price for {customer_info.get('name')}",
                "output_data": pricing_data.model_dump(),
                "status": "completed",
                "started_at": step_start.isoformat(),
                "completed_at": datetime.utcnow().isoformat(),
                "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
            })
            
            output_data["pricing"] = {
                "base_premium": pricing_data.base_premium,
                "final_annual_premium": pricing_data.final_annual_premium,
                "discount_percentage": pricing_data.total_discount_percentage
            }
            
            # Continue with policy and billing...
            output_data["status"] = "completed"
        
        # Update workflow execution
        await cosmos.update_workflow_execution(workflow_id, {
            "output_data": output_data,
            "updated_at": datetime.utcnow().isoformat()
        })
        
        # Update input data with additional info
        input_data["customer_info"] = customer_info
        await cosmos.update_workflow_execution(workflow_id, {
            "input_data": input_data
        })
        
        return {
            "workflow_id": workflow_id,
            "status": output_data.get("status"),
            "underwriting": output_data.get("underwriting"),
            "message": "Additional information processed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error providing additional quote info: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/claims/{claim_id}/provide-info")
async def provide_additional_claim_info(claim_id: str, additional_data: Dict[str, Any]):
    """Provide additional information for a claim needing more details.
    
    When a claim settlement requires more information from the customer,
    they can use this endpoint to provide the missing data.
    
    Args:
        claim_id: The claim workflow ID
        additional_data: Dictionary with additional claim information
        
    Returns:
        Updated claim with new assessment
    """
    try:
        logger.info(f"Providing additional info for claim: {claim_id}")
        
        cosmos = get_cosmos_client()
        
        # Get existing workflow
        workflow = await cosmos.get_workflow_execution(claim_id)
        if not workflow:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        output_data = workflow.get("output_data", {})
        settlement = output_data.get("settlement", {})
        
        # Check if claim needs more info
        if settlement.get("decision") != "MORE_INFO_REQUIRED":
            raise HTTPException(
                status_code=400,
                detail="Claim is not waiting for additional information"
            )
        
        # Re-run claims adjuster with additional information
        logger.info(f"Re-running claims adjuster with additional info for {claim_id}")
        
        foundry_base_url = os.getenv("AI_FOUNDRY_BASE_URL")
        if not foundry_base_url:
            raise ValueError("AI_FOUNDRY_BASE_URL environment variable not set")
        
        foundry_client = FoundryAgentClient(foundry_base_url, ai_foundry_credential)
        
        # Build input with original claim + additional info
        input_data = workflow.get("input_data", {})
        intake_data = output_data.get("intake", {})
        fraud_data = output_data.get("fraud", {})
        
        adjuster_input = f"""FIRST NOTICE OF LOSS (RESUBMISSION)

Claim Number: {intake_data.get('claim_number', claim_id)}
Original Description: {input_data.get('description', '')}

Additional Information Provided:
{chr(10).join(f'- {k}: {v}' for k, v in additional_data.items())}

Intake Assessment:
- Type: {intake_data.get('claim_type', 'Unknown')}
- Severity: {intake_data.get('severity', 'Unknown')}

Fraud Assessment:
- Risk Score: {fraud_data.get('fraud_risk_score', 0)}
- Risk Level: {fraud_data.get('risk_level', 'Unknown')}
"""
        
        step_start = datetime.utcnow()
        settlement_data = await claims_adjuster_foundry(adjuster_input, foundry_client)
        
        # Get current step number
        steps = await cosmos.list_workflow_steps(claim_id)
        next_step_number = len(steps) + 1
        
        # Log new adjuster step
        await cosmos.create_workflow_step({
            "execution_id": claim_id,
            "step_number": next_step_number,
            "agent_name": "Claims Adjuster Agent (Resubmission)",
            "agent_type": "adjudication",
            "input_summary": f"Review claim with additional info",
            "output_data": settlement_data.model_dump(),
            "status": "completed",
            "started_at": step_start.isoformat(),
            "completed_at": datetime.utcnow().isoformat(),
            "duration_ms": int((datetime.utcnow() - step_start).total_seconds() * 1000)
        })
        
        # Update output data
        output_data["settlement"] = {
            "decision": settlement_data.decision,
            "settlement_amount": settlement_data.settlement_amount,
            "payment_method": settlement_data.payment_method,
            "additional_info_required": settlement_data.additional_info_required,
            "required_information": settlement_data.required_information,
            "clarifying_questions": settlement_data.clarifying_questions
        }
        
        # If approved, proceed with payment
        if settlement_data.decision in ["APPROVE", "PARTIAL_APPROVE"]:
            output_data["status"] = "completed"
            # Could trigger payment workflow here
        else:
            output_data["status"] = settlement_data.decision.lower()
        
        # Update workflow execution
        await cosmos.update_workflow_execution(claim_id, {
            "output_data": output_data,
            "updated_at": datetime.utcnow().isoformat()
        })
        
        # Update claim record
        await cosmos.update_claim(claim_id, {
            "status": output_data.get("status"),
            "decision": settlement_data.decision,
            "settlement_amount": settlement_data.settlement_amount,
            "updated_at": datetime.utcnow().isoformat()
        })
        
        return {
            "claim_id": claim_id,
            "status": output_data.get("status"),
            "settlement": output_data.get("settlement"),
            "message": "Additional information processed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error providing additional claim info: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
