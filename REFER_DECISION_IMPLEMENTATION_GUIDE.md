# REFER Decision Handling Implementation Guide

## Overview

This guide explains how to implement support for REFER decisions and edge cases where the underwriting agent (using GPT-5.1 with knowledge base) needs additional information from customers. This applies to both:
1. **Quote Generation (New Business)** - when underwriting returns REFER
2. **Claims Processing (FNOL)** - when adjuster needs more details

## Problem Statement

Your underwriting agent (frontier-underwriting with GPT-5.1 + Frontier Insurance Underwriting Guidelines PDF) is returning REFER decisions when critical information is missing. Example response:

```json
{
  "decision": "REFER",
  "risk_tier": "Medium",
  "risk_score": 40,
  "conditions": [
    "Obtain credit score or at least credit band (e.g., excellent/average/poor).",
    "Provide driving history: years licensed, prior at-fault accidents..."
  ],
  "rationale": "According to Frontier's Auto guidelines, underwriting must consider credit score..."
}
```

**Issues:**
- ❌ 30-second timeout (30000ms) - GPT-5.1 with knowledge retrieval is slower
- ❌ 500 errors on second attempt
- ❌ No UI to collect additional information
- ❌ No API endpoint to resubmit with more data

## Solution Architecture

### 1. Timeout Configuration

**Backend Timeout (FastAPI/Uvicorn):**

Add to `src/api/app.py`:
```python
# Increase timeout for AI Foundry agents (GPT-5.1 with knowledge retrieval)
AGENT_TIMEOUT_SECONDS = 120  # 2 minutes for knowledge-based agents

# In workflow execution, add timeout handling
from asyncio import TimeoutError, wait_for

try:
    underwriting_data = await wait_for(
        underwriting_agent_foundry(underwriting_input, foundry_client),
        timeout=AGENT_TIMEOUT_SECONDS
    )
except TimeoutError:
    logger.error(f"Underwriting agent timeout after {AGENT_TIMEOUT_SECONDS}s")
    raise HTTPException(
        status_code=504,
        detail=f"Underwriting analysis taking longer than expected. Please try again."
    )
```

**Frontend Timeout (Axios):**

Update `customer-portal/src/services/api.service.ts`:
```typescript
const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 120000, // 2 minutes for AI agents
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor for longer timeout on specific endpoints
apiClient.interceptors.request.use((config) => {
  if (config.url?.includes('/quotes/generate') || config.url?.includes('/claims/process')) {
    config.timeout = 180000; // 3 minutes for workflow execution
  }
  return config;
});
```

### 2. Backend Changes

#### A. Update Pydantic Models

**File:** `frontier_insurance/models.py`

```python
class UnderwritingDecision(BaseModel):
    """Underwriting assessment and decision."""

    decision: Literal["APPROVE", "DECLINE", "REFER"]
    risk_tier: Literal["Low", "Medium", "High", "Unacceptable"]
    risk_score: int = Field(ge=0, le=100)
    risk_factors: list[str]
    conditions: list[str]
    rationale: str
    loss_ratio_prediction: str
    recommended_action: str
    # NEW: Fields for REFER decisions requiring additional information
    additional_info_required: bool = Field(default=False)
    required_fields: list[str] = Field(default_factory=list)  # e.g., ["credit_score", "driving_history"]
    field_descriptions: dict[str, str] = Field(default_factory=dict)  # Field name -> User-friendly description


class ClaimSettlement(BaseModel):
    """Final claim settlement decision."""

    decision: Literal["APPROVE", "PARTIAL_APPROVE", "DENY", "INVESTIGATE", "MORE_INFO_REQUIRED"]
    settlement_amount: str
    # NEW: Fields for claims requiring additional information
    additional_info_required: bool = Field(default=False)
    required_information: list[str] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(default_factory=list)
```

#### B. Update Workflow to Handle REFER

**File:** `src/api/app.py` - Modify `execute_quote_workflow` function

