# Copyright (c)
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import os
from pathlib import Path

from .llm.factory import LLMFactory
from .llm.base import BaseLLM


class BaseAgent(ABC):
    """Base class for all agents in the docstring generation system."""

    def __init__(self, name: str, config_path: Optional[str] = None):
        self.name = name
        self._memory: list[Dict[str, Any]] = []
        self.llm, self.llm_params = self._initialize_llm(name, config_path)

    def _initialize_llm(self, agent_name: str, config_path: Optional[str] = None):

        if config_path is None:
            config_path = "config/agent_config.yaml"
            print(f"Using default config from {config_path}")

        # Load YAML config
        config = LLMFactory.load_config(config_path)

        # Agent-specific LLM block
        agent_llm = config.get("agent_llms", {}).get(agent_name.lower())

        # Raw LLM block (may be None)
        raw_llm_config = agent_llm if agent_llm else config.get("llm")

        # --- SAFETY FIX #1: Guarantee llm_config is dict ---
        if not isinstance(raw_llm_config, dict):
            raw_llm_config = {}

        llm_config = raw_llm_config

        # --- SAFETY FIX #2: Guarantee type exists ---
        llm_type = llm_config.get("type", "")
        if not isinstance(llm_type, str):
            llm_type = ""

        llm_type = llm_type.lower().strip()

        if llm_type == "":
            # Default to ollama
            llm_type = "ollama"
            llm_config["type"] = "ollama"
            llm_config.setdefault("model", "llama3")
            llm_config.setdefault("host", "http://localhost:11434")

        # --- API key required only for cloud providers ---
        NO_API_KEY_NEEDED = ["ollama", "local", "huggingface"]

        if llm_type not in NO_API_KEY_NEEDED:
            if "api_key" not in llm_config or not llm_config.get("api_key"):
                raise ValueError("API key must be specified directly in the config file")

        # parameters
        llm_params = {
            "max_output_tokens": llm_config.get("max_output_tokens", 4096),
            "temperature": llm_config.get("temperature", 0.1),
            "model": llm_config.get("model")
        }

        return LLMFactory.create_llm(llm_config), llm_params

    # ====================== MEMORY ======================

    def add_to_memory(self, role: str, content: str) -> None:
        assert content, "Content cannot be empty"
        self._memory.append(self.llm.format_message(role, content))

    def refresh_memory(self, new_memory: list[Dict[str, Any]]) -> None:
        self._memory = [
            self.llm.format_message(msg["role"], msg["content"])
            for msg in new_memory
        ]

    def clear_memory(self) -> None:
        self._memory = []

    @property
    def memory(self) -> list[Dict[str, Any]]:
        return self._memory.copy()

    # ====================== LLM CALL ======================

    def generate_response(self, messages: Optional[List[Dict[str, Any]]] = None) -> str:
        return self.llm.generate(
            messages=messages if messages else self._memory,
            temperature=self.llm_params["temperature"],
            max_output_tokens=self.llm_params["max_output_tokens"]
        )

    # ======================= ABSTRACT =======================

    @abstractmethod
    def process(self, *args, **kwargs) -> Any:
        pass
