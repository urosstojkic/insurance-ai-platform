# Copyright (c) Microsoft. All rights reserved.
"""
Setup validation script for Insurance AI Platform.
Run this to verify your environment is configured correctly before running workflows.
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Verify Python version is 3.10 or higher."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f" Python 3.10+ required, found {version.major}.{version.minor}")
        return False
    print(f" Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_environment_variables():
    """Check if required Azure OpenAI environment variables are set."""
    print("\nChecking environment variables...")
    
    # Load .env file if it exists
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        from dotenv import load_dotenv
        load_dotenv(env_file)
        print(f" Found .env file at {env_file}")
    else:
        print(f"  No .env file found at {env_file}")
    
    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_DEPLOYMENT_NAME",
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask the API key for security
            if "KEY" in var:
                display_value = f"{value[:10]}...{value[-4:]}" if len(value) > 14 else "***"
            else:
                display_value = value
            print(f" {var} = {display_value}")
        else:
            print(f" {var} not set")
            missing.append(var)
    
    if missing:
        print(f"\n  Missing variables: {', '.join(missing)}")
        print("Please create a .env file with these variables (see .env.example)")
        return False
    
    return True


def check_dependencies():
    """Verify required Python packages are installed."""
    print("\nChecking Python dependencies...")
    
    required_packages = [
        ("agent_framework", "agent-framework-core"),
        ("agent_framework_azure_ai", "agent-framework-azure-ai"),
        ("agent_framework_devui", "agent-framework-devui"),
        ("pydantic", "pydantic"),
        ("dotenv", "python-dotenv"),
    ]
    
    missing = []
    for module_name, package_name in required_packages:
        try:
            __import__(module_name)
            print(f" {package_name}")
        except ImportError:
            print(f" {package_name} not found")
            missing.append(package_name)
    
    if missing:
        print(f"\n  Missing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print("  cd c:\\Users\\urstojki\\agent-framework\\python")
        print("  pip install -e packages/core")
        print("  pip install -e packages/azure-ai")
        print("  pip install -e packages/devui")
        print("  pip install pydantic python-dotenv")
        return False
    
    return True


def check_workflow_files():
    """Verify all workflow files exist."""
    print("\nChecking workflow files...")
    
    workflows = {
        "Frontier Insurance - New Business": "frontier_insurance/workflow_newbusiness.py",
        "Frontier Insurance - Claims": "frontier_insurance/workflow_claims.py",
        "Underwriting": "underwriting/workflow.py",
        "Claims Single": "claims_single/workflow_claims.py",
        "Claims Batch": "claims_batch/workflow_batch_full.py",
    }
    
    project_root = Path(__file__).parent
    all_exist = True
    
    for name, path in workflows.items():
        full_path = project_root / path
        if full_path.exists():
            print(f" {name}: {path}")
        else:
            print(f" {name}: {path} NOT FOUND")
            all_exist = False
    
    return all_exist


def check_data_files():
    """Verify CSV database files exist."""
    print("\nChecking data files...")
    
    data_files = [
        "frontier_insurance/data/customers.csv",
        "frontier_insurance/data/policies.csv",
        "frontier_insurance/data/claims.csv",
    ]
    
    project_root = Path(__file__).parent
    all_exist = True
    
    for path in data_files:
        full_path = project_root / path
        if full_path.exists():
            # Count lines (including header)
            with open(full_path, 'r') as f:
                lines = len(f.readlines())
            print(f" {path} ({lines-1} records)")
        else:
            print(f" {path} NOT FOUND")
            all_exist = False
    
    return all_exist


def main():
    """Run all validation checks."""
    print("=" * 60)
    print("Insurance AI Platform - Setup Validation")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Environment Variables", check_environment_variables),
        ("Python Dependencies", check_dependencies),
        ("Workflow Files", check_workflow_files),
        ("Data Files", check_data_files),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n Error during {name} check: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    all_passed = all(results.values())
    for name, passed in results.items():
        status = " PASS" if passed else " FAIL"
        print(f"{status} - {name}")
    
    print("=" * 60)
    
    if all_passed:
        print(" All checks passed! You're ready to run workflows.")
        print("\nNext steps:")
        print("  1. Run DevUI: python run.py")
        print("  2. Open browser: http://localhost:8080")
        print("  3. Select a workflow from the dropdown")
        print("  4. Enter your inputs and click Run")
    else:
        print("  Some checks failed. Please fix the issues above.")
        print("\nRefer to INSTALL.md for setup instructions.")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
