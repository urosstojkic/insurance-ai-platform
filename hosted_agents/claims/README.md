# Azure AI Foundry Hosted Agents - Deployment Guide

Complete guide for deploying Frontier Insurance Claims workflow as a hosted agent on Azure AI Foundry.

## 📋 Table of Contents

- [What Changed](#what-changed)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Local Testing](#local-testing)
- [Cloud Deployment](#cloud-deployment)
- [Testing the Hosted Agent](#testing-the-hosted-agent)
- [Monitoring and Tracing](#monitoring-and-tracing)
- [Troubleshooting](#troubleshooting)
- [Windows ARM64 Considerations](#windows-arm64-considerations)

---

## 🔄 What Changed

### From DevUI to Hosted Agent

| Aspect | DevUI (Old) | Hosted Agent (New) |
|--------|-------------|-------------------|
| **Execution** | Local dev server (port 8097) | Azure-managed containers |
| **Entry Point** | `devui . --port 8097` | `from_agent_framework(workflow).run()` |
| **Protocol** | Internal WorkflowBuilder | Responses API v1 (HTTP) |
| **Scaling** | Single instance | Auto-scaling (1-3 replicas) |
| **Tracing** | Optional (AI Toolkit) | Built-in (Application Insights) |
| **Deployment** | Not applicable | Containerized (Docker) |
| **State** | In-memory | Checkpoint storage |
| **Testing** | Browser UI (localhost:8097) | REST API (localhost:8088) |

### New Files Created

```
hosted_agents/claims/
├── agent.yaml                    # ✅ Hosted agent configuration
├── workflow_claims_hosted.py     # ✅ Workflow with hosting adapter
├── Dockerfile                    # ✅ Container definition
├── requirements.txt              # ✅ Container dependencies
└── README.md                     # ✅ This deployment guide
```

### Key Code Changes

**Old (DevUI):**
```python
def main():
    from agent_framework.devui import serve
    serve(workflow, port=8097)
```

**New (Hosted Agent):**
```python
def main():
    from azure.ai.agentshosting import from_agent_framework
    from_agent_framework(workflow).run()  # Starts HTTP server on :8088
```

---

## ✅ Prerequisites

### Required Tools

1. **Azure Developer CLI (azd)**
   ```powershell
   # Install azd
   winget install microsoft.azd
   
   # Verify installation
   azd version
   
   # Should show version 1.5.0 or later
   ```

2. **Azure Subscription**
   - Active Azure subscription
   - Permissions: `Azure AI User` + `Owner` (for first-time setup)
   - Subscription must be registered for Microsoft Foundry

3. **Azure AI Foundry Project**
   - North Central US region (only region currently supported)
   - Project with Azure OpenAI deployment (gpt-4o recommended)
   - Azure Container Registry (will be created by azd)

### Optional Tools (for local testing)

4. **Docker Desktop** (optional - only if testing container locally)
   - **NOT required** for deployment (azd builds in cloud!)
   - Windows ARM64 users: Skip Docker, use azd only ✅

---

## 🚀 Quick Start

### 1. Initialize Azure Developer Environment

```powershell
# Navigate to the hosted agent directory
cd C:\Users\urstojki\insurance-ai-platform\hosted_agents\claims

# Login to Azure
azd auth login

# Download the Microsoft Foundry starter template (one-time setup)
azd init -t https://github.com/Azure-Samples/azd-ai-starter-basic

# Check that AI agent extension is installed
azd ext list
# Should show: microsoft.foundry.agents
```

### 2. Configure Your Agent

```powershell
# Initialize the agent with your AI Foundry project
# Replace with your actual project ID:
# /subscriptions/{SUBSCRIPTION_ID}/resourceGroups/{RESOURCE_GROUP}/providers/Microsoft.CognitiveServices/accounts/{ACCOUNT_NAME}/projects/{PROJECT_NAME}

azd ai agent init `
  --project-id "/subscriptions/YOUR_SUBSCRIPTION_ID/resourceGroups/YOUR_RG/providers/Microsoft.CognitiveServices/accounts/YOUR_ACCOUNT/projects/YOUR_PROJECT" `
  -m agent.yaml
```

This command:
- Registers your agent configuration
- Sets up environment variables
- Prepares Azure resources (ACR, Application Insights, etc.)

### 3. Deploy to Azure

```powershell
# Build container, provision resources, and deploy agent
azd up
```

**What `azd up` does:**
1. ✅ Builds Dockerfile in **Azure Container Registry** (linux/amd64)
2. ✅ Pushes image to ACR
3. ✅ Provisions Application Insights (if needed)
4. ✅ Creates hosted agent version in AI Foundry
5. ✅ Starts deployment with configured replicas
6. ✅ Configures managed identity and RBAC

**Time:** 5-10 minutes for first deployment

### 4. Verify Deployment

```powershell
# Check agent status
az cognitiveservices agent show `
  --account-name YOUR_ACCOUNT `
  --project-name YOUR_PROJECT `
  --name frontier-claims-processor
```

---

## 🧪 Local Testing

### Option 1: Test with Hosting Adapter (Recommended)

Test the exact same code that will run in Azure, but locally.

```powershell
# Install dependencies
cd C:\Users\urstojki\insurance-ai-platform\hosted_agents\claims
pip install -r requirements.txt

# Set environment variables
$env:AZURE_OPENAI_ENDPOINT = "https://YOUR_ENDPOINT.openai.azure.com/"
$env:AZURE_OPENAI_API_KEY = "your-api-key"
$env:AZURE_OPENAI_DEPLOYMENT_NAME = "gpt-4o"
$env:OUTPUT_DIR = "C:\Users\urstojki\insurance-ai-platform\hosted_agents\claims\output"

# Run the hosted agent locally
python workflow_claims_hosted.py
```

**Expected output:**
```
================================================================================
FRONTIER INSURANCE - CLAIMS PROCESSING (HOSTED AGENT)
================================================================================

Starting Azure AI Foundry Hosted Agent...

Workflow: FNOL → Intake → Fraud Detection → Adjudication → Payment
Framework: Microsoft Agent Framework
Protocol: Responses API v1

Server will start on: http://localhost:8088
Health check: http://localhost:8088/health
Responses API: http://localhost:8088/responses

================================================================================
```

### Test the API

**Health Check:**
```powershell
curl http://localhost:8088/health
# Should return: {"status": "healthy"}
```

**Process a Claim:**
```powershell
$body = @{
    input = @{
        messages = @(
            @{
                role = "user"
                content = "Rear-end collision with minor bumper damage, estimated $2,500"
            }
        )
    }
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "http://localhost:8088/responses" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

**Expected Response:**
```json
{
  "output": {
    "messages": [
      {
        "role": "assistant",
        "content": "Claim processing complete. Report saved to claim_20251120_143022.md"
      }
    ]
  },
  "usage": {
    "input_tokens": 1250,
    "output_tokens": 890
  }
}
```

### Option 2: Test with Docker (Optional)

**Skip this if you're on Windows ARM64 - use Option 1 instead!**

```powershell
# Build container (requires Docker Desktop)
docker build -t frontier-claims:latest .

# Run container
docker run -p 8088:8088 `
  -e AZURE_OPENAI_ENDPOINT="https://YOUR_ENDPOINT.openai.azure.com/" `
  -e AZURE_OPENAI_API_KEY="your-api-key" `
  -e AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4o" `
  frontier-claims:latest

# Test with curl (same as Option 1)
curl http://localhost:8088/health
```

---

## ☁️ Cloud Deployment

### Deploy New Version

```powershell
# Make changes to workflow_claims_hosted.py
# Then deploy new version:

azd up

# This creates a new agent version (e.g., v2)
# The deployment automatically switches to the new version
```

### Update Scaling Configuration

```powershell
# Scale to handle more load
az cognitiveservices agent update `
  --account-name YOUR_ACCOUNT `
  --project-name YOUR_PROJECT `
  --name frontier-claims-processor `
  --agent-version 1 `
  --min-replicas 2 `
  --max-replicas 5
```

### Stop Agent (save costs during development)

```powershell
# Stop the deployment (keeps agent definition)
az cognitiveservices agent stop `
  --account-name YOUR_ACCOUNT `
  --project-name YOUR_PROJECT `
  --name frontier-claims-processor `
  --agent-version 1
```

### Start Agent

```powershell
# Resume the deployment
az cognitiveservices agent start `
  --account-name YOUR_ACCOUNT `
  --project-name YOUR_PROJECT `
  --name frontier-claims-processor `
  --agent-version 1
```

### Delete Agent

```powershell
# Delete specific version
az cognitiveservices agent delete `
  --account-name YOUR_ACCOUNT `
  --project-name YOUR_PROJECT `
  --name frontier-claims-processor `
  --agent-version 1

# Delete all versions
az cognitiveservices agent delete `
  --account-name YOUR_ACCOUNT `
  --project-name YOUR_PROJECT `
  --name frontier-claims-processor
```

### Clean Up All Resources

```powershell
# Remove all Azure resources created by azd
azd down
```

---

## 🧪 Testing the Hosted Agent

### From Azure AI Foundry Portal

1. Navigate to **Azure AI Foundry** portal: https://ai.azure.com
2. Open your project
3. Go to **Agents** → **Hosted Agents**
4. Select **frontier-claims-processor**
5. Click **Test in playground**
6. Send message: "Rear-end collision with minor bumper damage, estimated $2,500"
7. View results and trace

### From Code (Python SDK)

```python
#!/usr/bin/env python3
"""Test deployed hosted agent"""

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import AgentReference

# Configuration
PROJECT_ENDPOINT = "https://YOUR_PROJECT.services.ai.azure.com/api/projects/YOUR_PROJECT"
AGENT_NAME = "frontier-claims-processor"
AGENT_VERSION = "1"

# Initialize client
client = AIProjectClient(
    endpoint=PROJECT_ENDPOINT, 
    credential=DefaultAzureCredential()
)

# Get agent
agent = client.agents.retrieve(agent_name=AGENT_NAME)

# Get OpenAI client and send message
openai_client = client.get_openai_client()
response = openai_client.responses.create(
    input=[{
        "role": "user", 
        "content": "Car accident - rear-end collision, bumper damage, $2,500 estimated"
    }],
    extra_body={
        "agent": AgentReference(
            name=agent.name, 
            version=AGENT_VERSION
        ).as_dict()
    }
)

print(f"Claim processed: {response.output_text}")
```

### From REST API (PowerShell)

```powershell
# Get Azure access token
$token = (az account get-access-token --resource https://cognitiveservices.azure.com --query accessToken -o tsv)

# Call hosted agent
$headers = @{
    "Authorization" = "Bearer $token"
    "Content-Type" = "application/json"
}

$body = @{
    input = @{
        messages = @(
            @{
                role = "user"
                content = "Car accident - rear-end collision, bumper damage, $2,500"
            }
        )
    }
    agent = @{
        name = "frontier-claims-processor"
        version = "1"
    }
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "https://YOUR_PROJECT.services.ai.azure.com/api/agents/responses" `
  -Method POST `
  -Headers $headers `
  -Body $body
```

---

## 📊 Monitoring and Tracing

### View Traces in AI Foundry Portal

1. Open **Azure AI Foundry** portal
2. Navigate to your project
3. Go to **Agents** → **Hosted Agents** → **frontier-claims-processor**
4. Click **Traces** tab
5. View execution traces with timing, inputs, outputs

### View Traces in Application Insights

```powershell
# Get Application Insights workspace ID from azd
azd env get-values | Select-String "APPLICATIONINSIGHTS"

# Open Application Insights in Azure Portal
# Navigate to: Transaction search
# Filter by: Operation Name = "workflow_execution"
```

### View Traces in AI Toolkit (Local)

1. Install **AI Toolkit** extension in VS Code
2. Click **Start Collector** in AI Toolkit panel
3. Set environment variable:
   ```powershell
   $env:OTEL_EXPORTER_ENDPOINT = "http://localhost:4317"
   ```
4. Run workflow locally:
   ```powershell
   python workflow_claims_hosted.py
   ```
5. View traces in AI Toolkit

### Export Traces to Custom Endpoint

```powershell
# Set custom OpenTelemetry collector endpoint
$env:OTEL_EXPORTER_ENDPOINT = "https://your-collector.example.com:4317"

# Traces will be sent to your custom endpoint
python workflow_claims_hosted.py
```

---

## 🔧 Troubleshooting

### Agent Build Fails

**Error:** `SubscriptionIsNotRegistered`

**Solution:**
```powershell
# Register Microsoft Foundry resource provider
az provider register --namespace Microsoft.CognitiveServices
```

---

**Error:** `InvalidAcrPullCredentials`

**Solution:**
```powershell
# Grant ACR pull permissions to project managed identity
$projectIdentity = az cognitiveservices account identity show `
  --name YOUR_ACCOUNT `
  --resource-group YOUR_RG `
  --query principalId -o tsv

az role assignment create `
  --assignee $projectIdentity `
  --role "Container Registry Repository Reader" `
  --scope /subscriptions/YOUR_SUBSCRIPTION/resourceGroups/YOUR_RG/providers/Microsoft.ContainerRegistry/registries/YOUR_ACR
```

---

**Error:** `AcrImageNotFound`

**Solution:**
- Verify Dockerfile builds successfully
- Check image name/tag in agent.yaml matches ACR image
- Ensure `azd up` completed without errors

---

### Agent Deployment Fails

**Error:** `ValidationError - Invalid environment variables`

**Solution:**
- Check agent.yaml environment variables section
- Ensure all required variables are defined:
  - `AZURE_OPENAI_ENDPOINT`
  - `AZURE_OPENAI_API_KEY`
  - `AZURE_OPENAI_DEPLOYMENT_NAME`
- Set in azd environment:
  ```powershell
  azd env set AZURE_OPENAI_ENDPOINT "https://YOUR_ENDPOINT.openai.azure.com/"
  azd env set AZURE_OPENAI_API_KEY "your-key"
  ```

---

**Error:** `Agent deployment timeout`

**Solution:**
- Check Application Insights logs for startup errors
- Verify container health check passes:
  ```powershell
  # View deployment logs in portal
  # Or use CLI:
  az cognitiveservices agent show `
    --account-name YOUR_ACCOUNT `
    --project-name YOUR_PROJECT `
    --name frontier-claims-processor `
    --query "status"
  ```

---

### Runtime Errors

**Error:** `Import "models" could not be resolved`

**Solution:**
- Ensure models.py is copied to container
- Check Dockerfile `COPY` statement:
  ```dockerfile
  COPY ../../frontier_insurance/models.py ./models.py
  ```
- Rebuild container:
  ```powershell
  azd up
  ```

---

**Error:** `FileNotFoundError: data/policies.csv`

**Solution:**
- Data files are optional for hosted agents (use API input instead)
- To include data files, update Dockerfile:
  ```dockerfile
  COPY ../../frontier_insurance/data/ /app/data/
  ```
- Or mount as volume (advanced)

---

### Performance Issues

**Slow response times (>60 seconds)**

**Solution:**
- Increase replica count:
  ```powershell
  az cognitiveservices agent update `
    --min-replicas 2 `
    --max-replicas 5
  ```
- Check Application Insights for bottlenecks
- Optimize agent prompts/instructions
- Consider using GPT-4o-mini for faster responses

---

## 🖥️ Windows ARM64 Considerations

### Why Hosted Agents Are Perfect for ARM64

Traditional containerization on Windows ARM64 faces challenges:
- ❌ Docker Desktop emulation (slow)
- ❌ grpcio compilation failures
- ❌ Platform mismatches (arm64 vs amd64)

**Hosted Agents solve this completely:**
- ✅ No local Docker required!
- ✅ Builds happen in Azure Container Registry (cloud-based, linux/amd64)
- ✅ azd CLI handles everything
- ✅ Local testing via hosting adapter (pure Python, no Docker)

### Development Workflow (ARM64)

```powershell
# 1. Edit code locally (any text editor)
notepad workflow_claims_hosted.py

# 2. Test locally with hosting adapter (NO DOCKER)
python workflow_claims_hosted.py
# Server starts on http://localhost:8088

# 3. Test with curl
curl http://localhost:8088/health

# 4. Deploy to Azure (builds in cloud as linux/amd64)
azd up
# ✅ Container built in Azure Container Registry
# ✅ No local Docker needed!
```

### What Gets Built Where

| Component | Where Built | Platform |
|-----------|-------------|----------|
| **Local testing** | Your Windows ARM64 laptop | Native Python (no container) |
| **Container image** | Azure Container Registry | linux/amd64 (cloud) |
| **Deployment** | Azure AI Foundry | linux/amd64 (managed) |

**Result:** Zero platform-specific issues! 🎉

---

## 📚 Additional Resources

### Microsoft Documentation

- [Azure AI Foundry Hosted Agents](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/hosted-agents)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)

### Sample Code

- [Foundry Samples GitHub](https://github.com/azure-ai-foundry/foundry-samples)
- [Agent Framework Examples](https://github.com/microsoft/agent-framework/tree/main/python/samples)

### Support

- **Azure Support:** https://portal.azure.com/#create/Microsoft.Support
- **GitHub Issues:** https://github.com/microsoft/agent-framework/issues
- **Microsoft Q&A:** https://learn.microsoft.com/answers/tags/azure-ai-foundry

---

## 🎯 Next Steps

1. ✅ **Deploy your first hosted agent** (follow Quick Start)
2. 🧪 **Test in playground** (Azure AI Foundry portal)
3. 📊 **Monitor traces** (Application Insights)
4. 🚀 **Integrate with M365 Copilot** (publish agent)
5. 🔄 **Deploy other workflows** (new business, underwriting, etc.)

---

**Congratulations! You're ready to deploy Frontier Insurance workflows as enterprise-grade hosted agents on Azure AI Foundry!** 🎉
