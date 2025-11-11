# Copyright (c) Microsoft. All rights reserved.
"""
Frontier Insurance - New Business Workflow
Wrapper to make it discoverable by DevUI in root folder
"""

import sys
from pathlib import Path

# Add frontier_insurance to path
sys.path.insert(0, str(Path(__file__).parent / "frontier_insurance"))

# Import and re-export the workflow
from workflow_newbusiness import workflow, main

if __name__ == "__main__":
    main()
