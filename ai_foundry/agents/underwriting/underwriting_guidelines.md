# Frontier Insurance Underwriting Guidelines

**Version:** 1.0  
**Last Updated:** December 2, 2025  
**Purpose:** Define hard business rules and risk assessment criteria for insurance underwriting decisions

---

## HARD DECLINE RULES (Automatic Rejection)

These rules result in immediate application denial. The underwriting agent MUST check these FIRST before any other evaluation.

### Age Restrictions

#### Auto Insurance
- **DECLINE** if age > 80 years
- **DECLINE** if age < 18 years
- **Rationale:** Higher accident risk and legal restrictions

#### Life Insurance
- **DECLINE** if age > 75 years
- **DECLINE** if age < 18 years
- **Rationale:** Actuarial mortality tables and policy sustainability

#### Health Insurance
- **DECLINE** if age > 70 years
- **Rationale:** Pre-existing condition risk and claim frequency

#### Home Insurance
- **No age restrictions**

### Credit Score (if provided)

- **DECLINE** if credit score < 500
  - Rationale: Extreme financial risk indicator
- **Substandard Risk** if credit score 500-600
  - Higher premiums, stricter terms
- **Standard Risk** if credit score 601-700
  - Normal premiums and terms
- **Preferred Risk** if credit score > 700
  - Eligible for discounts

### Driving Record (Auto Insurance Only)

**DECLINE** if applicant has:
- 3 or more DUI/DWI convictions (lifetime)
- License suspended or revoked in past 3 years
- 5 or more at-fault accidents in past 3 years
- Reckless driving or vehicular manslaughter conviction in past year
- Currently no valid driver's license

### Fraud Risk Score

Based on fraud detection agent assessment:
- **DECLINE** if fraud risk score ≥ 80
  - Rationale: High likelihood of fraudulent application
- **REFER** if fraud risk score 60-79
  - Requires manual fraud investigation
- **APPROVE** if fraud risk score < 60
  - Acceptable risk level

### Medical History (Life and Health Insurance)

**DECLINE** if applicant has:
- Terminal illness diagnosis with < 12 months life expectancy
- Multiple organ failures requiring transplant
- Currently hospitalized for serious condition
- Active cancer treatment (stage 4)
- Severe uncontrolled diabetes with complications
- Recent heart attack or stroke (within 6 months)

### Criminal Record

**DECLINE** if applicant has:
- Insurance fraud conviction (any time)
- Arson conviction (home insurance)
- Financial crimes (embezzlement, fraud) within past 7 years

---

## DECISION MATRIX

### Priority Order for Evaluation

1. **Check HARD DECLINE RULES first**
   - If ANY rule is violated → Immediate DECLINE
   - Document specific rule(s) violated in rationale
   
2. **Check Fraud Score**
   - Score ≥ 80 → DECLINE
   - Score 60-79 → REFER to fraud investigation
   
3. **Evaluate Missing Information**
   - Critical fields missing (credit score, occupation) → REFER
   - Document required fields in response
   
4. **Risk Assessment**
   - Calculate overall risk tier based on available data
   - Low/Medium → APPROVE (if all other criteria met)
   - High → REFER for manual review
   - Unacceptable → DECLINE

---

## RISK TIER DEFINITIONS

### Low Risk
- Age: 25-65 (auto), 18-60 (life/health)
- Credit Score: > 700
- No accidents/claims in past 5 years
- Stable employment/income
- Fraud Risk: < 30

### Medium Risk
- Age: 18-24 or 66-75 (varies by policy type)
- Credit Score: 601-700
- 1-2 minor incidents in past 5 years
- Fraud Risk: 30-59

### High Risk
- Age: 76-80 (near limits)
- Credit Score: 500-600
- 3-4 incidents or claims
- Fraud Risk: 60-79
- **Requires manual review**

### Unacceptable Risk
- Violates any HARD DECLINE RULE
- Fraud Risk: ≥ 80
- **Must be DECLINED**

---

## REQUIRED INFORMATION BY POLICY TYPE

### Auto Insurance
**Must Have:**
- Age
- Driving record (years licensed, accidents, violations)
- Credit score
- Vehicle information

**Nice to Have:**
- Occupation
- Annual mileage
- Garage location

### Life Insurance
**Must Have:**
- Age
- Medical history
- Credit score
- Occupation (for hazardous work assessment)

**Nice to Have:**
- Family medical history
- Lifestyle factors (smoking, etc.)

### Health Insurance
**Must Have:**
- Age
- Medical history
- Pre-existing conditions

**Nice to Have:**
- Credit score
- Occupation

### Home Insurance
**Must Have:**
- Property location
- Home age and condition
- Claims history

**Nice to Have:**
- Credit score
- Occupation

---

## EXAMPLE DECISIONS

### DECLINE Example
```json
{
  "decision": "DECLINE",
  "risk_tier": "Unacceptable",
  "risk_score": 95,
  "risk_factors": [
    "Age 85 exceeds maximum limit of 80 for auto insurance",
    "Multiple DUI convictions on driving record"
  ],
  "conditions": [],
  "rationale": "Application declined: Applicant age (85) exceeds maximum age limit of 80 years for auto insurance per underwriting guidelines. Additionally, driving record shows 3 DUI convictions, which is an automatic decline criterion.",
  "loss_ratio_prediction": "Unacceptable",
  "recommended_action": "Decline application - inform applicant of age restriction"
}
```

### REFER Example
```json
{
  "decision": "REFER",
  "risk_tier": "High",
  "risk_score": 68,
  "risk_factors": [
    "Credit score not provided",
    "Fraud risk score in medium-high range (65)"
  ],
  "conditions": [
    "Obtain verified credit score",
    "Complete fraud investigation review"
  ],
  "rationale": "Application requires manual review: Credit score not provided (required field for final decision). Fraud detection flagged medium-high risk (65/100) requiring investigation. Applicant age and other factors are acceptable.",
  "loss_ratio_prediction": "Fair",
  "recommended_action": "Refer to senior underwriter for credit verification and fraud review"
}
```

### APPROVE Example
```json
{
  "decision": "APPROVE",
  "risk_tier": "Low",
  "risk_score": 25,
  "risk_factors": [],
  "conditions": [],
  "rationale": "Application approved: Age 35 is within acceptable range for auto insurance. Credit score 750 indicates low financial risk. No accidents or violations in driving record. Fraud risk score 15 is very low. All underwriting criteria met.",
  "loss_ratio_prediction": "Below average",
  "recommended_action": "Issue policy - customer qualifies for preferred rates"
}
```

---

## NOTES FOR UNDERWRITING AGENT

- **Always consult these guidelines FIRST** before making any decision
- **Be explicit** in rationale about which guideline rule was applied
- **Document** all risk factors clearly for customer communication
- **Err on the side of caution**: When in doubt between APPROVE and REFER, choose REFER
- **Never approve** if ANY hard decline rule is violated
- **Update risk_tier** to match decision (DECLINE = Unacceptable, APPROVE with issues = Medium/High)

---

## Regulatory Compliance

These guidelines comply with:
- Fair Credit Reporting Act (FCRA)
- Age Discrimination regulations (where applicable)
- State insurance department requirements
- Anti-fraud legislation

**Document Control:**  
This document should be uploaded to the frontier-underwriting agent's knowledge base in Azure AI Foundry.
Any updates must be version-controlled and re-uploaded to ensure agent consistency.
