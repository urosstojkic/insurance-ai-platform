"""
Enhanced Cosmos DB Data Population Script for CEO Dashboard.

This script generates comprehensive synthetic insurance data with:
- 500+ customers with realistic demographics
- 1200+ policies across multiple product lines
- 800+ claims with varied outcomes and fraud patterns
- 1000+ workflow executions showing AI agent performance
- Time-series data spanning 24 months for trend analysis
- Realistic business metrics for executive dashboards
"""

import asyncio
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.cosmos_client import get_cosmos_client


# ============================================================================
# CONFIGURATION & DATA GENERATORS
# ============================================================================

STATES = ["CA", "NY", "TX", "FL", "IL", "WA", "OR", "AZ", "CO", "MA", "GA", "NC", "VA", "PA", "OH"]
CITIES = {
    "CA": ["Los Angeles", "San Francisco", "San Diego", "San Jose", "Sacramento"],
    "NY": ["New York", "Buffalo", "Rochester", "Albany", "Syracuse"],
    "TX": ["Houston", "Dallas", "Austin", "San Antonio", "Fort Worth"],
    "FL": ["Miami", "Tampa", "Orlando", "Jacksonville", "Fort Lauderdale"],
    "IL": ["Chicago", "Aurora", "Naperville", "Joliet", "Rockford"],
    "WA": ["Seattle", "Spokane", "Tacoma", "Vancouver", "Bellevue"],
    "OR": ["Portland", "Salem", "Eugene", "Gresham", "Hillsboro"],
    "AZ": ["Phoenix", "Tucson", "Mesa", "Chandler", "Scottsdale"],
    "CO": ["Denver", "Colorado Springs", "Aurora", "Fort Collins", "Lakewood"],
    "MA": ["Boston", "Worcester", "Springfield", "Cambridge", "Lowell"],
    "GA": ["Atlanta", "Augusta", "Columbus", "Savannah", "Athens"],
    "NC": ["Charlotte", "Raleigh", "Greensboro", "Durham", "Winston-Salem"],
    "VA": ["Virginia Beach", "Norfolk", "Richmond", "Arlington", "Newport News"],
    "PA": ["Philadelphia", "Pittsburgh", "Allentown", "Erie", "Reading"],
    "OH": ["Columbus", "Cleveland", "Cincinnati", "Toledo", "Akron"]
}

FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth",
               "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen",
               "Christopher", "Nancy", "Daniel", "Lisa", "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra",
               "Donald", "Ashley", "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle",
               "Kenneth", "Dorothy", "Kevin", "Carol", "Brian", "Amanda", "George", "Melissa", "Edward", "Deborah"]

LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
              "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
              "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
              "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
              "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts"]

OCCUPATIONS = [
    "Software Engineer", "Teacher", "Nurse", "Sales Manager", "Marketing Director",
    "Financial Analyst", "Accountant", "Project Manager", "Engineer", "Consultant",
    "Attorney", "Doctor", "Pharmacist", "Retail Manager", "Operations Manager",
    "Data Analyst", "Business Analyst", "HR Manager", "Executive Assistant", "Designer",
    "Architect", "Construction Manager", "Real Estate Agent", "Insurance Agent", "Banker",
    "Restaurant Manager", "Chef", "IT Manager", "Security Analyst", "Product Manager"
]

STREETS = ["Main", "Oak", "Maple", "Cedar", "Pine", "Elm", "Washington", "Lake", "Hill", "Park",
           "River", "Forest", "Spring", "Sunset", "Highland", "Madison", "Lincoln", "Jefferson", "Adams", "Broadway"]

STREET_TYPES = ["St", "Ave", "Blvd", "Dr", "Ln", "Rd", "Way", "Ct", "Pl", "Ter"]

COVERAGE_TYPES = {
    "Auto": {"min_coverage": 25000, "max_coverage": 500000, "base_premium": 800},
    "Home": {"min_coverage": 100000, "max_coverage": 2000000, "base_premium": 1200},
    "Life": {"min_coverage": 100000, "max_coverage": 5000000, "base_premium": 600},
    "Health": {"min_coverage": 50000, "max_coverage": 1000000, "base_premium": 3600},
    "Business": {"min_coverage": 500000, "max_coverage": 10000000, "base_premium": 5000},
    "Umbrella": {"min_coverage": 1000000, "max_coverage": 5000000, "base_premium": 400}
}

