"""
Genesis Agent Client for ARES.

Calls Genesis agents via the OpenAI-compatible chat/completions endpoint.
Each agent is invoked at: POST /api/v1/agents/<agent-id>/chat/completions

Auth: Bearer token from Genesis Tokens page.
Docs: https://factory.ai.us.lmco.com/docs/genesis/agent-catalog
      https://factory.ai.us.lmco.com/docs/genesis/tokens
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger(__name__)

GENESIS_API_BASE = os.environ.get(
    "GENESIS_API_BASE", "https://api.ai.us.lmco.com"
)
GENESIS_TOKEN = os.environ.get("GENESIS_TOKEN", "")
GENESIS_ORG = os.environ.get("GENESIS_ORG", "")

# Agent IDs from the Genesis Panel (Discover > Agent Catalog or Build > Agents)
AGENT_IDS = {
    "parser": os.environ.get(
        "ARES_PARSER_AGENT_ID", "d708cb3a-b2a9-49ae-a147-ebe8ad7af17"
    ),
    "gap_coverage": os.environ.get("ARES_GAP_COVERAGE_AGENT_ID", ""),
    "determination": os.environ.get("ARES_DETERMINATION_AGENT_ID", ""),
    "reporting": os.environ.get("ARES_REPORTING_AGENT_ID", ""),
}


class GenesisAgentClient:
    """Client for calling Genesis agents via chat/completions API."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        token: Optional[str] = None,
        organization: Optional[str] = None,
    ):
        self.base_url = (base_url or GENESIS_API_BASE).rstrip("/")
        self.token = token or GENESIS_TOKEN
        self.organization = organization or GENESIS_ORG

        if not self.token:
            logger.warning(
                "No GENESIS_TOKEN set. Agent calls will fail. "
                "Set GENESIS_TOKEN env var or pass token= to constructor."
            )

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        if self.organization:
            headers["OpenAI-Organization"] = self.organization
        return headers

    def call_agent(
        self,
        agent_id: str,
        prompt: str,
        auto_approve_tools: Optional[List[str]] = None,
        stream: bool = False,
        timeout: int = 300,
    ) -> str:
        """
        Send a message to a Genesis agent and return its text response.

        Args:
            agent_id: The UUID of the deployed agent.
            prompt: The user message content (typically JSON-serialized input).
            auto_approve_tools: MCP tool names to auto-approve for this request.
            stream: Whether to stream the response (False for simple use).
            timeout: Request timeout in seconds.

        Returns:
            The assistant's response text content.

        Raises:
            GenesisAgentError: On API errors or unexpected responses.
        """
        url = f"{self.base_url}/api/v1/agents/{agent_id}/chat/completions"

        body: Dict[str, Any] = {
            "stream": stream,
            "messages": [
                {"role": "user", "content": prompt},
            ],
        }

        if auto_approve_tools:
            body["metadata"] = {
                "tool_approval": json.dumps(
                    {"v": 1, "auto_approve": auto_approve_tools}
                )
            }

        logger.info(f"Calling agent {agent_id} at {url}")
        logger.debug(f"Prompt length: {len(prompt)} chars")

        resp = requests.post(
            url,
            headers=self._headers(),
            json=body,
            timeout=timeout,
        )

        if resp.status_code != 200:
            raise GenesisAgentError(
                f"Agent call failed (HTTP {resp.status_code}): {resp.text[:500]}"
            )

        data = resp.json()

        # OpenAI-compatible response: choices[0].message.content
        choices = data.get("choices", [])
        if not choices:
            # Check if tool approval is pending
            meta = data.get("metadata", {})
            tool_approval = meta.get("tool_approval", "")
            if "approval_required" in tool_approval:
                raise GenesisAgentError(
                    "Agent requires tool approval that was not auto-approved. "
                    f"Approval payload: {tool_approval}"
                )
            raise GenesisAgentError(
                f"No choices in agent response: {json.dumps(data)[:500]}"
            )

        message = choices[0].get("message", {})
        content = message.get("content", "")

        if not content:
            raise GenesisAgentError(
                f"Empty content in agent response: {json.dumps(data)[:500]}"
            )

        logger.info(f"Agent {agent_id} responded ({len(content)} chars)")
        return content

    def call_agent_json(
        self,
        agent_id: str,
        prompt: str,
        auto_approve_tools: Optional[List[str]] = None,
        timeout: int = 300,
    ) -> Any:
        """
        Call agent and parse the response as JSON.

        Same as call_agent() but parses the response text as JSON.
        Raises GenesisAgentError if the response isn't valid JSON.
        """
        raw = self.call_agent(
            agent_id, prompt, auto_approve_tools=auto_approve_tools, timeout=timeout
        )

        # Try to extract JSON from the response (agent might wrap in markdown)
        text = raw.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise GenesisAgentError(
                f"Agent response is not valid JSON: {e}\nRaw: {raw[:500]}"
            ) from e


class GenesisAgentError(Exception):
    """Raised when a Genesis agent call fails."""
