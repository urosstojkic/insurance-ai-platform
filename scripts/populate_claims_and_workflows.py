"""
Populate only Claims and Workflows (customers and policies already exist).

This script generates:
- Claims for existing policies
- Workflow executions for claims and policies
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


CLAIM_TYPES = {
    "Auto": ["Collision", "Comprehensive", "Liability", "Uninsured Motorist", "Personal Injury"],
    "Home": ["Fire", "Theft", "Water Damage", "Storm Damage", "Vandalism", "Liability"],
    "Life": ["Death Benefit", "Terminal Illness", "Accidental Death"],
    "Health": ["Hospital", "Surgery", "Emergency Room", "Prescription", "Specialist Visit"],
    "Business": ["Property Damage", "Liability", "Business Interruption", "Cyber Attack", "Employee Injury"],
    "Umbrella": ["Excess Liability", "Legal Defense"]
}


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
    if days_between <= 0:
        return start_date
    
    random_days = random.randint(0, days_between)
    return start_date + timedelta(days=random_days)


async def get_existing_policies() -> List[Dict]:
    """Get all existing policies from Cosmos DB."""
    print("Loading existing policies from Cosmos DB...")
    
    cosmos = get_cosmos_client()
    query = "SELECT * FROM c WHERE c.entity_type = 'policy'"
    
    policies = list(cosmos.policies.query_items(
        query=query,
        enable_cross_partition_query=True
    ))
    
    print(f"  Found {len(policies)} existing policies\n")
    return policies


async def get_existing_claim_count() -> int:
    """Get count of existing claims."""
    cosmos = get_cosmos_client()
    query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'claim'"
    count = list(cosmos.claims.query_items(query=query, enable_cross_partition_query=True))[0]
    return count


async def generate_claims(policies: List[Dict], claim_rate: float = 0.7, target_total: int = 800) -> List[Dict]:
    """Generate synthetic claims data for existing policies."""
    
    existing_count = await get_existing_claim_count()
    needed = target_total - existing_count
    
    if needed <= 0:
        print(f"Already have {existing_count} claims. Target is {target_total}. Skipping claim generation.\n")
        return []
    
    print(f"Generating {needed} additional claims (current: {existing_count}, target: {target_total})...")
    
    cosmos = get_cosmos_client()
    claims = []
    
    # Filter policies that could have claims (at least 30 days old)
    min_claim_date = datetime.utcnow() - timedelta(days=30)
    eligible_policies = []
    
    for policy in policies:
        try:
            policy_date = datetime.strptime(policy["effective_date"], "%Y-%m-%d")
            if policy_date < min_claim_date:
                eligible_policies.append(policy)
        except:
            continue
    
    print(f"  Found {len(eligible_policies)} eligible policies (30+ days old)")
    
    # Randomly select policies for claims
    policies_for_claims = random.sample(
        eligible_policies, 
        min(needed, len(eligible_policies))
    )
    
    claim_index = existing_count
    for policy in policies_for_claims:
        # Most policies get 1 claim, some get 2
        num_claims = random.choices([1, 2], weights=[85, 15])[0]
        
        policy_date = datetime.strptime(policy["effective_date"], "%Y-%m-%d")
        max_claim_date = datetime.utcnow()
        
        for _ in range(num_claims):
            # Claim must be after policy effective date
            claim_date = random_date(policy_date + timedelta(days=30), max_claim_date)
            year = claim_date.year
            
            # Determine claim type based on coverage
            coverage_type = policy["coverage_type"]
            # Handle variations in coverage type names
            base_coverage = coverage_type.split()[0] if coverage_type in CLAIM_TYPES else "Auto"
            if base_coverage not in CLAIM_TYPES:
                base_coverage = "Auto"
            
            claim_type = random.choice(CLAIM_TYPES[base_coverage])
            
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
                "claim_type": f"{base_coverage} - {claim_type}",
                "claimed_amount": float(claimed_amount),
                "settled_amount": float(settled_amount),
                "status": status,
                "decision": decision,
                "fraud_score": fraud_score,
                "settlement_date": settlement_date,
                "entity_type": "claim",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            claims.append(claim)
            
            try:
                cosmos.claims.create_item(body=claim)
                claim_index += 1
                if claim_index % 100 == 0:
                    print(f"  ✓ Created {claim_index}/{existing_count + needed} total claims...")
            except Exception as e:
                if "Conflict" not in str(e):
                    print(f"  ✗ Error creating claim {claim['claim_number']}: {str(e)}")
            
            if len(claims) >= needed:
                break
        
        if len(claims) >= needed:
            break
    
    print(f"✅ Generated {len(claims)} new claims (Total: {claim_index})\n")
    return claims


async def generate_workflow_executions(target_total: int = 1000) -> List[Dict]:
    """Generate workflow execution records."""
    
    cosmos = get_cosmos_client()
    
    # Get existing count
    existing_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'workflow_execution'"
    existing_count = list(cosmos.workflow_executions.query_items(query=existing_query, enable_cross_partition_query=True))[0]
    
    needed = target_total - existing_count
    
    if needed <= 0:
        print(f"Already have {existing_count} workflows. Target is {target_total}. Skipping workflow generation.\n")
        return []
    
    print(f"Generating {needed} workflow executions (current: {existing_count}, target: {target_total})...")
    
    # Get all claims and policies for workflow generation
    claims_query = "SELECT * FROM c WHERE c.entity_type = 'claim'"
    claims = list(cosmos.claims.query_items(query=claims_query, enable_cross_partition_query=True))
    
    policies_query = "SELECT * FROM c WHERE c.entity_type = 'policy' AND c.status = 'Active'"
    policies = list(cosmos.policies.query_items(query=policies_query, enable_cross_partition_query=True))
    
    print(f"  Found {len(claims)} claims and {len(policies)} active policies")
    
    workflows = []
    
    # Mix: 60% claim workflows, 40% quote workflows
    claim_workflow_count = int(needed * 0.6)
    quote_workflow_count = needed - claim_workflow_count
    
    workflow_index = existing_count
    
    # Generate claim workflows
    claim_sample = random.sample(claims, min(claim_workflow_count, len(claims)))
    for claim in claim_sample:
        claim_date = datetime.strptime(claim["claim_date"], "%Y-%m-%d")
        
        # Workflow execution time based on complexity
        if claim["fraud_score"] >= 50:
            duration = random.randint(300, 1200)  # 5-20 minutes
        else:
            duration = random.randint(60, 300)  # 1-5 minutes
        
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
            "created_at": datetime.now().isoformat()
        }
        workflows.append(workflow)
        
        try:
            cosmos.workflow_executions.create_item(body=workflow)
            workflow_index += 1
            if workflow_index % 100 == 0:
                print(f"  ✓ Created {workflow_index}/{existing_count + needed} total workflows...")
        except Exception as e:
            if "Conflict" not in str(e):
                print(f"  ✗ Error creating workflow {workflow['workflow_id']}: {str(e)}")
    
    # Generate quote workflows
    policy_sample = random.sample(policies, min(quote_workflow_count, len(policies)))
    for policy in policy_sample:
        policy_date = datetime.strptime(policy["effective_date"], "%Y-%m-%d")
        
        # Quote workflows are faster
        duration = random.randint(45, 180)  # 45 seconds to 3 minutes
        
        started_at = policy_date - timedelta(days=random.randint(1, 14))
        completed_at = started_at + timedelta(seconds=duration)
        
        # Risk classification based on premium
        avg_premium = 1500  # rough average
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
            "created_at": datetime.now().isoformat()
        }
        workflows.append(workflow)
        
        try:
            cosmos.workflow_executions.create_item(body=workflow)
            workflow_index += 1
            if workflow_index % 100 == 0:
                print(f"  ✓ Created {workflow_index}/{existing_count + needed} total workflows...")
        except Exception as e:
            if "Conflict" not in str(e):
                print(f"  ✗ Error creating workflow {workflow['workflow_id']}: {str(e)}")
    
    print(f"✅ Generated {len(workflows)} new workflows (Total: {workflow_index})\n")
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
    if settled_count > 0:
        print(f"Avg Settlement Amount:        ${total_paid/settled_count:,.2f}")
    print(f"Loss Ratio:                   {total_paid/total_premium*100:.1f}%")
    
    print("\n🛡️  FRAUD DETECTION")
    print("-" * 80)
    print(f"High-Risk Claims Detected:    {fraud_detected:,} ({fraud_detected/claim_count*100:.1f}%)")
    
    print("\n🤖 AI AGENT PERFORMANCE")
    print("-" * 80)
    print(f"Total Workflows Executed:     {workflow_count:,}")
    print(f"Avg Processing Time:          {avg_duration:.0f} seconds ({avg_duration/60:.1f} minutes)")
    
    print("\n💡 INSIGHTS")
    print("-" * 80)
    print(f"Policy Conversion Rate:       {policy_count/customer_count:.2f} policies per customer")
    print(f"Claims Frequency:             {claim_count/active_policy_count*100:.1f}% of active policies")
    print(f"Profitability Indicator:      ${(total_premium - total_paid):,.2f} (Revenue - Claims)")
    
    print("\n" + "=" * 80)
    print("✅ Data ready for Fabric mirroring and CEO dashboard!")
    print("=" * 80 + "\n")


async def main():
    """Main execution function."""
    print("\n" + "=" * 80)
    print("FRONTIER INSURANCE - POPULATE CLAIMS")
    print("=" * 80 + "\n")
    
    try:
        # Get existing policies
        policies = await get_existing_policies()
        
        # Generate missing data
        claims = await generate_claims(policies, claim_rate=0.7, target_total=800)
        
        # Generate dashboard summary
        await generate_dashboard_summary()
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
