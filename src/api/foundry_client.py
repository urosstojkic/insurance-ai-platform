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
            
            # Debug: Log full response for troubleshooting
            logger.info(f"Full response from {agent_name}: {json.dumps(result, indent=2)[:1000]}")
            
            # Extract content from the Responses API format
            # Response structure: {"output": [{"type": "message", "content": [{"type": "output_text", "text": "..."}]}]}
            if "output" in result and len(result["output"]) > 0:
                # Agents may return multiple output items (e.g., file_search_call, then message)
                # We need to find the actual message/text response
                content = None
                
                for output_item in result["output"]:
                    message = output_item
                    
                    # Skip file_search_call and other intermediate steps
                    if message.get("type") == "file_search_call":
                        logger.info(f"Agent {agent_name} performed file search")
                        continue
                    
                    # Handle reasoning model format (o1/o4/GPT-5.1)
                    if message.get("type") == "reasoning":
                        # Reasoning models have a "summary" array with content items
                        if "summary" in message and len(message["summary"]) > 0:
                            # Extract text from summary content items
                            summary_texts = []
                            for item in message["summary"]:
                                if isinstance(item, dict) and "text" in item:
                                    summary_texts.append(item["text"])
                                elif isinstance(item, dict) and "type" in item and item["type"] == "output_text":
                                    summary_texts.append(item.get("text", ""))
                            content = "\n".join(summary_texts) if summary_texts else None
                        else:
                            # Reasoning model returned empty summary - this is a limitation
                            logger.error(f"Reasoning model {agent_name} returned empty summary. Reasoning models (o1/o4/GPT-5.1) don't support structured JSON output well via Responses API. Consider switching to GPT-4 for this agent or using chat completion API instead.")
                            raise ValueError(f"Reasoning model {agent_name} did not return usable content. Please reconfigure the agent to use GPT-4 or GPT-4o for structured JSON responses.")
                    # Handle standard message format
                    elif "content" in message and len(message["content"]) > 0:
                        content = message["content"][0].get("text", "")
                    
                    # If we found content, use it
                    if content:
                        break
                
                # If no content found in any output item, log and use full result
                if not content:
                    logger.warning(f"Could not extract text content from agent {agent_name} response")
                    content = json.dumps(result)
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
