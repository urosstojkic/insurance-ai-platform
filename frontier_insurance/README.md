# Frontier Insurance - AI-Powered Insurance Company

**An executable prototype of a fully autonomous insurance company powered by AI agents**

## 🎯 Overview

Frontier Insurance is a working demonstration of how AI agents can orchestrate and execute the core processes of a modern insurance company. This project uses the **Microsoft Agent Framework** to create modular, intelligent agents that collaborate through workflows to handle everything from quote generation to claims settlement.

## 🏗️ Architecture

### Core Agents

The system comprises 11 specialized agents, each responsible for specific business functions:

| Agent | Responsibility | Key KPIs |
|-------|---------------|----------|
| **Lead & Quote Agent** | Generate competitive insurance quotes | Quote conversion rate, turnaround time |
| **Underwriting Agent** | Assess risk and make accept/decline decisions | STP rate, loss ratio accuracy |
| **Pricing Agent** | Calculate optimal premiums with discounts | Price competitiveness, profitability |
| **Policy Admin Agent** | Issue policies and manage policy lifecycle | Issuance time, accuracy rate |
| **Billing Agent** | Manage premium billing and payments | Collection rate, DSO |
| **Claims Intake Agent** | Receive and validate first notice of loss | Intake time, registration accuracy |
| **Claims Adjuster Agent** | Investigate and settle claims | Settlement time, customer satisfaction |
| **Fraud Detection Agent** | Identify suspicious claims/applications | Detection rate, false positives |
| **Customer Service Agent** | Handle inquiries and service requests | First contact resolution, NPS |
| **Risk Analytics Agent** | Monitor portfolio risk and recommend adjustments | Loss ratio, combined ratio |
| **Compliance Agent** | Ensure regulatory compliance | Compliance rate, violations |

### Event Model

Agents communicate through structured events organized into categories:

**Quote & Application Events:**
- `QuoteRequested` → `QuoteGenerated` → `ApplicationStarted` → `UnderwritingCompleted` → `PolicyApproved`/`ApplicationDeclined`

**Policy Events:**
- `PricingCompleted` → `PolicyIssued` → `BillingInitiated`

**Claims Events:**
- `ClaimReported` → `ClaimRegistered` → `ClaimRouted` → `ClaimSettled`/`ClaimDenied`

**Service Events:**
- `CustomerInquiry` → `InquiryResolved` → `RiskReportGenerated`

## 📂 Project Structure

```
frontier_insurance/
├── README.md                    # This file
├── ARCHITECTURE.md              # Detailed architecture documentation
├── .env.example                # Environment variables template
├── .env                        # Your actual Azure OpenAI credentials
├── models.py                   # Pydantic models for all data structures
├── workflow_newbusiness.py     # Quote to policy issuance workflow
├── workflow_claims.py          # Claims processing workflow
├── data/
│   ├── customers.csv           # Mock customer profiles
│   └── policies.csv            # Mock policy data
└── output/                     # Generated reports (created at runtime)
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+** installed
2. **Azure OpenAI** access with GPT-4 deployment
3. **Microsoft Agent Framework** installed

### Installation

1. **Navigate to the frontier_insurance directory:**
   ```powershell
   cd c:\Users\urstojki\agent-framework\python\samples\getting_started\devui\frontier_insurance
   ```

2. **Set up environment variables:**
   
   Copy `.env.example` to `.env` and fill in your Azure OpenAI credentials:
   ```
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_ENDPOINT=your-endpoint-here
   AZURE_OPENAI_DEPLOYMENT=gpt-4o
   ```

### Running the Workflows

#### Option 1: New Business Workflow (Quote → Policy Issuance)

```powershell
devui . --port 8097
```

Then open http://localhost:8097 in your browser and:
- **Input:** Customer name (e.g., "Alice Johnson") or leave empty for first customer
- **Watch:** The workflow processes through 6 agents: Quote → Fraud Check → Underwriting → Pricing → Policy Issuance → Billing
- **Output:** Complete application record saved to `output/new_business_YYYYMMDD_HHMMSS.md`

**What to Expect:**
1. Quote Agent generates a competitive quote based on customer profile
2. Fraud Detection screens for suspicious patterns
3. Underwriting assesses risk and approves/declines
4. Pricing calculates final premium with applicable discounts
5. Policy Admin issues the policy document
6. Billing generates the first invoice
7. Complete application record saved to file

#### Option 2: Claims Processing Workflow (FNOL → Settlement)

```powershell
devui . --port 8098
```

Then open http://localhost:8098 and:
- **Input:** Claim description (e.g., "Rear-end collision with minor bumper damage") or leave empty for sample claim
- **Watch:** The workflow processes through 4 agents: Intake → Fraud Detection → Adjudication → Payment
- **Output:** Complete claim record saved to `output/claim_YYYYMMDD_HHMMSS.md`

**What to Expect:**
1. Claims Intake validates FNOL and assigns claim number
2. Fraud Detection analyzes for fraud indicators
3. Claims Adjuster investigates and makes settlement decision
4. Payment processes approved settlements
5. Complete claim record saved to file

### Running Individual Workflows Directly

**New Business:**
```powershell
python workflow_newbusiness.py
```

**Claims Processing:**
```powershell
python workflow_claims.py
```

## 📊 Example Scenarios

### Scenario 1: Straightforward Auto Insurance Application

**Input:** `"Alice Johnson"`

**Expected Flow:**
- Quote Agent: Generates quote for preferred risk (excellent credit, no claims)
- Fraud Detection: Low risk score (< 20)
- Underwriting: APPROVE with Low risk tier
- Pricing: Applies multiple discounts (claim-free, good credit, safe occupation)
- Policy Admin: Issues policy POL-2025-XXXX
- Billing: Generates invoice INV-2025-XXXXXX

**Result:** ✅ Application approved, policy issued, premium ~$1,200-$1,500/year

### Scenario 2: High-Risk Applicant

**Input:** `"James Wilson"` (has 4 prior claims, low credit score)

**Expected Flow:**
- Quote Agent: Generates quote with Substandard classification
- Fraud Detection: Medium-High risk score (50-70)
- Underwriting: DECLINE or REFER due to excessive claims history
- Workflow terminates (no policy issued)

**Result:** ❌ Application declined due to unacceptable risk

### Scenario 3: Simple Claims Processing

**Input:** `"Minor fender bender - $2,500 estimated damage"`

**Expected Flow:**
- Claims Intake: Registers as Fast Track (minor, under $5K)
- Fraud Detection: Low fraud score
- Claims Adjuster: APPROVE with deductible applied
- Payment: Processes settlement of $2,000 ($500 deductible)

**Result:** ✅ Claim approved and paid in 3-5 days

### Scenario 4: Suspicious Claim

**Input:** `"Total loss - vehicle stolen on day 2 after policy started - claiming $85,000"`

**Expected Flow:**
- Claims Intake: Flags as Fraud Review routing
- Fraud Detection: Critical fraud score (85+) - suspicious timing, high value
- Claims Adjuster: INVESTIGATE - requires SIU review
- No immediate payment

**Result:** 🔍 Claim flagged for investigation

## 🔍 Agent Interactions

### New Business Workflow Sequence

```
Customer Request
    ↓
