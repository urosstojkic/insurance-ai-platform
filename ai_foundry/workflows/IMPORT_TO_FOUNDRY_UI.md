# Importing Workflows to Microsoft Foundry Workflows UI

This guide explains how to import your YAML workflows into the new **Foundry Workflows UI** visual builder, announced at Microsoft Ignite 2024.

## Overview

The Foundry Workflows UI is a visual workflow builder that:
- ✅ Supports YAML import/export with visual editing
- ✅ Provides drag-and-drop node-based interface
- ✅ Enables Power Fx expressions (Excel-like formulas)
- ✅ Maintains version history (immutable versions)
- ✅ Integrates with deployed AI Foundry agents
- ✅ Supports multiple workflow types (Sequential, Human in the loop, Group chat)

## Prerequisites

1. **Deployed Agents**: Run `python ai_foundry/deployment/deploy_to_foundry.py` to deploy your 8 agents
2. **Azure Access**: Ensure you're logged in to https://ai.azure.com
3. **Project Access**: Navigate to your AI Foundry project: `uros-demo-project`

## Workflow Import Process

### Step 1: Access Foundry Workflows UI

1. Go to https://ai.azure.com
2. Make sure **New Foundry** toggle is ON (top right)
3. Select **Build** in the navigation
4. Click **Create new workflow**

### Step 2: Choose Workflow Type

Select the appropriate type for each workflow:

| Workflow | Type | Reason |
|----------|------|--------|
| **claims_processing** | Sequential | Fixed 8-step pipeline with predefined order |
| **new_business** | Sequential | Quote-to-policy flow with linear progression |
| **Custom approval flows** | Human in the loop | Requires user approval at key decision points |
| **Dynamic routing** | Group chat | Agent selection based on context/rules |

### Step 3: Import YAML Workflow

#### For Claims Processing Workflow:

1. In the workflow builder, toggle to **YAML view** (top right corner)
2. Open `ai_foundry/workflows/claims_processing/workflow.yaml` in your editor
3. Copy the **entire YAML content**
4. Paste into the YAML editor in Foundry
5. Toggle back to **Visualizer** view
6. You should see the workflow rendered as a visual graph

#### For New Business Workflow:

1. Repeat the same process using `ai_foundry/workflows/new_business/workflow.yaml`
2. This workflow includes 6 agents and 8 steps

### Step 4: Configure Agent Nodes

After importing, you may need to link agent nodes to your deployed agents:

1. Click on each **"Invoke agent"** node in the visualizer
2. In the configuration panel, search for your deployed agents:
   - `frontier-claims-intake`
   - `frontier-fraud-detection`
   - `frontier-claims-adjuster`
   - `frontier-underwriting`
   - `frontier-quote-agent`
   - `frontier-pricing`
   - `frontier-policy-admin`
   - `frontier-billing`
3. Select the appropriate agent for each node
4. Configure input/output mappings as needed

### Step 5: Validate Workflow

1. Review the visual graph to ensure all nodes are connected correctly
2. Check that Logic nodes (If/Else, Go To) have correct conditions
3. Verify Data Transformation nodes (Set Variable, Parse Value) have valid Power Fx expressions
4. Test the workflow using the **Run Workflow** button

### Step 6: Save and Version

