# Copyright (c) Microsoft. All rights reserved.

"""Agent Workflow - Full Batch Insurance Claims Processing with Agent Pipeline.

This workflow processes multiple claims from CSV through the complete claims assessment pipeline.
Each claim goes through: Intake → Fraud Detection → Coverage → Damage Assessment → Final Decision.
Results are compiled and saved to a CSV file.
"""

import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_framework import AgentExecutorResponse, WorkflowBuilder, WorkflowContext, executor
from agent_framework.azure import AzureOpenAIChatClient
from pydantic import BaseModel


# Reuse model definitions
class ClaimsIntakeReview(BaseModel):
    is_complete: bool
    missing_items: list[str]
    feedback: str
    completeness_score: int
    claim_type: str


class FraudAssessment(BaseModel):
    fraud_risk_level: str
    fraud_score: int
    red_flags: list[str]
    claim_history_pattern: str
    inconsistencies: list[str]
    investigation_required: bool
    recommendation: str


class CoverageVerification(BaseModel):
    is_covered: bool
    policy_status: str
    coverage_type: str
    policy_limits: str
    deductible_amount: str
    exclusions_apply: bool
    exclusion_details: list[str]
    coverage_percentage: int
    recommendation: str


class DamageAssessment(BaseModel):
    estimated_loss: str
    claim_amount_validity: str
    damage_severity: str
    supporting_documentation: str
    repair_cost_estimate: str
    depreciation_applied: str
    discrepancies: list[str]
    recommendation: str


class ClaimsDecision(BaseModel):
    decision: str
    settlement_amount: str
    denial_reason: str
    conditions: list[str]
    required_actions: list[str]
    payment_timeline: str
    rationale: str
    fraud_summary: str
    coverage_summary: str
    damage_summary: str


def is_claim_complete(message: Any) -> bool:
    """Check if claim has all required information."""
    # Always return True for string messages (claim narratives from CSV loader)
    if isinstance(message, str):
        return True
    if not isinstance(message, AgentExecutorResponse):
        return False
    try:
        intake = ClaimsIntakeReview.model_validate_json(message.agent_run_response.text)
        return intake.is_complete
    except Exception:
        return False


# Create Azure OpenAI chat client
chat_client = AzureOpenAIChatClient(api_key=os.environ.get("AZURE_OPENAI_API_KEY", ""))

# Create all agents
claims_intake = chat_client.create_agent(
    name="Claims Intake Specialist",
    instructions=(
        "You are an expert insurance claims intake specialist reviewing claim data. "
        "Review the claim information provided and assess completeness. "
        "For batch processing, if the claim has basic information (claim ID, claimant, "
        "incident description, and claimed amount), mark it as COMPLETE even if some "
        "optional details are missing. Only mark as incomplete if critical information "
        "is entirely absent. Identify the claim type from the description."
    ),
    response_format=ClaimsIntakeReview,
)

fraud_detector = chat_client.create_agent(
    name="Fraud Detection Specialist",
    instructions=(
        "You are an expert insurance fraud detection specialist. "
        "Analyze the claim for fraud indicators and assign a risk level. "
        "Look for patterns like multiple previous claims, suspicious timing, "
        "lack of documentation, or unusually high amounts."
    ),
    response_format=FraudAssessment,
)

coverage_verifier = chat_client.create_agent(
    name="Coverage Verification Analyst",
    instructions=(
        "You are an expert insurance coverage verification analyst. "
        "Verify if the claim is covered under the policy. Check policy status, "
        "coverage type, and calculate coverage percentage."
    ),
    response_format=CoverageVerification,
)

damage_assessor = chat_client.create_agent(
    name="Damage Assessment Adjuster",
    instructions=(
        "You are an expert insurance damage assessment adjuster. "
        "Evaluate the claim amount, damage severity, and determine if the "
        "claimed amount is reasonable based on the description provided."
    ),
    response_format=DamageAssessment,
)

claims_adjuster = chat_client.create_agent(
    name="Claims Adjuster",
    instructions=(
        "You are a senior claims adjuster making final decisions. "
        "Review the fraud, coverage, and damage assessments from the conversation history. "
        "Make a final decision (APPROVE/PARTIAL_APPROVE/DENY/INVESTIGATE) and "
        "determine the settlement amount. Provide clear rationale."
    ),
    response_format=ClaimsDecision,
)


# Store batch context as a module-level variable (workaround for shared state issue)
_batch_context = {
    "all_claims": [],
    "total_claims": 0,
    "processed_results": []
}


