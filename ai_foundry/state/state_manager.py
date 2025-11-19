"""
State Management for Persistent Agents and Workflows.

This module provides state persistence and checkpoint management for AI agents
and workflows, enabling them to be discoverable and reusable in AI Foundry.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

from azure.cosmos import CosmosClient
from azure.identity import DefaultAzureCredential
from pydantic import BaseModel


class AgentState(BaseModel):
    """Agent execution state."""
    agent_id: str
    agent_name: str
    execution_id: str
    status: str  # pending, running, completed, failed
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: str
    completed_at: Optional[str] = None
    duration_ms: Optional[int] = None
    metadata: Dict[str, Any] = {}


class WorkflowState(BaseModel):
    """Workflow execution state."""
    workflow_id: str
    workflow_name: str
    execution_id: str
    status: str  # pending, running, completed, failed, paused
    current_step: int
    total_steps: int
    steps: List[AgentState]
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]] = None
    started_at: str
    completed_at: Optional[str] = None
    checkpoints: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}


class StateManager:
    """
    Manages state persistence for agents and workflows.
    
    Supports multiple storage backends:
    - Cosmos DB (production)
    - Local JSON files (development)
    - AI Foundry managed state (future)
    """
    
    def __init__(
        self,
        storage_type: str = "cosmos_db",
        cosmos_account: Optional[str] = None,
        cosmos_database: Optional[str] = None,
        local_path: Optional[Path] = None
    ):
        """
        Initialize state manager.
        
        Args:
            storage_type: 'cosmos_db' or 'local'
            cosmos_account: Cosmos DB account name
            cosmos_database: Cosmos DB database name
            local_path: Path for local JSON storage
        """
        self.storage_type = storage_type
        
        if storage_type == "cosmos_db":
            if not cosmos_account:
                cosmos_account = os.getenv("COSMOS_ACCOUNT_NAME")
            if not cosmos_database:
                cosmos_database = os.getenv("COSMOS_DATABASE_NAME", "frontier-insurance")
            
            if not cosmos_account:
                raise ValueError("Cosmos account name required for cosmos_db storage")
            
            endpoint = f"https://{cosmos_account}.documents.azure.com:443/"
            credential = DefaultAzureCredential()
            
            self.cosmos_client = CosmosClient(endpoint, credential=credential)
            self.database = self.cosmos_client.get_database_client(cosmos_database)
            self.agent_states = self.database.get_container_client("agent_states")
            self.workflow_states = self.database.get_container_client("workflow_states")
            
        elif storage_type == "local":
            self.local_path = local_path or Path(__file__).parent / "local_state"
            self.local_path.mkdir(parents=True, exist_ok=True)
            self.agent_path = self.local_path / "agents"
            self.workflow_path = self.local_path / "workflows"
            self.agent_path.mkdir(exist_ok=True)
            self.workflow_path.mkdir(exist_ok=True)
        else:
            raise ValueError(f"Unsupported storage type: {storage_type}")
    
    # ========================================================================
    # Agent State Management
    # ========================================================================
    
    def save_agent_state(self, state: AgentState) -> None:
        """Save agent execution state."""
        if self.storage_type == "cosmos_db":
            self._save_agent_state_cosmos(state)
        elif self.storage_type == "local":
            self._save_agent_state_local(state)
    
    def get_agent_state(self, execution_id: str) -> Optional[AgentState]:
        """Retrieve agent execution state."""
        if self.storage_type == "cosmos_db":
            return self._get_agent_state_cosmos(execution_id)
        elif self.storage_type == "local":
            return self._get_agent_state_local(execution_id)
    
    def list_agent_executions(
        self,
        agent_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[AgentState]:
        """List agent execution history."""
        if self.storage_type == "cosmos_db":
            return self._list_agent_executions_cosmos(agent_id, status, limit)
        elif self.storage_type == "local":
            return self._list_agent_executions_local(agent_id, status, limit)
    
    def _save_agent_state_cosmos(self, state: AgentState) -> None:
        """Save to Cosmos DB."""
        item = {
            "id": state.execution_id,
            "entity_type": "agent_state",
            **state.model_dump()
        }
        self.agent_states.upsert_item(item)
    
    def _get_agent_state_cosmos(self, execution_id: str) -> Optional[AgentState]:
        """Get from Cosmos DB."""
        try:
            item = self.agent_states.read_item(
                item=execution_id,
                partition_key=execution_id
            )
            return AgentState(**item)
        except Exception:
            return None
    
    def _list_agent_executions_cosmos(
        self,
        agent_id: Optional[str],
        status: Optional[str],
        limit: int
    ) -> List[AgentState]:
        """List from Cosmos DB."""
        query = "SELECT * FROM c WHERE c.entity_type = 'agent_state'"
        params: List[Dict[str, Any]] = []
        
        if agent_id:
            query += " AND c.agent_id = @agent_id"
            params.append({"name": "@agent_id", "value": agent_id})
        
        if status:
            query += " AND c.status = @status"
            params.append({"name": "@status", "value": status})
        
        query += f" ORDER BY c.started_at DESC OFFSET 0 LIMIT {limit}"
        
        items = list(self.agent_states.query_items(
            query=query,
            parameters=params if params else None,
            enable_cross_partition_query=True
        ))
        
        return [AgentState(**item) for item in items]
    
    def _save_agent_state_local(self, state: AgentState) -> None:
        """Save to local JSON file."""
        file_path = self.agent_path / f"{state.execution_id}.json"
        file_path.write_text(state.model_dump_json(indent=2))
    
    def _get_agent_state_local(self, execution_id: str) -> Optional[AgentState]:
        """Get from local JSON file."""
        file_path = self.agent_path / f"{execution_id}.json"
        if file_path.exists():
            return AgentState.model_validate_json(file_path.read_text())
        return None
    
    def _list_agent_executions_local(
        self,
        agent_id: Optional[str],
        status: Optional[str],
        limit: int
    ) -> List[AgentState]:
        """List from local JSON files."""
        states = []
        for file_path in self.agent_path.glob("*.json"):
            try:
                state = AgentState.model_validate_json(file_path.read_text())
                if agent_id and state.agent_id != agent_id:
                    continue
                if status and state.status != status:
                    continue
                states.append(state)
            except Exception:
                continue
        
        # Sort by started_at descending
        states.sort(key=lambda x: x.started_at, reverse=True)
        return states[:limit]
    
    # ========================================================================
    # Workflow State Management
    # ========================================================================
    
    def save_workflow_state(self, state: WorkflowState) -> None:
        """Save workflow execution state."""
        if self.storage_type == "cosmos_db":
            self._save_workflow_state_cosmos(state)
        elif self.storage_type == "local":
            self._save_workflow_state_local(state)
    
    def get_workflow_state(self, execution_id: str) -> Optional[WorkflowState]:
        """Retrieve workflow execution state."""
        if self.storage_type == "cosmos_db":
            return self._get_workflow_state_cosmos(execution_id)
        elif self.storage_type == "local":
            return self._get_workflow_state_local(execution_id)
    
    def create_checkpoint(
        self,
        execution_id: str,
        checkpoint_data: Dict[str, Any]
    ) -> None:
        """Create a checkpoint for workflow recovery."""
        state = self.get_workflow_state(execution_id)
        if not state:
            raise ValueError(f"Workflow {execution_id} not found")
        
        checkpoint = {
            "checkpoint_id": str(uuid4()),
            "step": state.current_step,
            "timestamp": datetime.now().isoformat(),
            "data": checkpoint_data
        }
        
        state.checkpoints.append(checkpoint)
        self.save_workflow_state(state)
    
    def restore_from_checkpoint(
        self,
        execution_id: str,
        checkpoint_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Restore workflow state from checkpoint."""
        state = self.get_workflow_state(execution_id)
        if not state or not state.checkpoints:
            return None
        
        if checkpoint_id:
            for checkpoint in state.checkpoints:
                if checkpoint["checkpoint_id"] == checkpoint_id:
                    return checkpoint["data"]
        else:
            # Return latest checkpoint
            return state.checkpoints[-1]["data"]
        
        return None
    
    def _save_workflow_state_cosmos(self, state: WorkflowState) -> None:
        """Save to Cosmos DB."""
        item = {
            "id": state.execution_id,
            "entity_type": "workflow_state",
            **state.model_dump()
        }
        self.workflow_states.upsert_item(item)
    
    def _get_workflow_state_cosmos(self, execution_id: str) -> Optional[WorkflowState]:
        """Get from Cosmos DB."""
        try:
            item = self.workflow_states.read_item(
                item=execution_id,
                partition_key=execution_id
            )
            return WorkflowState(**item)
        except Exception:
            return None
    
    def _save_workflow_state_local(self, state: WorkflowState) -> None:
        """Save to local JSON file."""
        file_path = self.workflow_path / f"{state.execution_id}.json"
        file_path.write_text(state.model_dump_json(indent=2))
    
    def _get_workflow_state_local(self, execution_id: str) -> Optional[WorkflowState]:
        """Get from local JSON file."""
        file_path = self.workflow_path / f"{execution_id}.json"
        if file_path.exists():
            return WorkflowState.model_validate_json(file_path.read_text())
        return None


# Singleton instance
_state_manager: Optional[StateManager] = None


def get_state_manager(
    storage_type: Optional[str] = None,
    **kwargs
) -> StateManager:
    """Get or create singleton state manager instance."""
    global _state_manager
    
    if _state_manager is None:
        if storage_type is None:
            storage_type = os.getenv("STATE_STORAGE_TYPE", "cosmos_db")
        _state_manager = StateManager(storage_type=storage_type, **kwargs)
    
    return _state_manager
