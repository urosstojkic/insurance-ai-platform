"""
Sync agent configurations FROM AI Foundry back TO local YAML files.

This script enables bi-directional sync:
- Exports agent configurations from AI Foundry
- Updates local YAML files with changes made in AI Foundry Studio
- Detects drift between local and remote configurations
- Prompts for conflict resolution

Usage:
    python ai_foundry/deployment/sync_from_foundry.py
    python ai_foundry/deployment/sync_from_foundry.py --dry-run
    python ai_foundry/deployment/sync_from_foundry.py --agent frontier-claims-intake
"""

import argparse
import os
import sys
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()


class AIFoundrySyncManager:
    """Sync agent configurations from AI Foundry to local YAML files."""
    
    def __init__(self, project_endpoint: str = None):
        """
        Initialize sync manager.
        
        Args:
            project_endpoint: AI Foundry project endpoint URL
        """
        self.project_endpoint = project_endpoint or os.getenv("AI_FOUNDRY_PROJECT_ENDPOINT")
        
        if not self.project_endpoint:
            raise ValueError(
                "AI_FOUNDRY_PROJECT_ENDPOINT must be set. "
                "Get this from Azure AI Foundry Studio > Project > Overview"
            )
        
        print(f"🔐 Authenticating with Azure using DefaultAzureCredential...")
        print(f"📍 Project endpoint: {self.project_endpoint}")
        
        self.client = AIProjectClient(
            endpoint=self.project_endpoint,
            credential=DefaultAzureCredential()
        )
        
        self.agents_dir = Path(__file__).parent.parent / "agents"
        self.backup_dir = Path(__file__).parent.parent / "backups" / datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def list_remote_agents(self) -> List[Dict[str, Any]]:
        """List all agents deployed in AI Foundry."""
        print("\n📋 Fetching agents from AI Foundry...")
        
        try:
            agents = self.client.agents.list_agents()
            agent_list = []
            
            for agent in agents:
                agent_info = {
                    "id": agent.id,
                    "name": getattr(agent, 'name', 'unknown'),
                    "model": getattr(agent, 'model', 'unknown'),
                    "instructions": getattr(agent, 'instructions', ''),
                    "tools": getattr(agent, 'tools', []),
                    "metadata": getattr(agent, 'metadata', {}),
                }
                agent_list.append(agent_info)
                print(f"  • {agent_info['name']} ({agent_info['id']})")
            
            return agent_list
        
        except Exception as e:
            print(f"❌ Error listing agents: {str(e)}")
            return []
    
    def get_remote_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed agent configuration from AI Foundry."""
        try:
            agent = self.client.agents.get_agent(agent_id)
            
            return {
                "id": agent.id,
                "name": getattr(agent, 'name', 'unknown'),
                "model": getattr(agent, 'model', 'unknown'),
                "instructions": getattr(agent, 'instructions', ''),
                "tools": getattr(agent, 'tools', []),
                "metadata": getattr(agent, 'metadata', {}),
                "created_at": getattr(agent, 'created_at', None),
                "updated_at": getattr(agent, 'updated_at', None),
            }
        
        except Exception as e:
            print(f"❌ Error fetching agent {agent_id}: {str(e)}")
            return None
    
    def load_local_agent_config(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Load local YAML configuration for an agent."""
        # Map AI Foundry agent name to local directory
        # frontier-claims-intake -> claims_intake
        local_name = agent_name.replace("frontier-", "").replace("-", "_")
        config_path = self.agents_dir / local_name / "agent.yaml"
        
        if not config_path.exists():
            return None
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"❌ Error loading {config_path}: {str(e)}")
            return None
    
    def detect_drift(
        self, 
        local_config: Dict[str, Any], 
        remote_agent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Detect differences between local and remote configurations.
        
        Returns:
            Dictionary with drift details
        """
        drift = {
            "has_drift": False,
            "differences": []
        }
        
        # Compare instructions
        local_instructions = local_config.get('instructions', '').strip()
        remote_instructions = remote_agent.get('instructions', '').strip()
        
        if local_instructions != remote_instructions:
            drift["has_drift"] = True
            drift["differences"].append({
                "field": "instructions",
                "local": local_instructions[:100] + "..." if len(local_instructions) > 100 else local_instructions,
                "remote": remote_instructions[:100] + "..." if len(remote_instructions) > 100 else remote_instructions
            })
        
        # Compare model
        local_model = local_config.get('model', {}).get('deployment', '')
        remote_model = remote_agent.get('model', '')
        
        if local_model != remote_model:
            drift["has_drift"] = True
            drift["differences"].append({
                "field": "model",
                "local": local_model,
                "remote": remote_model
            })
        
        # Compare metadata
        local_metadata = local_config.get('metadata', {})
        remote_metadata = remote_agent.get('metadata', {})
        
        if local_metadata != remote_metadata:
            drift["has_drift"] = True
            drift["differences"].append({
                "field": "metadata",
                "local": local_metadata,
                "remote": remote_metadata
            })
        
        return drift
    
    def backup_local_config(self, agent_name: str) -> Optional[Path]:
        """Create backup of local configuration before updating."""
        local_name = agent_name.replace("frontier-", "").replace("-", "_")
        config_path = self.agents_dir / local_name / "agent.yaml"
        
        if not config_path.exists():
            return None
        
        # Create backup directory
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        backup_path = self.backup_dir / f"{local_name}_agent.yaml"
        
        try:
            import shutil
            shutil.copy2(config_path, backup_path)
            return backup_path
        except Exception as e:
            print(f"⚠ Warning: Could not create backup: {str(e)}")
            return None
    
    def update_local_config(
        self, 
        agent_name: str, 
        remote_agent: Dict[str, Any],
        dry_run: bool = False
    ) -> bool:
        """
        Update local YAML configuration with remote changes.
        
        Args:
            agent_name: Name of the agent (e.g., frontier-claims-intake)
            remote_agent: Remote agent configuration from AI Foundry
            dry_run: If True, don't actually write changes
            
        Returns:
            True if successful, False otherwise
        """
        local_name = agent_name.replace("frontier-", "").replace("-", "_")
        config_path = self.agents_dir / local_name / "agent.yaml"
        
        if not config_path.exists():
            print(f"⚠ Local config not found: {config_path}")
            return False
        
        # Load existing config
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                local_config = yaml.safe_load(f)
        except Exception as e:
            print(f"❌ Error reading {config_path}: {str(e)}")
            return False
        
        # Update fields that might have changed in AI Foundry
        local_config['instructions'] = remote_agent.get('instructions', '')
        
        if remote_agent.get('model'):
            if 'model' not in local_config:
                local_config['model'] = {}
            local_config['model']['deployment'] = remote_agent['model']
        
        if remote_agent.get('metadata'):
            local_config['metadata'].update(remote_agent['metadata'])
        
        # Add sync metadata
        if 'sync' not in local_config:
            local_config['sync'] = {}
        
        local_config['sync']['last_synced'] = datetime.now().isoformat()
        local_config['sync']['synced_from'] = 'ai_foundry'
        local_config['sync']['remote_agent_id'] = remote_agent.get('id')
        
        if dry_run:
            print(f"  [DRY RUN] Would update: {config_path}")
            return True
        
        # Create backup
        backup_path = self.backup_local_config(agent_name)
        if backup_path:
            print(f"  💾 Backup created: {backup_path}")
        
        # Write updated config
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.safe_dump(
                    local_config, 
                    f, 
                    default_flow_style=False, 
                    sort_keys=False,
                    allow_unicode=True
                )
            print(f"  ✓ Updated: {config_path}")
            return True
        
        except Exception as e:
            print(f"  ❌ Error writing {config_path}: {str(e)}")
            return False
    
    def sync_all(self, dry_run: bool = False, force: bool = False) -> Dict[str, Any]:
        """
        Sync all agents from AI Foundry to local configs.
        
        Args:
            dry_run: If True, show what would change without making changes
            force: If True, update without prompting for confirmation
            
        Returns:
            Summary of sync operation
        """
        summary = {
            "total_remote": 0,
            "synced": 0,
            "skipped": 0,
            "errors": 0,
            "drift_detected": []
        }
        
        # Get all remote agents
        remote_agents = self.list_remote_agents()
        summary["total_remote"] = len(remote_agents)
        
        if not remote_agents:
            print("\n⚠ No agents found in AI Foundry")
            return summary
        
        print(f"\n📊 Found {len(remote_agents)} agents in AI Foundry")
        print("="*80)
        
        for remote_agent in remote_agents:
            agent_name = remote_agent['name']
            print(f"\n🔍 Checking: {agent_name}")
            
            # Load local config
            local_config = self.load_local_agent_config(agent_name)
            
            if not local_config:
                print(f"  ⚠ No local config found - skipping")
                summary["skipped"] += 1
                continue
            
            # Get full remote agent details
            remote_details = self.get_remote_agent(remote_agent['id'])
            
            if not remote_details:
                print(f"  ❌ Could not fetch remote details")
                summary["errors"] += 1
                continue
            
            # Detect drift
            drift = self.detect_drift(local_config, remote_details)
            
            if not drift["has_drift"]:
                print(f"  ✓ No changes detected - in sync")
                summary["skipped"] += 1
                continue
            
            # Drift detected
            print(f"  🔀 Drift detected:")
            for diff in drift["differences"]:
                print(f"     • {diff['field']}:")
                print(f"       Local:  {diff['local']}")
                print(f"       Remote: {diff['remote']}")
            
            summary["drift_detected"].append(agent_name)
            
            # Prompt for update (unless force mode)
            if not force and not dry_run:
                response = input(f"\n  Update local config with remote changes? [y/N]: ")
                if response.lower() != 'y':
                    print(f"  ⊘ Skipped by user")
                    summary["skipped"] += 1
                    continue
            
            # Update local config
            if self.update_local_config(agent_name, remote_details, dry_run):
                summary["synced"] += 1
            else:
                summary["errors"] += 1
        
        return summary
    
    def sync_agent(self, agent_name: str, dry_run: bool = False) -> bool:
        """
        Sync a specific agent from AI Foundry to local config.
        
        Args:
            agent_name: Name of agent to sync (e.g., frontier-claims-intake)
            dry_run: If True, show what would change without making changes
            
        Returns:
            True if successful, False otherwise
        """
        print(f"\n🔍 Syncing agent: {agent_name}")
        print("="*80)
        
        # Get all remote agents to find the one we want
        remote_agents = self.list_remote_agents()
        
        target_agent = None
        for agent in remote_agents:
            if agent['name'] == agent_name:
                target_agent = agent
                break
        
        if not target_agent:
            print(f"❌ Agent not found in AI Foundry: {agent_name}")
            return False
        
        # Load local config
        local_config = self.load_local_agent_config(agent_name)
        
        if not local_config:
            print(f"❌ Local config not found for: {agent_name}")
            return False
        
        # Get full remote details
        remote_details = self.get_remote_agent(target_agent['id'])
        
        if not remote_details:
            print(f"❌ Could not fetch remote details")
            return False
        
        # Detect drift
        drift = self.detect_drift(local_config, remote_details)
        
        if not drift["has_drift"]:
            print(f"✓ No changes detected - already in sync")
            return True
        
        # Show drift
        print(f"\n🔀 Drift detected:")
        for diff in drift["differences"]:
            print(f"  • {diff['field']}:")
            print(f"    Local:  {diff['local']}")
            print(f"    Remote: {diff['remote']}")
        
        # Update
        return self.update_local_config(agent_name, remote_details, dry_run)


def main():
    """Main sync function."""
    parser = argparse.ArgumentParser(
        description="Sync agent configurations from AI Foundry to local YAML files"
    )
    parser.add_argument(
        "--agent",
        type=str,
        help="Sync specific agent (e.g., frontier-claims-intake)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without making changes"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Update all without prompting for confirmation"
    )
    
    args = parser.parse_args()
    
    try:
        # Check for required environment variables
        if not os.getenv("AI_FOUNDRY_PROJECT_ENDPOINT"):
            print("❌ AI_FOUNDRY_PROJECT_ENDPOINT not configured.")
            print("\nAdd to your .env file:")
            print("  AI_FOUNDRY_PROJECT_ENDPOINT=<your-project-endpoint>")
            sys.exit(1)
        
        print("\n" + "="*80)
        print("AI FOUNDRY → LOCAL SYNC")
        print("="*80)
        
        if args.dry_run:
            print("\n🔍 DRY RUN MODE - No changes will be made")
        
        sync_manager = AIFoundrySyncManager()
        
        if args.agent:
            # Sync specific agent
            success = sync_manager.sync_agent(args.agent, args.dry_run)
            sys.exit(0 if success else 1)
        else:
            # Sync all agents
            summary = sync_manager.sync_all(args.dry_run, args.force)
            
            print("\n" + "="*80)
            print("SYNC SUMMARY")
            print("="*80)
            print(f"Total agents in AI Foundry: {summary['total_remote']}")
            print(f"✓ Synced: {summary['synced']}")
            print(f"⊘ Skipped: {summary['skipped']}")
            print(f"❌ Errors: {summary['errors']}")
            
            if summary['drift_detected']:
                print(f"\n🔀 Drift detected in:")
                for agent in summary['drift_detected']:
                    print(f"  • {agent}")
            
            print("\n" + "="*80)
            
            if args.dry_run:
                print("\n💡 Run without --dry-run to apply changes")
            
            print()
    
    except Exception as e:
        print(f"\n❌ Sync failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
