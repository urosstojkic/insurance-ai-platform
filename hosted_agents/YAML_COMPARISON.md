# Quick Reference: Old vs New YAML Configurations

## ❌ OLD: Prompt-Based Agent YAML (ai_foundry/agents/claims_intake/agent.yaml)

**Purpose:** Configuration for AI Foundry's prompt-based agents (no code)

```yaml
# This is for PROMPT-BASED agents (not hosted agents)
name: frontier-claims-intake
version: 1.0.0
description: Expert claims intake specialist...

# Model configuration (uses Azure OpenAI directly)
model:
  provider: azure_openai
  deployment: gpt-4o
  api_version: 2024-08-01-preview
  temperature: 0.3
  max_tokens: 2000

# Agent instructions (prompt)
instructions: |
  You are an expert claims intake specialist...

# Response format (JSON schema)
response_format:
  type: json_schema
  schema:
    type: object
    properties:
      claim_number: ...

# AI Foundry project reference
ai_foundry:
  project_id: ""
  workspace_id: ""
  agent_id: frontier-claims-intake
```

**Deployment Method:** 
- Manual creation in AI Foundry portal
- SDK: `client.agents.create_agent(name=..., instructions=...)`

**Runtime:**
- Runs on AI Foundry's managed prompt-based agent infrastructure
- No containers
- No custom code

---

## ✅ NEW: Hosted Agent YAML (hosted_agents/claims/agent.yaml)

**Purpose:** Configuration for containerized code-based agents

```yaml
# This is for HOSTED agents (containerized code)
name: frontier-claims-processor
version: "1.0"
description: Complete claims processing workflow...

# Container configuration (REQUIRED for hosted agents)
container:
  # Protocol versions
  protocol_versions:
    - protocol: responses
      version: v1
  
  # Resource allocation
  resources:
    cpu: "1"
    memory: "2Gi"
  
  # Auto-scaling
  replicas:
    min: 1
    max: 3
  
  # HTTP port (hosting adapter)
  port: 8088
  
  # Environment variables
  environment:
    AZURE_OPENAI_ENDPOINT: "${AZURE_OPENAI_ENDPOINT}"
    AZURE_OPENAI_API_KEY: "${AZURE_OPENAI_API_KEY}"
    AZURE_OPENAI_DEPLOYMENT_NAME: "${AZURE_OPENAI_DEPLOYMENT_NAME}"

# Deployment configuration
deployment:
  registry: "${AZURE_CONTAINER_REGISTRY}"
  image_name: "frontier-claims-processor"
  image_tag: "${IMAGE_TAG:-latest}"
  
  health_check:
    path: "/health"
    interval: 30
    timeout: 10
```

**Deployment Method:**
- Automated deployment via `azd up`
- Builds Dockerfile in Azure Container Registry
- Creates hosted agent version in AI Foundry

**Runtime:**
- Runs in managed containers on Azure
- Auto-scaling (1-3 replicas)
- Built-in tracing to Application Insights
- Custom code (Python) in container

---

## 🔍 Key Differences

| Feature | Prompt-Based (OLD) | Hosted Agent (NEW) |
|---------|-------------------|-------------------|
| **Code** | No code (prompt only) | Full Python code |
| **Container** | Not containerized | Dockerized |
| **Deployment** | Portal or SDK | `azd up` |
| **Scaling** | Managed by AI Foundry | Configurable (1-3 replicas) |
| **Resources** | Fixed | Configurable (CPU/memory) |
| **Protocol** | Internal | Responses API v1 |
| **Port** | N/A | 8088 (HTTP) |
| **Health Check** | N/A | `/health` endpoint |
| **Tracing** | Basic | OpenTelemetry + App Insights |
| **Complexity** | Simple (single agent) | Advanced (workflows, multi-agent) |

---

## 📦 File Structure Comparison

### OLD Structure (ai_foundry/)

```
ai_foundry/
├── agents/
│   ├── claims_intake/
│   │   └── agent.yaml              # Prompt-based config
│   ├── fraud_detection/
│   │   └── agent.yaml              # Prompt-based config
│   └── claims_adjuster/
│       └── agent.yaml              # Prompt-based config
│
└── workflows/
    └── claims_processing/
        └── workflow.yaml           # Workflow orchestration config
                                    # (for Foundry Workflows UI)
```

**Purpose:** Define individual prompt-based agents and workflow connections in AI Foundry UI

---

### NEW Structure (hosted_agents/claims/)

```
hosted_agents/claims/
├── agent.yaml                      # Hosted agent configuration
├── workflow_claims_hosted.py       # Complete workflow code
├── Dockerfile                      # Container definition
├── requirements.txt                # Python dependencies
├── .env.template                   # Environment variables
└── README.md                       # Deployment guide
```

**Purpose:** Deploy entire workflow as a single containerized hosted agent

---

## 🚀 Migration Path

### Step 1: Understand What You Had

**Your old files (ai_foundry/):**
- ✅ Good documentation of agent responsibilities
- ✅ Useful for understanding workflow structure
- ❌ NOT compatible with hosted agents
- ❌ Require manual import to Foundry Workflows UI

### Step 2: What We Built (hosted_agents/claims/)

**Your new files:**
- ✅ Complete containerized workflow
- ✅ Automated deployment via azd
- ✅ Production-ready hosted agent
- ✅ Windows ARM64 friendly (no local Docker)

### Step 3: Keep or Delete Old Files?

**Recommendation: KEEP for reference**

The old YAML files are still useful as:
- Documentation of agent roles and responsibilities
- Schema reference for structured outputs
- Workflow design documentation

But they won't be deployed as hosted agents.

**To avoid confusion, add a README:**

```powershell
# Create README in old directory
@"
# Legacy AI Foundry Configuration (Prompt-Based Agents)

⚠️ **Note:** These YAML files are for prompt-based agents and Foundry Workflows UI.

For **hosted agents** deployment, see: `../hosted_agents/claims/`

## Purpose

This directory contains legacy configurations used for:
- Understanding agent responsibilities
- Documenting workflow structure
- Reference for structured output schemas

## Migration Status

✅ **Migrated to hosted agents:** See `hosted_agents/claims/`
- agent.yaml → Container-based configuration
- workflow.yaml → Code-first workflow (workflow_claims_hosted.py)
- All agents → Consolidated in single workflow

## Do Not Deploy

These files are kept for reference only. 
To deploy, use the hosted agents version instead.
"@ | Out-File -FilePath "ai_foundry\README.md"
```

---

## 💡 When to Use Which Approach

### Use Prompt-Based Agents (OLD) When:
- ✅ Simple single-agent tasks
- ✅ No custom code needed
- ✅ Quick prototyping in portal
- ✅ Learning AI Foundry basics

### Use Hosted Agents (NEW) When:
- ✅ Complex multi-agent workflows
- ✅ Custom Python code required
- ✅ Need auto-scaling and production deployment
- ✅ Want containerized, version-controlled agents
- ✅ **Your use case: Frontier Insurance workflows** ✅

---

## 🎯 Summary

**Your old YAML files (ai_foundry/):**
- Designed for prompt-based agents
- NOT compatible with hosted agents
- Keep for reference/documentation

**Your new files (hosted_agents/claims/):**
- Designed for hosted agents
- Production-ready containerized deployment
- Deploy with `azd up`

**Bottom line:** You needed completely different YAML schema for hosted agents! The old files were a good starting point for understanding the workflow, but hosted agents require containerization configuration (resources, replicas, health checks, etc.) that prompt-based agents don't need.
