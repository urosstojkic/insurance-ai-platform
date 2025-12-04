"""Cosmos DB client for Frontier Insurance.

This module provides a singleton Cosmos DB client for accessing
the insurance database containers.
"""

import logging
import os
from typing import Any, Dict, List, Optional

from azure.cosmos import CosmosClient, PartitionKey
from azure.cosmos import exceptions
from azure.cosmos.exceptions import CosmosResourceNotFoundError
from azure.identity import DefaultAzureCredential

logger = logging.getLogger(__name__)


class FrontierCosmosClient:
    """Singleton Cosmos DB client for Frontier Insurance."""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Cosmos DB client with managed identity."""
        if self._initialized:
            return
            
        # Get Cosmos DB configuration from environment
        cosmos_account = os.getenv("COSMOS_ACCOUNT_NAME", "frontier-cosmos-77j3dadp2kpai")
        database_name = os.getenv("COSMOS_DATABASE_NAME", "frontier-insurance")
        
        # Build endpoint URL
        self.endpoint = f"https://{cosmos_account}.documents.azure.com:443/"
        self.database_name = database_name
        
        try:
            # Use managed identity for authentication
            credential = DefaultAzureCredential()
            
            # Initialize Cosmos client
            self.client = CosmosClient(self.endpoint, credential=credential)
            self.database = self.client.get_database_client(database_name)
            
            # Get container clients
            self.customers = self.database.get_container_client("customers")
            self.policies = self.database.get_container_client("policies")
            self.claims = self.database.get_container_client("claims")
            self.workflow_executions = self.database.get_container_client("workflow_executions")
            self.workflow_steps = self.database.get_container_client("workflow_steps")
            self.events = self.database.get_container_client("events")
            self.documents = self.database.get_container_client("documents")
            
            logger.info(f"Connected to Cosmos DB: {cosmos_account}, database: {database_name}")
            self._initialized = True
            
        except Exception as e:
            logger.error(f"Failed to initialize Cosmos DB client: {str(e)}")
            raise
    
    # ========================================================================
    # Claims Operations
    # ========================================================================
    
    async def create_claim(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new claim in Cosmos DB.
        
        Args:
            claim_data: Claim data including claim_number, policy_number, etc.
            
        Returns:
            Created claim document
        """
        try:
            # Ensure required fields
            if "id" not in claim_data:
                claim_data["id"] = claim_data.get("claim_number")
            
            if "policy_id" not in claim_data:
                claim_data["policy_id"] = claim_data.get("policy_number", "UNKNOWN")
            
            # Add metadata
            claim_data["entity_type"] = "claim"
            
            # Create in Cosmos DB
            result = self.claims.create_item(body=claim_data)
            logger.info(f"Created claim: {claim_data['id']}")
            return result
            
        except Exception as e:
            logger.error(f"Error creating claim: {str(e)}")
            raise
    
    # ========================================================================
    # Customer Operations
    # ========================================================================
    
    async def create_customer(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new customer in Cosmos DB.
        
        Args:
            customer_data: Customer data including email, name, etc.
            
        Returns:
            Created customer document
        """
        try:
            # Ensure required fields - id and customer_id (partition key)
            email = customer_data.get("email")
            if "id" not in customer_data:
                customer_data["id"] = email
            if "customer_id" not in customer_data:
                customer_data["customer_id"] = email  # Partition key
            
            # Add metadata
            customer_data["entity_type"] = "customer"
            
            from datetime import datetime
            customer_data["created_at"] = datetime.utcnow().isoformat()
            customer_data["updated_at"] = datetime.utcnow().isoformat()
            
            # Create in Cosmos DB
            result = self.customers.create_item(body=customer_data)
            logger.info(f"Created customer: {customer_data['id']}")
            return result
            
        except exceptions.CosmosResourceExistsError:
            # Customer with this ID already exists
            logger.warning(f"Customer already exists: {customer_data.get('id', 'unknown')}")
            from fastapi import HTTPException
            raise HTTPException(status_code=409, detail=f"Customer with email {customer_data.get('id')} already exists")
        except Exception as e:
            logger.error(f"Error creating customer: {str(e)}")
            raise
    
    async def get_customer(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a customer by ID (email).
        
        Args:
            customer_id: Customer email
            
        Returns:
            Customer document or None if not found
        """
        try:
            # Use query instead of point read to handle items with different partition key values
            query = "SELECT * FROM c WHERE c.id = @customer_id"
            parameters = [{"name": "@customer_id", "value": customer_id}]
            
            items = list(self.customers.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            
            if items:
                logger.info(f"Retrieved customer: {customer_id}")
                return items[0]
            else:
                logger.warning(f"Customer not found: {customer_id}")
                return None
            
        except Exception as e:
            logger.error(f"Error retrieving customer: {str(e)}")
            raise
    
    async def get_customer_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Retrieve a customer by email address.
        
        Args:
            email: Customer email address
            
        Returns:
            Customer document or None if not found
        """
        return await self.get_customer(email)
    
    async def update_customer(self, customer_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update a customer's information.
        
        Args:
            customer_id: Customer email
            updates: Fields to update
            
        Returns:
            Updated customer document
        """
        try:
            # Get existing customer
            existing = await self.get_customer(customer_id)
            if not existing:
                raise ValueError(f"Customer not found: {customer_id}")
            
            # Update fields
            from datetime import datetime
            existing.update(updates)
            existing["updated_at"] = datetime.utcnow().isoformat()
            
            # Save to Cosmos DB
            result = self.customers.replace_item(
                item=customer_id,
                body=existing
            )
            logger.info(f"Updated customer: {customer_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error updating customer: {str(e)}")
            raise
    
    async def get_claim(self, claim_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a claim by ID.
        
        Args:
            claim_id: Claim number/ID
            
        Returns:
            Claim document or None if not found
        """
        try:
            # Query across partitions (since we don't know policy_id)
            query = "SELECT * FROM c WHERE c.id = @claim_id"
            parameters = [{"name": "@claim_id", "value": claim_id}]
            
            items = list(self.claims.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            
            if items:
                logger.info(f"Retrieved claim: {claim_id}")
                return items[0]
            else:
                logger.warning(f"Claim not found: {claim_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving claim {claim_id}: {str(e)}")
            raise
    
    async def update_claim(self, claim_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing claim.
        
        Args:
            claim_id: Claim number/ID
            updates: Fields to update
            
        Returns:
            Updated claim document
        """
        try:
            # Get existing claim first
            existing = await self.get_claim(claim_id)
            if not existing:
                raise ValueError(f"Claim not found: {claim_id}")
            
            # Merge updates
            existing.update(updates)
            
            # Replace in Cosmos DB
            result = self.claims.replace_item(
                item=existing["id"],
                body=existing
            )
            logger.info(f"Updated claim: {claim_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error updating claim {claim_id}: {str(e)}")
            raise
    
    async def list_claims(self, policy_number: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """List claims, optionally filtered by policy.
        
        Args:
            policy_number: Optional policy number to filter by
            limit: Maximum number of claims to return
            
        Returns:
            List of claim documents
        """
        try:
            if policy_number:
                query = "SELECT * FROM c WHERE c.policy_id = @policy_id ORDER BY c._ts DESC"
                parameters = [{"name": "@policy_id", "value": policy_number}]
            else:
                query = "SELECT * FROM c ORDER BY c._ts DESC"
                parameters = []
            
            items = list(self.claims.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=not policy_number,
                max_item_count=limit
            ))
            
            logger.info(f"Retrieved {len(items)} claims")
            return items
            
        except Exception as e:
            logger.error(f"Error listing claims: {str(e)}")
            raise
    
    # ========================================================================
    # Quote/Policy Operations
    # ========================================================================
    
    async def create_policy(self, policy_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new policy/quote in Cosmos DB.
        
        Args:
            policy_data: Policy data including policy_number, customer_id, etc.
            
        Returns:
            Created policy document
        """
        try:
            # Ensure required fields
            if "id" not in policy_data:
                policy_data["id"] = policy_data.get("policy_number") or policy_data.get("quote_id")
            
            if "customer_id" not in policy_data:
                policy_data["customer_id"] = policy_data.get("customer_name", "UNKNOWN")
            
            # Add metadata
            policy_data["entity_type"] = "policy"
            
            # Create in Cosmos DB
            result = self.policies.create_item(body=policy_data)
            logger.info(f"Created policy/quote: {policy_data['id']}")
            return result
            
        except Exception as e:
            logger.error(f"Error creating policy: {str(e)}")
            raise
    
    async def get_policy(self, policy_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a policy by ID.
        
        Args:
            policy_id: Policy number/quote ID
            
        Returns:
            Policy document or None if not found
        """
        try:
            # Query across partitions
            query = "SELECT * FROM c WHERE c.id = @policy_id"
            parameters = [{"name": "@policy_id", "value": policy_id}]
            
            items = list(self.policies.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            
            if items:
                logger.info(f"Retrieved policy: {policy_id}")
                return items[0]
            else:
                logger.warning(f"Policy not found: {policy_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving policy {policy_id}: {str(e)}")
            raise
    
    # ========================================================================
    # Workflow Execution Tracking
    # ========================================================================
    
    async def create_workflow_execution(self, execution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a workflow execution record.
        
        Args:
            execution_data: Workflow execution data
            
        Returns:
            Created execution document
        """
        try:
            # Ensure required fields
            if "id" not in execution_data:
                execution_data["id"] = execution_data.get("workflow_id")
            
            if "workflow_name" not in execution_data:
                execution_data["workflow_name"] = execution_data.get("workflow_type", "UNKNOWN")
            
            # Add metadata
            execution_data["entity_type"] = "workflow_execution"
            
            # Create in Cosmos DB
            result = self.workflow_executions.create_item(body=execution_data)
            logger.info(f"Created workflow execution: {execution_data['id']}")
            return result
            
        except Exception as e:
            logger.error(f"Error creating workflow execution: {str(e)}")
            raise
    
    async def update_workflow_execution(self, workflow_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update a workflow execution record.
        
        Args:
            workflow_id: Workflow execution ID
            updates: Fields to update
            
        Returns:
            Updated execution document
        """
        try:
            # Query to find the execution
            query = "SELECT * FROM c WHERE c.id = @workflow_id"
            parameters = [{"name": "@workflow_id", "value": workflow_id}]
            
            items = list(self.workflow_executions.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            
            if not items:
                raise ValueError(f"Workflow execution not found: {workflow_id}")
            
            existing = items[0]
            
            # Merge updates
            existing.update(updates)
            
            # Replace in Cosmos DB
            result = self.workflow_executions.replace_item(
                item=existing["id"],
                body=existing
            )
            logger.info(f"Updated workflow execution: {workflow_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error updating workflow execution {workflow_id}: {str(e)}")
            raise
    
    async def get_workflow_execution(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a workflow execution by ID.
        
        Args:
            workflow_id: Workflow execution ID
            
        Returns:
            Workflow execution document or None if not found
        """
        try:
            query = "SELECT * FROM c WHERE c.id = @workflow_id"
            parameters = [{"name": "@workflow_id", "value": workflow_id}]
            
            items = list(self.workflow_executions.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            
            if items:
                logger.info(f"Retrieved workflow execution: {workflow_id}")
                return items[0]
            else:
                logger.warning(f"Workflow execution not found: {workflow_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving workflow execution {workflow_id}: {str(e)}")
            raise
    
    async def query_workflow_executions(self, query: str, max_items: int = 100) -> List[Dict[str, Any]]:
        """Query workflow executions with a custom SQL query.
        
        Args:
            query: Cosmos DB SQL query
            max_items: Maximum number of items to return
            
        Returns:
            List of matching workflow execution documents
        """
        try:
            items = list(self.workflow_executions.query_items(
                query=query,
                enable_cross_partition_query=True,
                max_item_count=max_items
            ))
            
            logger.info(f"Query returned {len(items)} workflow executions")
            return items
            
        except Exception as e:
            logger.error(f"Error querying workflow executions: {str(e)}")
            raise
    
    # ========================================================================
    # Workflow Step Tracking
    # ========================================================================
    
    async def create_workflow_step(self, step_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a workflow step record (agent execution).
        
        Args:
            step_data: Step data including execution_id, agent_name, etc.
            
        Returns:
            Created step document
        """
        try:
            # Ensure required fields
            if "id" not in step_data:
                execution_id = step_data.get("execution_id")
                step_number = step_data.get("step_number", 0)
                step_data["id"] = f"{execution_id}-step-{step_number}"
            
            if "execution_id" not in step_data:
                raise ValueError("execution_id is required for workflow step")
            
            # Add metadata
            step_data["entity_type"] = "workflow_step"
            
            # Create in Cosmos DB
            result = self.workflow_steps.create_item(body=step_data)
            logger.info(f"Created workflow step: {step_data['id']}")
            return result
            
        except Exception as e:
            logger.error(f"Error creating workflow step: {str(e)}")
            raise
    
    async def list_workflow_steps(self, execution_id: str) -> List[Dict[str, Any]]:
        """List all steps for a workflow execution.
        
        Args:
            execution_id: Workflow execution ID
            
        Returns:
            List of step documents ordered by step_number
        """
        try:
            query = "SELECT * FROM c WHERE c.execution_id = @execution_id ORDER BY c.step_number ASC"
            parameters = [{"name": "@execution_id", "value": execution_id}]
            
            items = list(self.workflow_steps.query_items(
                query=query,
                parameters=parameters,
                partition_key=execution_id
            ))
            
            logger.info(f"Retrieved {len(items)} workflow steps for execution {execution_id}")
            return items
            
        except Exception as e:
            logger.error(f"Error listing workflow steps for {execution_id}: {str(e)}")
            raise


# Global instance
_cosmos_client: Optional[FrontierCosmosClient] = None


def get_cosmos_client() -> FrontierCosmosClient:
    """Get or create the global Cosmos DB client instance.
    
    Returns:
        FrontierCosmosClient instance
    """
    global _cosmos_client
    if _cosmos_client is None:
        _cosmos_client = FrontierCosmosClient()
    return _cosmos_client
