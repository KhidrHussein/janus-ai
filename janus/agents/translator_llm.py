# janus/agents/translator_llm.py
from __future__ import annotations

from openai import AsyncOpenAI
from pathlib import Path
import json
import logging
from typing import Dict, Optional, Any

from ..orchestrator.contracts import TranslationTask, TranslationResult, TranslationStatus
from ..config import OpenAIConfig, TranslationConfig

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = None
if OpenAIConfig.API_KEY:
    try:
        client = AsyncOpenAI(api_key=OpenAIConfig.API_KEY)
    except Exception as e:
        logger.error(f"Failed to initialize OpenAI client: {str(e)}")
        client = None

if not client:
    logger.warning("OpenAI API key not configured or client failed to initialize. LLM translation will be disabled.")


class LLMTranslator:
    def __init__(
        self,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ):
        """Initialize the LLM Translator.
        
        Args:
            model: The OpenAI model to use. Defaults to config value.
            temperature: Sampling temperature. Defaults to config value.
            max_tokens: Maximum tokens to generate. Defaults to config value.
        """
        self.model = model or OpenAIConfig.MODEL
        self.temperature = temperature if temperature is not None else OpenAIConfig.TEMPERATURE
        self.max_tokens = max_tokens or OpenAIConfig.MAX_TOKENS
        
    async def translate(self, task: TranslationTask) -> TranslationResult:
        """Translate a COBOL code chunk using LLM.
        
        Args:
            task: The translation task containing COBOL code and context
            
        Returns:
            TranslationResult with the translated Java code or error information
        """
        if not client:
            return TranslationResult(
                status=TranslationStatus.fail,
                java_code="",
                confidence_score=0.0,
                log=["OpenAI API key not configured or client failed to initialize. LLM translation will be disabled."]
            )
            
        try:
            # Prepare the prompt with context
            prompt = self._build_prompt(task.source_code, task.context)
            logger.debug(f"Sending prompt to {self.model} (tokens: ~{len(prompt)//4})")
            
            # Call the LLM with error handling and retries
            try:
                response = await client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
            except Exception as e:
                logger.error(f"OpenAI API error: {str(e)}")
                return TranslationResult(
                    status=TranslationStatus.fail,
                    java_code="",
                    confidence_score=0.0,
                    log=[f"OpenAI API error: {str(e)}"]
                )
            
            # Extract the translated code from the response and clean markdown code fences
            translated_code = response.choices[0].message.content
            
            # Remove markdown code fences if present
            if translated_code.startswith('```java'):
                translated_code = translated_code[7:]
            translated_code = translated_code.rstrip('`\n').lstrip()
            
            # Count tokens used
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            
            # Validate the cleaned response
            if not translated_code:
                logger.error("Empty or invalid response from OpenAI API")
                return TranslationResult(
                    status=TranslationStatus.fail,
                    java_code="",
                    confidence_score=0.0,
                    log=["Empty or invalid response from OpenAI API"]
                )
                
            # Log token usage
            logger.debug(f"Used {total_tokens} tokens for translation (in: {input_tokens}, out: {output_tokens})")
            
            # Create the result with the cleaned code
            return TranslationResult(
                status=TranslationStatus.success,
                java_code=translated_code, # Use the cleaned code
                confidence_score=0.8, # Could be derived from LLM confidence if available
                tokens_used=total_tokens
            )
            
        except Exception as e:
            logger.exception("Unexpected error during LLM translation")
            return TranslationResult(
                status=TranslationStatus.fail,
                java_code="",
                confidence_score=0.0,
                log=[f"LLM translation failed: {str(e)}"]
            )
    
    
    def _build_prompt(self, cobol_code: str, context: Dict[str, Any]) -> str:
        """Build a detailed prompt for the LLM.
        
        Args:
            cobol_code: The COBOL code to translate
            context: Additional context for the translation
            
        Returns:
            A formatted prompt string for the LLM
        """
        # Build context information
        context_info = []
        
        # Add project structure if available
        if 'project_structure' in context:
            context_info.append(f"Project Structure:\n{context['project_structure']}")
            
        # Add data models if available
        if 'data_models' in context and context['data_models']:
            try:
                context_info.append("Data Models:\n" + 
                    json.dumps(context['data_models'], indent=2))
            except (TypeError, ValueError):
                context_info.append("Data Models: [Could not serialize]")
                
        # Add called programs if available
        if 'called_programs' in context and context['called_programs']:
            context_info.append("Called Programs: " + 
                ", ".join(str(p) for p in context['called_programs']))
                
        # Add any additional context
        for key, value in context.items():
            if key not in ('project_structure', 'data_models', 'called_programs') and value:
                try:
                    context_info.append(f"{key}: {json.dumps(value, indent=2)}")
                except (TypeError, ValueError):
                    context_info.append(f"{key}: {str(value)}")
        
        context_block = "\n\n".join(context_info) if context_info else "No additional context available."
        
        return f"""You are an expert COBOL to Java translator. Your task is to translate the following COBOL code to modern, maintainable Java while preserving all business logic.

CONTEXT:
{context_block}

COBOL CODE TO TRANSLATE:
```cobol
{cobol_code}
```

INSTRUCTIONS:
1. Preserve all business logic exactly as in the original
2. Use appropriate Java data structures (e.g., BigDecimal for financial calculations)
3. Add clear comments for complex logic
4. Follow Java naming conventions (camelCase for variables/methods, PascalCase for classes)
5. Include proper error handling and input validation
6. Use modern Java features where appropriate (e.g., Optional, Streams)
7. Keep the code clean, modular, and well-structured
8. Add appropriate JavaDoc comments for public methods/classes
9. Include necessary imports
10. Ensure thread safety if the original COBOL uses shared variables

Return ONLY the Java code, no explanations or markdown formatting. The code should be ready to compile and run."""