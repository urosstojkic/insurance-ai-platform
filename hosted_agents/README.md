# Frontier Insurance - Azure AI Foundry Hosted Agents

Complete hosted agent implementation for Frontier Insurance Claims Processing workflow.

## 📁 What's in This Directory

```
hosted_agents/
├── claims/                          # Claims processing hosted agent
│   ├── agent.yaml                   # ✅ Hosted agent configuration
│   ├── workflow_claims_hosted.py    # ✅ Workflow with hosting adapter
│   ├── Dockerfile                   # ✅ Container definition
│   ├── requirements.txt             # ✅ Python dependencies
│   ├── .env.template                # ✅ Environment variables template
│   └── README.md                    # ✅ Detailed deployment guide
│
├── MIGRATION_SUMMARY.md             # 📋 High-level migration overview
├── YAML_COMPARISON.md               # 📊 Old vs new YAML explained
└── README.md                        # 📖 This file
```

## 🚀 Quick Start

### 1. Install Prerequisites

```powershell
# Install Azure Developer CLI
winget install microsoft.azd

# Verify installation
azd version  # Should be 1.5.0+
```

### 2. Configure Environment

```powershell
# Navigate to claims directory
cd hosted_agents\claims

# Copy environment template
cp .env.template .env

# Edit with your Azure OpenAI credentials
notepad .env
```

### 3. Deploy to Azure

```powershell
# Login to Azure
azd auth login

# Initialize template (first time only)
azd init -t https://github.com/Azure-Samples/azd-ai-starter-basic

# Initialize agent
azd ai agent init --project-id "YOUR_PROJECT_ID" -m agent.yaml

# Deploy!
azd up
```

**That's it! Your hosted agent will be live in 5-10 minutes.** 🎉

## 📚 Documentation Guide

### Start Here

1. **New to hosted agents?** → Read `MIGRATION_SUMMARY.md`
   - Explains what changed from DevUI to hosted agents
   - Architecture comparison
   - Key benefits for Windows ARM64

2. **Confused about YAML files?** → Read `YAML_COMPARISON.md`
   - Why your old ai_foundry/ YAML files don't work
   - Difference between prompt-based and hosted agents
   - Schema comparison

3. **Ready to deploy?** → Read `claims/README.md`
   - Complete step-by-step deployment guide
   - Local testing instructions
   - Troubleshooting section
   - Windows ARM64 specific guidance

### Configuration Files

- `claims/agent.yaml` - Hosted agent configuration
  - Container resources (CPU, memory)
  - Scaling configuration (min/max replicas)
  - Environment variables
  - Health check settings

- `claims/.env.template` - Environment variable reference
  - Copy to `.env` and fill in your values
  - Required: Azure OpenAI credentials
  - Optional: Cosmos DB, Application Insights

### Code Files

- `claims/workflow_claims_hosted.py` - Main workflow
  - Same agents as DevUI version
  - Added hosting adapter (`from_agent_framework`)
  - HTTP server on localhost:8088
  - Responses API v1 compatible

- `claims/Dockerfile` - Container definition
  - Python 3.11 base image
  - Dependencies installation
  - Health check configuration
  - Non-root user for security

- `claims/requirements.txt` - Python dependencies
  - agent-framework-core
  - azure-ai-agentserver-agentframework (hosting adapter)
  - Azure SDK packages
  - FastAPI, Uvicorn (HTTP server)

## 🎯 What's Different from DevUI?

| Aspect | DevUI (Before) | Hosted Agent (After) |
|--------|----------------|---------------------|
| **Start command** | `devui . --port 8097` | `azd up` |
| **Port** | 8097 (browser UI) | 8088 (HTTP API) |
| **Testing** | Browser interface | REST API / Portal playground |
| **Deployment** | Not applicable | Azure Container Registry → AI Foundry |
| **Scaling** | Single instance | Auto-scaling (1-3 replicas) |
| **Tracing** | Optional (AI Toolkit) | Built-in (Application Insights) |
| **State** | In-memory | Checkpoint storage |
| **Windows ARM64** | Native Python | Cloud build (no local Docker!) |

## 💡 Why Hosted Agents?

### Benefits for Your Workflow

1. **Production-Ready Deployment**
   - Managed infrastructure
   - Auto-scaling based on load
   - Built-in monitoring and tracing

2. **Windows ARM64 Friendly**
   - ✅ No local Docker required!
   - ✅ Container built in Azure (linux/amd64)
   - ✅ Local testing via pure Python

3. **Enterprise Features**
   - M365 Copilot integration ready
   - Copilot Studio plugin support
   - OAuth passthrough for user context
   - MCP server tool integration

