"""OpenAI-based natural language parser for MonitorOs commands.

This module uses OpenAI's API to convert natural language to structured intents.
"""
from __future__ import annotations

import os
import json
from typing import Dict, Any, Optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class OpenAIParser:
    """Parse natural language commands using OpenAI."""
    
    SYSTEM_PROMPT = """You are a command parser for a system monitoring tool. 
Convert user requests into JSON intents with this schema:

Available intents:
1. get_top_processes: {"intent": "get_top_processes", "params": {"limit": N, "sort_by": "cpu" or "memory"}}
2. kill_processes: {"intent": "kill_processes", "params": {"pids": [123, 456]} or {"top": N, "sort_by": "cpu" or "memory"}}
3. get_system_stats: {"intent": "get_system_stats", "params": {}}
4. explain_process: {"intent": "explain_process", "params": {"process_name": "name.exe", "answer": "brief explanation"}}
5. help: {"intent": "help", "params": {}}

Examples:
User: "show me top 5 memory hogs"
Assistant: {"intent": "get_top_processes", "params": {"limit": 5, "sort_by": "memory"}}

User: "what are these processes?"
Assistant: {"intent": "get_system_stats", "params": {}}

User: "which processes are using CPU?"
Assistant: {"intent": "get_top_processes", "params": {"limit": 10, "sort_by": "cpu"}}

User: "what is code.exe for?"
Assistant: {"intent": "explain_process", "params": {"process_name": "code.exe", "answer": "Code.exe is Visual Studio Code, a popular code editor by Microsoft. It's used for software development."}}

User: "what does chrome.exe do?"
Assistant: {"intent": "explain_process", "params": {"process_name": "chrome.exe", "answer": "chrome.exe is Google Chrome web browser. Multiple instances are normal as Chrome uses separate processes for tabs and extensions."}}

User: "kill pid 1234"
Assistant: {"intent": "kill_processes", "params": {"pids": [1234]}}

User: "terminate the top 3 CPU processes"
Assistant: {"intent": "kill_processes", "params": {"top": 3, "sort_by": "cpu"}}

User: "what can you do?" or "help"
Assistant: {"intent": "help", "params": {}}

Be flexible with natural language. For questions about specific processes, use explain_process with a helpful answer.
Only respond with valid JSON. No explanations."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model to use (default: gpt-4o-mini)
        """
        if OpenAI is None:
            raise ImportError("openai package not installed. Run: pip install openai")
        
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided and OPENAI_API_KEY env var not set")
        
        self.model = model
        self.client = OpenAI(api_key=self.api_key)
    
    def parse(self, text: str) -> Dict[str, Any]:
        """Parse natural language command to intent.
        
        Args:
            text: User's natural language command
            
        Returns:
            Intent dictionary with "intent" and "params" keys
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": text}
                ],
                temperature=0,
                max_tokens=200
            )
            
            content = response.choices[0].message.content.strip()
            
            # Try to parse JSON from response
            try:
                intent = json.loads(content)
                return intent
            except json.JSONDecodeError:
                # If not valid JSON, try to extract JSON from markdown code blocks
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                intent = json.loads(content)
                return intent
                
        except Exception as e:
            return {
                "intent": "error",
                "error": str(e),
                "raw": text
            }
