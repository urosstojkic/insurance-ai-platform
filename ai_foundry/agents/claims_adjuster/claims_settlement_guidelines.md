# Frontier Insurance – Claims Settlement Guidelines

**Version 1.0**

**Products Covered**: Auto Insurance, Life Insurance, Home Insurance

This document defines the claims settlement framework and decision rules used by Frontier Insurance and the Frontier Claims Settlement AI Agent.

---

## 1. Purpose & Scope

These guidelines establish how Frontier Insurance settles claims for:
- **Auto Insurance** (collision, theft, liability, comprehensive)
- **Life Insurance** (death benefits, critical illness)
- **Home Insurance** (property damage, theft, natural disasters)

The guidelines translate the generic settlement framework into product-specific rules, including coverage verification, settlement calculations, fraud handling, and decision rules for APPROVE, DENY, and INVESTIGATE outcomes.

---

## 2. Global Settlement Framework (All Products)

### 2.1 Core Settlement Principles

For every claim, evaluate the following:

1. **Policy Coverage Verification**
   - Is the policy active at time of incident?
   - Does the incident fall within covered perils?
   - Are there any exclusions that apply?

2. **Fraud Risk Assessment**
   - Review fraud score from fraud detection agent
   - Verify documentation consistency
   - Check for historical fraud patterns

3. **Loss Verification**
   - Is the claimed amount reasonable?
   - Is there supporting documentation?
   - Are there police/medical/inspection reports when required?

4. **Payment Calculation**
   - Apply deductibles
   - Apply coverage limits
   - Consider depreciation (for property)
   - Verify replacement costs vs actual cash value

### 2.2 Decision Rules

After evaluating fraud score (0-100) and coverage verification, apply these rules:

- **APPROVE**: Fraud score < 60 AND coverage verified AND documentation complete AND amount reasonable
- **DENY**: Fraud score ≥ 80 OR coverage not applicable OR policy lapsed OR claim exceeds policy limits significantly OR material misrepresentation
- **INVESTIGATE**: Fraud score 60-79 OR missing documentation OR amount questionable OR coverage unclear OR conflicting information

### 2.3 Fraud Score Impact

| Fraud Score | Action | Rationale |
|-------------|--------|-----------|
| 0-59 | Proceed with settlement evaluation | Low fraud risk |
| 60-79 | **INVESTIGATE** - Require additional verification | Medium fraud risk |
| 80-100 | **DENY** - High fraud risk detected | High fraud risk |

**Important**: Fraud score ≥ 80 is an automatic DENY unless extraordinary circumstances exist.

---

## 3. Auto Insurance – Claims Settlement Guidelines

### 3.1 Covered Perils

**Collision Coverage**:
- Accidents with other vehicles
- Single-vehicle accidents (hitting objects, rollovers)
- Requires accident report or police report for claims > $5,000

**Comprehensive Coverage**:
- Theft (requires police report)
- Vandalism (requires police report for claims > $2,000)
- Natural disasters (storm, flood, hail)
- Fire, falling objects, animal strikes

**Liability Coverage**:
- Bodily injury to third parties
- Property damage to third parties
- Requires police report for injury claims

### 3.2 Common Exclusions (Auto)

- Racing or competitive driving
- Intentional damage
- Wear and tear, mechanical breakdown
- Driving under influence (DUI)
- Driving without valid license
- Use for commercial purposes (if not covered)
- War, nuclear incidents

### 3.3 Settlement Calculation (Auto)

**Total Loss** (damage ≥ 75% of vehicle value):
- Settlement = Actual Cash Value (ACV) - Deductible
- ACV = Market value at time of loss, considering age, mileage, condition

**Partial Loss**:
- Settlement = Repair Cost - Deductible
- Require repair estimates from certified shops
- Consider parts (OEM vs aftermarket)

**Deductibles**:
- Collision: Typically $500-$1,000
- Comprehensive: Typically $250-$500
- Verify deductible from policy terms

### 3.4 Documentation Requirements (Auto)

| Claim Type | Required Documentation | Optional but Helpful |
|------------|----------------------|---------------------|
| Theft | Police report, registration, keys | Security footage, witness statements |
| Collision (> $5k) | Police/accident report, photos | Repair estimates, medical reports |
| Comprehensive | Photos of damage, incident report | Weather reports (for natural disasters) |
| Liability | Police report, third-party details | Witness statements, medical bills |

### 3.5 Red Flags for Fraud (Auto)

- **No police report for theft or major accidents**
- **Claimed damage far exceeds vehicle value**
- **Recent policy inception (< 30 days) with large claim**
- **Vague or inconsistent incident description**
- **No witnesses for suspicious incidents**
- **Multiple claims in short period**
- **Damage inconsistent with described incident**

