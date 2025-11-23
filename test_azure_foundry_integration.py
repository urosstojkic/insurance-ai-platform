#!/usr/bin/env python3
"""Test script for Azure AI Foundry integration.

This script tests that the Azure API can successfully call AI Foundry agents.
Run this before deploying to Azure to validate local setup.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from azure.identity import AzureCliCredential, AzureDeveloperCliCredential, ChainedTokenCredential

# Load environment
load_dotenv()

# Import our modules
from src.api.foundry_client import FoundryAgentClient
from src.api.foundry_agents import claims_intake_foundry


async def test_foundry_integration():
    """Test AI Foundry integration."""
    
    print("="*80)
    print("AI FOUNDRY INTEGRATION TEST")
    print("="*80)
    print()
    
    # Check environment
    print("1. Checking environment configuration...")
    ai_foundry_url = os.getenv("AI_FOUNDRY_BASE_URL")
    if not ai_foundry_url:
        print("❌ ERROR: AI_FOUNDRY_BASE_URL not set in .env")
        print("   Add: AI_FOUNDRY_BASE_URL=https://your-project.services.ai.azure.com/api/projects/your-project")
        return False
    
    print(f"✅ AI_FOUNDRY_BASE_URL: {ai_foundry_url[:50]}...")
    print()
    
    # Check authentication
    print("2. Checking Azure AD authentication...")
    try:
        credential = ChainedTokenCredential(
            AzureCliCredential(),
            AzureDeveloperCliCredential()
        )
        token = credential.get_token("https://ai.azure.com/.default")
        print("✅ Azure AD authentication successful")
        print(f"   Token expires: {token.expires_on}")
    except Exception as e:
        print(f"❌ ERROR: Authentication failed: {str(e)}")
        print("   Run: az login")
        return False
    print()
    
    # Test agent call
    print("3. Testing AI Foundry agent call...")
    try:
        foundry_client = FoundryAgentClient(ai_foundry_url, credential)
        
        test_fnol = """FIRST NOTICE OF LOSS (FNOL)

Policy Number: TEST-001
Customer: Test User
Description: Minor test claim for integration validation
Date of Loss: 2024-11-23
"""
        
        print("   Calling frontier-claims-intake agent...")
        result = await claims_intake_foundry(test_fnol, foundry_client)
        
        print("✅ Agent call successful!")
        print(f"   Claim Number: {result.claim_number}")
        print(f"   Claim Type: {result.claim_type}")
        print(f"   Severity: {result.severity}")
        print(f"   Valid: {result.is_valid}")
    except Exception as e:
        print(f"❌ ERROR: Agent call failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    print()
    
    # Test Cosmos DB connection (optional)
    print("4. Testing Cosmos DB connection (optional)...")
    try:
        from src.api.cosmos_client import get_cosmos_client
        cosmos = get_cosmos_client()
        print("✅ Cosmos DB client initialized")
        print("   Note: Actual read/write not tested (would require valid data)")
    except Exception as e:
        print(f"⚠️  WARNING: Cosmos DB client failed: {str(e)}")
        print("   This is OK if you haven't deployed Cosmos DB yet")
    print()
    
    # Summary
    print("="*80)
    print("INTEGRATION TEST COMPLETE")
    print("="*80)
    print()
    print("✅ AI Foundry integration is working correctly!")
    print()
    print("Next steps:")
    print("1. Test full workflows: python workflow_frontier_claims_foundry.py")
    print("2. Test API locally: python src/api/app.py")
    print("3. Deploy to Azure with updated Bicep templates")
    print()
    
    return True


if __name__ == "__main__":
    success = asyncio.run(test_foundry_integration())
    sys.exit(0 if success else 1)