[Load Customer Data Executor]
    ↓
Lead & Quote Agent
    ↓ (if not Declined)
Fraud Detection Agent
    ↓ (if fraud score < 80)
Underwriting Agent
    ↓ (if APPROVE)
Pricing Agent
    ↓
Policy Admin Agent
    ↓
Billing Agent
    ↓
[Collect & Save Executor]
```

### Claims Processing Workflow Sequence

```
FNOL Report
    ↓
[Load Claim Report Executor]
    ↓
Claims Intake Agent
    ↓ (if valid & complete)
Fraud Detection Agent
    ↓ (if fraud acceptable)
Claims Adjuster Agent
    ↓ (if approved) ↓ (always)
Billing/Payment  [Save Results]
    ↓
[Save Results]
```

## 🎨 Key Design Decisions

1. **Microsoft Agent Framework:** Uses `WorkflowBuilder`, `@executor` decorator, and structured `Pydantic` response formats
2. **DevUI Integration:** All workflows runnable in DevUI for visual debugging and demonstration
3. **Strongly-Typed Outputs:** Every agent returns Pydantic models for reliability and type safety
4. **Observable Execution:** Extensive console logging shows agent decision-making in real-time
5. **Realistic Data:** Mock customer and policy data reflects real insurance business scenarios
6. **Modular Workflows:** Separate workflows for different business processes enable focused testing

## 📈 KPI Tracking (Conceptual)

Each agent tracks business metrics:

**Efficiency Metrics:**
- Quote turnaround time (target: < 5 minutes)
- Claims settlement time (target: 3-14 days)
- Straight-through processing rate (target: > 70%)

**Quality Metrics:**
- Underwriting accuracy (loss ratio prediction)
- Fraud detection rate vs false positives
- Customer satisfaction scores

**Financial Metrics:**
- Loss ratio (target: 60-70%)
- Combined ratio (target: < 100%)
- Profitability margin (target: 25-35%)

## 🔧 Customization

### Adding a New Agent

1. Define Pydantic response model in `models.py`
2. Create agent using `chat_client.create_agent()` with clear instructions
3. Add agent to workflow using `.add_edge(source, new_agent, condition=...)`

### Creating a New Workflow

1. Create new file `workflow_<name>.py`
2. Define agents and executors
3. Build workflow using `WorkflowBuilder`
4. Add main() function with `serve()`

### Modifying Business Rules

Edit agent instructions to change:
- Underwriting criteria (risk thresholds)
- Fraud detection sensitivity
- Pricing discount rules
- Claims settlement policies

## 🚨 Limitations & Assumptions

1. **In-Memory Processing:** No persistent database (uses CSV files)
2. **Simplified Rules:** Not jurisdiction-specific regulatory compliance
3. **Mock Data:** Credit scores and risk factors are simulated
4. **No External Integrations:** No real payment processing or third-party APIs
5. **Single-Threaded:** Processes one application/claim at a time
6. **Development Environment:** Azure OpenAI required (not production-ready)

## 📖 Further Reading

- **ARCHITECTURE.md:** Detailed agent specifications and event model
- **Microsoft Agent Framework Docs:** https://github.com/microsoft/agent-framework
- **Pydantic Documentation:** https://docs.pydantic.dev/

## 🤝 Contributing

This is a prototype/demonstration project. To extend:

1. Add more agents (e.g., Reinsurance Agent, Marketing Agent)
2. Implement portfolio analytics workflows
3. Add customer service chatbot workflow
4. Create compliance audit workflow
5. Build risk monitoring dashboard

## 📝 License

Copyright (c) Microsoft. All rights reserved.

---

**Built with ❤️ using Microsoft Agent Framework**

*Frontier Insurance: Where AI meets insurance innovation*
