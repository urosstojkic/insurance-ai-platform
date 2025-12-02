"""Test REFER decision handling via API."""
import asyncio
import httpx
import json

async def test_refer_decision():
    """Test quote with missing credit_score - should return REFER."""
    
    # Test data with missing credit_score
    quote_data = {
        "customer_info": {
            "name": "John Doe",
            "age": 35,
            "email": "john@example.com"
            # credit_score intentionally missing
        },
        "policy_type": "auto",
        "coverage_type": "comprehensive",
        "coverage_amount": 50000
    }
    
    print("=" * 80)
    print("TEST: Quote with Missing Credit Score (Should Return REFER)")
    print("=" * 80)
    print(f"\nRequest Data:\n{json.dumps(quote_data, indent=2)}")
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            "http://localhost:8000/api/quotes/generate",
            json=quote_data
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nResponse:\n{json.dumps(result, indent=2)}")
            
            # Check for REFER decision
            # Status can be at top level or nested in result
            status = result.get("result", {}).get("status") or result.get("status")
            underwriting = result.get("result", {}).get("underwriting", {}) or result.get("underwriting", {})
            decision = underwriting.get("decision")
            
            print("\n" + "=" * 80)
            print("RESULTS:")
            print("=" * 80)
            print(f"Workflow Status: {status}")
            print(f"Underwriting Decision: {decision}")
            
            if decision == "REFER":
                print(f"✅ REFER decision detected!")
                print(f"Additional Info Required: {underwriting.get('additional_info_required')}")
                print(f"Required Fields: {underwriting.get('required_fields')}")
                print(f"Field Descriptions: {json.dumps(underwriting.get('field_descriptions', {}), indent=2)}")
            elif decision == "APPROVE":
                print(f"⚠️  Expected REFER but got APPROVE")
            elif decision == "DECLINE":
                print(f"⚠️  Expected REFER but got DECLINE")
            
            if status == "pending_additional_info":
                print(f"✅ Workflow correctly stopped at REFER!")
            else:
                print(f"⚠️  Workflow status is '{status}', expected 'pending_additional_info'")
                
        else:
            print(f"\n❌ Error: {response.text}")

if __name__ == "__main__":
    asyncio.run(test_refer_decision())
