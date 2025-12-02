"""Test quote resubmission after REFER decision."""
import asyncio
import httpx
import json

async def test_quote_resubmission():
    """Test full quote flow: REFER -> provide info -> APPROVE -> complete."""
    
    print("=" * 80)
    print("TEST: Complete Quote Resubmission Flow")
    print("=" * 80)
    
    # Step 1: Submit quote with missing credit_score
    print("\n[STEP 1] Submitting quote with missing credit_score...")
    quote_data = {
        "customer_info": {
            "name": "Jane Smith",
            "age": 28,
            "email": "jane.smith@example.com"
        },
        "policy_type": "auto",
        "coverage_type": "comprehensive",
        "coverage_amount": 75000
    }
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            "http://localhost:8000/api/quotes/generate",
            json=quote_data
        )
        
        if response.status_code != 200:
            print(f"❌ Error in initial quote: {response.text}")
            return
        
        result = response.json()
        workflow_id = result.get("workflow_id")
        underwriting = result.get("result", {}).get("underwriting", {})
        
        print(f"✅ Quote created: {workflow_id}")
        print(f"   Decision: {underwriting.get('decision')}")
        print(f"   Status: {result.get('result', {}).get('status')}")
        print(f"   Required Fields: {underwriting.get('required_fields')}")
        
        if underwriting.get("decision") != "REFER":
            print(f"⚠️  Expected REFER decision but got {underwriting.get('decision')}")
            return
        
        # Step 2: Provide missing information
        print(f"\n[STEP 2] Providing missing credit_score...")
        additional_info = {
            "credit_score": 750
        }
        
        response = await client.patch(
            f"http://localhost:8000/api/quotes/{workflow_id}/provide-info",
            json=additional_info
        )
        
        if response.status_code != 200:
            print(f"❌ Error providing additional info: {response.text}")
            return
        
        result = response.json()
        print(f"✅ Additional info processed")
        print(f"\nUpdated Response:\n{json.dumps(result, indent=2)}")
        
        # Check final status
        print("\n" + "=" * 80)
        print("FINAL RESULTS:")
        print("=" * 80)
        
        status = result.get("status")
        underwriting = result.get("underwriting", {})
        pricing = result.get("pricing", {})
        policy = result.get("policy", {})
        billing = result.get("billing", {})
        
        print(f"Workflow Status: {status}")
        print(f"Underwriting Decision: {underwriting.get('decision')}")
        
        if underwriting.get("decision") == "APPROVE":
            print(f"✅ Quote APPROVED after resubmission!")
            
            if status == "completed":
                print(f"✅ Workflow completed successfully!")
                print(f"\nPricing:")
                print(f"  - Base Premium: {pricing.get('base_premium')}")
                print(f"  - Annual Premium: {pricing.get('final_annual_premium')}")
                print(f"  - Monthly Premium: {pricing.get('final_monthly_premium')}")
                print(f"  - Discount: {pricing.get('discount_percentage')}%")
                
                print(f"\nPolicy:")
                print(f"  - Policy Number: {policy.get('policy_number')}")
                print(f"  - Effective Date: {policy.get('effective_date')}")
                print(f"  - Expiration Date: {policy.get('expiration_date')}")
                
                print(f"\nBilling:")
                print(f"  - Invoice Number: {billing.get('invoice_number')}")
                print(f"  - Amount Due: {billing.get('amount_due')}")
                print(f"  - Due Date: {billing.get('due_date')}")
            else:
                print(f"⚠️  Workflow status is '{status}', expected 'completed'")
                
        elif underwriting.get("decision") == "REFER":
            print(f"⚠️  Still REFER - needs more info:")
            print(f"  Required Fields: {underwriting.get('required_fields')}")
        elif underwriting.get("decision") == "DECLINE":
            print(f"❌ Quote DECLINED after resubmission")
            print(f"  Rationale: {underwriting.get('rationale')}")

if __name__ == "__main__":
    asyncio.run(test_quote_resubmission())