```python
# After Step 3: Underwriting Agent
workflow_result["underwriting"] = {
    "decision": underwriting_data.decision,
    "risk_tier": underwriting_data.risk_tier,
    "risk_score": underwriting_data.risk_score,
    "risk_factors": underwriting_data.risk_factors,
    "conditions": underwriting_data.conditions,
    "rationale": underwriting_data.rationale,
    # NEW: Include additional info fields
    "additional_info_required": underwriting_data.additional_info_required,
    "required_fields": underwriting_data.required_fields,
    "field_descriptions": underwriting_data.field_descriptions
}

# Check underwriting decision
if underwriting_data.decision == "DECLINE":
    workflow_result["status"] = "declined_underwriting"
    workflow_result["total_steps"] = step_number
    return workflow_result
elif underwriting_data.decision == "REFER":
    # NEW: Mark as pending additional information
    workflow_result["status"] = "pending_additional_info"
    workflow_result["total_steps"] = step_number
    # Don't proceed to pricing - wait for customer to provide info
    return workflow_result
# If APPROVE, continue to pricing...
```

#### C. Add Resubmission Endpoints

**File:** `src/api/app.py` - Add after `generate_quote` endpoint

```python
@app.patch("/api/quotes/{workflow_id}/provide-info")
async def provide_additional_quote_info(workflow_id: str, additional_data: Dict[str, Any]):
    """Provide additional information for a REFER quote decision.
    
    When underwriting returns REFER with required additional information,
    customers can use this endpoint to provide the missing data and rerun
    the underwriting and pricing steps.
    
    Args:
        workflow_id: The quote workflow ID (e.g., QTE-20251128120000)
        additional_data: Dictionary with additional customer information
            Example: {
                "credit_score": 720,
                "driving_history": "10 years licensed, no accidents",
                "vehicle_details": "2020 Honda Civic, personal use, garage parking"
            }
        
    Returns:
        Updated workflow with new underwriting decision
        
    Example:
        PATCH /api/quotes/QTE-20251128120000/provide-info
        {
            "credit_score": 720,
            "years_licensed": 10,
            "prior_accidents": 0,
            "vehicle_make_model": "2020 Honda Civic",
            "annual_mileage": 12000,
            "primary_use": "personal",
            "parking": "garage"
        }
    """
    try:
        logger.info(f"Providing additional info for quote: {workflow_id}")
        
        cosmos = get_cosmos_client()
        
        # Get existing workflow
        workflow = await cosmos.get_workflow_execution(workflow_id)
        if not workflow:
            raise HTTPException(status_code=404, detail="Quote not found")
        
        # Check if workflow is in pending_additional_info state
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
        foundry_base_url = os.getenv("AI_FOUNDRY_BASE_URL")
        if not foundry_base_url:
            raise ValueError("AI_FOUNDRY_BASE_URL environment variable not set")
        
        foundry_client = FoundryAgentClient(foundry_base_url, ai_foundry_credential)
        
        # Get fraud assessment from previous workflow
        fraud_data = output_data.get("fraud_assessment", {})
        
        # Re-run underwriting with updated info
        underwriting_input = f"""NEW INSURANCE APPLICATION (RESUBMISSION WITH ADDITIONAL INFORMATION)

Customer: {customer_info.get('name', 'Unknown')}
Age: {customer_info.get('age', 'Unknown')}
Coverage Type: {input_data.get('coverage_type')}
Requested Coverage: ${input_data.get('coverage_amount', 100000):,.0f}

ADDITIONAL INFORMATION PROVIDED BY CUSTOMER:
{chr(10).join(f'- {k}: {v}' for k, v in additional_data.items())}

Previous Fraud Assessment:
- Risk Score: {fraud_data.get('fraud_risk_score', 0)}
- Level: {fraud_data.get('risk_level', 'Unknown')}

Please re-assess with the complete information now provided.
"""
        
        step_start = datetime.utcnow()
        underwriting_data = await wait_for(
            underwriting_agent_foundry(underwriting_input, foundry_client),
            timeout=AGENT_TIMEOUT_SECONDS
        )
        
        # Get current step number
        steps = await cosmos.list_workflow_steps(workflow_id)
        next_step_number = len(steps) + 1
        
        # Log new underwriting step
        await cosmos.create_workflow_step({
            "execution_id": workflow_id,
            "step_number": next_step_number,
            "agent_name": "Underwriting Agent (Resubmission)",
            "agent_type": "underwriting",
            "input_summary": f"Resubmit with additional info: {', '.join(additional_data.keys())}",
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
            # Still needs more info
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
Risk Score: {underwriting_data.risk_score}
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
            "pricing": output_data.get("pricing"),
            "message": "Additional information processed successfully"
        }
        
    except HTTPException:
        raise
    except TimeoutError:
        logger.error(f"Underwriting resubmission timeout for {workflow_id}")
        raise HTTPException(status_code=504, detail="Underwriting taking longer than expected")
    except Exception as e:
        logger.error(f"Error providing additional quote info: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/claims/{claim_id}/provide-info")
async def provide_additional_claim_info(claim_id: str, additional_data: Dict[str, Any]):
    """Provide additional information for a claim needing more details.
    
    Similar pattern for claims that need MORE_INFO_REQUIRED.
    """
    # Similar implementation to quote resubmission
    # Re-run claims adjuster with additional information
    pass
```