4. **Cost Effective**
   - FREE during public preview (until Feb 2026)
   - Pay-as-you-go pricing after preview
   - Auto-scaling reduces idle costs

## 🔄 Migration Status

### ✅ Completed: Claims Processing Workflow

**Workflow:** FNOL → Intake → Fraud Detection → Adjudication → Payment

**Status:** Ready to deploy

**Files:**
- ✅ agent.yaml (hosted agent config)
- ✅ workflow_claims_hosted.py (code with hosting adapter)
- ✅ Dockerfile (containerization)
- ✅ requirements.txt (dependencies)
- ✅ README.md (deployment guide)

### 🔜 Future Workflows

Ready to migrate next:

1. **New Business Workflow** (6 agents)
   - Quote → Fraud → Underwriting → Pricing → Policy → Billing
   - Similar structure to claims

2. **Underwriting Workflow** (5 agents)
   - Intake → Financial → Medical → Profile → Summarizer
   - Risk classification (A/B/C/D)

3. **Batch Processing** (orchestrator + agents)
   - Process multiple claims in parallel
   - CSV input/output

## 🛠️ Development Workflow

### Local Development (Windows ARM64)

```powershell
# 1. Edit code
notepad workflow_claims_hosted.py

# 2. Test locally (no Docker!)
python workflow_claims_hosted.py
# → HTTP server on localhost:8088

# 3. Test API
curl http://localhost:8088/health

# 4. Deploy to Azure
azd up
# → Builds in cloud (linux/amd64)
# → No local Docker needed! ✅
```

### Testing After Deployment

**Option 1: Azure Portal Playground**
1. Open https://ai.azure.com
2. Navigate to Agents → Hosted Agents
3. Select frontier-claims-processor
4. Test in playground

**Option 2: REST API**
```powershell
# Get token
$token = az account get-access-token --resource https://cognitiveservices.azure.com --query accessToken -o tsv

# Call agent
Invoke-RestMethod -Uri "https://YOUR_PROJECT.services.ai.azure.com/api/agents/responses" `
  -Method POST `
  -Headers @{"Authorization"="Bearer $token"; "Content-Type"="application/json"} `
  -Body '{"input":{"messages":[{"role":"user","content":"Car accident, $2,500"}]},"agent":{"name":"frontier-claims-processor","version":"1"}}'
```

## 📊 Monitoring

### View Traces

**Azure AI Foundry Portal:**
- Agents → Hosted Agents → frontier-claims-processor → Traces

**Application Insights:**
- Transaction search
- Filter by Operation Name = "workflow_execution"
- View timing, inputs, outputs

**AI Toolkit (Local):**
1. Install AI Toolkit extension in VS Code
2. Start collector
3. Set `OTEL_EXPORTER_ENDPOINT=http://localhost:4317`
4. Run workflow locally
5. View traces in AI Toolkit panel

## 🔧 Troubleshooting

### Common Issues

**Build fails:** Check Dockerfile syntax, verify all COPY paths exist

**Deployment fails:** Verify Azure OpenAI credentials in .env

**Agent not responding:** Check health endpoint, view Application Insights logs

**Import errors:** Ensure models.py is copied to container (Dockerfile line 58)

**Data not found:** CSV files are optional - workflow uses API input instead

For detailed troubleshooting, see `claims/README.md` → Troubleshooting section.

## 📖 Additional Resources

### Microsoft Documentation
- [Azure AI Foundry Hosted Agents](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/hosted-agents)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)

### Sample Code
- [Foundry Samples](https://github.com/azure-ai-foundry/foundry-samples)
- [Agent Framework Examples](https://github.com/microsoft/agent-framework/tree/main/python/samples)

## 🎯 Next Steps

### Immediate Actions

1. ✅ Deploy claims workflow
   ```powershell
   cd hosted_agents\claims
   azd up
   ```

2. 🧪 Test in playground
   - Open Azure AI Foundry portal
   - Test with sample claim

3. 📊 Monitor execution
   - View traces in portal
   - Check Application Insights

### Future Enhancements

- 🔗 Publish to M365 Copilot
- 🤖 Create Copilot Studio actions
- 🔧 Add MCP server tools
- 📡 Enable OAuth passthrough
- 🚀 Migrate other workflows (new business, underwriting)

## 📞 Support

**Issues with deployment?**
- Check `claims/README.md` troubleshooting section
- Review Application Insights logs
- Open issue on GitHub: microsoft/agent-framework

**Questions about hosted agents?**
- Microsoft Learn Q&A: https://learn.microsoft.com/answers/tags/azure-ai-foundry
- Azure Support: https://portal.azure.com/#create/Microsoft.Support

---

**Ready to deploy?** Start with `claims/README.md` and run `azd up`! 🚀
