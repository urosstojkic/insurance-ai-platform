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
        self.timeout = 180.0  # 3 minutes timeout for agent calls (especially for file_search)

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

        # Create timeout configuration (connect, read, write, pool)
        timeout_config = httpx.Timeout(self.timeout, connect=60.0)
        
        async with httpx.AsyncClient(timeout=timeout_config) as client:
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
            # Note: output array may contain multiple messages - iterate through all to find output_text
            logger.info(f"Full AI Foundry response - output array length: {len(result.get('output', []))}")
            logger.debug(f"Full AI Foundry response structure: {json.dumps(result, indent=2)[:3000]}")
            
            content = None
            if "output" in result and len(result["output"]) > 0:
                # Iterate through all messages in output array (there may be multiple)
                for msg_idx, message in enumerate(result["output"]):
                    logger.debug(f"Message {msg_idx}: type={message.get('type')}, keys={list(message.keys())}, content_length={len(message.get('content', []))}")
                    
                    if "content" not in message or len(message["content"]) == 0:
                        logger.debug(f"Message {msg_idx} has no content, skipping")
                        continue
                    
                    # Look for output_text in content array (skip tool calls like file_search_call)
                    for item_idx, item in enumerate(message["content"]):
                        logger.debug(f"  Message {msg_idx}, Item {item_idx}: type={item.get('type')}, has_text={'text' in item}")
                        
                        if item.get("type") == "output_text" and "text" in item:
                            content = item["text"]
                            logger.info(f"Found output_text in message {msg_idx}, item {item_idx}")
                            break
                        elif "text" in item and item["text"].strip():
                            # Fallback: any item with text
                            content = item["text"]
                            logger.info(f"Found text (type={item.get('type')}) in message {msg_idx}, item {item_idx}")
                            break
                    
                    if content:
                        break  # Found content, stop searching
                
                if not content:
                    logger.error(f"Agent {agent_name} - no output_text found in ANY message!")
                    logger.error(f"Full response: {json.dumps(result, indent=2)[:5000]}")
                    raise ValueError(f"Agent {agent_name} did not return any output_text content")
                    
            elif "choices" in result:
                # Fallback to OpenAI format if present
                content = result["choices"][0]["message"]["content"]
            else:
                # Unknown format, return full result
                logger.warning(f"Unknown response format from agent {agent_name}")
                content = json.dumps(result)
            
            logger.info(f"AI Foundry agent {agent_name} responded successfully (response length: {len(content)} chars)")
            logger.debug(f"Raw AI Foundry response for {agent_name}: {content[:500]}")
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