### 3. Frontend Changes

#### A. Update QuoteResultPage to Show REFER UI

**File:** `customer-portal/src/pages/QuoteResultPage.tsx`

Add state and form for additional information:

```typescript
export default function QuoteResultPage() {
  const { workflowId } = useParams<{ workflowId: string }>();
  const navigate = useNavigate();
  const [workflow, setWorkflow] = useState<WorkflowExecution | null>(null);
  const [steps, setSteps] = useState<WorkflowStep[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // NEW: State for handling REFER decisions
  const [isSubmittingAdditionalInfo, setIsSubmittingAdditionalInfo] = useState(false);
  const [additionalInfoError, setAdditionalInfoError] = useState<string | null>(null);
  const [additionalInfoData, setAdditionalInfoData] = useState<Record<string, any>>({});

  // Check if workflow needs additional information
  const isPendingAdditionalInfo = workflow?.output_data?.status === 'pending_additional_info';
  const underwriting = workflow?.output_data?.underwriting;
  const requiredFields = underwriting?.required_fields || [];
  const fieldDescriptions = underwriting?.field_descriptions || {};
  const conditions = underwriting?.conditions || [];

  const handleAdditionalInfoSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmittingAdditionalInfo(true);
    setAdditionalInfoError(null);

    try {
      const response = await apiClient.provideAdditionalQuoteInfo(
        workflowId!,
        additionalInfoData
      );

      // Refresh workflow data
      await loadWorkflowDetails();

      // Show success message
      alert('Additional information submitted successfully!');
    } catch (err: any) {
      setAdditionalInfoError(
        err.response?.data?.message || err.message || 'Failed to submit additional information'
      );
    } finally {
      setIsSubmittingAdditionalInfo(false);
    }
  };

  const handleFieldChange = (fieldName: string, value: any) => {
    setAdditionalInfoData(prev => ({
      ...prev,
      [fieldName]: value
    }));
  };

  // Render REFER UI if workflow is pending additional info
  if (isPendingAdditionalInfo && underwriting) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-yellow-50 to-orange-100 py-12 px-4">
        <div className="max-w-3xl mx-auto space-y-6">
          <div className="text-center">
            <AlertTriangle className="w-16 h-16 text-yellow-600 mx-auto mb-4" />
            <h1 className="text-4xl font-bold text-gray-900 mb-2">Additional Information Required</h1>
            <p className="text-muted-foreground">Workflow ID: {workflowId}</p>
          </div>

          {/* Underwriting Decision Summary */}
          <Card>
            <CardHeader>
              <CardTitle>Underwriting Assessment</CardTitle>
              <CardDescription>
                Our underwriting team needs additional information to complete your quote
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-muted-foreground">Decision</p>
                  <p className="font-semibold text-yellow-700">REFER</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Risk Tier</p>
                  <p className="font-semibold">{underwriting.risk_tier}</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Risk Score</p>
                  <p className="font-semibold">{underwriting.risk_score}/100</p>
                </div>
              </div>

              <div>
                <h4 className="font-semibold mb-2">Rationale:</h4>
                <p className="text-sm text-muted-foreground">{underwriting.rationale}</p>
              </div>

              {conditions.length > 0 && (
                <div>
                  <h4 className="font-semibold mb-2">Required Information:</h4>
                  <ul className="space-y-1">
                    {conditions.map((condition: string, idx: number) => (
                      <li key={idx} className="text-sm flex items-start gap-2">
                        <AlertTriangle className="w-4 h-4 text-yellow-600 mt-0.5 flex-shrink-0" />
                        <span>{condition}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Additional Information Form */}
          <Card>
            <CardHeader>
              <CardTitle>Provide Additional Information</CardTitle>
              <CardDescription>
                Please fill in the missing details to continue with your quote
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleAdditionalInfoSubmit} className="space-y-4">
                {/* Dynamic form fields based on required_fields */}
                {requiredFields.map((fieldName: string) => (
                  <div key={fieldName} className="space-y-2">
                    <Label htmlFor={fieldName}>
                      {fieldDescriptions[fieldName] || fieldName.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                    </Label>
                    <Input
                      id={fieldName}
                      name={fieldName}
                      value={additionalInfoData[fieldName] || ''}
                      onChange={(e) => handleFieldChange(fieldName, e.target.value)}
                      placeholder={`Enter ${fieldName.replace(/_/g, ' ')}`}
                      required
                    />
                  </div>
                ))}

                {/* Fallback: Free-form text area if no specific fields */}
                {requiredFields.length === 0 && (
                  <div className="space-y-2">
                    <Label htmlFor="additional_details">Additional Details</Label>
                    <Textarea
                      id="additional_details"
                      name="additional_details"
                      value={additionalInfoData.additional_details || ''}
                      onChange={(e) => handleFieldChange('additional_details', e.target.value)}
                      placeholder="Provide the requested information..."
                      rows={6}
                      required
                    />
                  </div>
                )}

                {additionalInfoError && (
                  <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-md">
                    {additionalInfoError}
                  </div>
                )}

                <div className="flex gap-4">
                  <Button
                    type="submit"
                    className="flex-1"
                    disabled={isSubmittingAdditionalInfo}
                  >
                    {isSubmittingAdditionalInfo ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Submitting...
                      </>
                    ) : (
                      'Submit Information'
                    )}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => navigate('/dashboard')}
                  >
                    Cancel
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  // ... rest of normal quote result rendering
}
```