1. Click **Save** in the top toolbar
2. Enter a descriptive **version name** (e.g., "Initial import from YAML")
3. Foundry creates an **immutable version** (you can't edit v1, only create v2)
4. View version history via the **Version dropdown** (left of Save button)

## Understanding the Visual Builder

### Node Types Available

| Node Type | Purpose | Examples |
|-----------|---------|----------|
| **Agent** | Invoke an AI agent | Invoke fraud_detection agent |
| **Logic** | Control flow | If/Else (claim_approved?), Go To (skip to step 5), ForEach (process batch) |
| **Data Transformation** | Manipulate data | Set Variable (claim_status = "APPROVED"), Parse Value (extract JSON field) |
| **Basic chat** | User interaction | Send message ("Claim approved!"), Ask question ("Enter policy number") |

### Power Fx Expressions

Use Excel-like formulas for dynamic values:

```powerfx
// Uppercase transformation
{Upper(Local.CustomerName)}

// Conditional logic
{If(Local.ClaimAmount > 10000, "High Value", "Standard")}

// String concatenation
{Concatenate("Claim #", Local.ClaimNumber)}

// Date formatting
{Text(Local.ClaimDate, "yyyy-MM-dd")}

// JSON parsing
{ParseJSON(Local.AgentOutput).status}
```

### System Variables

Available in all expressions:

- `Activity` - Current activity context
- `Bot` - Bot metadata
- `Conversation` - Conversation state
- `User` - User information
- `LastMessage` - Most recent message

## Workflow Structure Mapping

### Claims Processing Workflow

```
YAML Structure → Foundry UI Visualization
─────────────────────────────────────────
workflow.steps[0]: load_claim_report
  ↓
workflow.steps[1]: claims_intake (Agent node)
  ↓ claim_is_valid?
workflow.steps[2]: fraud_detection (Agent node)
  ↓ fraud_acceptable?
workflow.steps[3]: claims_adjuster (Agent node)
  ↓ claim_approved?
workflow.steps[4]: billing_payment (Agent node)
  ↓
workflow.steps[5]: save_results
```

### New Business Workflow

```
YAML Structure → Foundry UI Visualization
─────────────────────────────────────────
workflow.steps[0]: load_customer_data
  ↓
workflow.steps[1]: generate_quote (Agent node)
  ↓ quote_acceptable?
workflow.steps[2]: fraud_screening (Agent node)
  ↓ fraud_check_passed?
workflow.steps[3]: underwriting_review (Agent node)
  ↓ underwriting_approved?
workflow.steps[4]: calculate_pricing (Agent node)
  ↓
workflow.steps[5]: issue_policy (Agent node)
  ↓
workflow.steps[6]: generate_invoice (Agent node)
  ↓
workflow.steps[7]: save_results
```

## Editing Workflows Visually

### Add New Nodes

1. Click the **+** icon in the workflow visualizer
2. Select node type from dropdown
3. Configure node settings in side panel
4. Click **Done** to add to workflow

### Modify Existing Nodes

1. Click on any node
2. Edit settings in the right panel
3. Change agent, conditions, or expressions
4. Click **Save** in the panel

### Reorganize Nodes

1. Click the **three dots** on a node
2. Select **Move**
3. Choose new position (before/after another node)

### Add Conditions

1. Add an **If/Else** logic node
2. Configure condition using Power Fx:
   ```powerfx
   {Local.ClaimAmount > 10000}
   ```
3. Connect true/false branches to appropriate next steps

## Exporting Workflows

### Export to YAML

1. Open your workflow in Foundry UI
2. Toggle to **YAML view**
3. Click **Copy** or manually copy the YAML
4. Save to your Git repository for version control

### Sync with Git Repository

Use the bi-directional sync script:

```bash
# Sync all workflows from Foundry back to Git
python ai_foundry/deployment/sync_from_foundry.py

# Dry run to preview changes
python ai_foundry/deployment/sync_from_foundry.py --dry-run

# Sync specific workflow
python ai_foundry/deployment/sync_from_foundry.py --workflow claims_processing
```

## Best Practices

### 1. Version Management

- **Always** enter descriptive version names when saving
- **Review** version history before creating new version
- **Delete** old versions periodically to reduce clutter
- **Export** YAML after significant changes for backup

### 2. Agent Integration

- **Test** each agent independently in AI Foundry Studio before using in workflow
- **Document** expected input/output schemas for each agent
- **Handle** agent errors gracefully with fallback logic nodes

### 3. Workflow Design

- **Keep** workflows simple and linear when possible
- **Use** descriptive node names (e.g., "Check Fraud Score" vs "Step 2")
- **Add** notes to the visualizer for complex logic
- **Test** thoroughly with various input scenarios

### 4. Power Fx Expressions

- **Validate** expressions before saving (syntax errors prevent saving)
- **Use** meaningful variable names (e.g., `claim_amount` not `var1`)
- **Document** complex formulas with notes
- **Test** edge cases (null values, empty strings, etc.)

### 5. Git Integration

- **Export** YAML after every major change
- **Commit** to Git with descriptive messages
- **Use** sync script to detect drift between Foundry and Git
- **Backup** before importing new YAML versions

## Troubleshooting

### Issue: Agents Not Showing in Dropdown

**Cause**: Agents not deployed to AI Foundry project

**Solution**:
```bash
python ai_foundry/deployment/deploy_to_foundry.py
```

### Issue: YAML Import Fails

**Cause**: Invalid YAML structure or syntax

**Solution**:
1. Validate YAML locally: `python -c "import yaml; yaml.safe_load(open('workflow.yaml'))"`
2. Check for required fields: `name`, `version`, `workflow.steps`
3. Ensure `agents_used` list matches deployed agent names

### Issue: Power Fx Expression Error

**Cause**: Syntax error or undefined variable

**Solution**:
1. Check [Power Fx formula reference](https://learn.microsoft.com/power-platform/power-fx/formula-reference-copilot-studio)
2. Verify variable exists: Use only `Local.`, `Activity.`, `Bot.`, `Conversation.`, `User.`, or `LastMessage.` prefixes
3. Test expression in a simple Send Message node first

### Issue: Workflow Doesn't Execute

**Cause**: Missing required inputs or broken node connections

**Solution**:
1. Check all agent nodes have valid agent selections
2. Verify If/Else nodes have both true/false branches connected
3. Ensure workflow has a clear start and end point
4. Test with **Run Workflow** button and check execution logs

### Issue: Version Not Saving

**Cause**: Validation errors or missing required fields

**Solution**:
1. Toggle to YAML view to see validation errors
2. Check all nodes have required configurations
3. Ensure no disconnected nodes in the graph
4. Verify all Power Fx expressions are syntactically valid

## Advanced Features

### Batch Processing with ForEach

```yaml
# Add ForEach logic node
node_type: Logic
logic_type: ForEach
collection: {Local.ClaimsList}
iterator: CurrentClaim
  # Inside loop: Invoke agent with CurrentClaim
```

### Dynamic Agent Selection

```yaml
# Use If/Else to route to different agents
If {Local.ClaimAmount > 50000}:
  → Invoke senior_adjuster_agent
Else:
  → Invoke standard_adjuster_agent
```

### Error Handling

```yaml
# Wrap agent calls in try/catch pattern
Try:
  → Invoke fraud_detection_agent
Catch:
  → Send message "Fraud check failed, manual review required"
  → Go To manual_review_step
```

### Human Approval Gates

```yaml
# Add Ask Question node for approval
Ask Question: "Approve claim for $10,000?"
Save response as: approval_decision

If {Local.approval_decision == "Yes"}:
  → Continue to billing
Else:
  → Go To decline_claim
```

## Next Steps

1. **Import Both Workflows**: Start with `claims_processing`, then `new_business`
2. **Test Thoroughly**: Run multiple scenarios with various inputs
3. **Customize**: Add your own logic nodes, conditions, transformations
4. **Export & Commit**: Save YAML back to Git repository
5. **Deploy to Production**: Once validated, use in production systems

## Resources

- **Foundry Workflows UI**: https://ai.azure.com
- **Documentation**: https://learn.microsoft.com/azure/ai-foundry/agents/concepts/workflow
- **Power Fx Reference**: https://learn.microsoft.com/power-platform/power-fx/formula-reference-copilot-studio
- **Agent Framework**: https://learn.microsoft.com/agent-framework/user-guide/workflows/orchestrations/overview
- **Support**: https://learn.microsoft.com/answers/tags/452/azure-ai-services

---

**Last Updated**: November 19, 2024  
**Version**: 1.0  
**Author**: AI Foundry Deployment Team
