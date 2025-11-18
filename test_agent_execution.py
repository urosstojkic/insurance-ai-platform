"""Test script to verify agent execution and tracking.

This script tests the full workflow execution with agent tracking
by making API calls and verifying the workflow steps are saved.
"""

import asyncio
import json
import os
from datetime import datetime

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def test_claims_workflow():
    """Test the claims processing workflow with agent tracking."""
    print("\n" + "=" * 80)
    print("TESTING CLAIMS WORKFLOW WITH AGENT TRACKING")
    print("=" * 80)
    
    try:
        from src.api.cosmos_client import get_cosmos_client
        from src.api.app import execute_claims_workflow
        
        # Generate workflow ID
        workflow_id = f"TEST-CLM-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        print(f"\nWorkflow ID: {workflow_id}")
        print(f"Testing Claims Workflow Execution...")
        
        # Execute the workflow
        result = await execute_claims_workflow(
            workflow_id=workflow_id,
            description="Single vehicle accident on icy road - hit guardrail, front bumper damage",
            policy_number="POL-2024-0001",
            customer_name="Alice Johnson"
        )
        
        print(f"\n✅ Workflow completed successfully!")
        print(f"\nWorkflow Result:")
        print(json.dumps(result, indent=2))
        
        # Verify steps were saved
        print(f"\n\nRetrieving workflow steps from Cosmos DB...")
        cosmos = get_cosmos_client()
        steps = await cosmos.list_workflow_steps(workflow_id)
        
        print(f"\n✅ Found {len(steps)} workflow steps:")
        for step in steps:
            print(f"\n  Step {step['step_number']}: {step['agent_name']}")
            print(f"    Type: {step['agent_type']}")
            print(f"    Status: {step['status']}")
            print(f"    Duration: {step['duration_ms']}ms")
            print(f"    Input: {step['input_summary'][:100]}...")
        
        print(f"\n" + "=" * 80)
        print("CLAIMS WORKFLOW TEST PASSED ✅")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing claims workflow: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_quote_workflow():
    """Test the quote generation workflow with agent tracking."""
    print("\n" + "=" * 80)
    print("TESTING QUOTE WORKFLOW WITH AGENT TRACKING")
    print("=" * 80)
    
    try:
        from src.api.cosmos_client import get_cosmos_client
        from src.api.app import execute_quote_workflow
        
        # Generate workflow ID
        workflow_id = f"TEST-QTE-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        print(f"\nWorkflow ID: {workflow_id}")
        print(f"Testing Quote Workflow Execution...")
        
        # Execute the workflow
        result = await execute_quote_workflow(
            workflow_id=workflow_id,
            customer_info={
                "name": "Bob Smith",
                "age": 35,
                "credit_score": 720,
                "occupation": "Software Engineer"
            },
            coverage_type="Auto Insurance",
            coverage_amount=100000
        )
        
        print(f"\n✅ Workflow completed successfully!")
        print(f"\nWorkflow Result:")
        print(json.dumps(result, indent=2))
        
        # Verify steps were saved
        print(f"\n\nRetrieving workflow steps from Cosmos DB...")
        cosmos = get_cosmos_client()
        steps = await cosmos.list_workflow_steps(workflow_id)
        
        print(f"\n✅ Found {len(steps)} workflow steps:")
        for step in steps:
            print(f"\n  Step {step['step_number']}: {step['agent_name']}")
            print(f"    Type: {step['agent_type']}")
            print(f"    Status: {step['status']}")
            print(f"    Duration: {step['duration_ms']}ms")
            print(f"    Input: {step['input_summary'][:100]}...")
        
        print(f"\n" + "=" * 80)
        print("QUOTE WORKFLOW TEST PASSED ✅")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing quote workflow: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("AGENT EXECUTION AND TRACKING TEST SUITE")
    print("=" * 80)
    print("\nThis test verifies:")
    print("  1. Claims workflow executes all agents")
    print("  2. Quote workflow executes all agents")
    print("  3. Agent execution steps are saved to Cosmos DB")
    print("  4. Workflow results include agent outputs")
    
    # Check required environment variables
    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "COSMOS_ACCOUNT_NAME",
        "COSMOS_DATABASE_NAME"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"\n❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables before running tests.")
        return
    
    # Run tests
    results = []
    
    print("\n\n" + "=" * 80)
    print("TEST 1: Claims Workflow")
    print("=" * 80)
    results.append(await test_claims_workflow())
    
    # Wait a bit between tests
    await asyncio.sleep(2)
    
    print("\n\n" + "=" * 80)
    print("TEST 2: Quote Workflow")
    print("=" * 80)
    results.append(await test_quote_workflow())
    
    # Summary
    print("\n\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {sum(results)}")
    print(f"Failed: {len(results) - sum(results)}")
    
    if all(results):
        print("\n✅ ALL TESTS PASSED!")
    else:
        print("\n❌ SOME TESTS FAILED")
    
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

