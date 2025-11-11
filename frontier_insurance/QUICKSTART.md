# Frontier Insurance - Quick Start Guide

## ✅ What's Been Built

A complete, executable AI-powered insurance company with:

- **11 Specialized AI Agents** (Quote, Underwriting, Pricing, Policy Admin, Billing, Claims, Fraud Detection, etc.)
- **2 Working Workflows** ready to run in DevUI
- **Mock Data** (10 customers, 9 policies)
- **Structured Output** (Pydantic models for all agent responses)
- **Full Documentation** (README, ARCHITECTURE, code comments)

## 🚀 How to Run

### Workflow 1: New Business (Quote → Policy Issuance)

**Currently Running:** http://localhost:8097

```powershell
cd c:\Users\urstojki\agent-framework\python\samples\getting_started\devui\frontier_insurance
devui . --port 8097
```

**Try These Inputs:**
- `Alice Johnson` - Preferred customer (excellent credit, no claims) → Approved
- `James Wilson` - High-risk customer (4 prior claims, low credit) → Likely Declined
- Empty `{}` - Uses first customer from database

**What Happens:**
1. Loads customer profile from `data/customers.csv`
2. Quote Agent generates quote with risk classification
3. Fraud Detection screens application
4. Underwriting makes approve/decline decision
5. Pricing calculates final premium with discounts
6. Policy Admin issues policy document
7. Billing generates invoice
8. Saves complete record to `output/new_business_*.md`

### Workflow 2: Claims Processing (FNOL → Settlement)

```powershell
cd c:\Users\urstojki\agent-framework\python\samples\getting_started\devui\frontier_insurance
devui . --port 8098
```

**Try These Inputs:**
- `Minor fender bender - $2,500 damage` - Fast track → Approved
- `Total loss - vehicle stolen day after policy start - $85,000` - Fraud flags → Investigation
- Empty `{}` - Uses sample claim scenario

**What Happens:**
1. Loads policy from `data/policies.csv`
2. Claims Intake validates FNOL and assigns claim number
3. Fraud Detection analyzes for suspicious patterns
4. Claims Adjuster investigates and settles
5. Payment processes approved claims
6. Saves complete record to `output/claim_*.md`

## 📂 File Structure

```
frontier_insurance/
├── README.md                    ← Comprehensive documentation
├── ARCHITECTURE.md              ← Detailed agent specs & event model
├── QUICKSTART.md                ← This file
├── .env                         ← Azure OpenAI credentials (configured)
├── models.py                    ← Pydantic models (11 data structures)
├── workflow_newbusiness.py      ← Quote to policy workflow (6 agents)
├── workflow_claims.py           ← Claims processing workflow (4 agents)
├── data/
│   ├── customers.csv            ← 10 mock customers
│   └── policies.csv             ← 9 mock policies
└── output/                      ← Generated reports (auto-created)
```

## 🎯 Key Features

### Agent Framework Patterns Used

✅ **WorkflowBuilder** - Declarative workflow construction  
✅ **@executor** decorator - Custom business logic executors  
✅ **Pydantic response_format** - Structured, type-safe agent outputs  
✅ **Conditional edges** - Smart routing based on agent decisions  
✅ **DevUI integration** - Visual workflow execution and debugging  
✅ **AgentExecutorResponse** - Standard message passing  
✅ **WorkflowContext** - Conversation history access  

### Business Logic Highlights

**Underwriting Rules:**
- APPROVE if risk score ≤ 70 and fraud score < 60
- DECLINE if risk score > 85 or fraud score ≥ 80
- REFER if between thresholds

**Fraud Detection:**
- Low risk: 0-30
- Medium risk: 31-60
- High risk: 61-79
- Critical risk: 80-100

**Claims Routing:**
- Fast Track: < $5,000, clear documentation
- Standard: $5,000-$25,000
- Complex: > $25,000 or unusual circumstances
- Fraud Review: Suspicious patterns

**Pricing Discounts:**
- Excellent credit: 5-10%
- Claim-free history: 10-20%
- Multi-policy: 5-15%
- Safe occupation: 5%
- Loyalty: 2-5%

## 📊 Example Output

After running the new business workflow, you'll get a markdown report like:

```markdown
# Frontier Insurance - New Business Application

**Application Date**: 2025-11-10 18:30:45
**Customer**: Alice Johnson
**Policy Number**: POL-2025-0142
**Status**: ✅ APPROVED & ISSUED

## 💰 Final Billing
**Invoice Number**: INV-2025-000142
**Amount Due**: $1,245.00
**Due Date**: 2025-12-10

## 📊 Application Summary
- ✅ Quote Generated
- ✅ Fraud Check Passed
- ✅ Underwriting Approved
- ✅ Pricing Finalized
- ✅ Policy Issued
- ✅ Billing Initiated
```

## 🔧 Customization Tips

**Change Underwriting Rules:**
Edit `underwriting_agent` instructions in `workflow_newbusiness.py`

**Adjust Fraud Sensitivity:**
Edit `fraud_detection_agent` instructions in either workflow

**Add More Customers:**
Edit `data/customers.csv` with new profiles

**Create New Workflow:**
1. Copy `workflow_newbusiness.py` as template
2. Define new agents
3. Build workflow with `WorkflowBuilder`
4. Add to DevUI

## 🎓 What You've Learned

This prototype demonstrates:

1. **Multi-Agent Orchestration** - How AI agents collaborate through workflows
2. **Conditional Routing** - Smart decision trees based on agent outputs
3. **Structured Outputs** - Type-safe Pydantic models for reliability
4. **Business Process Automation** - Complete insurance processes end-to-end
5. **Observable AI** - Transparent decision-making with full audit trails
6. **DevUI Integration** - Visual debugging and demonstration capabilities

## 🚀 Next Steps

**Extend the System:**
- Add Customer Service Agent workflow (handle policy inquiries)
- Build Risk Analytics workflow (portfolio monitoring)
- Create Renewal workflow (policy renewals with re-underwriting)
- Implement Batch Processing (process multiple applications from CSV)

**Production Readiness:**
- Add persistent database (replace CSV files)
- Implement proper authentication & authorization
- Add API layer for external integrations
- Build compliance audit trail
- Add monitoring & alerting

## 💡 Design Philosophy

**"Each agent is an expert in one thing, and agents collaborate to solve complex problems"**

This follows Microsoft Agent Framework best practices:
- **Modularity**: Each agent has a single, clear responsibility
- **Composability**: Agents combine into workflows for complex processes
- **Observable**: Every decision is logged and traceable
- **Type-Safe**: Pydantic models ensure data integrity
- **Testable**: Workflows can be tested with mock data

---

**Built using Microsoft Agent Framework** | **Demo-ready** | **Production-inspired**
