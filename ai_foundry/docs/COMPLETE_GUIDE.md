# AI Foundry Persistent Agents - Complete Guide

This guide provides complete instructions for transforming the Insurance AI Platform agents and workflows into persistent, discoverable resources available across Microsoft AI Foundry, Microsoft 365 Copilot, and Copilot Studio.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Deployment](#deployment)
- [Using Persistent Agents](#using-persistent-agents)
- [Integration Platforms](#integration-platforms)
- [State Management](#state-management)
- [Troubleshooting](#troubleshooting)

## Overview

The Insurance AI Platform now supports **persistent agents and workflows** that can be:

✅ **Discovered** - Agents are cataloged and searchable in AI Foundry  
✅ **Reused** - Workflows can be invoked from multiple platforms  
✅ **Stateful** - Execution state is persisted and recoverable  
✅ **Versioned** - Agent configurations support semantic versioning  
✅ **Integrated** - Available in Copilot Studio and M365 Copilot  

### Available Agents

1. **Claims Intake Agent** (`frontier-claims-intake`)
   - Validates FNOL reports
   - Generates claim numbers
   - Routes claims appropriately

2. **Fraud Detection Agent** (`frontier-fraud-detection`)
   - Analyzes fraud patterns
   - Calculates risk scores (0-100)
   - Recommends investigations

3. **Quote Agent** (`frontier-quote-agent`)
   - Generates insurance quotes
   - Assesses customer risk
   - Calculates premiums

4. **Claims Adjuster Agent** (`frontier-claims-adjuster`)
   - Reviews claim details
   - Determines settlements
   - Approves/denies claims

5. **Underwriting Agent** (`frontier-underwriting`)
   - Risk classification
   - Policy approval decisions
   - Loss ratio predictions

6. **Pricing Agent** (`frontier-pricing`)
   - Premium calculations
   - Discount applications
   - Payment options

7. **Policy Admin Agent** (`frontier-policy-admin`)
   - Policy document generation
   - Coverage details management
   - Policy number assignment

8. **Billing Agent** (`frontier-billing`)
   - Invoice generation
   - Payment term management
   - Payment processing

### Available Workflows

1. **Claims Processing Workflow** (`frontier-claims-processing`)
   - FNOL → Intake → Fraud → Adjudication → Payment
   - Average execution: 20-40 seconds
   - Supports checkpointing and recovery

2. **New Business Workflow** (`frontier-new-business`)
   - Quote → Fraud → Underwriting → Pricing → Policy → Billing
   - Average execution: 30-60 seconds
   - Complete policy issuance pipeline

## Architecture

### Component Structure

```
Insurance AI Platform
├── Agents (Python implementations)
│   └── Deployed to AI Foundry as persistent agents
│
├── Workflows (Orchestration logic)
│   └── Registered in AI Foundry with state management
│
├── State Management (Cosmos DB)
│   ├── Agent execution history
│   ├── Workflow checkpoints
│   └── Recovery points
│
└── Integrations
    ├── AI Foundry (native)
    ├── Copilot Studio (custom actions)
    └── M365 Copilot (plugins)
```

### Data Flow

```
User Request
    ↓
Platform (AI Foundry / Copilot Studio / M365)
    ↓
API Gateway (/api/claims/process or /api/quotes/generate)
    ↓
Workflow Orchestrator
    ↓
Agent Execution (with state persistence)
    ↓
State Manager (saves to Cosmos DB)
    ↓
Response to User
```

## Prerequisites

### Required Services

1. **Azure OpenAI Service**
   - Deployment: GPT-4o or GPT-4
   - API key and endpoint configured

2. **Azure Cosmos DB**
   - Database: `frontier-insurance`
   - Containers: `agent_states`, `workflow_states`, `workflow_executions`, `workflow_steps`

3. **Azure Container Apps** (optional, for API hosting)
   - Current deployment: `frontier-app-dev`

4. **Microsoft AI Foundry** (for agent registry)
   - Workspace ID
   - Project ID
   - Connection string

### Environment Variables

Create or update `.env` file:

```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4o

# Cosmos DB
COSMOS_ACCOUNT_NAME=frontier-cosmos-77j3dadp2kpai
COSMOS_DATABASE_NAME=frontier-insurance

# AI Foundry
AI_FOUNDRY_CONNECTION_STRING=your-connection-string
# OR
AI_FOUNDRY_WORKSPACE_ID=your-workspace-id
AI_FOUNDRY_PROJECT_ID=your-project-id

# State Management
STATE_STORAGE_TYPE=cosmos_db  # or 'local' for development
```

### Python Dependencies

```bash
pip install -r requirements.txt

# Additional AI Foundry SDK
pip install azure-ai-projects
```

## Deployment

### Step 1: Validate Agent Configurations

All agent configurations are defined in `ai_foundry/agents/*/agent.yaml`:

```bash
# Check agent configs
ls ai_foundry/agents/*/agent.yaml

# Output:
# ai_foundry/agents/claims_intake/agent.yaml
# ai_foundry/agents/fraud_detection/agent.yaml
# ai_foundry/agents/quote_agent/agent.yaml
```

Each configuration includes:
- Agent metadata (name, version, description)
- Model configuration (provider, deployment, parameters)
- Instructions (system prompt)
- Input/output schemas
- Response format
- AI Foundry integration settings

### Step 2: Deploy to AI Foundry

```bash
# Activate virtual environment
.\\venv\\Scripts\\Activate.ps1

# Run deployment script
python ai_foundry/deployment/deploy_to_foundry.py
```

**Output:**
```
================================================================================
AI FOUNDRY DEPLOYMENT
================================================================================

📦 Deploying Agents...
--------------------------------------------------------------------------------
Deploying agent: frontier-claims-intake v1.0.0
  ✓ Agent deployed: agent-claims-intake-001
    Name: frontier-claims-intake
    Version: 1.0.0
    Category: Insurance/Claims

Deploying agent: frontier-fraud-detection v1.0.0
  ✓ Agent deployed: agent-fraud-detection-001
    Name: frontier-fraud-detection
    Version: 1.0.0
    Category: Insurance/Risk

[... more agents ...]

🔄 Deploying Workflows...
--------------------------------------------------------------------------------
Deploying workflow: frontier-claims-processing v1.0.0
  ✓ Workflow deployed: frontier-claims-processing-1.0.0
    Name: frontier-claims-processing
    Version: 1.0.0
    Agents: 4
    Steps: 8

================================================================================
DEPLOYMENT SUMMARY
================================================================================
✅ Agents Deployed: 8
✅ Workflows Deployed: 2
```

### Step 3: Verify Deployment

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

# Connect to AI Foundry
client = AIProjectClient.from_connection_string(
    os.getenv("AI_FOUNDRY_CONNECTION_STRING"),
    credential=DefaultAzureCredential()
)

# List deployed agents
agents = client.agents.list()
for agent in agents:
    print(f"Agent: {agent.name} (ID: {agent.id})")

# Get specific agent
agent = client.agents.get("frontier-claims-intake")
print(f"Found agent: {agent.name}")
```

## Using Persistent Agents

### From AI Foundry Studio

1. **Navigate to AI Foundry Studio**
   - Go to https://ai.azure.com
   - Select your workspace and project

2. **Find Your Agents**
   - Go to "Agents" section
   - Filter by category: "Insurance"
   - See all deployed Frontier Insurance agents

3. **Test an Agent**
   - Select "frontier-claims-intake"
   - Click "Test in Playground"
   - Provide sample FNOL:
   ```json
   {
     "fnol_report": "Auto accident on Highway 101...",
     "policy_number": "POL-2024-001",
     "estimated_amount": 4500
   }
   ```
   - Review agent response

4. **Monitor Executions**
   - Go to "Executions" tab
   - See execution history with timestamps
   - View input/output for each run
   - Check performance metrics

### From Python Code

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
import os

# Initialize client
client = AIProjectClient.from_connection_string(
    os.getenv("AI_FOUNDRY_CONNECTION_STRING"),
    credential=DefaultAzureCredential()
)

# Get agent
agent = client.agents.get("frontier-claims-intake")

# Run agent
result = await agent.run({
    "fnol_report": "Water damage from burst pipe in basement...",
    "policy_number": "POL-2024-002",
    "estimated_amount": 8500
})

# Get results
claim_number = result.output["claim_number"]
routing = result.output["routing_decision"]
print(f"Claim {claim_number} routed to: {routing}")
```

### From FastAPI Endpoints

The existing API already integrates with persistent state:

```bash
# Process claim (invokes workflow with state persistence)
curl -X POST https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/process \\
  -H "Content-Type: application/json" \\
  -d '{
    "description": "Auto accident damage",
    "policy_number": "POL-2024-001"
  }'

# Response
{
  "workflow_id": "WF-CLM-20241119-001",
  "status": "running",
  "message": "Claim processing initiated"
}

# Check status
curl https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/workflows/WF-CLM-20241119-001

# Get execution steps
curl https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/workflows/WF-CLM-20241119-001/steps
```

## Integration Platforms

### Copilot Studio Integration

#### Deploy Custom Actions

```bash
python ai_foundry/deployment/setup_connectors.py --platform copilot-studio
```

#### Use in Copilot Studio

1. **Create New Copilot**
   - Go to Copilot Studio (https://copilotstudio.microsoft.com)
   - Click "Create" → "New copilot"
   - Name: "Frontier Insurance Assistant"

2. **Import Actions**
   - Go to "Actions" tab
   - Click "Add action"
   - Select "From file"
   - Upload `ai_foundry/connectors/copilot_studio/actions/processClaim.json`
   - Upload `ai_foundry/connectors/copilot_studio/actions/generateQuote.json`

3. **Create Topics**
   - **Topic: File Claim**
     - Trigger: "I need to file a claim"
     - Action: Call "Process Insurance Claim"
     - Input: Get claim description from user
     - Output: Show workflow ID and status

   - **Topic: Get Quote**
     - Trigger: "I want a quote"
     - Action: Call "Generate Insurance Quote"
     - Input: Get coverage type and amount
     - Output: Show premium and risk classification

4. **Test Your Copilot**
   - Click "Test your copilot"
   - Try: "I need to file a claim for an auto accident"
   - Copilot will call the action and process the claim

#### Sample Conversation

```
User: I need to file a claim for water damage

Copilot: I can help you file a claim. Please describe what happened.

User: Burst pipe in basement caused flooding and damage to carpet

Copilot: [Calls Process Insurance Claim action]
        I've initiated your claim processing. Your claim is being 
        reviewed by our AI agents. Workflow ID: WF-CLM-20241119-042
        
        You should receive a claim number within a few minutes.
        Would you like me to check the status?

User: Yes

Copilot: [Calls Get Workflow Status]
        Your claim CLM-2024-1523 has been processed:
        • Routing: Standard
        • Fraud Score: 15 (Low Risk)
        • Estimated Settlement: $7,500
        • Status: Under review
```

### Microsoft 365 Copilot Plugin

#### Package Plugin

```bash
# Navigate to M365 connector directory
cd ai_foundry/connectors/m365

# Create app package
zip -r frontier-claims-plugin.zip manifest.json frontier-claims.json outline.png color.png
```

#### Deploy to Teams Admin

1. **Upload to Teams Admin Center**
   - Go to https://admin.teams.microsoft.com
   - Navigate to "Teams apps" → "Manage apps"
   - Click "Upload" → "Upload custom app"
   - Upload `frontier-claims-plugin.zip`

2. **Configure Permissions**
   - Set up API permissions for your API
   - Configure authentication (OAuth 2.0 / Managed Identity)

3. **Approve for Organization**
   - Set app as available to your organization
   - Assign to specific users or groups

#### Use in Microsoft 365 Copilot

**In Outlook:**
```
@Frontier Process this claim: Customer reported auto accident 
with rear-end collision causing bumper damage
```

**In Teams:**
```
@Frontier Generate a quote for $500,000 life insurance for John Smith
```

**In Word:**
```
Use Frontier Claims to process the incident described in this document
```

**Natural Language Examples:**
```
"File an insurance claim for the accident I described earlier"
"Get me a quote for home insurance with $300K coverage"
"What's the status of claim CLM-2024-1523?"
"Check if this claim looks fraudulent" [with claim details]
```

## State Management

### Automatic State Persistence

All workflow executions automatically persist state to Cosmos DB:

```python
from ai_foundry.state.state_manager import get_state_manager

# State manager is used automatically by workflows
state_manager = get_state_manager()

# View agent execution history
executions = state_manager.list_agent_executions(
    agent_id="frontier-claims-intake",
    status="completed",
    limit=10
)

for execution in executions:
    print(f"Execution: {execution.execution_id}")
    print(f"  Status: {execution.status}")
    print(f"  Duration: {execution.duration_ms}ms")
    print(f"  Output: {execution.output_data}")
```

### Checkpoints and Recovery

Workflows create checkpoints at key stages:

```python
# Create manual checkpoint
state_manager.create_checkpoint(
    execution_id="WF-CLM-20241119-001",
    checkpoint_data={
        "step": "after_fraud_check",
        "claim_number": "CLM-2024-1523",
        "fraud_score": 25
    }
)

# Restore from checkpoint
checkpoint_data = state_manager.restore_from_checkpoint(
    execution_id="WF-CLM-20241119-001"
)

print(f"Restored from checkpoint at step: {checkpoint_data['step']}")
```

### Query Workflow State

```python
# Get workflow state
workflow_state = state_manager.get_workflow_state("WF-CLM-20241119-001")

print(f"Workflow: {workflow_state.workflow_name}")
print(f"Status: {workflow_state.status}")
print(f"Current Step: {workflow_state.current_step}/{workflow_state.total_steps}")
print(f"Checkpoints: {len(workflow_state.checkpoints)}")

# Get all agent steps
for step in workflow_state.steps:
    print(f"  Step: {step.agent_name}")
    print(f"  Status: {step.status}")
    print(f"  Duration: {step.duration_ms}ms")
```

## Troubleshooting

### Agent Not Found in AI Foundry

**Problem:** Agent doesn't appear in AI Foundry Studio

**Solution:**
1. Check deployment logs for errors
2. Verify AI Foundry connection string
3. Ensure agent YAML is valid:
   ```bash
   python -c "import yaml; yaml.safe_load(open('ai_foundry/agents/claims_intake/agent.yaml'))"
   ```
4. Re-deploy: `python ai_foundry/deployment/deploy_to_foundry.py`

### Workflow Execution Fails

**Problem:** Workflow fails with state persistence error

**Solution:**
1. Check Cosmos DB connection:
   ```python
   from src.api.cosmos_client import get_cosmos_client
   cosmos = get_cosmos_client()
   print("✓ Cosmos DB connected")
   ```

2. Verify containers exist:
   ```bash
   az cosmosdb sql container show \\
     --account-name frontier-cosmos-77j3dadp2kpai \\
     --database-name frontier-insurance \\
     --name agent_states
   ```

3. Check execution logs in Cosmos DB:
   ```sql
   SELECT * FROM c 
   WHERE c.entity_type = 'workflow_execution' 
   AND c.status = 'failed'
   ORDER BY c.started_at DESC
   ```

### Copilot Studio Action Not Working

**Problem:** Custom action fails to invoke

**Solution:**
1. Verify API endpoint is accessible:
   ```bash
   curl https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/health
   ```

2. Check action JSON schema:
   ```bash
   python -c "import json; json.load(open('ai_foundry/connectors/copilot_studio/actions/processClaim.json'))"
   ```

3. Test action directly:
   ```bash
   curl -X POST https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/process \\
     -H "Content-Type: application/json" \\
     -d '{"description": "test claim"}'
   ```

4. Re-import action in Copilot Studio

### M365 Copilot Plugin Not Loading

**Problem:** Plugin doesn't appear in M365 Copilot

**Solution:**
1. Verify manifest.json is valid
2. Check app package contents: `unzip -l frontier-claims-plugin.zip`
3. Ensure app is approved in Teams Admin Center
4. Wait 24 hours for propagation (first deployment)
5. Clear Teams cache and restart

## Next Steps

1. **Customize Agents**
   - Edit agent YAML files in `ai_foundry/agents/*/agent.yaml`
   - Modify instructions, parameters, or response formats
   - Re-deploy with `python ai_foundry/deployment/deploy_to_foundry.py`

2. **Create New Workflows**
   - Copy `ai_foundry/workflows/claims_processing/` as template
   - Define new workflow steps in `workflow.yaml`
   - Add to deployment script

3. **Monitor and Optimize**
   - Review execution metrics in AI Foundry
   - Analyze agent performance in Cosmos DB
   - Optimize prompts based on results

4. **Extend Integrations**
   - Add more Copilot Studio topics
   - Create Power Automate flows
   - Build custom dashboards

## Support

For questions or issues:
- Check AI Foundry documentation: https://learn.microsoft.com/azure/ai-studio
- Review Copilot Studio docs: https://learn.microsoft.com/microsoft-copilot-studio
- See M365 Copilot extensibility: https://learn.microsoft.com/microsoft-365-copilot

---

**Last Updated:** November 19, 2024  
**Version:** 1.0.0
