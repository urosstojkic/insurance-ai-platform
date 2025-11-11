# Installation Guide - Insurance AI Platform

## Option 1: Install from Agent Framework Repository (Recommended)

Since the agent framework packages are currently in development, install them directly from the parent repository:

```powershell
# Navigate to the agent-framework Python directory
cd c:\Users\urstojki\agent-framework\python

# Install the core packages in editable mode
pip install -e packages/core
pip install -e packages/azure-ai
pip install -e packages/devui

# Verify installation
python -c "import agent_framework; print('Core installed:', agent_framework.__version__)"
python -c "import agent_framework_azure_ai; print('Azure AI installed')"
python -c "import agent_framework_devui; print('DevUI installed')"
```

Then install other dependencies:

```powershell
cd c:\Users\urstojki\insurance-ai-platform
pip install pydantic>=2.0.0 python-dotenv>=1.0.0
```

## Option 2: Install from PyPI (When Available)

If the packages are published to PyPI:

```powershell
cd c:\Users\urstojki\insurance-ai-platform
pip install -r requirements.txt
```

## Verify Your Installation

Run the validation script:

```powershell
cd c:\Users\urstojki\insurance-ai-platform
python test_setup.py
```

You should see all checks pass 

## Troubleshooting

### Issue: "No module named 'agent_framework'"

**Solution**: Install from the agent-framework repository using Option 1 above.

### Issue: "ModuleNotFoundError: No module named 'azure'"

**Solution**: Install Azure dependencies:
```powershell
pip install azure-ai-projects azure-ai-agents azure-identity
```

### Issue: "Could not find a version that satisfies the requirement"

**Solution**: The packages are not yet on PyPI. Use Option 1 (editable install from repo).

---

## Next Steps

After successful installation:

1. Run **test_setup.py** to validate
2. Run **python run.py** to start DevUI
3. Open http://localhost:8080
4. Select a workflow and run it!

See **SETUP_COMPLETE.md** for the full quick start guide.
