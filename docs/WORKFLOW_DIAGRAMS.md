# Workflow Visual Diagrams

This document provides ASCII diagrams for all workflows in the Insurance AI Platform.

## Frontier Insurance - New Business Workflow

```
┌──────────────────────────────────────────────────────────────────┐
│                     NEW BUSINESS WORKFLOW                        │
│                  (Application → Policy Issuance)                 │
└──────────────────────────────────────────────────────────────────┘

INPUT: Customer Data (JSON)
  • customer_id, name, email, phone
  • coverage_amount, coverage_type, term_years
                    │
                    ▼
        ┌───────────────────────┐
        │   QUOTE AGENT         │
        │  • Calculate premium  │
        │  • Classify risk      │
        │  • Set terms          │
        └───────────┬───────────┘
                    │ Quote Generated
                    │ (Premium, Risk Level)
                    ▼
        ┌───────────────────────┐
        │  FRAUD DETECTION      │
        │  • Screen applicant   │
        │  • Check red flags    │
        │  • Risk score         │
        └───────────┬───────────┘
                    │ Fraud Assessment
                    │ (Risk: LOW/MEDIUM/HIGH)
                    ▼
        ┌───────────────────────┐
        │  UNDERWRITING AGENT   │
        │  • Review risk        │
        │  • APPROVE/DECLINE    │
        │  • Set conditions     │
        └───────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
   DECLINED                 APPROVED
        │                       │
        ▼                       ▼
   WORKFLOW             ┌───────────────────┐
     ENDS               │  PRICING AGENT    │
                        │  • Final premium  │
                        │  • Apply discounts│
                        │  • Confirm terms  │
                        └─────────┬─────────┘
                                  │ Final Price
                                  ▼
                        ┌───────────────────┐
                        │  POLICY ADMIN     │
                        │  • Create policy  │
                        │  • Assign number  │
                        │  • Generate docs  │
                        └─────────┬─────────┘
                                  │ Policy Document
                                  ▼
                        ┌───────────────────┐
                        │  BILLING AGENT    │
                        │  • Create invoice │
                        │  • Payment terms  │
                        │  • Due date       │
                        └─────────┬─────────┘
                                  │
                                  ▼
                        ┌───────────────────┐
                        │  SAVE RESULTS     │
                        │  • Markdown PDF   │
                        │  • CSV database   │
                        │  • Policy record  │
                        └───────────────────┘

OUTPUT FILES:
  • frontier_insurance/output/new_business_YYYYMMDD_HHMMSS.md
  • frontier_insurance/data/policies.csv (appended)

EXECUTION TIME: ~30-60 seconds
AGENTS: 6 (Quote, Fraud, Underwriting, Pricing, Policy, Billing)
```

## Frontier Insurance - Claims Processing Workflow

```
┌──────────────────────────────────────────────────────────────────┐
│                     CLAIMS WORKFLOW                              │
│                  (FNOL → Settlement & Payment)                   │
└──────────────────────────────────────────────────────────────────┘

INPUT: Claim Report (JSON)
  • policy_number
  • claim_description, date_of_loss
  • claim_amount
                    │
                    ▼
        ┌───────────────────────┐
        │  CLAIMS INTAKE        │
        │  • Validate claim     │
        │  • Assign number      │
        │  • Route by severity  │
        └───────────┬───────────┘
                    │ Claim Registered
                    │ (Claim #, Severity)
                    ▼
        ┌───────────────────────┐
        │  FRAUD DETECTION      │
        │  • Pattern analysis   │
        │  • Risk assessment    │
        │  • Flag suspicious    │
        └───────────┬───────────┘
                    │ Fraud Score
                    │ (Low/Medium/High)
                    ▼
        ┌───────────────────────┐
        │  CLAIMS ADJUSTER      │
        │  • Evaluate claim     │
        │  • Determine amount   │
        │  • APPROVE/DENY       │
        └───────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
      DENIED                 APPROVED
        │                       │
        ▼                       ▼
   WORKFLOW             ┌───────────────────┐
     ENDS               │  PAYMENT AGENT    │
                        │  • Process payment│
                        │  • Set method     │
                        │  • Confirm amount │
                        └─────────┬─────────┘
                                  │
                                  ▼
                        ┌───────────────────┐
                        │  SAVE RESULTS     │
                        │  • Markdown report│
                        │  • CSV database   │
                        │  • Claim record   │
                        └───────────────────┘

OUTPUT FILES:
  • frontier_insurance/output/claims_YYYYMMDD_HHMMSS.md
  • frontier_insurance/data/claims.csv (appended)

EXECUTION TIME: ~20-40 seconds
AGENTS: 4 (Intake, Fraud, Adjuster, Payment)
```

