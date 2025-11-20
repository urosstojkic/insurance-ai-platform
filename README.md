# Insurance AI Platform

A complete AI-powered insurance company built with Microsoft Agent Framework. This platform demonstrates multi-agent workflows for insurance underwriting, claims processing, and policy management.

## 🎯 Overview

This is a standalone project showcasing:
- **Frontier Insurance**: A complete AI insurance company with quote-to-policy and claims workflows
- **Underwriting Agents**: Multi-agent insurance application underwriting
- **Claims Processing**: Single and batch claims processing with agent pipelines
- **DevUI Integration**: Visual workflow debugging and execution

## 🏗️ Project Structure

```
insurance-ai-platform/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── pyproject.toml                     # Project configuration
├── .env.example                       # Environment variables template
├── .env                              # Your Azure OpenAI credentials
│
├── frontier_insurance/                # Complete AI insurance company
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── QUICKSTART.md
│   ├── DIAGRAMS.md
│   ├── models.py
│   ├── workflow_newbusiness.py
│   ├── workflow_claims.py
│   ├── data/
│   │   ├── customers.csv
│   │   ├── policies.csv
│   │   └── claims.csv
│   └── output/
│
├── underwriting/                      # Insurance underwriting workflows
│   ├── workflow.py
│   ├── .env
│   └── output/
│
├── claims_single/                     # Single claim processing
│   ├── workflow_claims.py
│   ├── .env
│   └── output/
│
├── claims_batch/                      # Batch claims processing
│   ├── workflow_batch_full.py
│   ├── sample_fnol_data.csv
│   ├── .env
│   └── output/
│
└── docs/
    ├── INSTALLATION.md
    ├── USAGE.md
    └── ARCHITECTURE.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Azure OpenAI account with GPT-4 access

### Installation

> **📖 Complete Setup Guide:** See [DEVELOPER_SETUP.md](DEVELOPER_SETUP.md) for step-by-step instructions, troubleshooting, and best practices.

1. **Clone or download this project**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   
   Copy `.env.example` to `.env` and fill in your Azure OpenAI credentials:
   ```
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=gpt-5
   AZURE_OPENAI_ENDPOINT=your-endpoint-here
   AZURE_OPENAI_API_VERSION=2024-10-21
   ```

### Running Workflows

#### Option 1: Run All Workflows Together (Recommended)

```bash
cd insurance-ai-platform
devui . --port 8080
```

Then open http://localhost:8080 and select from:
- Frontier Insurance - New Business
- Frontier Insurance - Claims Processing  
- Underwriting Workflow
- Claims Processing (Single)
- Batch Claims Processing

#### Option 2: Run Individual Workflows

**Frontier Insurance:**
```bash
cd frontier_insurance
devui . --port 8097
```

**Underwriting:**
```bash
cd underwriting
python workflow.py
```

**Claims (Single):**
```bash
cd claims_single
python workflow_claims.py
```

**Claims (Batch):**
```bash
cd claims_batch
python workflow_batch_full.py
```

## 📊 Workflows Overview

### 1. Frontier Insurance - New Business
**Purpose**: Complete quote-to-policy issuance workflow

**Agents**: Quote → Fraud Detection → Underwriting → Pricing → Policy Admin → Billing

**Input**: Customer name (e.g., "Alice Johnson") or empty for first customer

**Output**: 
- Complete application report (markdown)
- New policy appended to `data/policies.csv`

### 2. Frontier Insurance - Claims Processing
**Purpose**: FNOL to settlement workflow

**Agents**: Claims Intake → Fraud Detection → Claims Adjuster → Payment

**Input**: Claim description or empty for sample claim

**Output**:
- Complete claim report (markdown)
- New claim appended to `data/claims.csv`

### 3. Underwriting Workflow
**Purpose**: 4-tier risk classification for insurance applications

**Agents**: Intake → Financial Review → Medical Review → Customer Profile → Risk Summarizer

**Input**: Applicant information

**Output**: Risk classification (A/B/C/D) with detailed report

### 4. Claims Processing (Single)
**Purpose**: Process individual insurance claims through 5-agent pipeline

**Agents**: Intake → Fraud → Coverage → Damage → Adjuster

**Input**: Claim narrative

**Output**: Settlement decision with detailed rationale

### 5. Batch Claims Processing
**Purpose**: Process multiple claims from CSV file

**Agents**: Orchestrator → Agent Pipeline → Results Collector

**Input**: CSV content with multiple claims

**Output**: 
- Batch processing report
- Results CSV with all decisions

## 🔧 Configuration

### Environment Variables

All workflows use the same environment variables. You can:

1. **Use root `.env` file** (recommended): Set credentials once in the root directory
2. **Use individual `.env` files**: Each workflow folder has its own `.env`

The workflows will automatically use Azure OpenAI credentials from the nearest `.env` file.

### Customizing Workflows

Edit agent instructions in workflow files:
- `frontier_insurance/workflow_newbusiness.py` - Underwriting rules, pricing discounts
- `frontier_insurance/workflow_claims.py` - Claims settlement policies
- `underwriting/workflow.py` - Risk classification criteria
- `claims_single/workflow_claims.py` - Claims processing rules
- `claims_batch/workflow_batch_full.py` - Batch processing logic

## 📚 Documentation

- **[Installation Guide](docs/INSTALLATION.md)** - Detailed setup instructions
- **[Usage Guide](docs/USAGE.md)** - How to use each workflow
- **[Architecture](docs/ARCHITECTURE.md)** - System design and agent specifications
- **[Frontier Insurance README](frontier_insurance/README.md)** - Complete insurance company docs

## 🎓 Learning Resources

This project demonstrates:
- Multi-agent orchestration with Microsoft Agent Framework
- Conditional workflow routing based on agent decisions
- Type-safe agent responses with Pydantic models
- CSV-based data persistence
- DevUI visual workflow debugging
- Batch processing with orchestrator patterns

## 📊 Sample Data

The project includes:
- **10 customer profiles** in `frontier_insurance/data/customers.csv`
- **9 insurance policies** in `frontier_insurance/data/policies.csv`
- **5 historical claims** in `frontier_insurance/data/claims.csv`
- **10 FNOL claims** in `claims_batch/sample_fnol_data.csv`

## 🔍 Verifying Installation

Run this test to verify everything works:

```bash
cd insurance-ai-platform
python -c "from agent_framework import WorkflowBuilder; from agent_framework.azure import AzureOpenAIChatClient; print('✅ Agent Framework imported successfully')"
```

## 🚨 Troubleshooting

**Issue**: "Module 'agent_framework' not found"
- **Fix**: `pip install azure-ai-agent-framework`

**Issue**: "Azure OpenAI authentication failed"
- **Fix**: Check your `.env` file has correct API key and endpoint

**Issue**: "DevUI won't start"
- **Fix**: Ensure port 8080 is not in use, or use different port: `devui . --port 8090`

**Issue**: "Workflows not showing in DevUI"
- **Fix**: Run DevUI from the root `insurance-ai-platform` folder or specific workflow folder

## 📝 License

This project demonstrates the use of Microsoft Agent Framework for insurance workflows.

## 🤝 Contributing

This is a demonstration project. To extend:
1. Add new agents in workflow files
2. Create new workflows by copying existing ones
3. Modify Pydantic models in `models.py` files
4. Update mock data in CSV files

## 📧 Support

For issues with:
- **Agent Framework**: https://github.com/microsoft/agent-framework
- **This project**: Check documentation in `docs/` folder

---

**Built with Microsoft Agent Framework** | **Production-Ready Patterns** | **Ready to Demo**
