# Architecture Overview

## System Design

The Insurance AI Platform is built on a multi-agent architecture using the Microsoft Agent Framework. Each workflow consists of specialized AI agents that collaborate to complete complex insurance business processes.

## Core Principles

1. **Agent Specialization**: Each agent has a single, well-defined responsibility
2. **Type Safety**: All agent responses use Pydantic models for data validation
3. **Observable Execution**: Every decision is logged and traceable
4. **Modular Design**: Workflows are independent and reusable
5. **Data Persistence**: CSV-based databases for demonstrable state changes

## Technology Stack

```
┌─────────────────────────────────────────┐
│         DevUI (Browser Interface)       │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│    Microsoft Agent Framework            │
│  • WorkflowBuilder                      │
│  • Executor pattern                     │
│  • AgentExecutorResponse                │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         Pydantic Models                 │
│  • Type-safe data structures            │
│  • Validation & serialization           │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│       Azure OpenAI (GPT-4/5)            │
│  • Language understanding               │
│  • Structured outputs                   │
└─────────────────────────────────────────┘
```

## Workflows Architecture

### 1. Frontier Insurance - New Business

**Purpose**: Complete insurance application processing from quote to policy issuance

**Agent Pipeline**:
```
Customer Data
      ↓
Quote Agent (generates quote + risk classification)
      ↓
Fraud Detection Agent (screens application)
      ↓
Underwriting Agent (approve/decline decision)
      ↓
Pricing Agent (final premium calculation)
      ↓
Policy Admin Agent (issues policy document)
      ↓
Billing Agent (generates invoice)
      ↓
Results Saved (markdown + CSV database)
```

**Key Features**:
- Conditional routing (quote declined → workflow stops)
- Capture executors store each agent's response
- Global context maintains state across agents
- Automatic policy database updates

**Data Models**:
- `Quote`: Coverage details, premium, risk classification
- `FraudAssessment`: Risk score, red flags
- `UnderwritingDecision`: Approve/decline, risk tier
- `PricingDecision`: Final premium, discounts
- `PolicyDocument`: Policy details, coverage
- `Invoice`: Billing information

### 2. Frontier Insurance - Claims Processing

**Purpose**: Process insurance claims from FNOL to settlement

**Agent Pipeline**:
```
FNOL Report
      ↓
Claims Intake Agent (validates & registers claim)
      ↓
Fraud Detection Agent (analyzes for fraud)
      ↓
Claims Adjuster Agent (settles/denies claim)
      ↓
Payment Agent (processes approved claims)
      ↓
Results Saved (markdown + CSV database)
```

**Key Features**:
- Parallel execution option (denied claims skip payment)
- Fraud score threshold routing
- Automatic claims database updates
- Settlement decision tracking

**Data Models**:
- `ClaimIntake`: Claim number, severity, routing
- `FraudAssessment`: Risk analysis
- `ClaimSettlement`: Decision, amount, rationale
- `PaymentConfirmation`: Payment details

### 3. Underwriting Workflow

**Purpose**: 4-tier risk classification for insurance applications

**Agent Pipeline**:
```
Application
      ↓
Intake Agent (validates application)
      ↓
Financial Analyst Agent (income/credit assessment)
      ↓
Medical Review Agent (health evaluation)
      ↓
Customer Profile Agent (lifestyle factors)
      ↓
Risk Summarizer Agent (final tier assignment)
      ↓
Markdown Report
```

**Risk Tiers**:
- **Tier A**: Preferred (0-25% risk)
- **Tier B**: Standard Plus (26-50% risk)
- **Tier C**: Standard (51-75% risk)
- **Tier D**: Substandard (76-100% risk)

### 4. Claims Processing (Single)

**Purpose**: Detailed claim processing with 5-agent pipeline

**Agent Pipeline**:
```
Claim Narrative
      ↓
Intake Specialist (completeness check)
      ↓
Fraud Detector (pattern analysis)
      ↓
Coverage Verifier (policy check)
      ↓
Damage Assessor (amount validation)
      ↓
Claims Adjuster (final decision)
      ↓
Markdown Report
```

### 5. Batch Claims Processing

**Purpose**: Process multiple claims efficiently

**Architecture**:
```
CSV File (10+ claims)
      ↓
Orchestrator Executor (loads all claims)
      ↓
┌─────────────────────┐
│  For Each Claim:    │
│    ↓                │
│  Intake Agent       │
│    ↓                │
│  Fraud Agent        │
│    ↓                │
│  Coverage Agent     │
│    ↓                │
│  Damage Agent       │
│    ↓                │
│  Adjuster Agent     │
│    ↓                │
│  Collector Executor │
└─────────────────────┘
      ↓
Results CSV + Markdown Report
```

**Key Features**:
- Global context for batch state management
- Claim-by-claim processing through agent pipeline
- Automatic result compilation
- Progress tracking (claim X of Y)

## Design Patterns

### 1. Executor Pattern

Custom business logic wrapped in `@executor` decorator:

```python
@executor
async def custom_logic(input_data: Any, ctx: WorkflowContext[str]) -> None:
    # Process input
    # Call agents or perform operations
    await ctx.send_message(result)
```