CLAIM_TYPES = {
    "Auto": ["Collision", "Comprehensive", "Liability", "Uninsured Motorist", "Personal Injury"],
    "Home": ["Fire", "Theft", "Water Damage", "Storm Damage", "Vandalism", "Liability"],
    "Life": ["Death Benefit", "Terminal Illness", "Accidental Death"],
    "Health": ["Hospital", "Surgery", "Emergency Room", "Prescription", "Specialist Visit"],
    "Business": ["Property Damage", "Liability", "Business Interruption", "Cyber Attack", "Employee Injury"],
    "Umbrella": ["Excess Liability", "Legal Defense"]
}


def generate_customer_id(index: int) -> str:
    """Generate customer ID."""
    return f"CUST{str(index + 1).zfill(5)}"


def generate_policy_number(index: int, year: int = 2024) -> str:
    """Generate policy number."""
    return f"POL-{year}-{str(index + 1).zfill(5)}"


def generate_claim_number(index: int, year: int = 2024) -> str:
    """Generate claim number."""
    return f"CLM-{year}-{str(index + 1).zfill(5)}"


def generate_workflow_id(workflow_type: str, date: datetime, index: int) -> str:
    """Generate workflow ID."""
    type_code = "CLM" if workflow_type == "claim" else "QTE"
    date_str = date.strftime("%Y%m%d")
    return f"WF-{type_code}-{date_str}-{str(index).zfill(3)}"


def random_date(start_date: datetime, end_date: datetime) -> datetime:
    """Generate random date between start and end."""
    time_between = end_date - start_date
    days_between = time_between.days
    
    # Handle case where start is after end
    if days_between < 0:
        return start_date
    
    random_days = random.randint(0, days_between)
    return start_date + timedelta(days=random_days)


def calculate_premium(coverage_type: str, coverage_amount: int, age: int, credit_score: int, prior_claims: int) -> float:
    """Calculate realistic premium based on factors."""
    base = COVERAGE_TYPES[coverage_type]["base_premium"]
    
    # Coverage amount factor
    coverage_factor = coverage_amount / COVERAGE_TYPES[coverage_type]["min_coverage"]
    
    # Age factor (higher for very young and elderly)
    if age < 25:
        age_factor = 1.5
    elif age < 30:
        age_factor = 1.2
    elif age < 65:
        age_factor = 1.0
    else:
        age_factor = 1.3
    
    # Credit score factor
    if credit_score >= 750:
        credit_factor = 0.85
    elif credit_score >= 700:
        credit_factor = 0.95
    elif credit_score >= 650:
        credit_factor = 1.05
    else:
        credit_factor = 1.25
    
    # Claims history factor
    claims_factor = 1.0 + (prior_claims * 0.15)
    
    premium = base * coverage_factor * age_factor * credit_factor * claims_factor
    return round(premium, 2)


# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

