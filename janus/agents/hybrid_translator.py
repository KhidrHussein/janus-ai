from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import asyncio

from .translator_llm import LLMTranslator
from .translator_rule import rule_based_translate
from ..orchestrator.contracts import TranslationTask, TranslationResult, TranslationStatus
from ..config import OpenAIConfig, TranslationConfig

# Configure logging
logger = logging.getLogger(__name__)

@dataclass
class TranslationConfig:
    """Configuration for the hybrid translator."""
    use_llm: bool = True
    use_templates: bool = True
    use_rules: bool = True
    llm_model: str = "gpt-4"
    temperature: float = 0.2
    max_retries: int = 3
    confidence_threshold: float = 0.7  # Added the missing threshold

    @classmethod
    def default(cls) -> 'TranslationConfig':
        """Create a default configuration."""
        return cls()

class HybridTranslator:
    """
    Hybrid translator that combines multiple translation strategies:
    1. Rule-based translation (fast, deterministic)
    2. Template-based translation (for common patterns)
    3. LLM-based translation (for complex cases)
    """

    def __init__(self, config: Optional[TranslationConfig] = None):
        """Initialize the hybrid translator."""
        self.config = config or TranslationConfig.default()
        self.template_cache: Dict[str, Any] = {}
        self.llm_translator = LLMTranslator()

    async def translate(self, task: TranslationTask) -> TranslationResult:
        """
        Translate a COBOL file to Java using the hybrid approach.
        """
        # 1. Attempt rule-based translation first
        rule_result = rule_based_translate(task.source_code)

        is_rule_based_successful = (
            rule_result.status == TranslationStatus.success
            and rule_result.java_code is not None
            and len(rule_result.java_code) > 0
        )

        # 2. Check if the result is successful and meets confidence threshold
        # If not, fall back to LLM translation
        if not is_rule_based_successful or rule_result.confidence_score < self.config.confidence_threshold:
            logger.debug(f"Rule-based translation not fully successful or confidence too low ({rule_result.confidence_score:.2f} < {self.config.confidence_threshold}), trying LLM")

            # 3. Attempt LLM-based translation
            llm_result = await self.llm_translator.translate(task)

            # If the LLM result is successful, return it
            if llm_result.status == TranslationStatus.success and len(llm_result.java_code) > 0:
                logger.info("LLM translation was successful.")
                return llm_result
            else:
                logger.warning("LLM translation also failed. Returning original rule-based result.")
                return rule_result

        # 4. If rule-based translation was successful, return its result
        logger.info("Rule-based translation was successful and met confidence criteria.")
        return rule_result