#### B. Add API Service Methods

**File:** `customer-portal/src/services/api.service.ts`

```typescript
class ApiService {
  // ... existing methods

  async provideAdditionalQuoteInfo(
    workflowId: string,
    additionalData: Record<string, any>
  ): Promise<any> {
    const response = await apiClient.patch(
      `/api/quotes/${workflowId}/provide-info`,
      additionalData
    );
    return response.data;
  }

  async provideAdditionalClaimInfo(
    claimId: string,
    additionalData: Record<string, any>
  ): Promise<any> {
    const response = await apiClient.patch(
      `/api/claims/${claimId}/provide-info`,
      additionalData
    );
    return response.data;
  }
}
```

### 4. Agent Instructions Update

Your underwriting agent instructions should explicitly populate the new fields:

```
Output Requirements
For every application, respond with:

1. Product and key input facts (short summary).
2. Risk assessment by factor with short reasoning.
3. Risk score (0–100) and fraud score (0–100).
4. Predicted loss ratio band (Excellent / Good / Fair / Poor).
5. Decision: Approve / Decline / Refer.

IMPORTANT FOR REFER DECISIONS:
When decision is REFER, you MUST set:
- additional_info_required: true
- required_fields: ["credit_score", "driving_history", "vehicle_details", ...]
- field_descriptions: {
    "credit_score": "Credit score (300-850) or credit band (excellent/good/fair/poor)",
    "driving_history": "Years licensed, prior accidents (5 years), major violations",
    "vehicle_details": "Make/model/year, annual mileage, primary use, parking situation",
    ...
  }

This structured output allows the customer portal to collect exactly the information needed.
```

