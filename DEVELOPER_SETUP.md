# Developer Setup Guide

This guide helps you set up the development environment for the Insurance AI Platform.

## 🚀 Setup Instructions

```powershell
# 1. Clone the repository
git clone https://github.com/urstojki_microsoft/insurance-ai-platform.git
cd insurance-ai-platform

# 2. Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies from PyPI
pip install -r requirements.txt

# 4. Set up environment variables
Copy-Item .env.example .env
# Edit .env with your Azure credentials

# 5. Run workflows locally
cd frontier_insurance
devui . --port 8097
```

## � Dependency Management

## � Working with Dependencies

### View Installed Packages

```powershell
# See all installed packages
pip list

# Check agent-framework versions
pip list | Select-String "agent-framework"
```

### Update Dependencies

```powershell
# Activate virtual environment (if not already active)
.\venv\Scripts\Activate.ps1

# Check for outdated packages
pip list --outdated

# Update specific packages
pip install --upgrade agent-framework-core agent-framework-devui

# Update all packages (use with caution)
pip install --upgrade -r requirements.txt

# Always test after updating
cd frontier_insurance
devui . --port 8097
```

## 💡 Best Practices

1. **Always use the virtual environment** - Keeps dependencies isolated from system Python
2. **Activate venv in each new terminal** - Run `.\venv\Scripts\Activate.ps1` 
3. **Update dependencies monthly** - Keep packages current for security and features
4. **Test after updates** - Run workflows to ensure compatibility
5. **Check `.env` into source control** - Use `.env.example` as a template, never commit actual credentials

### Check Installed Versions

```powershell
# View all agent-framework packages
pip list | Select-String "agent-framework"
```

### Common Issues

#### Issue: Module import errors

**Problem:** Module import errors or missing packages

**Solution:**
```powershell
# Ensure venv is activated (you should see "(venv)" in prompt)
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### DevUI Issues

**Problem:** DevUI won't start

**Problem:** DevUI won't start

**Solution:**
```powershell
# Check if port is already in use
netstat -ano | findstr :8097

# Kill process if needed (replace PID with actual process ID)
Stop-Process -Id <PID>

# Or use a different port
devui . --port 8098
```

### Azure OpenAI Issues

**Problem:** Authentication errors or API failures

**Problem:** Authentication errors or API failures

**Solution:**
```powershell
# Verify .env file exists and has correct values
Get-Content .env

# Ensure all required variables are set:
# - AZURE_OPENAI_API_KEY
# - AZURE_OPENAI_CHAT_DEPLOYMENT_NAME
# - AZURE_OPENAI_ENDPOINT
# - AZURE_OPENAI_API_VERSION

# Test the endpoint
Invoke-RestMethod -Uri "$env:AZURE_OPENAI_ENDPOINT/openai/deployments?api-version=2023-05-15" `
  -Headers @{"api-key"=$env:AZURE_OPENAI_API_KEY}
```

## 📚 Next Steps

Once you're set up:

1. **Explore the workflows** - Check out [frontier_insurance/](frontier_insurance/) for the main workflows
2. **Read the architecture** - See [frontier_insurance/ARCHITECTURE.md](frontier_insurance/ARCHITECTURE.md) for system design
3. **Try the API** - Review [frontier_insurance/QUICKSTART.md](frontier_insurance/QUICKSTART.md) for API usage
4. **Understand the agents** - Look at individual agent implementations in workflow files

## 🎯 Daily Workflow

```powershell
# 1. Navigate to project
cd C:\path\to\insurance-ai-platform

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Pull latest changes (if working with a team)
git pull

# 4. Start working on workflows
cd frontier_insurance
devui . --port 8097
```

## 🆘 Getting Help

If you're stuck:

1. ✅ Check the [Troubleshooting](#-troubleshooting) section above
2. ✅ Verify your Python and package versions with `pip list`
3. ✅ Ensure your `.env` file has valid Azure credentials  
4. ✅ Review error messages and logs carefully
5. ✅ Search the codebase for similar patterns or examples

## 📚 Additional Resources

- **[README.md](README.md)** - Project overview and features
- **[frontier_insurance/QUICKSTART.md](frontier_insurance/QUICKSTART.md)** - Azure deployment and API testing
- **[frontier_insurance/ARCHITECTURE.md](frontier_insurance/ARCHITECTURE.md)** - Detailed system design
- **[requirements.txt](requirements.txt)** - Complete dependency list

---

**Last Updated:** November 20, 2025  
**Audience:** Developers building insurance AI workflows  
**Prerequisites:** Python 3.10+, Azure OpenAI access