## Underwriting Workflow (4-Tier Risk Classification)

```
┌──────────────────────────────────────────────────────────────────┐
│                  UNDERWRITING WORKFLOW                           │
│              (Application → Risk Tier Assignment)                │
└──────────────────────────────────────────────────────────────────┘

INPUT: Application Narrative (Text)
  • Applicant background, health, finances, lifestyle
                    │
                    ▼
        ┌───────────────────────┐
        │  INTAKE AGENT         │
        │  • Validate data      │
        │  • Check completeness │
        │  • Extract key facts  │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  FINANCIAL ANALYST    │
        │  • Income assessment  │
        │  • Credit evaluation  │
        │  • Stability check    │
        └───────────┬───────────┘
                    │ Financial Score
                    ▼
        ┌───────────────────────┐
        │  MEDICAL REVIEWER     │
        │  • Health evaluation  │
        │  • Risk factors       │
        │  • Chronic conditions │
        └───────────┬───────────┘
                    │ Health Score
                    ▼
        ┌───────────────────────┐
        │  CUSTOMER PROFILE     │
        │  • Lifestyle factors  │
        │  • Occupation risk    │
        │  • Hobbies/activities │
        └───────────┬───────────┘
                    │ Lifestyle Score
                    ▼
        ┌───────────────────────┐
        │  RISK SUMMARIZER      │
        │  • Aggregate scores   │
        │  • Assign tier (A-D)  │
        │  • Provide rationale  │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  SAVE MARKDOWN        │
        │  • Tier assignment    │
        │  • Detailed report    │
        │  • Recommendations    │
        └───────────────────────┘

RISK TIERS:
  • Tier A: Preferred (0-25% risk)
  • Tier B: Standard Plus (26-50% risk)
  • Tier C: Standard (51-75% risk)
  • Tier D: Substandard (76-100% risk)

OUTPUT FILES:
  • underwriting/underwriting_output/underwriting_report_*.md

EXECUTION TIME: ~25-45 seconds
AGENTS: 5 (Intake, Financial, Medical, Profile, Summarizer)
```

## Claims Processing - Single Claim Workflow

```
┌──────────────────────────────────────────────────────────────────┐
│               CLAIMS PROCESSING (SINGLE)                         │
│              (Detailed Claim Analysis Pipeline)                  │
└──────────────────────────────────────────────────────────────────┘

INPUT: Claim Narrative (Text)
  • Detailed description of loss event
                    │
                    ▼
        ┌───────────────────────┐
        │  INTAKE SPECIALIST    │
        │  • Completeness check │
        │  • Extract key facts  │
        │  • Classify type      │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  FRAUD DETECTOR       │
        │  • Pattern matching   │
        │  • Inconsistency check│
        │  • Risk flagging      │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  COVERAGE VERIFIER    │
        │  • Policy check       │
        │  • Covered perils     │
        │  • Exclusions         │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  DAMAGE ASSESSOR      │
        │  • Estimate amount    │
        │  • Validate claim     │
        │  • Reasonableness     │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  CLAIMS ADJUSTER      │
        │  • Final decision     │
        │  • Settlement amount  │
        │  • Payment approval   │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  SAVE MARKDOWN        │
        │  • Decision document  │
        │  • Full assessment    │
        │  • Recommendation     │
        └───────────────────────┘

OUTPUT FILES:
  • claims_single/claims_output/claim_report_*.md

EXECUTION TIME: ~20-40 seconds
AGENTS: 5 (Intake, Fraud, Coverage, Damage, Adjuster)
```