async def generate_customers(count: int = 500) -> List[Dict]:
    """Generate synthetic customer data."""
    print(f"Generating {count} customers...")
    
    cosmos = get_cosmos_client()
    customers = []
    
    for i in range(count):
        state = random.choice(STATES)
        city = random.choice(CITIES[state])
        
        age = random.choices(
            range(21, 80),
            weights=[2 if 25 <= a <= 55 else 1 for a in range(21, 80)]
        )[0]
        
        # Credit score distribution (normal-ish)
        credit_scores = list(range(550, 850, 10))
        weights = [1, 2, 3, 5, 8, 10, 12, 14, 15, 14, 12, 10, 8, 5, 3, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        credit_score = random.choices(credit_scores, weights=weights[:len(credit_scores)])[0]
        
        prior_claims = random.choices([0, 1, 2, 3, 4, 5], weights=[40, 30, 15, 8, 5, 2])[0]
        years_claim_free = random.randint(0, 10) if prior_claims == 0 else random.randint(0, 3)
        
        customer = {
            "id": generate_customer_id(i),
            "customer_id": generate_customer_id(i),
            "name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "age": age,
            "address": f"{random.randint(100, 9999)} {random.choice(STREETS)} {random.choice(STREET_TYPES)} {city} {state}",
            "credit_score": credit_score,
            "prior_claims_count": prior_claims,
            "years_claim_free": years_claim_free,
            "occupation": random.choice(OCCUPATIONS),
            "marital_status": random.choice(["Single", "Married", "Divorced", "Widowed"]),
            "entity_type": "customer",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        customers.append(customer)
        
        try:
            cosmos.customers.create_item(body=customer)
            if (i + 1) % 50 == 0:
                print(f"  ✓ Created {i + 1}/{count} customers...")
        except Exception as e:
            if "Conflict" not in str(e):
                print(f"  ✗ Error creating customer {customer['customer_id']}: {str(e)}")
    
    print(f"✅ Generated {len(customers)} customers\n")
    return customers


async def generate_policies(customers: List[Dict], policies_per_customer: float = 2.4) -> List[Dict]:
    """Generate synthetic policy data."""
    total_policies = int(len(customers) * policies_per_customer)
    print(f"Generating {total_policies} policies...")
    
    cosmos = get_cosmos_client()
    policies = []
    
    # Start date for policies (2 years ago)
    start_date = datetime.utcnow() - timedelta(days=730)
    end_date = datetime.utcnow()
    
    policy_index = 0
    for customer in customers:
        # Each customer gets 1-4 policies
        num_policies = random.choices([1, 2, 3, 4], weights=[20, 50, 25, 5])[0]
        
        # Ensure primary coverage types first
        coverage_types = ["Auto", "Home"]
        if num_policies > 2:
            coverage_types.extend(random.sample(["Life", "Health", "Umbrella"], min(num_policies - 2, 3)))
        else:
            coverage_types = random.sample(["Auto", "Home", "Life"], num_policies)
        
        for coverage_type in coverage_types[:num_policies]:
            effective_date = random_date(start_date, end_date)
            year = effective_date.year
            
            coverage_config = COVERAGE_TYPES[coverage_type]
            coverage_amount = random.randint(
                coverage_config["min_coverage"],
                coverage_config["max_coverage"]
            )
            # Round to nearest 10000
            coverage_amount = round(coverage_amount / 10000) * 10000
            
            annual_premium = calculate_premium(
                coverage_type,
                coverage_amount,
                customer["age"],
                customer["credit_score"],
                customer["prior_claims_count"]
            )
            
            # 95% active, 5% lapsed
            status = random.choices(["Active", "Lapsed"], weights=[95, 5])[0]
            
            policy = {
                "id": generate_policy_number(policy_index, year),
                "policy_number": generate_policy_number(policy_index, year),
                "customer_id": customer["customer_id"],
                "coverage_type": coverage_type,
                "coverage_amount": coverage_amount,
                "annual_premium": annual_premium,
                "effective_date": effective_date.strftime("%Y-%m-%d"),
                "status": status,
                "entity_type": "policy",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            policies.append(policy)
            
            try:
                cosmos.policies.create_item(body=policy)
                policy_index += 1
                if policy_index % 100 == 0:
                    print(f"  ✓ Created {policy_index}/{total_policies} policies...")
            except Exception as e:
                if "Conflict" not in str(e):
                    print(f"  ✗ Error creating policy {policy['policy_number']}: {str(e)}")
    
    print(f"✅ Generated {len(policies)} policies\n")
    return policies


async def generate_claims(policies: List[Dict], claim_rate: float = 0.65) -> List[Dict]:
    """Generate synthetic claims data."""
    # Not all policies have claims
    policies_with_claims = random.sample(policies, int(len(policies) * claim_rate))
    total_claims = int(len(policies_with_claims) * 1.2)  # Some policies have multiple claims
    
    print(f"Generating {total_claims} claims...")
    
    cosmos = get_cosmos_client()
    claims = []
    
    claim_index = 0
    for policy in policies_with_claims:
        # Most policies have 1 claim, some have 2-3
        num_claims = random.choices([1, 2, 3], weights=[75, 20, 5])[0]
        
        policy_date = datetime.strptime(policy["effective_date"], "%Y-%m-%d")
        max_claim_date = datetime.utcnow()
        
        # Skip policies that are too new (less than 30 days old)
        if policy_date + timedelta(days=30) > max_claim_date:
            continue
        
        for _ in range(num_claims):
            # Claim must be after policy effective date
            claim_date = random_date(policy_date + timedelta(days=30), max_claim_date)
            year = claim_date.year
            
            claim_type_category = policy["coverage_type"]
            claim_type = random.choice(CLAIM_TYPES[claim_type_category])
            
            # Claim amount relative to coverage
            claimed_amount = random.randint(
                int(policy["coverage_amount"] * 0.01),
                int(policy["coverage_amount"] * 0.5)
            )
            # Round to nearest 100
            claimed_amount = round(claimed_amount / 100) * 100
            
            # Fraud score distribution (most low, some high)
            fraud_score = random.choices(
                range(0, 100, 5),
                weights=[20, 18, 15, 12, 10, 8, 5, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
            )[0]
            
            # Decision based on fraud score
            if fraud_score >= 75:
                decision = "DENY"
                settled_amount = 0
                status = "Denied"
            elif fraud_score >= 50:
                decision = "INVESTIGATE"
                settled_amount = 0
                status = "Investigating"
            elif fraud_score >= 35:
                decision = "PARTIAL_APPROVE"
                settled_amount = int(claimed_amount * random.uniform(0.6, 0.9))
                status = "Settled"
            else:
                decision = "APPROVE"
                settled_amount = int(claimed_amount * random.uniform(0.85, 1.0))
                status = "Settled"
            
            settlement_date = None
            if status == "Settled":
                settlement_date = (claim_date + timedelta(days=random.randint(7, 45))).strftime("%Y-%m-%d")
            
            claim = {
                "id": generate_claim_number(claim_index, year),
                "claim_number": generate_claim_number(claim_index, year),
                "policy_id": policy["policy_number"],
                "policy_number": policy["policy_number"],
                "claim_date": claim_date.strftime("%Y-%m-%d"),
                "claim_type": f"{claim_type_category} - {claim_type}",
                "claimed_amount": float(claimed_amount),
                "settled_amount": float(settled_amount),
                "status": status,
                "decision": decision,
                "fraud_score": fraud_score,
                "settlement_date": settlement_date,
                "entity_type": "claim",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            claims.append(claim)
            
            try:
                cosmos.claims.create_item(body=claim)
                claim_index += 1
                if claim_index % 100 == 0:
                    print(f"  ✓ Created {claim_index}/{total_claims} claims...")
            except Exception as e:
                if "Conflict" not in str(e):
                    print(f"  ✗ Error creating claim {claim['claim_number']}: {str(e)}")
            
            if claim_index >= total_claims:
                break
        
        if claim_index >= total_claims:
            break
    
    print(f"✅ Generated {len(claims)} claims\n")
    return claims


async def generate_workflow_executions(claims: List[Dict], policies: List[Dict], count: int = 1000) -> List[Dict]:
    """Generate workflow execution records for AI agent performance tracking."""
    print(f"Generating {count} workflow executions...")
    
    cosmos = get_cosmos_client()
    workflows = []
    
    # Mix of claim workflows and quote workflows
    claim_workflow_count = int(count * 0.6)
    quote_workflow_count = count - claim_workflow_count
    
    # Generate claim workflows
    workflow_index = 0
    for i in range(claim_workflow_count):
        if i < len(claims):
            claim = claims[i]
            claim_date = datetime.strptime(claim["claim_date"], "%Y-%m-%d")
            
            # Workflow execution time based on complexity
            if claim["fraud_score"] >= 50:
                duration = random.randint(300, 1200)  # 5-20 minutes for complex cases
            else:
                duration = random.randint(60, 300)  # 1-5 minutes for simple cases
            
            started_at = claim_date + timedelta(hours=random.randint(0, 48))
            completed_at = started_at + timedelta(seconds=duration)
            
            workflow = {
                "id": generate_workflow_id("claim", started_at, workflow_index),
                "workflow_id": generate_workflow_id("claim", started_at, workflow_index),
                "workflow_name": "claims_processing",
                "workflow_type": "claim",
                "related_entity_id": claim["claim_number"],
                "status": "completed",
                "started_at": started_at.isoformat(),
                "completed_at": completed_at.isoformat(),
                "duration_seconds": duration,
                "input_data": {
                    "claim_number": claim["claim_number"],
                    "claim_type": claim["claim_type"],
                    "claimed_amount": claim["claimed_amount"]
                },
                "result": {
                    "decision": claim["decision"],
                    "settlement_amount": claim["settled_amount"],
                    "fraud_score": claim["fraud_score"]
                },
                "entity_type": "workflow_execution",
                "created_at": datetime.utcnow().isoformat()
            }
            workflows.append(workflow)
            
            try:
                cosmos.workflow_executions.create_item(body=workflow)
                workflow_index += 1
                if workflow_index % 100 == 0:
                    print(f"  ✓ Created {workflow_index}/{count} workflows...")
            except Exception as e:
                if "Conflict" not in str(e):
                    print(f"  ✗ Error creating workflow {workflow['workflow_id']}: {str(e)}")
    
    # Generate quote workflows
    active_policies = [p for p in policies if p["status"] == "Active"]
    for i in range(quote_workflow_count):
        if i < len(active_policies):
            policy = active_policies[i]
            policy_date = datetime.strptime(policy["effective_date"], "%Y-%m-%d")
            
            # Quote workflows are faster
            duration = random.randint(45, 180)  # 45 seconds to 3 minutes
            
            started_at = policy_date - timedelta(days=random.randint(1, 14))
            completed_at = started_at + timedelta(seconds=duration)
            
            # Risk classification based on premium
            avg_premium = COVERAGE_TYPES[policy["coverage_type"]]["base_premium"]
            if policy["annual_premium"] < avg_premium * 0.8:
                risk_class = "Preferred"
            elif policy["annual_premium"] < avg_premium * 1.2:
                risk_class = "Standard"
            else:
                risk_class = "Substandard"
            
            workflow = {
                "id": generate_workflow_id("quote", started_at, workflow_index),
                "workflow_id": generate_workflow_id("quote", started_at, workflow_index),
                "workflow_name": "quote_generation",
                "workflow_type": "quote",
                "related_entity_id": policy["policy_number"],
                "status": "completed",
                "started_at": started_at.isoformat(),
                "completed_at": completed_at.isoformat(),
                "duration_seconds": duration,
                "input_data": {
                    "customer_id": policy["customer_id"],
                    "coverage_type": policy["coverage_type"],
                    "coverage_amount": policy["coverage_amount"]
                },
                "result": {
                    "policy_number": policy["policy_number"],
                    "annual_premium": policy["annual_premium"],
                    "risk_classification": risk_class
                },
                "entity_type": "workflow_execution",
                "created_at": datetime.utcnow().isoformat()
            }
            workflows.append(workflow)
            
            try:
                cosmos.workflow_executions.create_item(body=workflow)
                workflow_index += 1
                if workflow_index % 100 == 0:
                    print(f"  ✓ Created {workflow_index}/{count} workflows...")
            except Exception as e:
                if "Conflict" not in str(e):
                    print(f"  ✗ Error creating workflow {workflow['workflow_id']}: {str(e)}")
    
    print(f"✅ Generated {len(workflows)} workflow executions\n")
    return workflows


async def generate_dashboard_summary():
    """Generate and display summary statistics for CEO dashboard."""
    print("\n" + "=" * 80)
    print("CEO DASHBOARD SUMMARY - KEY METRICS")
    print("=" * 80)
    
    cosmos = get_cosmos_client()
    
    # Customer metrics
    customers_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'customer'"
    customer_count = list(cosmos.customers.query_items(query=customers_query, enable_cross_partition_query=True))[0]
    
    # Policy metrics
    policies_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'policy'"
    policy_count = list(cosmos.policies.query_items(query=policies_query, enable_cross_partition_query=True))[0]
    
    active_policies_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'policy' AND c.status = 'Active'"
    active_policy_count = list(cosmos.policies.query_items(query=active_policies_query, enable_cross_partition_query=True))[0]
    
    # Calculate total premium revenue
    premium_query = "SELECT VALUE SUM(c.annual_premium) FROM c WHERE c.entity_type = 'policy' AND c.status = 'Active'"
    total_premium = list(cosmos.policies.query_items(query=premium_query, enable_cross_partition_query=True))[0] or 0
    
    # Claims metrics
    claims_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'claim'"
    claim_count = list(cosmos.claims.query_items(query=claims_query, enable_cross_partition_query=True))[0]
    
    settled_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'claim' AND c.status = 'Settled'"
    settled_count = list(cosmos.claims.query_items(query=settled_query, enable_cross_partition_query=True))[0]
    
    denied_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'claim' AND c.status = 'Denied'"
    denied_count = list(cosmos.claims.query_items(query=denied_query, enable_cross_partition_query=True))[0]
    
    # Calculate total claims paid
    paid_query = "SELECT VALUE SUM(c.settled_amount) FROM c WHERE c.entity_type = 'claim' AND c.status = 'Settled'"
    total_paid = list(cosmos.claims.query_items(query=paid_query, enable_cross_partition_query=True))[0] or 0
    
    # Fraud detection
    fraud_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'claim' AND c.fraud_score >= 50"
    fraud_detected = list(cosmos.claims.query_items(query=fraud_query, enable_cross_partition_query=True))[0]
    
    # Workflow metrics
    workflow_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'workflow_execution'"
    workflow_count = list(cosmos.workflow_executions.query_items(query=workflow_query, enable_cross_partition_query=True))[0]
    
    # Average processing time
    avg_duration_query = "SELECT VALUE AVG(c.duration_seconds) FROM c WHERE c.entity_type = 'workflow_execution'"
    avg_duration = list(cosmos.workflow_executions.query_items(query=avg_duration_query, enable_cross_partition_query=True))[0] or 0
    
    print("\n📊 BUSINESS METRICS")
    print("-" * 80)
    print(f"Total Customers:              {customer_count:,}")
    print(f"Total Policies:               {policy_count:,}")
    print(f"Active Policies:              {active_policy_count:,} ({active_policy_count/policy_count*100:.1f}%)")
    print(f"Annual Premium Revenue:       ${total_premium:,.2f}")
    print(f"Avg Premium per Policy:       ${total_premium/active_policy_count:,.2f}")
    
    print("\n💰 CLAIMS METRICS")
    print("-" * 80)
    print(f"Total Claims Filed:           {claim_count:,}")
    print(f"Claims Settled:               {settled_count:,} ({settled_count/claim_count*100:.1f}%)")
    print(f"Claims Denied:                {denied_count:,} ({denied_count/claim_count*100:.1f}%)")
    print(f"Total Claims Paid:            ${total_paid:,.2f}")
    print(f"Avg Settlement Amount:        ${total_paid/settled_count:,.2f}")
    print(f"Loss Ratio:                   {total_paid/total_premium*100:.1f}%")
    
    print("\n🛡️  FRAUD DETECTION")
    print("-" * 80)
    print(f"High-Risk Claims Detected:    {fraud_detected:,} ({fraud_detected/claim_count*100:.1f}%)")
    print(f"Fraud Detection Rate:         {fraud_detected/claim_count*100:.1f}%")
    
    print("\n🤖 AI AGENT PERFORMANCE")
    print("-" * 80)
    print(f"Total Workflows Executed:     {workflow_count:,}")
    print(f"Avg Processing Time:          {avg_duration:.0f} seconds ({avg_duration/60:.1f} minutes)")
    print(f"Workflows per Day:            {workflow_count/730:.0f} (24-month period)")
    
    print("\n💡 INSIGHTS")
    print("-" * 80)
    print(f"Customer Acquisition:         {customer_count/730:.1f} customers/day")
    print(f"Policy Conversion Rate:       {policy_count/customer_count:.2f} policies per customer")
    print(f"Claims Frequency:             {claim_count/active_policy_count*100:.1f}% of policies")
    print(f"Profitability Indicator:      ${(total_premium - total_paid):,.2f} (Revenue - Claims)")
    
    print("\n" + "=" * 80)
    print("✅ Data population complete! Ready for Fabric mirroring and dashboard analysis.")
    print("=" * 80 + "\n")


async def main():
    """Main execution function."""
    print("\n" + "=" * 80)
    print("FRONTIER INSURANCE - ENHANCED COSMOS DB DATA POPULATION")
    print("CEO Dashboard Data Generation")
    print("=" * 80 + "\n")
    
    try:
        # Generate all data
        customers = await generate_customers(count=500)
        policies = await generate_policies(customers, policies_per_customer=2.4)
        claims = await generate_claims(policies, claim_rate=0.65)
        workflows = await generate_workflow_executions(claims, policies, count=1000)
        
        # Generate dashboard summary
        await generate_dashboard_summary()
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
