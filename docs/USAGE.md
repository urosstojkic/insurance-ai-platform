# Usage Guide

Complete guide for running all workflows in the Insurance AI Platform.

## Quick Reference

| Workflow | Command | Port | Purpose |
|----------|---------|------|---------|
| All Workflows | `devui . --port 8080` | 8080 | Run all workflows in one DevUI |
| Frontier - New Business | `cd frontier_insurance; python workflow_newbusiness.py` | 8097 | Quote to policy |
| Frontier - Claims | `cd frontier_insurance; python workflow_claims.py` | 8098 | Claims processing |
| Underwriting | `cd underwriting; python workflow.py` | 8080 | Risk classification |
| Claims Single | `cd claims_single; python workflow_claims.py` | 8080 | Single claim |
| Claims Batch | `cd claims_batch; python workflow_batch_full.py` | 8096 | Batch claims |

## Running All Workflows Together (Recommended)

### Start DevUI

```bash
cd insurance-ai-platform
devui . --port 8080
```

### Access in Browser

Open http://localhost:8080

You'll see a dropdown with all workflows:
- Frontier Insurance - New Business
- Frontier Insurance - Claims Processing
- Underwriting Workflow
- Claims Processing Workflow
- Batch Claims Processing Workflow

### Select and Run

1. Choose workflow from dropdown
2. Enter input (see specific workflow sections below)
3. Click "Run"
4. Watch agents process in real-time

## Workflow-Specific Usage

### 1. Frontier Insurance - New Business

**What it does**: Complete insurance application from quote to policy issuance

**Agents**: Quote → Fraud Detection → Underwriting → Pricing → Policy Admin → Billing

**Input Examples**:
```
Alice Johnson
```
or
```
Robert Chen
```
or empty `{}` for first customer

**What to Expect**:
1. Quote generated with risk classification
2. Fraud check (low score = approve)
3. Underwriting decision (APPROVE/DECLINE)
4. Final pricing with discounts
5. Policy issued with policy number
6. Invoice generated

**Output Files**:
- `frontier_insurance/output/new_business_YYYYMMDD_HHMMSS.md` - Full report
- `frontier_insurance/data/policies.csv` - Appended with new policy

**Success Criteria**:
- ✅ Policy number starts with POL-
- ✅ Status shows "APPROVED & ISSUED"
- ✅ Console shows "Policy saved to database"

### 2. Frontier Insurance - Claims Processing

**What it does**: Process insurance claim from FNOL to settlement

**Agents**: Claims Intake → Fraud Detection → Claims Adjuster → Payment

**Input Examples**:
```
Minor fender bender with rear bumper damage, estimated $2,500
```
or
```
Total loss - vehicle stolen - claiming $85,000
```
or empty `{}` for default claim

**What to Expect**:
1. Claim registered with claim number
2. Fraud analysis (high score = investigation)
3. Settlement decision (APPROVE/DENY)
4. Payment processed if approved

**Output Files**:
- `frontier_insurance/output/claim_YYYYMMDD_HHMMSS.md` - Full report
- `frontier_insurance/data/claims.csv` - Appended with new claim

**Decision Types**:
- **APPROVE**: Valid claim, full payment
- **PARTIAL_APPROVE**: Valid but amount reduced
- **DENY**: Not covered or fraud detected
- **INVESTIGATE**: Requires SIU review

### 3. Underwriting Workflow

**What it does**: 4-tier risk classification for insurance applications

**Agents**: Intake → Financial → Medical → Customer Profile → Risk Summarizer

**Input Example**:
```json
{
  "name": "John Smith",
  "age": 45,
  "occupation": "Software Engineer",
  "income": 120000,
  "health": "Good",
  "smoking": false
}
```

**Risk Tiers**:
- **Tier A**: Preferred - Lowest risk, best rates
- **Tier B**: Standard Plus - Above average
- **Tier C**: Standard - Average risk
- **Tier D**: Substandard - Higher risk/decline

**Output Files**:
- `underwriting/output/underwriting_result_*.md`

### 4. Claims Processing (Single)

**What it does**: Process one claim through 5-agent pipeline

**Agents**: Intake → Fraud → Coverage → Damage → Adjuster

**Input Example**:
```
CLAIM DETAILS:
Incident: Single vehicle accident on icy road
Damage: Front bumper, headlight
Claimed Amount: $4,500
Supporting Docs: Photos, police report
```

**Output Files**:
- `claims_single/output/claim_result_*.md`

### 5. Batch Claims Processing

**What it does**: Process multiple claims from CSV file