## Claims Batch Processing Workflow

```
┌──────────────────────────────────────────────────────────────────┐
│               BATCH CLAIMS PROCESSING                            │
│           (Orchestrator Pattern for Multiple Claims)             │
└──────────────────────────────────────────────────────────────────┘

INPUT: CSV File (10+ claims)
  claim_id, policy_number, description, date, amount
                    │
                    ▼
        ┌───────────────────────┐
        │  ORCHESTRATOR         │
        │  • Load CSV           │
        │  • Parse claims       │
        │  • Send all claims    │
        └───────────┬───────────┘
                    │
                    ▼
        ╔═══════════════════════╗
        ║  FOR EACH CLAIM:      ║
        ║                       ║
        ║  ┌─────────────────┐  ║
        ║  │ Intake Agent    │  ║
        ║  └────────┬────────┘  ║
        ║           │           ║
        ║  ┌────────▼────────┐  ║
        ║  │ Fraud Agent     │  ║
        ║  └────────┬────────┘  ║
        ║           │           ║
        ║  ┌────────▼────────┐  ║
        ║  │ Coverage Agent  │  ║
        ║  └────────┬────────┘  ║
        ║           │           ║
        ║  ┌────────▼────────┐  ║
        ║  │ Damage Agent    │  ║
        ║  └────────┬────────┘  ║
        ║           │           ║
        ║  ┌────────▼────────┐  ║
        ║  │ Adjuster Agent  │  ║
        ║  └────────┬────────┘  ║
        ║           │           ║
        ║  ┌────────▼────────┐  ║
        ║  │ Store Result    │  ║
        ║  └─────────────────┘  ║
        ╚═══════════════════════╝
                    │
                    ▼
        ┌───────────────────────┐
        │  COLLECTOR            │
        │  • Aggregate results  │
        │  • Generate CSV       │
        │  • Create summary     │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  SAVE OUTPUTS         │
        │  • Results CSV        │
        │  • Summary markdown   │
        │  • Processing log     │
        └───────────────────────┘

OUTPUT FILES:
  • claims_batch/batch_output/batch_results_*.csv
  • claims_batch/batch_output/batch_summary_*.md

EXECUTION TIME: ~5-10 seconds per claim (parallel-capable)
PATTERN: Orchestrator → Agent Pipeline → Collector
```

## Common Patterns Across Workflows

### 1. Capture Executor Pattern

```
Agent → Capture Executor → Global Context → Next Agent
         (Intercepts)        (Stores)
```

**Purpose**: Preserve agent responses for later use in workflow

### 2. Conditional Routing

```
Agent → Decision Point
          │
    ┌─────┴─────┐
    │           │
  TRUE        FALSE
    │           │
  Path A      Path B
```

**Purpose**: Smart workflow routing based on agent decisions

### 3. Global Context Management

```
Module Level:
_workflow_context = {
    "agent1_data": {},
    "agent2_data": {},
    ...
}

Each Agent:
  → Updates context
  → Reads previous data
  → Passes to next agent
```

**Purpose**: State management across disconnected executors

---

## Legend

```
┌─────────┐
│  AGENT  │  = AI Agent (processes with LLM)
└─────────┘

┌─────────┐
│ EXECUTOR│  = Business logic (custom code)
└─────────┘

    │
    ▼        = Sequential flow

    ┌───┐
    │ ? │    = Conditional routing
    └───┘

╔═══════╗
║ LOOP  ║    = Repeated operations
╚═══════╝
```

---

**All diagrams represent actual working workflows in the platform.**

For implementation details, see `docs/ARCHITECTURE.md`
