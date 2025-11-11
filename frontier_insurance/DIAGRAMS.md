# Frontier Insurance - System Diagrams

## New Business Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                    NEW BUSINESS WORKFLOW                        │
│                (Quote → Underwriting → Policy)                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│  Customer       │
│  Application    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Load Customer   │ ◄── Reads: data/customers.csv
│ Data Executor   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Quote Agent    │ ─── Generates: Quote + Risk Classification
└────────┬────────┘     Output: Preferred/Standard/Substandard/Declined
         │
         │ (if not Declined)
         ▼
┌─────────────────┐
│ Fraud Detection │ ─── Analyzes: Application patterns
│     Agent       │     Output: Fraud score (0-100) + red flags
└────────┬────────┘
         │
         │ (if fraud score < 80)
         ▼
┌─────────────────┐
│ Underwriting    │ ─── Decision: APPROVE/DECLINE/REFER
│     Agent       │     Output: Risk tier + conditions
└────────┬────────┘
         │
         │ (if APPROVE)
         ▼
┌─────────────────┐
│  Pricing Agent  │ ─── Calculates: Final premium + discounts
└────────┬────────┘     Output: Annual/monthly payment options
         │
         ▼
┌─────────────────┐
│ Policy Admin    │ ─── Issues: Policy document + policy number
│     Agent       │     Output: POL-YYYY-NNNN
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Billing Agent   │ ─── Generates: Invoice + payment terms
└────────┬────────┘     Output: INV-YYYY-NNNNNN
         │
         ▼
┌─────────────────┐
│ Collect & Save  │ ─── Saves: output/new_business_*.md
│    Executor     │
└─────────────────┘
```

## Claims Processing Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                  CLAIMS PROCESSING WORKFLOW                     │
│                   (FNOL → Investigation → Settlement)           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│  First Notice   │
│   of Loss       │
│    (FNOL)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Load Claim      │ ◄── Reads: data/policies.csv
│ Report Executor │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Claims Intake   │ ─── Validates: Completeness + coverage check
│     Agent       │     Output: Claim number + routing decision
└────────┬────────┘     Routes to: Fast Track/Standard/Complex/Fraud
         │
         │ (if valid & complete)
         ▼
┌─────────────────┐
│ Fraud Detection │ ─── Analyzes: Claim patterns + timing
│     Agent       │     Output: Fraud score + investigation triggers
└────────┬────────┘
         │
         │ (if fraud acceptable)
         ▼
┌─────────────────┐
│ Claims Adjuster │ ─── Decision: APPROVE/PARTIAL/DENY/INVESTIGATE
│     Agent       │     Output: Settlement amount + rationale
└────────┬────────┘
         │
         ├─────────────────┐
         │                 │
         │ (if approved)   │ (always)
         ▼                 ▼
┌─────────────────┐  ┌─────────────────┐
│ Billing/Payment │  │  Save Results   │
│     Agent       │  │    Executor     │
└────────┬────────┘  └─────────────────┘
         │
         │ ─── Saves: output/claim_*.md
         ▼
┌─────────────────┐
│  Save Results   │
│    Executor     │
└─────────────────┘
```

## Agent Interaction Matrix

```
┌──────────────────┬──────────┬──────────┬──────────┬──────────┬──────────┐
│                  │  Quote   │  Fraud   │Underwrite│ Pricing  │ Claims   │
│      Agent       │  Agent   │Detection │  Agent   │  Agent   │ Adjuster │
├──────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Quote Agent      │    -     │    ✓     │    ✓     │    -     │    -     │
│ Fraud Detection  │    ✓     │    -     │    ✓     │    -     │    ✓     │
│ Underwriting     │    ✓     │    ✓     │    -     │    ✓     │    -     │
│ Pricing Agent    │    ✓     │    -     │    ✓     │    -     │    -     │
│ Policy Admin     │    ✓     │    -     │    ✓     │    ✓     │    -     │
│ Billing Agent    │    ✓     │    -     │    -     │    ✓     │    ✓     │
│ Claims Intake    │    -     │    ✓     │    -     │    -     │    ✓     │
│ Claims Adjuster  │    -     │    ✓     │    -     │    -     │    -     │
└──────────────────┴──────────┴──────────┴──────────┴──────────┴──────────┘

Legend: ✓ = Agents that exchange information in workflows
```

## Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                             │
└─────────────────────────────────────────────────────────────────┘

                    ┌──────────────────┐
                    │ data/customers   │
                    │    .csv          │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │ data/policies    │
                    │    .csv          │
                    └────────┬─────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      WORKFLOW LAYER                             │
│  ┌────────────────┐         ┌────────────────┐                 │
│  │  New Business  │         │    Claims      │                 │
│  │   Workflow     │         │   Workflow     │                 │
│  └────────┬───────┘         └────────┬───────┘                 │
└───────────┼──────────────────────────┼──────────────────────────┘
            │                          │
            ▼                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                        AGENT LAYER                              │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐        │
│  │Quote │ │Fraud │ │Under │ │Price │ │Policy│ │Claims│        │
│  │ Agent│ │ Det. │ │Write │ │ Agent│ │ Admin│ │ Adj. │        │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘        │
└─────┼────────┼────────┼────────┼────────┼────────┼─────────────┘
      │        │        │        │        │        │
      └────────┴────────┴────────┴────────┴────────┘
                        │
                        ▼
           ┌────────────────────────┐
           │   Azure OpenAI GPT-4   │
           │   (LLM Provider)       │
           └────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OUTPUT LAYER                                 │
│                                                                 │
│  output/new_business_YYYYMMDD_HHMMSS.md                        │
│  output/claim_YYYYMMDD_HHMMSS.md                               │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                    TECHNOLOGY STACK                             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│   DevUI Layer   │  ← Browser-based visual workflow debugger
└────────┬────────┘
         │
┌────────▼────────┐
│ Microsoft Agent │  ← WorkflowBuilder, @executor, AgentExecutor
│   Framework     │
└────────┬────────┘
         │
┌────────▼────────┐
│    Pydantic     │  ← Type-safe data models & validation
└────────┬────────┘
         │
┌────────▼────────┐
│  Azure OpenAI   │  ← GPT-4/GPT-4o LLM provider
│   Python SDK    │
└────────┬────────┘
         │
┌────────▼────────┐
│  Python 3.10+   │  ← Runtime environment
└─────────────────┘
```

## Deployment Architecture (Conceptual)

```
┌─────────────────────────────────────────────────────────────────┐
│               PRODUCTION DEPLOYMENT (Future)                    │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐
│   Web UI     │  ← Customer-facing application portal
└──────┬───────┘
       │
       │ HTTPS
       ▼
┌──────────────┐
│  API Gateway │  ← Authentication, rate limiting, routing
└──────┬───────┘
       │
       ▼
┌────────────────────────────────────────────┐
│         Workflow Orchestration Service    │
│                                           │
│  ┌──────────┐  ┌──────────┐  ┌─────────┐│
│  │New Biz   │  │ Claims   │  │Customer ││
│  │Workflow  │  │Workflow  │  │Service  ││
│  └──────────┘  └──────────┘  └─────────┘│
└───────────────┬────────────────────────────┘
                │
       ┌────────┴────────┐
       │                 │
       ▼                 ▼
┌──────────────┐  ┌──────────────┐
│   Azure      │  │  PostgreSQL  │
│   OpenAI     │  │   Database   │
└──────────────┘  └──────────────┘
```

---

*Diagrams represent the current prototype architecture and conceptual production deployment*
