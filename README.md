# Insurance AI Platform

A comprehensive AI-powered insurance platform showcasing **three different implementation approaches** using Microsoft Agent Framework and Azure AI Foundry. Demonstrates multi-agent workflows for complete insurance operations from quote to settlement.

## 🎯 Overview

This project showcases **Frontier Insurance**, a complete AI insurance company, implemented in three ways:

1. 🏠 **Local Agent Execution** - Agents run locally with CSV database
2. ☁️ **Azure Deployment** - Production APIs + Cosmos DB + Container Apps
3. 🚀 **AI Foundry Published Agents** - Managed agents via REST API (newest!)

Plus **legacy examples** for learning: underwriting, single claims, and batch claims processing.

## 🏗️ Project Structure

```
insurance-ai-platform/
├── README.md                                    # This file
├── requirements.txt                             # Python dependencies
├── CHANGELOG.md                                 # Version history
├── .env.example                                 # Environment template
│
├── 🚀 AI Foundry Implementation (Production Ready - v1.1.0)
│   ├── workflow_frontier_claims_foundry.py      # Claims via published agents
│   ├── workflow_frontier_newbusiness_foundry.py # New business via published agents
│   └── AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md     # Complete guide
│
├── 🏠 Local Implementation (CSV Database)
│   └── frontier_insurance/
│       ├── workflow_claims.py                   # Local claims workflow
│       ├── workflow_newbusiness.py              # Local new business workflow
│       ├── models.py                            # Pydantic models
│       ├── data/                                # CSV database
│       │   ├── customers.csv
│       │   ├── policies.csv
│       │   └── claims.csv
│       └── output/                              # Generated reports
│
├── ☁️ Azure Deployment (APIs + Cosmos DB)
│   ├── infrastructure/                          # Bicep templates
│   │   ├── bicep/                              # Infrastructure as Code
│   │   ├── api/                                # API configurations
│   │   └── database/                           # Cosmos DB setup
│   ├── hosted_agents/                          # Container-ready agents
│   ├── ai_foundry/                             # Agent deployment scripts
│   │   ├── deployment/
│   │   │   ├── deploy_to_foundry.py
│   │   │   └── sync_from_foundry.py
│   │   └── agents/                             # Agent definitions
│   └── DEPLOYMENT_GUIDE.md
│
└── 📚 Legacy Examples (Learning Resources)
    ├── underwriting/                            # 4-tier risk classification
    ├── claims_single/                           # Single claim processing
    └── claims_batch/                            # Batch claims processing
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Azure OpenAI account with GPT-4 access
- (Optional) Azure CLI for AI Foundry workflows: `az login`

### Installation

> **📖 Complete Setup Guide:** See [DEVELOPER_SETUP.md](DEVELOPER_SETUP.md) for step-by-step instructions, troubleshooting, and best practices.

1. **Clone or download this project**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   
   Copy `.env.example` to `.env` and fill in your credentials:
   ```bash
   # Required for all local workflows
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=gpt-5
   AZURE_OPENAI_ENDPOINT=your-endpoint-here
   
   # Required only for AI Foundry workflows
   AI_FOUNDRY_BASE_URL=https://your-project.services.ai.azure.com/...
   ```

### Choose Your Implementation

**🚀 Recommended: AI Foundry (Newest!)**
```bash
# Requires: az login (Azure AD authentication)
python workflow_frontier_claims_foundry.py
python workflow_frontier_newbusiness_foundry.py
```

**🏠 Local Execution (Simplest)**
```bash
cd frontier_insurance
devui . --port 8097
# or directly: python workflow_claims.py
```

**☁️ Azure Deployment (Production)**
```bash
# See infrastructure/README.md for deployment
# Requires Azure subscription and infrastructure setup
```

## 📊 Implementation Comparison

| Feature | 🚀 AI Foundry | 🏠 Local | ☁️ Azure Deployed |
|---------|--------------|----------|-------------------|
| **Deployment** | Agents in Azure AI Foundry | Run on local machine | APIs + AI Foundry agents |
| **Database** | CSV files (dev) | CSV files | Cosmos DB |
| **Authentication** | Azure AD (automatic) | API keys | Azure AD Managed Identity |
| **Scaling** | Auto-scaled by Azure | Single machine | Azure auto-scale (APIs + agents) |
| **Management** | AI Foundry portal | Code-based | Infrastructure as Code + AI Foundry |
| **Monitoring** | Built-in tracing | Local logs | Application Insights + AI Foundry |
| **Best For** | Quick testing + learning | Development + demos | Enterprise production |
| **Setup Time** | ~30 min (publish agents) | ~5 min | ~2 hours (infrastructure + agents) |

### 🚀 AI Foundry Published Agents (Recommended!)

**Status**: ✅ Production Ready (v1.1.0)

Use published agents managed in Azure AI Foundry - no local agent execution, no containers!

#### Claims Processing
```bash
python workflow_frontier_claims_foundry.py [claim_number]
```
**Workflow**: Claims Intake → Fraud Detection → Claims Adjuster → Billing
- ✅ Azure AD authentication (no API keys)
- ✅ REST API calls to published agents
- ✅ Centralized version control
- ✅ Built-in monitoring & tracing
- 📄 Output: `claim_foundry_YYYYMMDD_HHMMSS.md`

#### New Business
```bash
python workflow_frontier_newbusiness_foundry.py [customer_name]
```
**Workflow**: Quote → Fraud → Underwriting → Pricing → Policy → Billing
- ✅ 6 agents orchestrated via REST API
- ✅ Complete quote-to-policy automation
- ✅ Fully tested and validated
- 📄 Output: `new_business_foundry_YYYYMMDD_HHMMSS.md`

**Benefits**:
- ✨ Simpler than containerized deployment
- 🔄 Version control for agents (v1, v2, etc.)
- 📊 Built-in monitoring in AI Foundry
- 🚀 No Docker/container complexity
- ⚡ Fast iteration (update agents in portal)

> 📖 **Complete Guide**: [AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md](AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md)

---

### 🏠 Local Agent Execution

**Status**: ✅ Fully Functional

Agents run locally using Microsoft Agent Framework with CSV database storage.

#### Claims Processing (Local)
```bash
cd frontier_insurance
python workflow_claims.py
# or via DevUI: devui . --port 8097
```

#### New Business (Local)
```bash
cd frontier_insurance
python workflow_newbusiness.py
# or via DevUI: devui . --port 8097
```

**Best For**:
- 🎓 Learning and experimentation
- 🔬 Local development and testing
- 📽️ Demos without Azure infrastructure
- 🐛 Debugging agent behavior

**Features**:
- Local CSV database (`data/*.csv`)
- DevUI visual debugging
- Complete control over agent code
- No cloud dependencies (except Azure OpenAI)

---

### ☁️ Azure Deployment

**Status**: ✅ Production Ready (uses AI Foundry agents)

Full production deployment with REST APIs, Cosmos DB, and AI Foundry published agents.

#### Architecture
- **Frontend**: REST APIs (FastAPI) - Azure Container Apps
- **Agents**: AI Foundry published agents (REST API calls)
- **Database**: Cosmos DB with RBAC
- **Authentication**: Azure AD Managed Identity
- **Monitoring**: Application Insights

#### Deployment
```bash
cd infrastructure
# See DEPLOYMENT_GUIDE_FOUNDRY.md for complete instructions
./deploy.sh
```

**Post-Deployment Setup**:
1. Grant AI Foundry access to Managed Identity (Azure Portal)
2. Grant Cosmos DB access: `./grant-cosmos-access.sh`
3. Test endpoints: See [API_TEST_COMMANDS.md](API_TEST_COMMANDS.md)

**Components**:
- `infrastructure/bicep/` - Infrastructure as Code (with AI Foundry integration)
- `src/api/app.py` - FastAPI with AI Foundry agent calls
- `src/api/foundry_client.py` - REST client for published agents
- `src/api/foundry_agents.py` - 8 agent wrapper functions
- `ai_foundry/agents/` - Agent definitions (published to AI Foundry)

**Best For**:
- 🏢 Enterprise production deployments
- 📈 High-scale operations with auto-scaling
- 🔐 Advanced security (Azure AD authentication)
- 🌐 Public API access with centralized agent management

> 📖 **Deployment Guides**: 
> - [DEPLOYMENT_GUIDE_FOUNDRY.md](DEPLOYMENT_GUIDE_FOUNDRY.md) - Complete deployment steps
> - [AZURE_FOUNDRY_INTEGRATION.md](AZURE_FOUNDRY_INTEGRATION.md) - Technical architecture
> - [API_TEST_COMMANDS.md](API_TEST_COMMANDS.md) - Testing the deployed APIs

---

### 📚 Legacy Examples

Learning resources showing foundational patterns:

#### 1. Underwriting Workflow
```bash
cd underwriting
python workflow.py
```
**Purpose**: 4-tier risk classification (A/B/C/D)  
**Agents**: Intake → Financial → Medical → Profile → Risk Summarizer

#### 2. Single Claim Processing
```bash
cd claims_single
python workflow_claims.py
```
**Purpose**: Process individual claims  
**Agents**: Intake → Fraud → Coverage → Damage → Adjuster

#### 3. Batch Claims Processing
```bash
cd claims_batch
python workflow_batch_full.py
```
**Purpose**: Process multiple claims from CSV  
**Agents**: Orchestrator → Pipeline → Results Collector

**Note**: These examples demonstrate core patterns used in Frontier Insurance but with simpler implementations.

## 🎓 Learning Path

**New to Multi-Agent Systems?** Start here:

1. 📚 **Begin with Legacy Examples** (`underwriting/`, `claims_single/`)
   - Simple, focused workflows
   - Learn agent communication patterns
   - Understand Pydantic models

2. 🏠 **Try Local Frontier Insurance** (`frontier_insurance/`)
   - Complete business workflows
   - CSV database persistence
   - DevUI visualization

3. 🚀 **Explore AI Foundry** (`workflow_frontier_*_foundry.py`)
   - Published agent management
   - REST API integration
   - Azure AD authentication

4. ☁️ **Deploy to Azure** (`infrastructure/`)
   - Production-ready infrastructure
   - Cosmos DB integration
   - Scalable architecture

## 🔧 Configuration

### Environment Variables

Set up `.env` in the root directory (recommended) or in individual folders:

```bash
# Required for all implementations
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=gpt-5
AZURE_OPENAI_ENDPOINT=your-endpoint
AZURE_OPENAI_API_VERSION=2024-10-21

# Required only for AI Foundry workflows
AI_FOUNDRY_BASE_URL=https://your-project.services.ai.azure.com/api/projects/your-project
```

**Note**: AI Foundry workflows use Azure AD authentication. Run `az login` before executing.

## 📚 Documentation

### Getting Started
- **[DEVELOPER_SETUP.md](DEVELOPER_SETUP.md)** - Complete setup guide with troubleshooting
- **[Frontier Insurance README](frontier_insurance/README.md)** - Business logic and architecture
- **[QUICK_START.md](QUICK_START.md)** - 5-minute getting started guide

### Implementation Guides
- **[AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md](AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md)** - AI Foundry published agents guide
- **[DEPLOYMENT_GUIDE_FOUNDRY.md](DEPLOYMENT_GUIDE_FOUNDRY.md)** - Azure deployment with AI Foundry integration
- **[AZURE_FOUNDRY_INTEGRATION.md](AZURE_FOUNDRY_INTEGRATION.md)** - Technical architecture and authentication
- **[API_TEST_COMMANDS.md](API_TEST_COMMANDS.md)** - Testing deployed APIs (PowerShell commands)
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Legacy deployment guide (pre-AI Foundry)
- **[CHANGELOG.md](CHANGELOG.md)** - Version history and release notes

### Architecture
- **[ARCHITECTURE_OVERVIEW.md](ARCHITECTURE_OVERVIEW.md)** - System design and patterns
- **[frontier_insurance/ARCHITECTURE.md](frontier_insurance/ARCHITECTURE.md)** - Detailed agent specifications
- **[infrastructure/README.md](infrastructure/README.md)** - Azure infrastructure details

## 🎯 Use Cases Demonstrated

This project shows how to build:

✅ **Multi-Agent Workflows**
- Conditional routing based on agent decisions
- Sequential and parallel agent execution
- Agent-to-agent communication

✅ **Type-Safe Systems**
- Pydantic models for structured outputs
- JSON schema validation
- Type hints throughout

✅ **Multiple Deployment Options**
- Local development (CSV storage)
- Cloud-managed agents (AI Foundry)
- Full Azure deployment (Cosmos DB + APIs)

✅ **Production Patterns**
- Error handling and retry logic
- Logging and monitoring
- Authentication (API keys + Azure AD)
- DevUI debugging integration

## 📊 Sample Data

The project includes realistic insurance data:
- **10 customer profiles** in `frontier_insurance/data/customers.csv`
- **9+ insurance policies** in `frontier_insurance/data/policies.csv`
- **5+ historical claims** in `frontier_insurance/data/claims.csv`
- **10 FNOL claims** in `claims_batch/sample_fnol_data.csv`

## 🔍 Verifying Installation

Run this test to verify everything works:

```bash
cd insurance-ai-platform
python -c "from agent_framework import WorkflowBuilder; from agent_framework.azure import AzureOpenAIChatClient; print('✅ Agent Framework imported successfully')"
```

## 🚨 Troubleshooting

**Issue**: "Module 'agent_framework' not found"
- **Fix**: `pip install -r requirements.txt`

**Issue**: "Azure OpenAI authentication failed"
- **Fix**: Check your `.env` file has correct API key and endpoint

**Issue**: "AI Foundry 401 Unauthorized"
- **Fix**: Run `az login` to authenticate with Azure AD

**Issue**: "DevUI won't start"
- **Fix**: Ensure port is not in use, or use: `devui . --port 8090`

**Issue**: "Workflows not showing in DevUI"
- **Fix**: Run DevUI from the correct folder (root or specific workflow folder)

## 🤝 Contributing

This is a demonstration project. To extend:

1. **Add New Agents**: Modify workflow files or create new ones
2. **Customize Business Logic**: Edit agent prompts and decision rules
3. **Add Data Sources**: Extend beyond CSV to databases
4. **Create New Workflows**: Copy existing patterns

### Project Evolution

- **v1.0.0** (Nov 2024): Initial release with local execution
- **v1.1.0** (Nov 2025): Added AI Foundry published agents + Azure deployment

See [CHANGELOG.md](CHANGELOG.md) for complete history.

## 📝 License

This project demonstrates the use of Microsoft Agent Framework for insurance workflows.

## 📧 Support

For issues with:
- **Agent Framework**: https://github.com/microsoft/agent-framework
- **Azure AI Foundry**: https://learn.microsoft.com/azure/ai-foundry/
- **This Project**: See documentation in this repository

---

**Three Ways to Deploy** | **Production-Ready Patterns** | **Built with Microsoft Agent Framework**
