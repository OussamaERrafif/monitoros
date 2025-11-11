"""AI parser factory - loads the appropriate parser based on config.
"""
from __future__ import annotations

import os
from typing import Dict, Any

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def get_parser():
    """Factory function to get the appropriate parser based on AI_BACKEND env var.
    
    Returns:
        Parser object with a parse(text: str) -> Dict[str, Any] method
    """
    backend = os.getenv("AI_BACKEND", "pattern").lower()
    
    if backend == "openai":
        from ai.openai_client import OpenAIParser
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        return OpenAIParser(api_key=api_key, model=model)
    
    elif backend == "ollama":
        # Placeholder for future Ollama integration
        raise NotImplementedError("Ollama backend not yet implemented")
    
    else:  # pattern/rule-based fallback
        from ai.parser import parse_command
        
        class PatternParser:
            def parse(self, text: str) -> Dict[str, Any]:
                return parse_command(text)
        
        return PatternParser()
