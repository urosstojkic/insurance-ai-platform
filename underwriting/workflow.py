# Copyright (c) Microsoft. All rights reserved.

"""Agent Workflow - Insurance Application Underwriting Process.

This sample demonstrates:
- Multi-agent underwriting workflow with parallel assessments
- Structured outputs for risk evaluation
- Convergence of multiple analysis paths

Use case: Insurance application underwriting process.
Intake Reviewer validates application completeness:
  - If incomplete: workflow stops with feedback
  - If complete: three parallel assessments (Financial, Medical, Customer Profile)
All assessments converge at Risk Summarizer for final risk classification (A-D).
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_framework import AgentExecutorResponse, WorkflowBuilder, WorkflowContext, executor
from agent_framework.azure import AzureOpenAIChatClient
from pydantic import BaseModel


# Define structured output for intake review
class IntakeReview(BaseModel):
    """Initial application completeness assessment."""

    is_complete: bool  # Whether all required information is present
    missing_items: list[str]  # List of missing required information
    feedback: str  # Detailed feedback on application quality
    completeness_score: int  # Completeness score (0-100)


# Define structured output for financial assessment
class FinancialAssessment(BaseModel):
    """Financial risk evaluation."""

    risk_score: int  # Financial risk score (0-100, higher = riskier)
    income_stability: str  # "Stable", "Moderate", "Unstable"
    debt_to_income_ratio: str  # "Low", "Medium", "High"
    credit_assessment: str  # Assessment of credit history
    financial_red_flags: list[str]  # Any concerning financial indicators
    recommendation: str  # Financial risk recommendation


# Define structured output for medical assessment
class MedicalAssessment(BaseModel):
    """Medical risk evaluation."""

    risk_score: int  # Medical risk score (0-100, higher = riskier)
    health_status: str  # "Excellent", "Good", "Fair", "Poor"
    pre_existing_conditions: list[str]  # List of pre-existing conditions
    lifestyle_factors: str  # Assessment of lifestyle risk factors
    medical_red_flags: list[str]  # Any concerning medical indicators
    recommendation: str  # Medical risk recommendation


# Define structured output for customer profile assessment
class CustomerProfileAssessment(BaseModel):
    """Customer profile and behavioral risk evaluation."""

    risk_score: int  # Profile risk score (0-100, higher = riskier)
    age_risk_category: str  # Age-based risk category
    occupation_risk: str  # "Low", "Medium", "High"
    claims_history: str  # Assessment of previous claims
    behavioral_indicators: list[str]  # Behavioral risk indicators
    recommendation: str  # Profile risk recommendation


# Define structured output for final risk classification
class RiskClassification(BaseModel):
    """Final underwriting decision with risk classification."""

    risk_class: str  # "A" (Excellent), "B" (Good), "C" (Fair), "D" (Poor/Decline)
    overall_risk_score: int  # Combined risk score (0-100)
    decision: str  # "APPROVE", "APPROVE_WITH_CONDITIONS", "DECLINE"
    premium_adjustment: str  # Recommended premium adjustment
    conditions: list[str]  # Any conditions for approval
    rationale: str  # Detailed explanation of the decision
    financial_summary: str  # Key financial findings
    medical_summary: str  # Key medical findings
    profile_summary: str  # Key profile findings


# Condition function: check if application is complete
def is_application_complete(message: Any) -> bool:
    """Check if application has all required information."""
    if not isinstance(message, AgentExecutorResponse):
        return False
    try:
        intake = IntakeReview.model_validate_json(message.agent_run_response.text)
        return intake.is_complete
    except Exception:
        return False


# Condition function: check if application is incomplete
def is_application_incomplete(message: Any) -> bool:
    """Check if application is missing required information."""
    return not is_application_complete(message)



# Create Azure OpenAI chat client
chat_client = AzureOpenAIChatClient(api_key=os.environ.get("AZURE_OPENAI_API_KEY", ""))

# Create Intake Reviewer agent - validates application completeness
intake_reviewer = chat_client.create_agent(
    name="Intake Reviewer",
    instructions=(
        "You are an expert insurance application intake reviewer. "
        "Your role is to verify that the insurance application contains all required information.\n\n"
        "Required information includes:\n"
        "- Personal details (name, age, contact, occupation)\n"
        "- Financial information (income, assets, debts, employment history)\n"
        "- Medical history (current health status, pre-existing conditions, medications, family history)\n"
        "- Lifestyle factors (smoking, alcohol, exercise, hobbies)\n"
        "- Coverage details (type of insurance, coverage amount requested)\n"
        "- Claims history (previous insurance claims)\n\n"
        "Carefully review the application and determine if it's complete. "
        "List any missing required items and provide specific feedback on what's needed.\n"
        "Calculate a completeness score (0-100) based on the presence of required information."
    ),
    response_format=IntakeReview,
)

# Create Financial Assessment agent - evaluates financial risk
financial_agent = chat_client.create_agent(
    name="Financial Analyst",
    instructions=(
        "You are an expert insurance underwriter specializing in financial risk assessment. "
        "Analyze the applicant's financial information to evaluate their financial stability and risk.\n\n"
        "Evaluate:\n"
        "1. Income Stability - Is their income consistent and reliable?\n"
        "2. Debt-to-Income Ratio - How much debt do they carry relative to income?\n"
        "3. Credit Assessment - What does their credit history indicate?\n"
        "4. Financial Red Flags - Any concerning financial patterns or issues?\n\n"
        "Assign a financial risk score (0-100, where higher means higher risk).\n"
        "Provide clear classifications (Stable/Moderate/Unstable, Low/Medium/High).\n"
        "Give a recommendation on financial acceptability for underwriting."
    ),
    response_format=FinancialAssessment,
)

# Create Medical Assessment agent - evaluates medical risk
medical_agent = chat_client.create_agent(
    name="Medical Underwriter",
    instructions=(
        "You are an expert medical underwriter for insurance applications. "
        "Analyze the applicant's medical history, current health status, and lifestyle factors.\n\n"
        "Evaluate:\n"
        "1. Current Health Status - Overall health condition (Excellent/Good/Fair/Poor)\n"
        "2. Pre-existing Conditions - Any chronic or serious medical conditions\n"
        "3. Lifestyle Factors - Smoking, alcohol use, exercise, high-risk activities\n"
        "4. Medical Red Flags - Any concerning health indicators or patterns\n\n"
        "Assign a medical risk score (0-100, where higher means higher risk).\n"
        "Consider family medical history and age-related health factors.\n"
        "Provide a clear recommendation on medical acceptability for underwriting."
    ),
    response_format=MedicalAssessment,
)

# Create Customer Profile agent - evaluates behavioral and demographic risk
customer_profile_agent = chat_client.create_agent(
    name="Customer Profile Analyst",
    instructions=(
        "You are an expert in customer profiling and behavioral risk assessment for insurance. "
        "Analyze the applicant's demographic profile, occupation, and behavioral patterns.\n\n"
        "Evaluate:\n"
        "1. Age Risk Category - Age-related risk factors\n"
        "2. Occupation Risk - Job-related hazards or stability (Low/Medium/High)\n"
        "3. Claims History - Frequency and nature of previous insurance claims\n"
        "4. Behavioral Indicators - Patterns that suggest higher or lower risk\n\n"
        "Assign a profile risk score (0-100, where higher means higher risk).\n"
        "Consider lifestyle consistency, claim patterns, and occupation stability.\n"
        "Provide a recommendation on profile acceptability for underwriting."
    ),
    response_format=CustomerProfileAssessment,
)

# Create Risk Summarizer agent - makes final underwriting decision
risk_summarizer = chat_client.create_agent(
    name="Risk Summarizer",
    instructions=(
        "You are the chief underwriter making final risk classification decisions. "
        "You will receive THREE separate assessments in the conversation history:\n"
        "1. Financial Analyst assessment (FinancialAssessment JSON)\n"
        "2. Medical Underwriter assessment (MedicalAssessment JSON)\n"
        "3. Customer Profile Analyst assessment (CustomerProfileAssessment JSON)\n\n"
        "IMPORTANT: You MUST review and reference ALL THREE assessments in your decision. "
        "Carefully read through the entire conversation history to find each assessment.\n\n"
        "Your task:\n"
        "1. Extract and synthesize all three risk assessments (Financial, Medical, Customer Profile)\n"
        "2. Calculate an overall risk score (0-100) by weighing:\n"
        "   - Financial risk: 30%\n"
        "   - Medical risk: 40%\n"
        "   - Customer profile risk: 30%\n"
        "3. Assign a Risk Class based on overall score:\n"
        "   - Class A (Excellent): Low risk, scores 0-25, standard or preferred rates\n"
        "   - Class B (Good): Moderate-low risk, scores 26-50, standard rates\n"
        "   - Class C (Fair): Moderate-high risk, scores 51-75, substandard rates with conditions\n"
        "   - Class D (Poor): High risk, scores 76-100, decline or heavily rated\n"
        "4. Make a decision: APPROVE, APPROVE_WITH_CONDITIONS, or DECLINE\n"
        "5. Recommend premium adjustment (Standard, +10%, +25%, +50%, etc.)\n"
        "6. List any conditions for approval (exclusions, waiting periods, medical exams)\n"
        "7. Provide detailed rationale that EXPLICITLY references findings from all three assessments\n\n"
        "In your financial_summary, medical_summary, and profile_summary fields, "
        "extract and summarize the key findings from each respective assessment.\n\n"
        "Be thorough, fair, and base decisions on actuarial principles and all risk data provided."
    ),
    response_format=RiskClassification,
)

@executor
async def save_to_markdown(message: Any, ctx: WorkflowContext[str]) -> None:
    """Save the final risk classification to a markdown file."""
    try:
        # Parse the risk classification from the message
        if isinstance(message, AgentExecutorResponse):
            risk_result = RiskClassification.model_validate_json(message.agent_run_response.text)
        else:
            # If it's already parsed, use it directly
            risk_result = message

        # Create output directory if it doesn't exist
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"underwriting_decision_{timestamp}.md"
        filepath = output_dir / filename

        # Format markdown content
        markdown_content = f"""# Insurance Underwriting Decision Report

