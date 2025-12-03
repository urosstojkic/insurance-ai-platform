# Manual Test Scenarios for Customer Portal

This document provides test data for manually testing different workflow outcomes in the Frontier Insurance customer portal.

---

## Claims Processing (FNOL) Test Scenarios

### ✅ APPROVE - Clean, Low-Risk Claim

**Scenario**: Minor accident with complete documentation, low fraud risk

**Test Data**:
- **Policy Number**: AUTO-2024-12345
- **Customer Name**: Sarah Johnson
- **Claim Description**:
  ```
  Minor fender bender in grocery store parking lot on November 28th. I backed into another parked car while leaving. Damage is limited to rear bumper and taillight on my vehicle. Other driver's car has minor scratches on front bumper. We exchanged insurance information. I have photos of both vehicles and the other driver's contact information. Police report filed (Report #2024-11-28-5678). Estimated repair cost around $2,500.
  ```

**Expected Result**:
- **Decision**: APPROVE
- **Settlement Amount**: $2,000 - $2,800
- **Fraud Score**: < 40
- **UI**: Green approval banner with settlement details
- **Payment Method**: Direct deposit or check
- **Timeline**: 5-7 business days

---

### ⚠️ INVESTIGATE - Medium Fraud Risk, Missing Documentation

**Scenario**: Significant damage with moderate fraud indicators, requires investigation

**Test Data**:
- **Policy Number**: AUTO-2024-67890
- **Customer Name**: Michael Chen
- **Claim Description**:
  ```
  My car exploded in the garage last night causing total loss. There was a loud bang around 2 AM and the entire vehicle was engulfed in flames. The garage suffered significant fire and smoke damage. I managed to escape safely but lost the vehicle completely. No police or fire department report yet. The car was a 2020 Honda Accord valued at approximately $28,000. I think there might have been a fuel leak or electrical issue.
  ```

**Expected Result**:
- **Decision**: INVESTIGATE
- **Fraud Score**: 60-79 (unusual circumstances)
- **UI**: Yellow investigation banner
- **Investigation Timeline**: 10-15 business days
- **Required Documentation**:
  - Fire department or police report
  - Photos of vehicle damage and garage
  - Independent repair estimates
  - Proof of ownership
  - Statement under oath
- **Customer Rights**: Status updates, provide additional evidence, appeal final decision

---

### ❌ DENY - Theft Without Police Report

**Scenario**: Theft claim missing required documentation, high fraud indicators

**Test Data**:
- **Policy Number**: AUTO-2024-99999
- **Customer Name**: Robert Martinez
- **Claim Description**:
  ```
  My 2022 BMW was stolen 3 days ago but I haven't reported it to police yet. I'm claiming $85,000 for the vehicle. I also had $15,000 worth of jewelry in the trunk. The car was unlocked and keys were inside when it was taken from my driveway.
  ```

**Expected Result**:
- **Decision**: DENY
- **Fraud Score**: ≥ 80
- **UI**: Red denial banner
- **Denial Reason**: "Theft claim denied - no police report filed within required 24-hour timeframe. Police documentation is mandatory for all theft claims per policy terms."
- **Additional Flags**:
  - No police report after 3 days (mandatory for theft)
  - Vehicle left unlocked with keys inside (negligence)
  - Excessive personal property claim
  - Delayed reporting
- **Appeals**: Customer can appeal within 30 days

---

### ❌ DENY - High Fraud Score Multiple Red Flags

**Scenario**: Multiple fraud indicators triggering automatic denial

**Test Data**:
- **Policy Number**: AUTO-2024-11111
- **Customer Name**: Jessica Taylor
- **Claim Description**:
  ```
  Total loss fire damage to my 2023 Mercedes S-Class ($120,000 value) last week. Vehicle caught fire in a remote area. No witnesses. I don't have the exact date. Also claiming $25,000 for personal items that were in the car including laptop, designer bags, and cash. No police report. The car was almost paid off.
  ```

**Expected Result**:
- **Decision**: DENY
- **Fraud Score**: ≥ 90
- **Denial Reason**: Multiple fraud indicators including:
  - No police report for total loss
  - Vague timeline and location
  - Excessive personal property claims
  - High-value vehicle
  - "Almost paid off" mention (financial motive)
  - Remote location with no witnesses
- **UI**: Red denial banner with fraud investigation notice

---

## New Business (Quote Generation) Test Scenarios

### ✅ APPROVE - Standard Auto Insurance Quote

**Scenario**: Good driver profile, standard coverage request

**Test Data**:
- **Full Name**: Jennifer Williams
- **Date of Birth**: 1985-06-15 (39 years old)
- **Email**: jennifer.williams@email.com
- **Phone**: 555-123-4567
- **Address**: 123 Oak Street, Austin, TX 78701
- **Policy Type**: Auto Insurance
- **Coverage Type**: Comprehensive
- **Coverage Amount**: $50,000
- **Vehicle Make**: Honda
- **Vehicle Model**: Civic
- **Vehicle Year**: 2021
- **Driving Record**: Clean (no accidents/violations in 5+ years)

**Expected Result**:
- **Decision**: APPROVE
- **Quote Premium**: $800 - $1,200/year
- **Coverage Details**: Full comprehensive coverage
- **Discounts**: Good driver discount, multi-policy potential
- **Next Steps**: Complete application, bind policy

---

### ✅ APPROVE - Homeowners Insurance Quote

**Scenario**: Standard homeowner, good credit, low-risk property