**Used For**:
- Loading data from CSV
- Capturing agent responses
- Saving results to files
- Orchestrating batch operations

### 2. Capture Executor Pattern

Intercepts agent responses to store in global context:

```python
@executor
async def capture_quote(message: Any, ctx: WorkflowContext[str]) -> None:
    if isinstance(message, AgentExecutorResponse):
        quote = Quote.model_validate_json(message.agent_run_response.text)
        _context["quote_data"] = quote.dict()
    await ctx.send_message(message)  # Pass through
```

**Benefits**:
- Maintains workflow state
- Enables cross-agent data access
- Simplifies result collection

### 3. Conditional Routing

Workflow edges with condition functions:

```python
def underwriting_approved(message: Any) -> bool:
    if isinstance(message, AgentExecutorResponse):
        decision = UnderwritingDecision.model_validate_json(...)
        return decision.decision == "APPROVE"
    return False

workflow.add_edge(underwriting_agent, pricing_agent, 
                  condition=underwriting_approved)
```

**Benefits**:
- Smart workflow routing
- Early termination on decline/error
- Parallel execution paths

### 4. Global Context Pattern

Module-level state for workflow data:

```python
_workflow_context = {
    "total_items": 0,
    "processed": [],
    "agent_data": {}
}
```

**Used For**:
- Batch processing state
- Cross-executor communication
- Result aggregation

## Data Flow

### New Business Workflow

```
customers.csv → Load Customer → Quote Agent → capture_quote → _context
                                                                   ↓
policies.csv ← Save Policy ← Billing ← Policy Admin ← Pricing ← capture_pricing
```

### Claims Workflow

```
policies.csv → Load Policy → Intake Agent → capture_intake → _context
                                                                   ↓
claims.csv ← Save Claim ← Payment ← Adjuster ← Fraud ← capture_fraud
```

## State Management

**Challenge**: WorkflowContext doesn't persist data across executors

**Solution**: Global module-level dictionaries

```python
_new_business_context = {
    "quote_data": {},
    "fraud_data": {},
    "underwriting_data": {},
    "pricing_data": {},
    "policy_data": {}
}
```

Each capture executor updates the global context, which is then read by the final save executor.

## Error Handling

**Approach**: Try-except blocks in all executors

```python
@executor
async def some_executor(input_data: Any, ctx: WorkflowContext[str]) -> None:
    try:
        # Main logic
        pass
    except Exception as e:
        import traceback
        error_msg = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        await ctx.send_message(error_msg)
```

**Benefits**:
- Graceful degradation
- Detailed error reporting
- User-friendly error messages

## Scalability Considerations

### Current Design (Prototype)

- Single-threaded execution
- In-memory/CSV data storage
- Sequential processing
- Single Azure OpenAI deployment

### Production Recommendations

1. **Database**: Replace CSV with PostgreSQL/MongoDB
2. **Queuing**: Add message queue (Azure Service Bus) for batch processing
3. **Caching**: Redis for frequently accessed data
4. **Monitoring**: Application Insights for telemetry
5. **Scaling**: Multiple agent instances with load balancer
6. **Security**: API authentication, encryption at rest
7. **Testing**: Unit tests for agents, integration tests for workflows

## Performance Metrics

**Current Performance** (approximate):
- New Business: 30-60 seconds (6 agents)
- Claims Processing: 20-40 seconds (4 agents)
- Underwriting: 25-45 seconds (5 agents)
- Batch Claims: 5-10 seconds per claim

**Bottlenecks**:
- Azure OpenAI API latency (1-3 seconds per agent call)
- Sequential agent execution
- Large context windows

**Optimization Strategies**:
- Parallel agent execution where possible
- Smaller, focused prompts
- Response caching for common scenarios
- Batch API calls

## Security Architecture

**Data Protection**:
- Environment variables for credentials (.env file)
- No hardcoded API keys
- .gitignore prevents credential commits

**Access Control**:
- DevUI runs locally (localhost only)
- No external endpoints exposed
- File system access only

**Compliance**:
- All decisions logged
- Full audit trail in output files
- Deterministic workflow execution

## Extension Points

### Adding New Agent

```python
new_agent = chat_client.create_agent(
    name="New Agent",
    instructions="Agent instructions...",
    response_format=NewModel,
)

workflow.add_edge(previous_agent, new_agent, condition=some_condition)
```

### Adding New Workflow

1. Copy existing workflow file
2. Define new agents
3. Build workflow with WorkflowBuilder
4. Add main() function with serve()
5. Place in project root for DevUI discovery

### Custom Data Models

```python
# In models.py
class CustomModel(BaseModel):
    field1: str
    field2: int
    field3: Literal["Option1", "Option2"]
```

## Best Practices

1. **Agent Instructions**: Be specific, include examples, set clear criteria
2. **Response Formats**: Use Pydantic models with constraints (Field validators)
3. **Error Messages**: Detailed, actionable, user-friendly
4. **Logging**: Console output at key workflow stages
5. **File Organization**: One workflow per file, clear naming
6. **Documentation**: Comment complex logic, document business rules

---

**Architecture designed for**: Clarity, Modularity, Extensibility, Observable Execution
