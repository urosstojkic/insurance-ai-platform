#!/usr/bin/env python3
"""
Insurance AI Platform - Quick Launcher
Starts DevUI with all workflows loaded
"""

import os
import sys
from pathlib import Path

def main():
    """Launch DevUI with all workflows."""
    
    # Ensure we're in the right directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    print("="*80)
    print("INSURANCE AI PLATFORM - LAUNCHER")
    print("="*80)
    print()
    print("Starting DevUI with all workflows...")
    print()
    print("Available workflows:")
    print("  • Frontier Insurance - New Business (Quote to Policy)")
    print("  • Frontier Insurance - Claims Processing (FNOL to Settlement)")
    print("  • Underwriting Workflow (Risk Classification)")
    print("  • Claims Processing (Single Claim)")
    print("  • Batch Claims Processing (Multiple Claims)")
    print()
    print("DevUI will open at: http://localhost:8080")
    print()
    print("="*80)
    print()
    
    # Import and run devui
    try:
        from agent_framework.devui import serve
        
        # Scan current directory for all workflows
        serve(port=8080, auto_open=True)
        
    except ImportError:
        print("ERROR: Agent Framework not installed!")
        print()
        print("Please install dependencies:")
        print("  pip install -r requirements.txt")
        print()
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nShutting down DevUI...")
        sys.exit(0)
    except Exception as e:
        print(f"\nERROR: {e}")
        print()
        print("Please check:")
        print("  1. .env file exists with Azure OpenAI credentials")
        print("  2. Python dependencies installed: pip install -r requirements.txt")
        print("  3. Port 8080 is not already in use")
        print()
        sys.exit(1)

if __name__ == "__main__":
    main()