@executor
async def batch_orchestrator(input_data: Any, ctx: WorkflowContext[str]) -> None:
    """Orchestrator that loads claims and sends them one-by-one through the agent pipeline."""
    global _batch_context
    
    try:
        csv_path_str = ""
        csv_content = None
        
        # Handle different input types
        if isinstance(input_data, str):
            if not input_data.strip():
                csv_path_str = ""
            elif input_data.strip().startswith("claim_id,") or "\n" in input_data:
                csv_content = input_data
            else:
                csv_path_str = input_data
        elif isinstance(input_data, dict):
            csv_path_str = input_data.get("csv_path", "")
            csv_content = input_data.get("csv_content", None)
        else:
            csv_path_str = ""
        
        # Read CSV data
        claims_list = []
        
        if csv_content:
            import io
            reader = csv.DictReader(io.StringIO(csv_content))
            for claim in reader:
                claims_list.append(claim)
        else:
            if not csv_path_str:
                csv_path = Path(__file__).parent / "sample_fnol_data.csv"
                if not csv_path.exists():
                    error_msg = f"Could not find sample_fnol_data.csv at: {csv_path.absolute()}"
                    await ctx.send_message(error_msg)
                    return
            else:
                csv_path = Path(csv_path_str)
            
            if not csv_path.exists():
                error_msg = f"CSV file not found at: {csv_path.absolute()}"
                await ctx.send_message(error_msg)
                return

            with open(csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for claim in reader:
                    claims_list.append(claim)

        if not claims_list:
            await ctx.send_message("Error: No claims found in CSV data.")
            return

        # Reset and store batch context globally
        _batch_context["all_claims"] = claims_list
        _batch_context["total_claims"] = len(claims_list)
        _batch_context["processed_results"] = []
        
        print(f"Orchestrator: Loaded {len(claims_list)} claims, starting batch processing...")
        print(f"Orchestrator: _batch_context set to total_claims={_batch_context['total_claims']}")
        
        # Send each claim through the agent pipeline
        for idx, claim_data in enumerate(claims_list):
            claim_narrative = f"""Insurance Claim Submission

CLAIM INFORMATION:
- Claim ID: {claim_data.get('claim_id', 'Unknown')}
- Claimant Name: {claim_data.get('claimant_name', 'Unknown')}
- Policy Number: {claim_data.get('policy_number', 'Unknown')}
- Claim Type: {claim_data.get('claim_type', 'Unknown')}

INCIDENT DETAILS:
- Date of Incident: {claim_data.get('incident_date', 'Unknown')}
- Description: {claim_data.get('incident_description', 'No description provided')}

FINANCIAL INFORMATION:
- Claimed Amount: {claim_data.get('claimed_amount', '$0')}

SUPPORTING INFORMATION:
- Documentation Provided: {claim_data.get('supporting_documents', 'None')}
- Previous Claims Count: {claim_data.get('previous_claims', '0')}
- Policy Status: {claim_data.get('policy_status', 'Unknown')}
- Witness Information: {claim_data.get('witness_info', 'None')}
- Third Party Information: {claim_data.get('third_party_info', 'None')}

Please review this claim for processing.
"""
            
            print(f"Orchestrator: Sending claim {idx + 1}/{len(claims_list)} - {claim_data.get('claim_id')} to agent pipeline")
            
            # Send to the agent pipeline
            await ctx.send_message(claim_narrative)

    except Exception as e:
        import traceback
        await ctx.send_message(f"Orchestrator error: {str(e)}\n\n{traceback.format_exc()}")


@executor
async def collect_and_save_results(message: Any, ctx: WorkflowContext[str]) -> None:
    """Collect results from the claims adjuster and save when all claims are processed."""
    global _batch_context
    
    try:
        # Parse the claims decision
        if isinstance(message, AgentExecutorResponse):
            claims_decision = ClaimsDecision.model_validate_json(message.agent_run_response.text)
        else:
            return
        
        # Get batch context from global variable
        total_claims = _batch_context["total_claims"]
        all_claims = _batch_context["all_claims"]
        
        print(f"Collector: DEBUG - total_claims={total_claims}, all_claims_count={len(all_claims)}")
        
        # Extract claim ID from conversation history to match the right claim
        claim_id = "Unknown"
        claimant_name = "Unknown"
        
        # Search conversation history for the claim narrative
        for msg in ctx.messages:
            if isinstance(msg.content, str) and "Claim ID:" in msg.content:
                # Extract claim ID from narrative
                for line in msg.content.split("\n"):
                    if "Claim ID:" in line:
                        claim_id = line.split("Claim ID:")[1].strip()
                    elif "Claimant Name:" in line:
                        claimant_name = line.split("Claimant Name:")[1].strip()
                break
        
        # Find matching claim data
        claim_data = {"claim_id": claim_id, "claimant_name": claimant_name}
        for claim in all_claims:
            if claim.get("claim_id") == claim_id:
                claim_data = claim
                break
        
        # Store this result
        result_entry = {
            "claim_id": claim_data.get("claim_id", "Unknown"),
            "claimant_name": claim_data.get("claimant_name", "Unknown"),
            "processing_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "final_decision": claims_decision.decision,
            "settlement_amount": claims_decision.settlement_amount,
            "fraud_summary": claims_decision.fraud_summary,
            "coverage_summary": claims_decision.coverage_summary,
            "damage_summary": claims_decision.damage_summary,
            "denial_reason": claims_decision.denial_reason if claims_decision.denial_reason else "N/A",
            "payment_timeline": claims_decision.payment_timeline,
        }
        
        _batch_context["processed_results"].append(result_entry)
        processed_count = len(_batch_context["processed_results"])
        
        print(f"Collector: Saved result for claim {processed_count}/{total_claims} - {claim_data.get('claim_id')}: {claims_decision.decision}")
        
        # Check if all claims are processed
        if processed_count >= total_claims and total_claims > 0:
            print(f"Collector: All {total_claims} claims processed! Saving final results...")
            processed_results = _batch_context["processed_results"]
            
            # Save results to files
            output_dir = Path(__file__).parent / "output"
            output_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = output_dir / f"batch_claims_results_{timestamp}.csv"
            
            fieldnames = [
                "claim_id", "claimant_name", "processing_timestamp",
                "final_decision", "settlement_amount", "fraud_summary",
                "coverage_summary", "damage_summary", "denial_reason", "payment_timeline"
            ]
            
            with open(output_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(processed_results)
            
            # Save markdown report
            markdown_file = output_dir / f"batch_claims_report_{timestamp}.md"
            markdown_content = f"""# Batch Claims Processing Report

**Timestamp**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Total Claims Processed**: {len(processed_results)}

---

"""
            
            for idx, result in enumerate(processed_results, 1):
                markdown_content += f"""## Claim {idx}: {result['claim_id']} - {result['claimant_name']}

**Decision**: {result['final_decision']}  
**Settlement Amount**: {result['settlement_amount']}  
**Payment Timeline**: {result['payment_timeline']}  
**Denial Reason**: {result['denial_reason']}

### Fraud Assessment
{result['fraud_summary']}

### Coverage Verification
{result['coverage_summary']}

### Damage Assessment
{result['damage_summary']}

---

"""
            
            markdown_file.write_text(markdown_content, encoding="utf-8")
            
            # Summary statistics
            decisions = [r["final_decision"] for r in processed_results]
            decision_counts = {}
            for d in decisions:
                decision_counts[d] = decision_counts.get(d, 0) + 1
            
            summary = f"""
{'='*60}
BATCH PROCESSING COMPLETE!
{'='*60}

Total Claims Processed: {len(processed_results)}

Decision Breakdown:
"""
            for decision, count in decision_counts.items():
                summary += f"  {decision}: {count}\n"
            
            summary += f"""
Results saved to:
- CSV: {output_file}
- Markdown: {markdown_file}
"""
            
            await ctx.send_message(summary)
        
    except Exception as e:
        import traceback
        print(f"Collector error: {str(e)}\n{traceback.format_exc()}")
        await ctx.send_message(f"Collector error: {str(e)}")


# Build batch processing workflow with orchestrator and agent pipeline
# Orchestrator sends claims → Agent Pipeline processes → Collector saves results
workflow = (
    WorkflowBuilder(
        name="Batch Claims Processing Workflow",
        description="Process multiple FNOL claims from CSV through full agent pipeline and output results",
    )
    .set_start_executor(batch_orchestrator)
    # Agent pipeline for processing individual claims
    .add_edge(batch_orchestrator, claims_intake)
    .add_edge(claims_intake, fraud_detector, condition=is_claim_complete)
    .add_edge(fraud_detector, coverage_verifier)
    .add_edge(coverage_verifier, damage_assessor)
    .add_edge(damage_assessor, claims_adjuster)
    # Collector receives results and saves when done
    .add_edge(claims_adjuster, collect_and_save_results)
    .build()
)


def main():
    """Launch the batch claims processing workflow in DevUI."""
    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    logger.info("Starting Batch Claims Processing Workflow")
    logger.info("Available at: http://localhost:8096")
    logger.info("\nWorkflow stages:")
    logger.info("1. Load claims from CSV file or CSV content")
    logger.info("2. Process through full agent pipeline")
    logger.info("3. Save results to output CSV and markdown")
    logger.info("\nInput options:")
    logger.info("  1. Empty {} - uses sample_fnol_data.csv")
    logger.info("  2. {'csv_path': 'path/to/file.csv'} - load from file")
    logger.info("  3. {'csv_content': 'claim_id,claimant_name,...'} - paste CSV content")
    logger.info("\nSample file location: claims_batch_agents/sample_fnol_data.csv")

    serve(entities=[workflow], port=8096, auto_open=True)


if __name__ == "__main__":
    main()
