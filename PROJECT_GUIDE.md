# Insurance AI Platform - Project Guide

## Quick Links

- **[Installation Guide](docs/INSTALLATION.md)** - Complete setup instructions
- **[Usage Guide](docs/USAGE.md)** - How to run each workflow
- **[Architecture](docs/ARCHITECTURE.md)** - System design and technical details

## Getting Started in 5 Minutes

### 1. Install Dependencies

```powershell
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure Azure OpenAI

Copy `.env.example` to `.env` and fill in your credentials:

```env
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
```

### 3. Validate Setup

```powershell
python test_setup.py
```

Expected output: All checks ✅ PASS

### 4. Launch DevUI

```powershell
python run.py
# Or on Windows:
run.bat
```

Browser will open at http://localhost:8080

### 5. Run Your First Workflow

1. Select **"Frontier Insurance - New Business"** from dropdown
2. Click **"Load Example Customer"** or paste customer data
3. Click **"Run Workflow"**
4. Watch agents process the application in real-time
5. Download results from `frontier_insurance/output/`

## Project Structure

```
insurance-ai-platform/
├── frontier_insurance/          # Complete AI insurance company
│   ├── workflow_newbusiness.py  # Application → Policy workflow
│   ├── workflow_claims.py       # FNOL → Settlement workflow
│   ├── models.py                # Pydantic data models
│   ├── data/                    # CSV databases
│   │   ├── customers.csv
│   │   ├── policies.csv
│   │   └── claims.csv
│   ├── output/                  # Generated reports (auto-created)
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── QUICKSTART.md
│   └── DIAGRAMS.md
│
├── underwriting/                # 4-tier risk classification
│   ├── workflow.py
│   └── underwriting_output/     # Reports (auto-created)
│
├── claims_single/               # Single claim processing
│   ├── workflow_claims.py
│   └── claims_output/           # Reports (auto-created)
│
├── claims_batch/                # Batch claims processing
│   ├── workflow_batch_full.py
│   └── batch_output/            # Reports (auto-created)
│
├── docs/                        # Documentation
│   ├── INSTALLATION.md
│   ├── USAGE.md
│   └── ARCHITECTURE.md
│
├── .env.example                 # Environment template
├── .env                         # Your credentials (gitignored)
├── requirements.txt             # Python dependencies
├── pyproject.toml               # Project metadata
├── run.py                       # Cross-platform launcher
├── run.bat                      # Windows launcher
├── test_setup.py                # Validation script
└── README.md                    # This file
```

## Workflows Overview

### Frontier Insurance - New Business (6 Agents)
**Purpose**: Process insurance applications from quote to policy issuance

**Flow**: Customer → Quote → Fraud Check → Underwriting → Pricing → Policy → Billing

**Input**: Customer data (JSON)
**Output**: Policy document (PDF-style markdown) + Invoice + CSV database entry
**Time**: ~30-60 seconds

### Frontier Insurance - Claims (4 Agents)
**Purpose**: Process claims from FNOL to payment

**Flow**: FNOL → Intake → Fraud Check → Adjuster → Payment

**Input**: Claim report (JSON)
**Output**: Settlement decision + Payment confirmation + CSV database entry
**Time**: ~20-40 seconds

### Underwriting Workflow (5 Agents)
**Purpose**: 4-tier risk classification for insurance applications

**Flow**: Intake → Financial Analysis → Medical Review → Customer Profile → Risk Summarizer

**Input**: Application narrative
**Output**: Risk tier (A/B/C/D) + Detailed report
**Time**: ~25-45 seconds

### Claims Processing - Single (5 Agents)
**Purpose**: Detailed claim assessment pipeline

**Flow**: Intake → Fraud → Coverage → Damage → Adjuster

**Input**: Claim narrative
**Output**: Claim decision + Detailed assessment
**Time**: ~20-40 seconds

### Claims Processing - Batch (Orchestrator + 5 Agents)
**Purpose**: Process multiple claims efficiently

**Flow**: CSV Upload → Orchestrator → (Per Claim: 5 agents) → Collector → Results

**Input**: CSV file with 10+ claims
**Output**: Results CSV + Summary report
**Time**: ~5-10 seconds per claim

## Common Tasks

### Running a Workflow

```powershell
# Start DevUI
python run.py

