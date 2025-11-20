# Frontier Insurance - Hosted Agents Migration Summary

**Date:** November 20, 2025  
**Status:** ✅ Ready for Deployment  
**Workflow:** Claims Processing (FNOL → Settlement)

---

## 🎯 What We Built

Complete hosted agent implementation for the Frontier Insurance Claims workflow, ready to deploy to Azure AI Foundry.

### Files Created

```
hosted_agents/claims/
├── agent.yaml                      # ✅ Hosted agent configuration
├── workflow_claims_hosted.py       # ✅ Workflow with hosting adapter  
├── Dockerfile                      # ✅ Container definition (linux/amd64)
├── requirements.txt                # ✅ Python dependencies
├── .env.template                   # ✅ Environment variable template
└── README.md                       # ✅ Complete deployment guide
```

---

## 🔑 Key Differences: Old vs New

### Your Existing YAML Files (ai_foundry/)

❌ **NOT compatible** with hosted agents:
- `ai_foundry/agents/claims_intake/agent.yaml` - Prompt-based agent config
- `ai_foundry/workflows/claims_processing/workflow.yaml` - Foundry Workflows UI config

These were designed for:
- Prompt-based agents (no code)
- Manual import to Foundry Workflows UI
- Different deployment model

### Your NEW Hosted Agent Files (hosted_agents/claims/)

✅ **Compatible** with hosted agents:
- `agent.yaml` - Container-based hosted agent config
- `workflow_claims_hosted.py` - Code-first workflow with hosting adapter
- `Dockerfile` - Containerization

These are designed for:
- Code-based agents (Microsoft Agent Framework)
- Automated deployment via `azd up`
- Managed containers on Azure AI Foundry

---

## 🚀 Deployment Process

### Step 1: Install Azure Developer CLI

```powershell
# Install azd
winget install microsoft.azd

# Verify
azd version  # Should be 1.5.0+
```

### Step 2: Configure Environment

```powershell
# Navigate to hosted agent directory
cd C:\Users\urstojki\insurance-ai-platform\hosted_agents\claims

# Copy environment template
cp .env.template .env

# Edit .env with your Azure OpenAI credentials
notepad .env
```

**Required values in .env:**
```env
AZURE_OPENAI_ENDPOINT=https://YOUR_RESOURCE.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key-here
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
```

### Step 3: Test Locally (Optional)

```powershell
# Install dependencies
pip install -r requirements.txt

# Load environment variables
Get-Content .env | ForEach-Object {
    if ($_ -match '^([^#].+?)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2])
    }
}

# Run hosting adapter (HTTP server on :8088)
python workflow_claims_hosted.py
```

**Test the API:**
```powershell
# Health check
curl http://localhost:8088/health

# Process claim
$body = @{
    input = @{
        messages = @(@{
            role = "user"
            content = "Car accident, rear-end collision, $2,500 damage"
        })
    }
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "http://localhost:8088/responses" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

### Step 4: Deploy to Azure

```powershell
# Login to Azure
azd auth login

# Initialize template (first time only)
azd init -t https://github.com/Azure-Samples/azd-ai-starter-basic

# Initialize agent with your AI Foundry project
azd ai agent init `
  --project-id "/subscriptions/SUB_ID/resourceGroups/RG_NAME/providers/Microsoft.CognitiveServices/accounts/ACCOUNT_NAME/projects/PROJECT_NAME" `
  -m agent.yaml

# Deploy! (builds container in cloud, deploys to AI Foundry)
azd up
```

**What azd up does:**
1. ✅ Builds Dockerfile in Azure Container Registry (linux/amd64)
2. ✅ Pushes image to ACR
3. ✅ Creates Application Insights workspace
4. ✅ Deploys hosted agent to AI Foundry
5. ✅ Starts with min 1, max 3 replicas
6. ✅ Configures managed identity + RBAC

**Time:** 5-10 minutes

### Step 5: Test in Azure

**Option A: Azure AI Foundry Portal**
1. Go to https://ai.azure.com
2. Open your project
3. Navigate to **Agents** → **Hosted Agents**
4. Select **frontier-claims-processor**
5. Click **Test in playground**
6. Send message: "Car accident, $2,500 damage"

**Option B: REST API**
```powershell
# Get access token
$token = az account get-access-token --resource https://cognitiveservices.azure.com --query accessToken -o tsv

# Call agent
$headers = @{
    "Authorization" = "Bearer $token"
    "Content-Type" = "application/json"
}

