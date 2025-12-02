"""
Test REFER Decision Handling Locally

This script tests the underwriting REFER decision flow without needing the full workflow.
It simulates what happens when the underwriting agent needs additional information.
"""

import asyncio
import os
from dotenv import load_dotenv
from src.api.foundry_client import FoundryAgentClient
from src.api.foundry_agents import underwriting_agent_foundry
from azure.identity import AzureCliCredential

# Load environment variables
load_dotenv()

async def test_refer_decision():
    """Test underwriting with missing information (should return REFER)."""
    
    print("=" * 60)
    print("Testing REFER Decision Handling")
    print("=" * 60)
    
    # Get AI Foundry URL
    foundry_base_url = os.getenv("AI_FOUNDRY_BASE_URL")
    if not foundry_base_url:
        print("❌ AI_FOUNDRY_BASE_URL not set in .env file")
        return
    
    print(f"✅ AI Foundry URL: {foundry_base_url}")
    
    # Create credential and client
    credential = AzureCliCredential()
    client = FoundryAgentClient(foundry_base_url, credential)
    
    # Test Case 1: Missing credit score and vehicle details (should REFER)
    print("\n" + "=" * 60)
    print("Test Case 1: Missing Critical Information")
    print("=" * 60)
    
    test_input_1 = """NEW INSURANCE APPLICATION

Customer: John Doe
Age: 35
Address: 123 Main St, San Francisco, CA
Phone: +1-555-0123
Email: john.doe@example.com
Occupation: Software Engineer
Marital Status: Married
Prior Claims: None reported

Coverage Type: Auto Insurance
Requested Coverage: $100,000
Coverage Details: Comprehensive and Collision

INFORMATION PROVIDED:
- Age: 35 years old
- No prior claims in last 5 years
- Clean driving record (self-reported)
- Employed (Software Engineer)

INFORMATION NOT PROVIDED:
- Credit score or credit band
- Driving history details (years licensed, accidents, violations)
- Vehicle details (make, model, year, usage, parking)
- Annual mileage

Please assess this application according to Frontier Insurance Underwriting Guidelines.
"""
    
    print("\nInput:")
    print("-" * 60)
    print(test_input_1[:400] + "...")
    
    try:
        print("\n⏳ Calling Underwriting Agent (this may take 60-90 seconds with knowledge retrieval)...")
        result = await underwriting_agent_foundry(test_input_1, client)
        
        print("\n" + "=" * 60)
        print("Underwriting Decision:")
        print("=" * 60)
        print(f"Decision: {result.decision}")
        print(f"Risk Tier: {result.risk_tier}")
        print(f"Risk Score: {result.risk_score}/100")
        print(f"\nRationale:")
        print(result.rationale)
        
        print(f"\nAdditional Info Required: {result.additional_info_required}")
        
        if result.additional_info_required:
            print(f"\n🔍 Required Fields:")
            for field in result.required_fields:
                description = result.field_descriptions.get(field, "No description")
                print(f"  - {field}: {description}")
        
        if result.conditions:
            print(f"\n📋 Conditions:")
            for condition in result.conditions:
                print(f"  - {condition}")
        
        # Test Case 2: Complete information (should APPROVE)
        print("\n\n" + "=" * 60)
        print("Test Case 2: Complete Information")
        print("=" * 60)
        
        test_input_2 = """NEW INSURANCE APPLICATION (RESUBMISSION WITH ADDITIONAL INFORMATION)

Customer: John Doe
Age: 35
Address: 123 Main St, San Francisco, CA
Phone: +1-555-0123
Email: john.doe@example.com
Occupation: Software Engineer
Marital Status: Married
Prior Claims: None reported

Coverage Type: Auto Insurance
Requested Coverage: $100,000

ADDITIONAL INFORMATION PROVIDED BY CUSTOMER:
- credit_score: 740 (Good credit)
- years_licensed: 15 years
- prior_accidents: 0 accidents in last 10 years
- prior_violations: 0 moving violations
- vehicle_make_model: 2020 Honda Civic
- vehicle_usage: Personal use only
- annual_mileage: 10,000 miles per year
- parking: Garage at home, covered parking at work

Previous Fraud Assessment:
- Risk Score: 15/100
- Level: Low Risk

Please re-assess with the complete information now provided.
"""
        
        print("\nInput:")
        print("-" * 60)
        print("(Complete application with credit score, driving history, vehicle details)")
        
        print("\n⏳ Calling Underwriting Agent with complete info...")
        result2 = await underwriting_agent_foundry(test_input_2, client)
        
        print("\n" + "=" * 60)
        print("Underwriting Decision (After Additional Info):")
        print("=" * 60)
        print(f"Decision: {result2.decision}")
        print(f"Risk Tier: {result2.risk_tier}")
        print(f"Risk Score: {result2.risk_score}/100")
        print(f"\nRationale:")
        print(result2.rationale)
        
        if result2.decision == "APPROVE":
            print("\n✅ SUCCESS! Application approved after providing additional information")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

async def test_backend_workflow():
    """Test that the backend workflow handles REFER correctly."""
    
    print("\n\n" + "=" * 60)
    print("Testing Backend Workflow Integration")
    print("=" * 60)
    
    print("\nThis would test:")
    print("1. ✅ Workflow stops at REFER (doesn't proceed to pricing)")
    print("2. ✅ Returns pending_additional_info status")
    print("3. ✅ Includes required_fields and field_descriptions")
    print("4. ✅ Customer can call PATCH /api/quotes/{id}/provide-info")
    print("5. ✅ Workflow continues from underwriting with new data")
    
    print("\nTo test full workflow:")
    print("1. Start backend: python -m uvicorn src.api.app:app --reload --port 8000")
    print("2. POST /api/quotes/generate with incomplete data")
    print("3. Check response has status='pending_additional_info'")
    print("4. PATCH /api/quotes/{workflow_id}/provide-info with additional data")
    print("5. Verify workflow completes successfully")

if __name__ == "__main__":
    print("\n🧪 REFER Decision Testing\n")
    
    # Check environment
    if not os.getenv("AI_FOUNDRY_BASE_URL"):
        print("❌ Please set AI_FOUNDRY_BASE_URL in your .env file")
        print("\nExample:")
        print("AI_FOUNDRY_BASE_URL=https://frontier-aiproject-77j3dadp2kpai.services.ai.azure.com/api/projects/frontier-aiproject")
        exit(1)
    
    # Run tests
    asyncio.run(test_refer_decision())
    asyncio.run(test_backend_workflow())
    
    print("\n" + "=" * 60)
    print("Testing Complete!")
    print("=" * 60)