**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## Final Decision

**Risk Classification**: {risk_result.risk_class}
**Overall Risk Score**: {risk_result.overall_risk_score}/100
**Decision**: {risk_result.decision}
**Premium Adjustment**: {risk_result.premium_adjustment}

---

## Assessment Summaries

### Financial Assessment
{risk_result.financial_summary}

### Medical Assessment
{risk_result.medical_summary}

### Customer Profile Assessment
{risk_result.profile_summary}

---

## Conditions for Approval

"""        
        if risk_result.conditions:
            for i, condition in enumerate(risk_result.conditions, 1):
                markdown_content += f"{i}. {condition}\n"
        else:
            markdown_content += "No special conditions.\n"

        markdown_content += f"""
---

## Detailed Rationale

{risk_result.rationale}

---

*This report was automatically generated by the Insurance Underwriting Workflow system.*
"""

        # Write to file
        filepath.write_text(markdown_content, encoding="utf-8")

        await ctx.send_message(f"Underwriting decision saved to: {filepath}")

    except Exception as e:
        await ctx.send_message(f"Error saving to markdown: {str(e)}")


# Build workflow with intake validation and sequential assessments:
# Intake Reviewer → Financial Analyst → Medical Underwriter → Customer Profile Analyst → Risk Summarizer → Save to Markdown
# This ensures all three assessments complete before the final decision and output is saved
workflow = (
    WorkflowBuilder(
        name="Insurance Underwriting Workflow",
        description="Multi-agent insurance underwriting with intake validation and sequential risk assessments",
    )
    .set_start_executor(intake_reviewer)
    # If application is complete, proceed to sequential assessments
    .add_edge(intake_reviewer, financial_agent, condition=is_application_complete)
    .add_edge(financial_agent, medical_agent)
    .add_edge(medical_agent, customer_profile_agent)
    # Final assessment goes to Risk Summarizer
    .add_edge(customer_profile_agent, risk_summarizer)
    # Save final decision to markdown file
    .add_edge(risk_summarizer, save_to_markdown)
    .build()
)


def main():
    """Launch the insurance underwriting workflow in DevUI."""
    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    logger.info("Starting Insurance Underwriting Workflow")
    logger.info("Available at: http://localhost:8093")
    logger.info("\nThis workflow demonstrates:")
    logger.info("- Stage 1: Intake Reviewer validates application completeness")
    logger.info("- Stage 2: Sequential assessments (Financial → Medical → Customer Profile)")
    logger.info("- Stage 3: Risk Summarizer makes final decision with A-D classification")
    logger.info("\nRisk Classifications:")
    logger.info("  Class A (Excellent): Low risk, preferred rates")
    logger.info("  Class B (Good): Moderate-low risk, standard rates")
    logger.info("  Class C (Fair): Moderate-high risk, substandard rates")
    logger.info("  Class D (Poor): High risk, decline or heavily rated")

    serve(entities=[workflow], port=8093, auto_open=True)


if __name__ == "__main__":
    main()
