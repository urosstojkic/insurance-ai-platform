# Microsoft AI Foundry Integration

This directory contains configuration and deployment artifacts for making Insurance AI Platform agents and workflows available as persistent, reusable resources in Microsoft AI Foundry, Microsoft 365 Copilot, and Copilot Studio.

## Directory Structure

```
ai_foundry/
├── agents/                    # Agent definitions
│   ├── claims_intake/        # Claims Intake Agent
│   ├── fraud_detection/      # Fraud Detection Agent
│   ├── claims_adjuster/      # Claims Adjuster Agent
│   ├── quote_agent/          # Quote Generation Agent
│   ├── underwriting_agent/   # Underwriting Agent
│   ├── pricing_agent/        # Pricing Agent
│   ├── policy_admin/         # Policy Administration Agent
│   └── billing_agent/        # Billing Agent
│
├── workflows/                 # Workflow definitions
│   ├── claims_processing/    # Claims Processing Workflow
│   └── new_business/         # New Business Workflow
│
├── connectors/               # Integration connectors
│   ├── copilot_studio/      # Copilot Studio actions
│   └── m365/                # M365 Copilot plugins
│
├── deployment/              # Deployment scripts
│   ├── deploy_to_foundry.py
│   ├── register_agents.py
│   └── setup_connectors.py
│
└── state/                   # State management
    ├── state_manager.py
    └── checkpoint_handler.py
```

## Features

### ✅ Persistent Agents
- Agent configurations stored as declarative YAML
- Versioned and discoverable in AI Foundry
- Reusable across projects

### ✅ Stateful Workflows
- Workflow definitions stored as YAML
- Importable into **Foundry Workflows UI** visual builder
- Support for visual editing with YAML backing
- Version history and Power Fx expressions
- Workflow state persistence and recovery
- Checkpoint management for long-running processes
- Execution history tracking

### ✅ Multi-Platform Integration
- **AI Foundry**: Native project integration
- **Copilot Studio**: Custom actions and skills
- **Microsoft 365 Copilot**: Plugin manifests

## Quick Start

### 1. Deploy Agents to AI Foundry

```bash
python ai_foundry/deployment/deploy_to_foundry.py
```

This deploys all 8 agents to your AI Foundry project.

### 2. Import Workflows to Foundry Workflows UI

Workflows are now imported via the visual Foundry Workflows UI (announced at Ignite 2024):

1. Go to https://ai.azure.com → Build → Create new workflow
2. Choose **Sequential** workflow type
3. Toggle to **YAML view**
4. Copy content from `ai_foundry/workflows/<workflow-name>/workflow.yaml`
5. Paste and toggle back to **Visualizer**
6. Save to create version 1

📘 **Detailed Guide**: [Import Workflows to Foundry UI](./workflows/IMPORT_TO_FOUNDRY_UI.md)

### 3. Setup Connectors (Optional)

```bash
python ai_foundry/deployment/setup_connectors.py
```

For Copilot Studio and M365 Copilot integration.

## Usage

### From AI Foundry

```python
from azure.ai.projects import AIProject Client

client = AIProjectClient.from_connection_string(conn_str)
agent = client.agents.get("frontier-claims-intake")
result = await agent.run({"claim_description": "..."})
```

### From Copilot Studio

Use the custom actions in your copilot topics:
- `ProcessClaim` - Complete claims workflow
- `GenerateQuote` - New business workflow
- `AssessFraud` - Fraud detection only

### From Microsoft 365 Copilot

Install the plugin and use natural language:
```
"Process this insurance claim for policy POL-2024-001..."
"Generate a quote for auto insurance with $100K coverage..."
```

## Agent Metadata

Each agent includes:
- **Name**: Human-readable identifier
- **Description**: Purpose and capabilities
- **Instructions**: System prompts and behavior
- **Parameters**: Input/output schemas
- **Version**: Semantic versioning
- **Dependencies**: Required services and models

## State Management

Workflow state is automatically persisted to:
- **Cosmos DB**: Production state and checkpoints
- **Local Storage**: Development and testing
- **AI Foundry**: Managed state service (optional)

## Documentation

- [**Workflow Import Guide**](./workflows/IMPORT_TO_FOUNDRY_UI.md) - **NEW**: Import workflows to Foundry Workflows UI
- [Complete Deployment Guide](./docs/COMPLETE_GUIDE.md) - Full deployment and usage documentation
- [Agent Configuration Guide](./docs/agent_configuration.md)
- [Workflow Persistence Guide](./docs/workflow_persistence.md)
- [Copilot Studio Integration](./docs/copilot_studio.md)
- [M365 Copilot Plugins](./docs/m365_plugins.md)
