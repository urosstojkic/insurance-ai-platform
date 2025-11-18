"""
Populate Cosmos DB with sample insurance data.

This script loads data from CSV files and populates Cosmos DB containers
with logically connected customer, policy, and claim records.
"""

import asyncio
import csv
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.cosmos_client import get_cosmos_client


async def load_customers():
    """Load customer data from CSV into Cosmos DB."""
    print("Loading customers...")
    
    cosmos = get_cosmos_client()
    csv_path = Path(__file__).parent.parent / "frontier_insurance" / "data" / "customers.csv"
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        customers = []
        
        for row in reader:
            customer = {
                "id": row["customer_id"],
                "customer_id": row["customer_id"],
                "name": row["name"],
                "age": int(row["age"]),
                "address": row["address"],
                "credit_score": int(row["credit_score"]),
                "prior_claims_count": int(row["prior_claims_count"]),
                "years_claim_free": int(row["years_claim_free"]),
                "occupation": row["occupation"],
                "marital_status": row["marital_status"],
                "entity_type": "customer",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            customers.append(customer)
    
    # Insert customers with partition key specification
    for customer in customers:
        try:
            cosmos.customers.create_item(body=customer)
            print(f"  ✓ Created customer: {customer['name']} ({customer['customer_id']})")
        except Exception as e:
            if "Conflict" in str(e):
                print(f"  - Customer already exists: {customer['customer_id']}")
            else:
                print(f"  ✗ Error creating customer {customer['customer_id']}: {str(e)}")
    
    print(f"Loaded {len(customers)} customers\n")
    return customers


async def load_policies():
    """Load policy data from CSV into Cosmos DB."""
    print("Loading policies...")
    
    cosmos = get_cosmos_client()
    csv_path = Path(__file__).parent.parent / "frontier_insurance" / "data" / "policies.csv"
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        policies = []
        
        for row in reader:
            policy = {
                "id": row["policy_number"],
                "policy_number": row["policy_number"],
                "customer_id": row["customer_id"],
                "coverage_type": row["coverage_type"],
                "coverage_amount": int(float(row["coverage_amount"])),
                "annual_premium": float(row["annual_premium"]),
                "effective_date": row["effective_date"],
                "status": row["status"],
                "entity_type": "policy",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            policies.append(policy)
    
    # Insert policies with partition key specification
    for policy in policies:
        try:
            cosmos.policies.create_item(body=policy)
            print(f"  ✓ Created policy: {policy['policy_number']} ({policy['coverage_type']}) for {policy['customer_id']}")
        except Exception as e:
            if "Conflict" in str(e):
                print(f"  - Policy already exists: {policy['policy_number']}")
            else:
                print(f"  ✗ Error creating policy {policy['policy_number']}: {str(e)}")
    
    print(f"Loaded {len(policies)} policies\n")
    return policies


async def load_claims():
    """Load claim data from CSV into Cosmos DB."""
    print("Loading claims...")
    
    cosmos = get_cosmos_client()
    csv_path = Path(__file__).parent.parent / "frontier_insurance" / "data" / "claims.csv"
    
    # First, get all existing policies to validate references
    policies_query = "SELECT c.policy_number FROM c WHERE c.entity_type = 'policy'"
    existing_policies = set([p["policy_number"] for p in cosmos.policies.query_items(
        query=policies_query,
        enable_cross_partition_query=True
    )])
    
    print(f"  Found {len(existing_policies)} existing policies")
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        claims = []
        
        for row in reader:
            policy_number = row["policy_number"]
            
            # Skip claims for non-existent policies
            if policy_number not in existing_policies:
                print(f"  ⚠ Skipping claim {row['claim_number']} - policy {policy_number} not found")
                continue
            
            claim = {
                "id": row["claim_number"],
                "claim_number": row["claim_number"],
                "policy_id": policy_number,  # This must match an existing policy
                "policy_number": policy_number,
                "claim_date": row["claim_date"],
                "claim_type": row["claim_type"],
                "claimed_amount": float(row["claimed_amount"]) if row["claimed_amount"] else 0,
                "settled_amount": float(row["settled_amount"]) if row["settled_amount"] else 0,
                "status": row["status"],
                "decision": row["decision"] if row["decision"] else None,
                "fraud_score": int(row["fraud_score"]) if row["fraud_score"] else None,
                "settlement_date": row["settlement_date"] if row["settlement_date"] else None,
                "entity_type": "claim",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            claims.append(claim)
    
    # Insert claims
    for claim in claims:
        try:
            cosmos.claims.create_item(body=claim)
            print(f"  ✓ Created claim: {claim['claim_number']} (${claim['claimed_amount']:.0f}) for policy {claim['policy_number']}")
        except Exception as e:
            if "Conflict" in str(e):
                print(f"  - Claim already exists: {claim['claim_number']}")
            else:
                print(f"  ✗ Error creating claim {claim['claim_number']}: {str(e)}")
    
    print(f"Loaded {len(claims)} claims\n")
    return claims


async def create_sample_workflow_executions():
    """Create sample workflow execution records."""
    print("Creating sample workflow executions...")
    
    cosmos = get_cosmos_client()
    
    workflows = [
        {
            "id": "WF-CLM-20241105-001",
            "workflow_id": "WF-CLM-20241105-001",
            "workflow_name": "claims_processing",
            "workflow_type": "claim",
            "related_entity_id": "CLM-2024-0001",
            "status": "completed",
            "started_at": "2024-11-05T10:30:00Z",
            "completed_at": "2024-11-05T10:32:45Z",
            "duration_seconds": 165,
            "input_data": {
                "claim_number": "CLM-2024-0001",
                "description": "Minor fender bender in parking lot"
            },
            "result": {
                "decision": "APPROVE",
                "settlement_amount": 2000,
                "fraud_score": 15
            },
            "entity_type": "workflow_execution",
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": "WF-QTE-20241110-001",
            "workflow_id": "WF-QTE-20241110-001",
            "workflow_name": "quote_generation",
            "workflow_type": "quote",
            "related_entity_id": "POL-2025-1184",
            "status": "completed",
            "started_at": "2024-11-10T14:15:00Z",
            "completed_at": "2024-11-10T14:16:30Z",
            "duration_seconds": 90,
            "input_data": {
                "customer_name": "Alice Johnson",
                "coverage_type": "Auto Insurance"
            },
            "result": {
                "quote_id": "POL-2025-1184",
                "annual_premium": 1225.0,
                "risk_classification": "Preferred"
            },
            "entity_type": "workflow_execution",
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": "WF-CLM-20241103-001",
            "workflow_id": "WF-CLM-20241103-001",
            "workflow_name": "claims_processing",
            "workflow_type": "claim",
            "related_entity_id": "CLM-2024-0003",
            "status": "completed",
            "started_at": "2024-11-03T09:00:00Z",
            "completed_at": "2024-11-03T09:15:30Z",
            "duration_seconds": 930,
            "input_data": {
                "claim_number": "CLM-2024-0003",
                "description": "Suspicious claim - vehicle damage reported day after policy start"
            },
            "result": {
                "decision": "DENY",
                "settlement_amount": 0,
                "fraud_score": 85,
                "reason": "High fraud indicators - claim timing suspicious"
            },
            "entity_type": "workflow_execution",
            "created_at": datetime.utcnow().isoformat()
        }
    ]
    
    for workflow in workflows:
        try:
            cosmos.workflow_executions.create_item(body=workflow)
            print(f"  ✓ Created workflow: {workflow['workflow_id']} ({workflow['workflow_type']})")
        except Exception as e:
            if "Conflict" in str(e):
                print(f"  - Workflow already exists: {workflow['workflow_id']}")
            else:
                print(f"  ✗ Error creating workflow {workflow['workflow_id']}: {str(e)}")
    
    print(f"Created {len(workflows)} workflow executions\n")


async def verify_data():
    """Verify the loaded data and show relationships."""
    print("=" * 70)
    print("DATA VERIFICATION & RELATIONSHIPS")
    print("=" * 70)
    
    cosmos = get_cosmos_client()
    
    # Count items in each container
    print("\nContainer Counts:")
    
    customers_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'customer'"
    customer_count = list(cosmos.customers.query_items(
        query=customers_query,
        enable_cross_partition_query=True
    ))[0]
    print(f"  Customers: {customer_count}")
    
    policies_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'policy'"
    policy_count = list(cosmos.policies.query_items(
        query=policies_query,
        enable_cross_partition_query=True
    ))[0]
    print(f"  Policies: {policy_count}")
    
    claims_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'claim'"
    claim_count = list(cosmos.claims.query_items(
        query=claims_query,
        enable_cross_partition_query=True
    ))[0]
    print(f"  Claims: {claim_count}")
    
    workflows_query = "SELECT VALUE COUNT(1) FROM c WHERE c.entity_type = 'workflow_execution'"
    workflow_count = list(cosmos.workflow_executions.query_items(
        query=workflows_query,
        enable_cross_partition_query=True
    ))[0]
    print(f"  Workflow Executions: {workflow_count}")
    
    # Show example relationships
    print("\nExample Relationships:")
    print("-" * 70)
    
    # Get Alice Johnson's data
    alice_query = "SELECT * FROM c WHERE c.customer_id = 'CUST001'"
    alice = list(cosmos.customers.query_items(
        query=alice_query,
        enable_cross_partition_query=True
    ))[0]
    
    print(f"\nCustomer: {alice['name']} ({alice['customer_id']})")
    print(f"  Credit Score: {alice['credit_score']}")
    print(f"  Prior Claims: {alice['prior_claims_count']}")
    
    # Get Alice's policies
    alice_policies_query = "SELECT * FROM c WHERE c.customer_id = 'CUST001'"
    alice_policies = list(cosmos.policies.query_items(
        query=alice_policies_query,
        enable_cross_partition_query=True
    ))
    
    print(f"\n  Policies ({len(alice_policies)}):")
    for policy in alice_policies:
        print(f"    - {policy['policy_number']}: {policy['coverage_type']} (${policy['coverage_amount']:,})")
        
        # Get claims for this policy
        claims_query = f"SELECT * FROM c WHERE c.policy_number = '{policy['policy_number']}'"
        policy_claims = list(cosmos.claims.query_items(
            query=claims_query,
            enable_cross_partition_query=True
        ))
        
        if policy_claims:
            print(f"      Claims ({len(policy_claims)}):")
            for claim in policy_claims:
                print(f"        • {claim['claim_number']}: ${claim['claimed_amount']:.0f} - {claim['status']}")
    
    print("\n" + "=" * 70)
    print("✅ Data population complete!")
    print("=" * 70)


async def main():
    """Main execution function."""
    print("\n" + "=" * 70)
    print("FRONTIER INSURANCE - COSMOS DB DATA POPULATION")
    print("=" * 70 + "\n")
    
    try:
        # Load all data
        await load_customers()
        await load_policies()
        await load_claims()
        await create_sample_workflow_executions()
        
        # Verify and show relationships
        await verify_data()
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