# Or run workflow directly (without UI)
cd frontier_insurance
python workflow_newbusiness.py
```

### Viewing Results

All workflows save markdown reports to their respective `output/` folders:

```powershell
# View latest new business policy
Get-Content frontier_insurance\output\new_business_*.md | Select-Object -Last 100

# View latest claim settlement
Get-Content frontier_insurance\output\claims_*.md | Select-Object -Last 50
```

### Checking Databases

```powershell
# View policies
Import-Csv frontier_insurance\data\policies.csv | Format-Table

# View claims
Import-Csv frontier_insurance\data\claims.csv | Format-Table

# Count records
(Import-Csv frontier_insurance\data\customers.csv).Count
```

### Adding Test Data

Edit CSV files directly or let workflows append automatically:

```csv
# customers.csv - New customer
11,Bob Smith,bob.smith@email.com,555-9999,987 Pine St
```

## Troubleshooting

### DevUI doesn't show workflows

**Solution**: Ensure all workflow files are in the correct locations and have a `main()` function that calls `serve()`

```powershell
# Check workflow files
python test_setup.py
```

### "Rate limit exceeded" errors

**Solution**: Azure OpenAI has token-per-minute limits. Wait 60 seconds and retry.

### Workflows produce empty outputs

**Solution**: Check your `.env` file has correct Azure OpenAI credentials

```powershell
# Validate environment
python test_setup.py
```

### Import errors

**Solution**: Ensure all dependencies are installed

```powershell
pip install -r requirements.txt --upgrade
```

### CSV database not updating

**Solution**: Check file permissions and ensure output folders exist

```powershell
# Verify write access
New-Item -ItemType File -Path frontier_insurance\data\test.txt -Force
Remove-Item frontier_insurance\data\test.txt
```

## Development

### Adding a New Agent

```python
from azure_ai_agent_framework import ChatClientAgent

new_agent = chat_client.create_agent(
    name="My New Agent",
    instructions="You are a specialized agent that...",
    response_format=MyResponseModel,
)

# Add to workflow
workflow.add_edge(previous_agent, new_agent)
```

### Creating a Custom Workflow

1. Copy existing workflow file (e.g., `frontier_insurance/workflow_newbusiness.py`)
2. Rename and modify agents
3. Update models in `models.py` if needed
4. Add `main()` function with `serve(workflow, ...)`
5. Place in project root or subfolder
6. DevUI will auto-discover it

### Modifying Response Formats

Edit `models.py` to change agent outputs:

```python
from pydantic import BaseModel, Field
from typing import Literal

class MyModel(BaseModel):
    decision: Literal["APPROVE", "DECLINE"]
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
```

## Performance Tips

1. **Smaller prompts**: Reduce agent instructions to essential points
2. **Parallel execution**: Use conditional routing to skip unnecessary agents
3. **Response caching**: Store common scenarios in memory
4. **Batch API calls**: Use Azure OpenAI batch endpoint for large jobs
5. **Database indexing**: Add indexes to CSV files for faster lookups (or migrate to real DB)

## Production Checklist

- [ ] Replace CSV with PostgreSQL/MongoDB
- [ ] Add authentication and authorization
- [ ] Implement rate limiting and retry logic
- [ ] Add monitoring (Application Insights)
- [ ] Encrypt sensitive data at rest
- [ ] Set up CI/CD pipeline
- [ ] Add comprehensive unit tests
- [ ] Create Docker container for deployment
- [ ] Document API endpoints
- [ ] Set up log aggregation

## Resources

- **Microsoft Agent Framework**: [Documentation](https://github.com/microsoft/agent-framework)
- **Azure OpenAI**: [Service Documentation](https://learn.microsoft.com/azure/ai-services/openai/)
- **Pydantic**: [Validation Library](https://docs.pydantic.dev/)
- **DevUI**: Included with agent framework for visual debugging

## Support

For issues or questions:

1. Check [docs/INSTALLATION.md](docs/INSTALLATION.md) for setup help
2. Review [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for technical details
3. Run `python test_setup.py` to diagnose environment issues
4. Check workflow-specific README files for detailed guidance

## License

This project uses components from the Microsoft Agent Framework.
See LICENSE file for details.

---

**Ready to start?** Run `python test_setup.py` to validate your environment!