### 5. Testing the Flow

#### Test Case 1: Missing Credit Score

**Request:**
```bash
POST /api/quotes/generate
{
  "customer_info": {
    "name": "John Doe",
    "age": 30,
    "email": "john@example.com",
    "phone": "+1-555-0123",
    "address": "123 Main St, City, State"
  },
  "coverage_type": "Auto",
  "coverage_amount": 100000
}
```

**Expected Response:**
```json
{
  "workflow_id": "QTE-20251128120000",
  "status": "completed",
  "result": {
    "status": "pending_additional_info",
    "underwriting": {
      "decision": "REFER",
      "risk_tier": "Medium",
      "risk_score": 40,
      "additional_info_required": true,
      "required_fields": ["credit_score", "driving_history", "vehicle_details"],
      "field_descriptions": {
        "credit_score": "Credit score (300-850) or band",
        "driving_history": "Years licensed, accidents, violations",
        "vehicle_details": "Vehicle info and usage"
      },
      "conditions": [
        "Obtain credit score or credit band...",
        "Provide driving history...",
        ...
      ]
    }
  }
}
```

#### Test Case 2: Provide Additional Info

**Request:**
```bash
PATCH /api/quotes/QTE-20251128120000/provide-info
{
  "credit_score": 720,
  "years_licensed": 10,
  "prior_accidents": 0,
  "vehicle_make_model": "2020 Honda Civic",
  "annual_mileage": 12000,
  "primary_use": "personal",
  "parking": "garage"
}
```

**Expected Response:**
```json
{
  "workflow_id": "QTE-20251128120000",
  "status": "completed",
  "underwriting": {
    "decision": "APPROVE",
    "risk_tier": "Low",
    "risk_score": 25
  },
  "pricing": {
    "final_annual_premium": "$1,200.00"
  },
  "message": "Additional information processed successfully"
}
```

## Deployment Steps

1. **Update Models:**
   ```bash
   # Already done - models updated with additional_info_required fields
   ```

2. **Update Backend:**
   ```bash
   # Add the PATCH endpoints to src/api/app.py
   # Copy from QUOTE_RESUBMISSION_ENDPOINT.py into app.py after generate_quote
   
   # Update execute_quote_workflow to handle REFER status
   # (Already done in app.py)
   ```

3. **Update Frontend:**
   ```bash
   cd customer-portal
   # Update QuoteResultPage.tsx with REFER UI
   # Update api.service.ts with new methods
   # Increase timeout in axios config
   npm run build
   ```

4. **Deploy Backend:**
   ```bash
   az containerapp up \
     --name frontier-app-dev \
     --resource-group frontier-insurance-dev-rg \
     --source . \
     --env-vars COSMOS_ENDPOINT="https://..." COSMOS_DATABASE="frontier-insurance" \
     --ingress external \
     --target-port 8000
   ```

5. **Deploy Frontend:**
   ```bash
   cd customer-portal
   npm run build
   az staticwebapp deploy ./dist \
     --name frontier-portal-dev \
     --resource-group frontier-insurance-dev-rg \
     --env production
   ```

## Summary

This implementation provides:

✅ **Timeout Handling** - 2-3 minute timeouts for GPT-5.1 with knowledge retrieval  
✅ **REFER Decision Support** - Structured fields for required information  
✅ **Customer Resubmission** - PATCH endpoints to provide additional data  
✅ **Smart UI** - Forms dynamically generated based on required_fields  
✅ **Workflow Continuity** - Picks up from underwriting step, no re-running fraud/intake  
✅ **Audit Trail** - All resubmissions logged as additional workflow steps  
✅ **Similar Pattern for Claims** - MORE_INFO_REQUIRED decision type  

The customer experience flow:
1. Submit quote → Underwriting returns REFER
2. UI shows "Additional Information Required" with specific fields
3. Customer fills in missing data (credit score, driving history, etc.)
4. System re-runs underwriting with complete information
5. If APPROVE → continues to pricing and completes quote
6. If still REFER → customer provides more info
7. If DECLINE → workflow ends with explanation