$body = @{
    input = @{ messages = @(@{ role = "user"; content = "Car accident, $2,500" }) }
    agent = @{ name = "frontier-claims-processor"; version = "1" }
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "https://YOUR_PROJECT.services.ai.azure.com/api/agents/responses" `
  -Method POST -Headers $headers -Body $body
```

---

## 💡 Windows ARM64 Benefits

### Why This Is Perfect for Your ARM64 Laptop

**Traditional Docker approach:**
- ❌ Slow emulation for linux/amd64
- ❌ grpcio compilation failures
- ❌ Platform mismatches
- ❌ Large downloads for ARM64-incompatible base images

**Hosted agents approach:**
- ✅ **No local Docker required!**
- ✅ Container built in Azure (cloud, not local)
- ✅ Local testing via pure Python (hosting adapter)
- ✅ Zero platform-specific issues

### Your Development Workflow (ARM64)

```
┌─────────────────────────────────────────────────────┐
│  Your Windows ARM64 Laptop                          │
│                                                     │
│  1. Edit: workflow_claims_hosted.py                │
│  2. Test: python workflow_claims_hosted.py         │
│           → HTTP server on localhost:8088          │
│           → No Docker needed! ✅                    │
│  3. Deploy: azd up                                 │
│           → Builds in Azure (linux/amd64) ✅       │
└─────────────────────────────────────────────────────┘
                        │
                        │ azd up
                        ▼
┌─────────────────────────────────────────────────────┐
│  Azure Container Registry (Cloud)                   │
│                                                     │
│  • Builds Dockerfile (linux/amd64)                 │
│  • No local platform issues                        │
│  • Fast cloud-based build                          │
└─────────────────────────────────────────────────────┘
                        │
                        │ deploy
                        ▼
┌─────────────────────────────────────────────────────┐
│  Azure AI Foundry (Hosted Agent Service)           │
│                                                     │
│  • Managed containers (linux/amd64)                │
│  • Auto-scaling (1-3 replicas)                     │
│  • Built-in tracing to App Insights                │
│  • Responses API endpoint                          │
└─────────────────────────────────────────────────────┘
```

---

## 📊 Architecture Comparison

### Before (DevUI)

```
Developer Laptop (Windows ARM64)
    │
    └─► devui . --port 8097
        │
        └─► Workflow runs locally
            • Single instance
            • Development only
            • No containerization
            • Browser UI for testing
```

### After (Hosted Agent)

```
Developer Laptop (Windows ARM64)
    │
    ├─► Local Testing: python workflow_claims_hosted.py
    │   • HTTP server :8088
    │   • Responses API
    │   • No Docker needed
    │
    └─► Deploy: azd up
        │
        └─► Azure Container Registry (Cloud Build)
            │
            └─► Azure AI Foundry (Managed Service)
                • Auto-scaling (1-3 replicas)
                • Built-in tracing
                • Production-ready
                • M365 Copilot integration
```

---

## 🎯 What Changed in Code

### Main Entry Point

**Old (DevUI):**
```python
def main():
    from agent_framework.devui import serve
    serve(workflow, port=8097)

if __name__ == "__main__":
    main()
```

**New (Hosted Agent):**
```python
def main():
    from azure.ai.agentshosting import from_agent_framework
    from_agent_framework(workflow).run()  # HTTP server on :8088

if __name__ == "__main__":
    main()
```

### Dependencies Added

**New packages in requirements.txt:**
```
azure-ai-agentserver-agentframework>=1.0.0  # Hosting adapter
azure-monitor-opentelemetry>=1.2.0          # Built-in tracing
fastapi>=0.104.0                            # HTTP server
uvicorn[standard]>=0.24.0                   # ASGI server
```

### Everything Else: UNCHANGED ✅

- Agent definitions (same)
- Workflow structure (same)
- Pydantic models (same)
- Executor functions (same)
- Business logic (same)

**Just wrapped with hosting adapter!**

---

## 📈 Cost and Limits (Public Preview)

### Pricing

- **FREE until February 1, 2026** (public preview)
- After preview: Check https://azure.microsoft.com/pricing/details/ai-foundry/

### Limits

| Resource | Limit |
|----------|-------|
| Agents per project | 200 |
| Min replicas | 2 |
| Max replicas | 5 |
| Region | North Central US only |

---

## 🔄 Next Steps

### Immediate Actions

1. ✅ **Deploy claims workflow** (follow deployment process above)
2. 🧪 **Test in playground** (Azure AI Foundry portal)
3. 📊 **Monitor traces** (Application Insights)

### Future Workflows

Once claims workflow is deployed and tested, migrate:

1. **New Business Workflow** (Quote → Policy Issuance)
   - 6 agents: Quote, Fraud, Underwriting, Pricing, Policy, Billing
   - Similar structure to claims

2. **Underwriting Workflow** (Risk Classification)
   - 5 agents: Intake, Financial, Medical, Profile, Summarizer
   - 4-tier risk classification

### Advanced Features

- 🔗 **Publish to M365 Copilot** (enable plugin support)
- 🤖 **Copilot Studio integration** (expose as action)
- 🔧 **MCP server tools** (external data sources)
- 📡 **OAuth passthrough** (user-specific context)

---

## 📚 Documentation References

| Document | Purpose |
|----------|---------|
| `README.md` | Complete deployment guide with troubleshooting |
| `agent.yaml` | Hosted agent configuration schema |
| `workflow_claims_hosted.py` | Source code with hosting adapter |
| `Dockerfile` | Container build instructions |
| `.env.template` | Environment variables reference |

---

## ✅ Pre-Deployment Checklist

- [ ] Azure subscription with Microsoft Foundry enabled
- [ ] Azure AI Foundry project (North Central US)
- [ ] Azure OpenAI deployment (gpt-4o recommended)
- [ ] Azure Developer CLI installed (`azd version`)
- [ ] Environment variables configured (`.env` file)
- [ ] Local testing successful (optional but recommended)
- [ ] Ready to run `azd up`!

---

## 🎉 Summary

You now have a **production-ready hosted agent** configuration for your Frontier Insurance Claims workflow!

**Key Benefits:**
- ✅ No Docker required on Windows ARM64
- ✅ Cloud-based container builds (azd)
- ✅ Auto-scaling managed infrastructure
- ✅ Built-in tracing to Application Insights
- ✅ M365 Copilot integration ready
- ✅ Same workflow code, just containerized!

**Ready to deploy?** Run `azd up` and watch it happen! 🚀
