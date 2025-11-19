"""
Deploy agents and workflows to Microsoft AI Foundry.

This script registers all agent configurations and workflow definitions
as persistent, discoverable resources in AI Foundry.
"""

import asyncio
import os
import sys
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()


class AIFoundryDeployer:
    """Deploy insurance agents and workflows to AI Foundry."""
    
    def __init__(
        self,
        project_endpoint: str = None
    ):
        """
        Initialize AI Foundry deployer.
        
        Args:
            project_endpoint: AI Foundry project endpoint URL
        """
        self.project_endpoint = project_endpoint or os.getenv("AI_FOUNDRY_PROJECT_ENDPOINT")
        
        if not self.project_endpoint:
            raise ValueError(
                "AI_FOUNDRY_PROJECT_ENDPOINT must be set. "
                "Get this from Azure AI Foundry Studio > Project > Overview"
            )
        
        # Initialize AI Project client with DefaultAzureCredential
        # This uses your Azure CLI login (az login)
        from azure.identity import DefaultAzureCredential
        
        print(f"🔐 Authenticating with Azure using DefaultAzureCredential...")
        print(f"📍 Project endpoint: {self.project_endpoint}")
        
        self.client = AIProjectClient(
            endpoint=self.project_endpoint,
            credential=DefaultAzureCredential()
        )
    
    def load_agent_config(self, agent_path: Path) -> Dict[str, Any]:
        """Load agent configuration from YAML file."""
        config_file = agent_path / "agent.yaml"
        if not config_file.exists():
            raise FileNotFoundError(f"Agent config not found: {config_file}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def load_workflow_config(self, workflow_path: Path) -> Dict[str, Any]:
        """Load workflow configuration from YAML file."""
        config_file = workflow_path / "workflow.yaml"
        if not config_file.exists():
            raise FileNotFoundError(f"Workflow config not found: {config_file}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def find_existing_agent(self, agent_name: str) -> Optional[str]:
        """
        Find existing agent by name in AI Foundry.
        
        Args:
            agent_name: Name of the agent to find
            
        Returns:
            Agent ID if found, None otherwise
        """
        try:
            agents = self.client.agents.list_agents()
            for agent in agents:
                if getattr(agent, 'name', None) == agent_name:
                    return agent.id
            return None
        except Exception:
            return None
    
    async def deploy_agent(self, agent_config: Dict[str, Any], update_existing: bool = True) -> str:
        """
        Deploy an agent to AI Foundry.
        
        Args:
            agent_config: Agent configuration dictionary
            update_existing: If True, update existing agent instead of creating duplicate
            
        Returns:
            Agent ID in AI Foundry
        """
        agent_name = agent_config['name']
        print(f"Deploying agent: {agent_name} v{agent_config['version']}")
        
        try:
            # Check if agent already exists
            existing_agent_id = self.find_existing_agent(agent_name)
            
            if existing_agent_id and update_existing:
                print(f"  ℹ Agent already exists: {existing_agent_id}")
                # Delete old version
                try:
                    self.client.agents.delete_agent(existing_agent_id)
                    print(f"  🗑 Deleted old version")
                except Exception as e:
                    print(f"  ⚠ Could not delete old version: {str(e)}")
            
            # Create agent in AI Foundry
            agent = self.client.agents.create_agent(
                model=agent_config['model']['deployment'],
                name=agent_config['name'],
                instructions=agent_config['instructions'],
                headers={
                    "x-ms-agent-version": agent_config['version'],
                    "x-ms-agent-category": agent_config['metadata']['category'],
                    "x-ms-agent-tags": ",".join(agent_config['metadata']['tags'])
                }
            )
            
            print(f"  ✓ Agent deployed: {agent.id}")
            print(f"    Name: {agent_config['name']}")
            print(f"    Version: {agent_config['version']}")
            print(f"    Category: {agent_config['metadata']['category']}")
            
            return agent.id
            
        except Exception as e:
            print(f"  ✗ Error deploying agent {agent_config['name']}: {str(e)}")
            raise
    
    async def deploy_workflow(self, workflow_config: Dict[str, Any]) -> str:
        """
        Validate and prepare workflow for AI Foundry.
        
        NOTE: As of November 2024, workflows are imported into the Foundry Workflows UI
        visual builder at https://ai.azure.com. This method validates the YAML structure
        and provides instructions for importing.
        
        The Foundry Workflows UI supports:
        - Visual workflow builder with YAML backing
        - Import/Export of YAML workflows
        - Node types: Agent (invoke agent), Logic (If/Else, Go To, ForEach),
          Data Transformation (Set Variable, Parse Value), Basic chat
        - Power Fx expressions for data manipulation
        - Versioning (each save creates immutable version)
        - Deployed agents available via "Invoke agent" nodes
        
        Args:
            workflow_config: Workflow configuration dictionary
            
        Returns:
            Workflow ID (validation successful)
        """
        print(f"Validating workflow: {workflow_config['name']} v{workflow_config['version']}")
        
        try:
            # Extract agents list - support both 'agents' and 'agents_used' keys
            agents = workflow_config.get('agents') or workflow_config.get('agents_used', [])
            
            # Extract steps - support both 'workflow_steps' and 'workflow.steps' keys
            steps = workflow_config.get('workflow_steps') or workflow_config.get('workflow', {}).get('steps', [])
            
            workflow_def = {
                "name": workflow_config['name'],
                "version": workflow_config['version'],
                "description": workflow_config['description'],
                "agents": agents,
                "steps": steps,
                "metadata": workflow_config['metadata']
            }
            
            # Validate workflow structure
            if not agents:
                print(f"  ⚠ Warning: No agents defined in workflow")
            if not steps:
                print(f"  ⚠ Warning: No steps defined in workflow")
            
            workflow_id = f"{workflow_config['name']}-{workflow_config['version']}"
            
            print(f"  ✓ Workflow validated: {workflow_id}")
            print(f"    Name: {workflow_config['name']}")
            print(f"    Version: {workflow_config['version']}")
            print(f"    Agents: {len(agents)}")
            print(f"    Steps: {len(steps)}")
            print(f"    📝 To import into Foundry Workflows UI:")
            print(f"       1. Go to https://ai.azure.com → Build → Create new workflow")
            print(f"       2. Toggle to YAML view")
            print(f"       3. Copy/paste content from ai_foundry/workflows/{workflow_config['name'].replace('frontier-', '')}/workflow.yaml")
            print(f"       4. Toggle back to Visualizer to see graphical view")
            print(f"       5. Click Save to create version 1")
            
            return workflow_id
            
        except Exception as e:
            print(f"  ✗ Error validating workflow {workflow_config['name']}: {str(e)}")
            print(f"  Debug: Available keys: {list(workflow_config.keys())}")
            raise
    
    async def deploy_all(self) -> Dict[str, List[str]]:
        """
        Deploy all agents and workflows from ai_foundry directory.
        
        Returns:
            Dictionary with deployed agent IDs and workflow IDs
        """
        ai_foundry_path = Path(__file__).parent.parent
        agents_path = ai_foundry_path / "agents"
        workflows_path = ai_foundry_path / "workflows"
        
        deployed = {
            "agents": [],
            "workflows": []
        }
        
        print("\n" + "="*80)
        print("AI FOUNDRY DEPLOYMENT")
        print("="*80 + "\n")
        
        # Deploy agents
        print("📦 Deploying Agents...")
        print("-"*80)
        
        for agent_dir in agents_path.iterdir():
            if agent_dir.is_dir() and (agent_dir / "agent.yaml").exists():
                try:
                    agent_config = self.load_agent_config(agent_dir)
                    agent_id = await self.deploy_agent(agent_config)
                    deployed["agents"].append(agent_id)
                except Exception as e:
                    print(f"  ⚠ Skipping {agent_dir.name}: {str(e)}")
        
        print()
        
        # Deploy workflows
        print("🔄 Deploying Workflows...")
        print("-"*80)
        
        for workflow_dir in workflows_path.iterdir():
            if workflow_dir.is_dir() and (workflow_dir / "workflow.yaml").exists():
                try:
                    workflow_config = self.load_workflow_config(workflow_dir)
                    workflow_id = await self.deploy_workflow(workflow_config)
                    deployed["workflows"].append(workflow_id)
                except Exception as e:
                    print(f"  ⚠ Skipping {workflow_dir.name}: {str(e)}")
        
        print()
        print("="*80)
        print("DEPLOYMENT SUMMARY")
        print("="*80)
        print(f"✅ Agents Deployed: {len(deployed['agents'])}")
        print(f"✅ Workflows Validated: {len(deployed['workflows'])}")
        print()
        print("📌 IMPORTANT: Workflow Import Instructions")
        print("-"*80)
        print("Workflows are now imported via the Foundry Workflows UI:")
        print()
        print("1. Access Foundry Workflows UI:")
        print("   https://ai.azure.com → Build → Create new workflow")
        print()
        print("2. Choose workflow type:")
        print("   • Sequential - For claims_processing and new_business")
        print("   • Human in the loop - For approval workflows")
        print("   • Group chat - For dynamic agent routing")
        print()
        print("3. Import YAML workflow:")
        print("   • Toggle to YAML view (top right)")
        print("   • Copy content from ai_foundry/workflows/<workflow-name>/workflow.yaml")
        print("   • Paste into editor")
        print("   • Toggle back to Visualizer")
        print()
        print("4. Your deployed agents are available:")
        for agent_id in deployed['agents'][:3]:  # Show first 3
            print(f"   • frontier-* agents in 'Invoke agent' node dropdown")
            break
        print()
        print("5. Edit visually:")
        print("   • Drag nodes to reorganize")
        print("   • Add Logic nodes (If/Else, Go To, ForEach)")
        print("   • Use Power Fx expressions: {Upper(Local.Var01)}")
        print("   • Each Save creates new immutable version")
        print()
        print("📚 Learn more:")
        print("   https://learn.microsoft.com/azure/ai-foundry/agents/concepts/workflow")
        print()
        
        return deployed


async def main():
    """Main deployment function."""
    try:
        # Check for required environment variables
        required_vars = [
            "AZURE_OPENAI_API_KEY",
            "AZURE_OPENAI_ENDPOINT"
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        if missing_vars:
            print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
            print("\nPlease set these in your .env file:")
            for var in missing_vars:
                print(f"  {var}=<your-value>")
            sys.exit(1)
        
        # Check AI Foundry configuration
        if not os.getenv("AI_FOUNDRY_PROJECT_ENDPOINT"):
            print("⚠ AI Foundry project endpoint not configured.")
            print("\nTo deploy to AI Foundry, add to your .env file:")
            print("  AI_FOUNDRY_PROJECT_ENDPOINT=<your-project-endpoint>")
            print("\nGet this from: https://ai.azure.com > Your Project > Overview")
            print("\nFor now, agent configurations will be validated but not deployed.")
            print()
            return
        
        # Check Azure authentication
        print("\n" + "="*80)
        print("AUTHENTICATING WITH AZURE")
        print("="*80)
        print("\n🔐 Checking Azure CLI authentication...")
        print("   Run 'az login' if you see authentication errors\n")
        
        deployer = AIFoundryDeployer()
        results = await deployer.deploy_all()
        
        print("\n" + "="*80)
        print("✅ Deployment Complete!")
        print("="*80)
        print("\nYour agents are now live in AI Foundry.")
        print("Workflows are ready to import into Foundry Workflows UI.")
        print("\nNext steps:")
        print("  1. Import workflows to Foundry Workflows UI:")
        print("     https://ai.azure.com → Build → Create new workflow → Import YAML")
        print()
        print("  2. Test agents in AI Foundry Studio:")
        print("     https://ai.azure.com → Build → Agents → Select agent → Test")
        print()
        print("  3. Use agents in Workflows UI:")
        print("     Add 'Invoke agent' nodes → Search for frontier-* agents")
        print()
        print("  4. Export to Copilot Studio:")
        print("     python ai_foundry/deployment/setup_connectors.py")
        print()
        print("  5. Deploy M365 Copilot plugins:")
        print("     Package and upload from ai_foundry/connectors/m365/")
        print()
        
    except Exception as e:
        print(f"\n❌ Deployment failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
