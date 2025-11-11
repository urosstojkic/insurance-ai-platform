# Installation Guide

## System Requirements

- **Operating System**: Windows 10/11, macOS, or Linux
- **Python**: 3.10 or higher
- **Internet**: Required for Azure OpenAI API calls
- **Azure OpenAI**: Active subscription with GPT-4 deployment

## Step-by-Step Installation

### 1. Verify Python Installation

```bash
python --version
# Should show Python 3.10.x or higher
```

If Python is not installed:
- **Windows**: Download from https://python.org
- **macOS**: `brew install python@3.10`
- **Linux**: `sudo apt install python3.10`

### 2. Download the Project

Option A: Clone (if using Git):
```bash
git clone <repository-url>
cd insurance-ai-platform
```

Option B: Download ZIP:
- Extract to `c:\Users\YourName\insurance-ai-platform`

### 3. Create Virtual Environment (Recommended)

```bash
# Navigate to project folder
cd insurance-ai-platform

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Windows CMD:
.\venv\Scripts\activate.bat

# macOS/Linux:
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- `azure-ai-agent-framework` - Core agent orchestration
- `azure-ai-openai` - Azure OpenAI integration
- `pydantic` - Type-safe data models
- `python-dotenv` - Environment variable management

### 5. Configure Azure OpenAI

**Step 5.1: Get Azure OpenAI Credentials**

1. Go to Azure Portal (https://portal.azure.com)
2. Navigate to your Azure OpenAI resource
3. Find:
   - API Key (under "Keys and Endpoint")
   - Endpoint URL
   - Deployment name (usually "gpt-4" or "gpt-4o")

**Step 5.2: Create `.env` file**

```bash
# Copy the example file
cp .env.example .env

# Edit .env with your credentials
# Windows:
notepad .env

# macOS/Linux:
nano .env
```

**Step 5.3: Fill in your credentials**

```env
AZURE_OPENAI_API_KEY=abc123...your-key-here
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-10-21
```

### 6. Verify Installation

Run this test command:

```bash
python -c "from agent_framework import WorkflowBuilder; from agent_framework.azure import AzureOpenAIChatClient; print('✅ Installation successful!')"
```

Expected output: `✅ Installation successful!`

### 7. Test with DevUI

```bash
# Start DevUI
devui . --port 8080
```

Expected output:
```
Agent Framework DevUI
==================================================
Entities directory: C:\Users\...\insurance-ai-platform
Server URL: http://127.0.0.1:8080
UI enabled: Yes
==================================================
```

Open http://localhost:8080 in your browser. You should see all workflows in the dropdown.

## Troubleshooting

### Issue: "python: command not found"

**Solution**: Python not in PATH
- Windows: Reinstall Python, check "Add to PATH"
- macOS/Linux: Use `python3` instead of `python`

### Issue: "pip: command not found"

**Solution**: 
```bash
python -m ensurepip --upgrade
python -m pip install --upgrade pip
```

### Issue: "ModuleNotFoundError: No module named 'agent_framework'"

**Solution**: Install dependencies again
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If still failing:
```bash
pip install azure-ai-agent-framework --force-reinstall
```

### Issue: "Azure OpenAI authentication failed"

**Solutions**:
1. Check `.env` file exists in project root
2. Verify API key is correct (no extra spaces/quotes)
3. Ensure endpoint URL is complete
4. Test API key in Azure Portal

### Issue: "DevUI not found"

**Solution**: DevUI is part of agent-framework
```bash
pip install azure-ai-agent-framework --upgrade
```

### Issue: Port 8080 already in use

**Solution**: Use different port
```bash
devui . --port 8090
```

### Issue: Workflows not appearing in DevUI

**Solutions**:
1. Ensure you're running `devui .` from project root
2. Check workflow files have no syntax errors:
   ```bash
   python -m py_compile frontier_insurance/workflow_newbusiness.py
   ```
3. Look at DevUI console output for errors

## Platform-Specific Notes

### Windows

- Use PowerShell (recommended) or Command Prompt
- Virtual environment activation: `.\venv\Scripts\Activate.ps1`
- If PowerShell execution policy blocks: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### macOS

- May need to use `python3` and `pip3`
- Virtual environment activation: `source venv/bin/activate`
- Install OpenSSL if SSL errors: `brew install openssl`

### Linux

- May need `python3-venv` package: `sudo apt install python3-venv`
- Virtual environment activation: `source venv/bin/activate`

## Next Steps

After successful installation:
1. Read [USAGE.md](USAGE.md) for workflow instructions
2. Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
3. Try the Quick Start examples in main README.md

## Getting Help

- Check error messages carefully
- Review `.env` file configuration
- Ensure all dependencies installed: `pip list | grep agent-framework`
- Test Azure OpenAI connection separately
- Check Python version: `python --version`

---

**Installation complete!** Proceed to [USAGE.md](USAGE.md) to run your first workflow.
