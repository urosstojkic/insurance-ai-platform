# Copyright (c) Microsoft. All rights reserved.

"""Pydantic models for Frontier Insurance agent responses and data structures."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


# ============================================================================
# Quote & Application Models
# ============================================================================


class QuoteRequest(BaseModel):
    """Customer request for insurance quote."""

    customer_name: str
    customer_age: int
    coverage_type: Literal["Auto", "Home", "Life", "Health"]
    coverage_amount: int
    address: str
    risk_factors: list[str] = Field(default_factory=list)


class Quote(BaseModel):
    """Insurance quote generated for customer."""

    quote_id: str
    customer_name: str
    coverage_type: str
    coverage_amount: str
    annual_premium: str
    monthly_premium: str
    risk_classification: Literal["Preferred", "Standard", "Substandard", "Declined"]
    coverage_details: list[str]
    exclusions: list[str]
    quote_expiration_date: str
    next_steps: str


class UnderwritingDecision(BaseModel):
    """Underwriting assessment and decision."""

    decision: Literal["APPROVE", "DECLINE", "REFER"]
    risk_tier: Literal["Low", "Medium", "High", "Unacceptable"]
    risk_score: int = Field(ge=0, le=100)
    risk_factors: list[str]
    conditions: list[str]
    rationale: str
    loss_ratio_prediction: str
    recommended_action: str
    # Fields for REFER decisions requiring additional information
    additional_info_required: bool = Field(default=False)
    required_fields: list[str] = Field(default_factory=list)  # List of field names needed
    field_descriptions: dict[str, str] = Field(default_factory=dict)  # Field name -> description


class PricingDecision(BaseModel):
    """Final pricing with discounts and payment options."""

    base_premium: str
    discounts_applied: list[str]
    total_discount_percentage: int
    final_annual_premium: str
    final_monthly_premium: str
    payment_options: list[str]
    price_competitiveness: Literal["Below Market", "Market Rate", "Above Market"]
    profitability_margin: str


class PolicyDocument(BaseModel):
    """Issued insurance policy."""

    policy_number: str
    customer_name: str
    coverage_type: str
    coverage_amount: str
    annual_premium: str
    effective_date: str
    expiration_date: str
    coverage_details: list[str]
    exclusions: list[str]
    deductible: str
    policy_conditions: list[str]


# ============================================================================
# Claims Models
# ============================================================================


class ClaimIntake(BaseModel):
    """Initial claim registration and validation."""

    claim_number: str
    is_valid: bool
    completeness_score: int = Field(ge=0, le=100)
    missing_information: list[str]
    claim_type: str
    severity: Literal["Minor", "Moderate", "Major", "Catastrophic"]
    initial_reserve: str
    routing_decision: Literal["Fast Track", "Standard", "Complex", "Fraud Review"]
    next_steps: str


class FraudAssessment(BaseModel):
    """Fraud detection analysis."""

    fraud_risk_score: int = Field(ge=0, le=100)
    risk_level: Literal["Low", "Medium", "High", "Critical"]
    red_flags: list[str]
    suspicious_patterns: list[str]
    investigation_required: bool
    recommendation: str
    estimated_fraud_probability: str


class ClaimSettlement(BaseModel):
    """Final claim settlement decision."""

    decision: Literal["APPROVE", "PARTIAL_APPROVE", "DENY", "INVESTIGATE", "MORE_INFO_REQUIRED"]
    settlement_amount: str
    # Fields for claims requiring additional information
    additional_info_required: bool = Field(default=False)
    required_information: list[str] = Field(default_factory=list)  # List of information needed
    clarifying_questions: list[str] = Field(default_factory=list)  # Questions for customer
    denial_reason: str
    payment_method: str
    payment_timeline: str
    deductible_applied: str
    coverage_verification: str
    conditions: list[str]
    customer_communication: str


# ============================================================================
# Billing Models
# ============================================================================


class Invoice(BaseModel):
    """Billing invoice for customer."""

    invoice_number: str
    policy_number: str
    customer_name: str
    amount_due: str
    due_date: str
    billing_period: str
    payment_methods: list[str]
    late_payment_consequences: str


class PaymentConfirmation(BaseModel):
    """Payment processing confirmation."""

    payment_id: str
    invoice_number: str
    amount_paid: str
    payment_date: str
    payment_method: str
    remaining_balance: str
    next_payment_due: str
    status: Literal["Paid in Full", "Partial Payment", "Overpayment"]


# ============================================================================
# Customer Service Models
# ============================================================================


class ServiceResponse(BaseModel):
    """Customer service inquiry response."""

    inquiry_id: str
    customer_name: str
    inquiry_type: str
    resolution: str
    actions_taken: list[str]
    follow_up_required: bool
    customer_satisfaction_predicted: Literal["High", "Medium", "Low"]
    estimated_resolution_time: str


# ============================================================================
# Risk & Analytics Models
# ============================================================================


class RiskReport(BaseModel):
    """Portfolio risk analysis and recommendations."""

    report_date: str
    portfolio_size: int
    total_exposure: str
    current_loss_ratio: str
    combined_ratio: str
    risk_concentration: list[str]
    emerging_risks: list[str]
    pricing_recommendations: list[str]
    underwriting_recommendations: list[str]
    action_items: list[str]


class ComplianceReport(BaseModel):
    """Compliance monitoring results."""

    report_id: str
    audit_date: str
    areas_reviewed: list[str]
    violations_found: list[str]
    severity: Literal["None", "Minor", "Major", "Critical"]
    corrective_actions: list[str]
    compliance_score: int = Field(ge=0, le=100)
    regulatory_notes: str


# ============================================================================
# Internal Data Models (for CSV storage)
# ============================================================================


class CustomerProfile(BaseModel):
    """Customer master data."""

    customer_id: str
    name: str
    age: int
    address: str
    credit_score: int
    prior_claims_count: int
    years_claim_free: int
    occupation: str
    marital_status: str


class PolicyRecord(BaseModel):
    """Policy master data."""

    policy_number: str
    customer_id: str
    coverage_type: str
    coverage_amount: int
    annual_premium: float
    effective_date: date
    status: Literal["Active", "Lapsed", "Cancelled"]


class ClaimRecord(BaseModel):
    """Claim transaction data."""

    claim_number: str
    policy_number: str
    claim_date: date
    claim_type: str
    claimed_amount: float
    settled_amount: float
    status: Literal["Open", "Settled", "Denied", "Investigating"]