### 3.6 Decision Examples (Auto)

#### APPROVE Example
```json
{
  "decision": "APPROVE",
  "settlement_amount": 2800,
  "payment_method": "direct_deposit",
  "denial_reason": null,
  "payment_timeline": "5-7 business days",
  "deductible_applied": 500,
  "coverage_verification": "Collision coverage active, incident within policy period, police report filed",
  "conditions": [],
  "customer_communication": "Your claim has been approved. Payment of $2,800 will be processed within 5-7 business days (repair cost $3,300 minus $500 deductible)."
}
```

**Scenario**: Collision claim, $3,300 repair cost, police report filed, fraud score 25, photos provided, coverage verified.

#### DENY Example
```json
{
  "decision": "DENY",
  "settlement_amount": 0,
  "payment_method": null,
  "denial_reason": "Fraud score 85 - High fraud risk detected. No police report filed for theft claim. Claimed vehicle value ($80,000) vastly exceeds actual vehicle value ($35,000). Vague incident description with inconsistencies.",
  "payment_timeline": null,
  "deductible_applied": 0,
  "coverage_verification": "Theft coverage active, but claim denied due to fraud concerns",
  "conditions": [],
  "customer_communication": "Your claim has been denied due to elevated fraud risk indicators. You have the right to appeal this decision by providing additional documentation and verification. Contact our claims team at 1-800-FRONTIER."
}
```

**Scenario**: Theft claim, no police report, claimed value $80,000 vs actual $35,000, fraud score 85, vague description.

#### INVESTIGATE Example
```json
{
  "decision": "INVESTIGATE",
  "settlement_amount": 0,
  "payment_method": null,
  "denial_reason": null,
  "payment_timeline": "10-15 business days pending investigation",
  "deductible_applied": 0,
  "coverage_verification": "Coverage active, incident type covered, but additional verification required",
  "conditions": [
    "Obtain police report for incident",
    "Provide repair estimates from certified shops",
    "Submit photos of vehicle damage"
  ],
  "customer_communication": "Your claim requires additional investigation due to missing documentation. Please provide the requested items within 10 business days. Investigation timeline: 10-15 business days."
}
```

**Scenario**: Collision claim, no police report, fraud score 65, damage amount reasonable but documentation incomplete.

---

## 4. Life Insurance – Claims Settlement Guidelines

### 4.1 Covered Events

- Death (any cause, subject to exclusions)
- Critical illness (if rider purchased)
- Terminal illness (accelerated benefit)
- Permanent disability (if rider purchased)

### 4.2 Common Exclusions (Life)

- Suicide within first 2 years of policy
- Death during commission of a crime
- War, terrorism (in some policies)
- Misrepresentation of health status at application
- Non-payment of premiums (policy lapsed)

### 4.3 Settlement Calculation (Life)

- **Death Benefit**: Sum assured as per policy terms
- **No deductibles** for life insurance
- **Accelerated Benefits**: Percentage of sum assured (e.g., 80% for terminal illness)

### 4.4 Documentation Requirements (Life)

| Claim Type | Required Documentation |
|------------|----------------------|
| Death Claim | Death certificate, policy document, claimant ID, beneficiary proof |
| Critical Illness | Medical reports, diagnosis from specialist, policy document |
| Terminal Illness | Medical prognosis, doctor's certification, policy document |

### 4.5 Red Flags for Fraud (Life)

- Policy inception very recent (< 6 months) with large death claim
- Inconsistent medical records
- Beneficiary changes shortly before death
- Missing death certificate or suspicious circumstances
- Multiple policies with different beneficiaries

### 4.6 Decision Thresholds (Life)

- **APPROVE**: Fraud score < 60, all documentation complete, no exclusions apply
- **DENY**: Fraud score ≥ 80 OR exclusion applies (suicide < 2 years, misrepresentation) OR policy lapsed
- **INVESTIGATE**: Fraud score 60-79 OR missing documentation OR recent policy changes OR suspicious circumstances

---

## 5. Home Insurance – Claims Settlement Guidelines

### 5.1 Covered Perils

- Fire, smoke damage
- Natural disasters (storm, hail, wind, lightning)
- Theft, burglary (requires police report)
- Vandalism (requires police report for > $2,000)
- Water damage (from burst pipes, not flooding)
- Falling objects, structural collapse

### 5.2 Common Exclusions (Home)

- Flood (requires separate flood insurance)
- Earthquake (requires separate earthquake coverage)
- Wear and tear, maintenance issues
- Intentional damage
- War, nuclear events
- Vacant property (> 60 days unoccupied)

### 5.3 Settlement Calculation (Home)