**Input Format** (paste CSV content):
```
claim_id,claimant_name,policy_number,claim_type,incident_date,incident_description,claimed_amount,supporting_documents,previous_claims,policy_status,witness_info,third_party_info
CLM001,John Smith,POL-001,Auto,2024-11-01,Rear-end collision,2500,Photos and police report,0,Active,Witness: Jane Doe,Other driver: Mark Wilson
```

or use the sample file:
```bash
# Copy content from sample_fnol_data.csv and paste into input
cat claims_batch/sample_fnol_data.csv
```

**What to Expect**:
1. All claims loaded (shows count)
2. Each claim processed through agent pipeline
3. Results compiled
4. Saved to CSV + markdown

**Output Files**:
- `claims_batch/output/batch_claims_results_*.csv` - All decisions
- `claims_batch/output/batch_claims_report_*.md` - Full report

## Tips and Best Practices

### Input Formatting

**Simple text**: Works for most workflows
```
Alice Johnson
```

**JSON**: For structured data
```json
{"customer_name": "Alice Johnson"}
```

**CSV content**: For batch processing
```csv
claim_id,claimant_name,...
CLM001,John Smith,...
```

### Monitoring Execution

**Console Output**:
- Watch agent names and decisions
- Look for "Decision: APPROVE" type messages
- Check for errors in red

**DevUI Interface**:
- Shows message flow between agents
- Displays structured responses
- Highlights errors

### Interpreting Results

**New Business**:
- Policy number → Application approved
- "Declined" → Application rejected
- Check risk classification (Preferred is best)

**Claims**:
- APPROVE → Full payment
- PARTIAL_APPROVE → Reduced payment
- DENY → No payment
- INVESTIGATE → Needs review

**Underwriting**:
- Tier A/B → Good risk, approved
- Tier C → Average risk, conditional
- Tier D → High risk, likely declined

## Common Workflows

### Scenario 1: Good Customer, Simple Claim

```bash
# 1. Create new policy
devui . --port 8080
# Select: Frontier Insurance - New Business
# Input: Alice Johnson
# Result: Policy POL-2025-XXXX issued

# 2. File a claim
# Select: Frontier Insurance - Claims Processing
# Input: Minor collision - $2,000 damage
# Result: Claim approved, payment processed
```

### Scenario 2: High-Risk Application

```bash
# Select: Frontier Insurance - New Business
# Input: James Wilson
# Result: Likely declined due to claims history and low credit
```

### Scenario 3: Batch Processing

```bash
# Select: Batch Claims Processing
# Input: Paste CSV content from sample_fnol_data.csv
# Result: All 10 claims processed, results in CSV
```

## Troubleshooting

### Workflow Not Responding

**Check**:
- Console for errors
- Azure OpenAI API is accessible
- Input format is correct

**Solution**:
- Refresh browser
- Restart DevUI
- Check .env credentials

### Agent Gives Unexpected Response

**Possible Causes**:
- Input format incorrect
- LLM interpretation varies
- Missing data in input

**Solution**:
- Provide more detailed input
- Check agent instructions in workflow file
- Run again (LLM responses can vary)

### Output Files Not Created

**Check**:
- `output/` folder exists
- Workflow completed successfully
- Check console for "saved to" messages

**Solution**:
```bash
# Create output folders
mkdir -p frontier_insurance/output
mkdir -p underwriting/output
mkdir -p claims_single/output
mkdir -p claims_batch/output
```

### CSV Database Not Updating

**Check**:
- `data/` folder has CSV files
- Workflow completed fully
- Check file permissions

**Solution**:
```bash
# Verify CSV files exist
ls -l frontier_insurance/data/
```

## Advanced Usage

### Custom Scenarios

Edit workflow files to customize:
- Agent instructions
- Business rules
- Output formats

Example:
```python
# frontier_insurance/workflow_newbusiness.py
underwriting_agent = chat_client.create_agent(
    name="Underwriting Agent",
    instructions=(
        "Your custom instructions here..."
        "APPROVE if risk score ≤ 80"  # Changed from 70
    ),
    response_format=UnderwritingDecision,
)
```

### Running Multiple Instances

```bash
# Terminal 1
cd frontier_insurance
devui . --port 8097

# Terminal 2
cd underwriting
devui . --port 8098

# Terminal 3
cd claims_batch
devui . --port 8099
```

### Batch Processing with Custom CSV

1. Create your CSV file:
```csv
claim_id,claimant_name,policy_number,...
CLM100,Your Name,POL-123,...
```

2. Paste entire CSV content into DevUI input

3. Run workflow

## Next Steps

- Explore [ARCHITECTURE.md](ARCHITECTURE.md) to understand system design
- Check `frontier_insurance/README.md` for detailed docs
- Experiment with different inputs
- Review output files to understand agent decisions

---

**Happy automating!** 🚀