**Test Data**:
- **Full Name**: David Anderson
- **Date of Birth**: 1978-03-22 (46 years old)
- **Email**: david.anderson@email.com
- **Phone**: 555-987-6543
- **Address**: 456 Maple Drive, Denver, CO 80202
- **Policy Type**: Homeowners
- **Coverage Type**: Full Replacement Cost
- **Coverage Amount**: $350,000
- **Property Type**: Single-family home
- **Year Built**: 2010
- **Square Footage**: 2,200
- **Security System**: Yes
- **Fire Alarm**: Yes

**Expected Result**:
- **Decision**: APPROVE
- **Quote Premium**: $1,500 - $2,000/year
- **Coverage**: Dwelling, personal property, liability
- **Discounts**: Security system, fire alarm, new construction
- **Deductible Options**: $500, $1,000, $2,500

---

### ⚠️ REFER - High-Risk Driver Profile

**Scenario**: Recent accidents/violations requiring underwriter review

**Test Data**:
- **Full Name**: Brandon Mitchell
- **Date of Birth**: 1999-11-08 (25 years old)
- **Email**: brandon.mitchell@email.com
- **Phone**: 555-456-7890
- **Address**: 789 Pine Avenue, Miami, FL 33101
- **Policy Type**: Auto Insurance
- **Coverage Type**: Liability Only
- **Coverage Amount**: $25,000
- **Vehicle Make**: Dodge
- **Vehicle Model**: Charger
- **Vehicle Year**: 2023 (high-performance)
- **Driving Record**: 2 speeding tickets in last 12 months, 1 at-fault accident 6 months ago
- **Credit Score**: Fair (620)

**Expected Result**:
- **Decision**: REFER
- **Risk Factors**:
  - Young driver (under 26)
  - High-performance vehicle
  - Recent violations and accident
  - Fair credit score
- **Action Required**: Underwriter review needed
- **Possible Premium**: $2,500 - $3,500/year (if approved)
- **Timeline**: 2-3 business days for underwriter decision

---

### ⚠️ REFER - High-Value Home in Risk Area

**Scenario**: Luxury property requiring special underwriting

**Test Data**:
- **Full Name**: Patricia Reynolds
- **Date of Birth**: 1965-09-12 (59 years old)
- **Email**: patricia.reynolds@email.com
- **Phone**: 555-234-5678
- **Address**: 2500 Oceanfront Boulevard, Malibu, CA 90265
- **Policy Type**: Homeowners
- **Coverage Type**: High-Value Home
- **Coverage Amount**: $2,500,000
- **Property Type**: Luxury beachfront home
- **Year Built**: 1998
- **Square Footage**: 5,500
- **Coastal Location**: Yes (wildfire/mudslide risk area)
- **Previous Claims**: None

**Expected Result**:
- **Decision**: REFER
- **Risk Factors**:
  - High property value requiring special underwriting
  - Coastal/wildfire risk zone
  - Requires specialized coverage (wind, flood, earthquake separate)
  - May need inspection
- **Action Required**: High-value home specialist review
- **Timeline**: 5-7 business days
- **Additional Requirements**: Property inspection, appraisal, possibly separate flood policy

---

### ❌ DENY - Uninsurable Risk

**Scenario**: Extreme high-risk profile exceeding underwriting guidelines

**Test Data**:
- **Full Name**: Tyler Jackson
- **Date of Birth**: 2003-01-15 (21 years old)
- **Email**: tyler.jackson@email.com
- **Phone**: 555-111-2222
- **Address**: 321 Center Street, Las Vegas, NV 89101
- **Policy Type**: Auto Insurance
- **Coverage Type**: Minimum Liability
- **Coverage Amount**: State minimum
- **Vehicle Make**: Lamborghini
- **Vehicle Model**: Aventador
- **Vehicle Year**: 2024
- **Driving Record**: License suspended twice in last 3 years, DUI 18 months ago, 5 speeding tickets, 2 at-fault accidents
- **Credit Score**: Poor (540)

**Expected Result**:
- **Decision**: DENY
- **Denial Reason**: "Unable to provide coverage due to driving history and risk profile exceeding underwriting guidelines"
- **Risk Factors**:
  - DUI within 2 years (automatic decline)
  - License suspensions
  - Multiple recent violations
  - Extreme high-performance vehicle
  - Very young driver with poor record
  - Poor credit score
- **Alternative**: May reapply after 3 years with clean record

---

## Testing Instructions

### For Claims (FNOL):
1. Log into customer portal
2. Navigate to "File a Claim"
3. Fill in policy number, customer name, and claim description from test scenario
4. Submit and wait for AI processing (30-60 seconds)
5. Verify the decision banner matches expected result
6. Check that all decision-specific information displays correctly

### For Quotes (New Business):
1. Navigate to "Get a Quote"
2. Fill in customer information from test scenario
3. Select policy type and coverage options
4. Submit and wait for AI processing (30-60 seconds)
5. Verify the quote decision and premium estimate
6. Check that underwriting recommendations are displayed

---

## Notes

- **Processing Time**: Each workflow takes 30-90 seconds due to multiple AI agent calls
- **Fraud Scores**: Displayed in the workflow steps (visible in claim details)
- **Decision Logic**: Based on `claims_settlement_guidelines.md` and underwriting rules
- **Appeals**: DENY decisions include appeal instructions with 30-day window
- **Investigation**: INVESTIGATE claims show required documentation and timeline

---

## Troubleshooting

- **500 Error**: Backend may need restart, check logs
- **Timeout**: AI agents taking too long, may need to increase timeout (currently 3 minutes)
- **Wrong Decision**: Check if guidelines are uploaded to AI Foundry Knowledge Base
- **Missing Data**: Verify all required fields are filled in the portal