**Replacement Cost**:
- Full cost to rebuild/repair to original condition
- No depreciation applied
- Requires receipts or contractor estimates

**Actual Cash Value**:
- Replacement cost minus depreciation
- Applied when replacement cost coverage not purchased

**Deductibles**:
- Standard: $1,000-$2,500
- Percentage deductibles for natural disasters (e.g., 2% of dwelling value)

### 5.4 Documentation Requirements (Home)

| Claim Type | Required Documentation |
|------------|----------------------|
| Fire | Fire department report, photos, repair estimates |
| Theft | Police report, itemized list of stolen items, receipts |
| Storm Damage | Photos, contractor estimates, weather reports |
| Water Damage | Photos, plumber report, repair estimates |

### 5.5 Red Flags for Fraud (Home)

- No police report for theft/vandalism
- Excessive valuation of stolen items without receipts
- Recent policy increase before large claim
- Vague damage description
- Multiple claims in short period
- Damage inconsistent with described cause

### 5.6 Decision Thresholds (Home)

- **APPROVE**: Fraud score < 60, documentation complete, damage consistent with coverage
- **DENY**: Fraud score ≥ 80 OR exclusion applies (flood, earthquake) OR damage from maintenance neglect OR policy lapsed
- **INVESTIGATE**: Fraud score 60-79 OR missing documentation OR excessive claimed value OR suspicious circumstances

---

## 6. Payment Processing

### 6.1 Payment Methods

- **Direct Deposit** (fastest, 5-7 business days)
- **Check by Mail** (7-10 business days)
- **Pay to Repair Shop** (for auto/home repairs, 7-10 business days after completion)

### 6.2 Payment Timeline

| Decision | Timeline |
|----------|----------|
| APPROVE (simple) | 5-7 business days |
| APPROVE (complex) | 10-14 business days |
| INVESTIGATE | 10-15 business days pending investigation |
| DENY | Notification within 3 business days, no payment |

---

## 7. Customer Communication

### 7.1 Transparency Requirements

For ALL decisions, provide:
- Clear decision (APPROVE, DENY, INVESTIGATE)
- Rationale for decision
- Next steps for customer
- Contact information for questions
- Reference claim number

### 7.2 DENY Communication Requirements

When denying a claim, MUST include:
- Specific reason for denial (fraud risk, exclusion, coverage issue)
- Reference to policy terms or fraud indicators
- Appeals process information
- Contact information for claims team
- Customer rights statement

### 7.3 INVESTIGATE Communication Requirements

When requiring investigation, MUST include:
- Reason for investigation (missing docs, fraud concerns, unclear coverage)
- List of required documentation
- Timeline for providing information (typically 10 business days)
- Expected investigation duration (10-15 business days)
- Contact information

---

## 8. Appeals Process

Customers have the right to appeal any DENY or INVESTIGATE decision by:
1. Providing additional documentation
2. Clarifying incident details
3. Submitting third-party verification
4. Requesting senior adjuster review

Appeals must be submitted within 30 days of decision notification.

---

## 9. Use by AI Claims Settlement Agent

The Frontier Claims Settlement AI Agent must use this document as authoritative guidance when evaluating claims.

The agent should:
1. **Retrieve these guidelines** from knowledge base before assessing any claim
2. **Identify product type** (Auto, Life, Home) and apply relevant section
3. **Check fraud score** first - if ≥ 80, strongly consider DENY
4. **Verify coverage** - check policy status, covered perils, exclusions
5. **Evaluate documentation** - is it complete and consistent?
6. **Calculate settlement** - apply deductibles, limits, depreciation
7. **Make decision** - APPROVE, DENY, or INVESTIGATE based on rules
8. **Provide clear rationale** - reference specific guideline sections
9. **Communicate clearly** - customers will see your explanation

### 9.1 Critical Reminders for AI Agent

- **Fraud score ≥ 80 = Strong presumption of DENY**
- **Missing police report for theft/major incidents = INVESTIGATE at minimum**
- **No coverage or exclusion applies = DENY with clear explanation**
- **Claim amount vastly exceeds reasonable value = High fraud risk**
- **Always populate "conditions" array for INVESTIGATE decisions**
- **Always provide customer_communication text - customers will read this**

---

## 10. Regulatory Compliance

These guidelines comply with:
- State insurance regulations for timely claim processing
- Fair Claims Settlement Practices regulations
- Consumer protection laws requiring transparency
- Anti-fraud statutes

All decisions must be documented, justified, and communicated clearly to maintain regulatory compliance and customer trust.

---

**Document Control**:
- Version: 1.0
- Effective Date: December 2, 2025
- Review Frequency: Quarterly
- Owner: Frontier Insurance Claims Department
