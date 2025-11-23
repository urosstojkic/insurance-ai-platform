# Copyright (c) Microsoft. All rights reserved.

"""AI Foundry Agent Client for calling published agents via REST API.

This module provides a reusable client for interacting with AI Foundry published agents.
Used by both standalone workflows and Azure-deployed APIs.
"""

import json
import logging
import re
from typing import Type

import httpx
from azure.identity import ChainedTokenCredential
from pydantic import BaseModel

# Configure logging
logger = logging.getLogger(__name__)


class FoundryAgentClient:
    """Client for calling AI Foundry published agents via Responses API."""

    def __init__(self, base_url: str, credential: ChainedTokenCredential):
        """Initialize the Foundry Agent Client.
        
        Args:
            base_url: AI Foundry project base URL
            credential: Azure credential for authentication
        """
        self.base_url = base_url
        self.credential = credential
        self.timeout = 120.0  # 2 minutes timeout for agent calls

    async def call_agent(
        self, agent_name: str, message: str, response_format: Type[BaseModel]
    ) -> str:
        """Call a published AI Foundry agent and get structured response.

        Args:
            agent_name: Name of the published agent (e.g., 'frontier-claims-intake')
            message: User message to send to the agent
            response_format: Pydantic model for structured output

        Returns:
            JSON string of the structured response
        """
        endpoint = f"{self.base_url}/applications/{agent_name}/protocols/openai/responses"
        params = {"api-version": "2025-11-15-preview"}

        # Get Azure AD access token with AI Foundry scope
        token = self.credential.get_token("https://ai.azure.com/.default")

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token.token}",
        }

        # Build request body (Responses API format uses 'input' not 'messages')
        request_body = {
            "input": [{"role": "user", "content": message}],
        }

        logger.info(f"Calling AI Foundry agent: {agent_name} (message length: {len(message)} chars)")

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                endpoint, params=params, headers=headers, json=request_body
            )
            
            # Debug output for errors
            if response.status_code != 200:
                logger.error(
                    f"AI Foundry API Error - Agent: {agent_name}, "
                    f"Status: {response.status_code}, "
                    f"Response: {response.text[:500]}"
                )
            
            response.raise_for_status()

            result = response.json()
            
            # Extract content from the Responses API format
            # Response structure: {"output": [{"type": "message", "content": [{"type": "output_text", "text": "..."}]}]}
            if "output" in result and len(result["output"]) > 0:
                message = result["output"][0]
                if "content" in message and len(message["content"]) > 0:
                    content = message["content"][0].get("text", "")
                else:
                    content = json.dumps(message)
            elif "choices" in result:
                # Fallback to OpenAI format if present
                content = result["choices"][0]["message"]["content"]
            else:
                # Unknown format, return full result
                logger.warning(f"Unknown response format from agent {agent_name}")
                content = json.dumps(result)
            
            logger.info(f"AI Foundry agent {agent_name} responded successfully (response length: {len(content)} chars)")
            return content


def extract_json_from_text(text: str) -> str:
    """Extract JSON from text response (handles markdown code blocks and plain JSON).
    
    Args:
        text: Response text that may contain JSON
        
    Returns:
        Extracted JSON string
        
    Raises:
        ValueError: If JSON cannot be extracted
    """
    # Try to find JSON in markdown code block
    json_match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
    if json_match:
        return json_match.group(1)
    
    # Try to find JSON in plain code block
    json_match = re.search(r'```\s*(\{.*?\})\s*```', text, re.DOTALL)
    if json_match:
        return json_match.group(1)
    
    # Check if already JSON
    if text.strip().startswith('{'):
        return text.strip()
    
    # Try to extract JSON from anywhere in the text
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        return json_match.group(0)
    
    raise ValueError(f"Could not extract JSON from response: {text[:200]}")
