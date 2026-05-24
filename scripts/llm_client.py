"""
Local Cognitive Architecture - LLM Client (Native Ollama API)
Uses Ollama's /api/generate endpoint for reliable local inference.
"""
import json
import os
import re
import requests
from typing import List, Dict, Any, Optional, Generator
from pydantic import BaseModel
from scripts.config import CONFIG


class LLMClient:
    """Client for local LLM inference via Ollama native API."""

    def __init__(self):
        self.config = CONFIG.llm
        base = os.getenv("OLLAMA_HOST", self.config.api_base)
        self.base_url = base.replace("/v1", "").rstrip("/")
        self.model = self.config.model_name
        self.timeout = int(os.getenv("LLM_REQUEST_TIMEOUT", str(self.config.request_timeout)))

    def _post(self, endpoint: str, payload: Dict) -> Dict:
        """Make POST request to Ollama with long timeout."""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise TimeoutError(
                f"Ollama request timed out after {self.timeout}s. "
                "Try a smaller model or lower max_tokens in .env."
            )
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                "Cannot connect to Ollama. Start it with: ollama serve"
            )
        except Exception as e:
            raise RuntimeError(f"Ollama API error: {e}") from e

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = 4096,
        stream: bool = False,
    ) -> str:
        """Send completion via native Ollama /api/generate."""
        temp = temperature if temperature is not None else self.config.temperature
        prompt = self._messages_to_prompt(messages)

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": temp,
                "num_predict": max_tokens,
                "num_ctx": min(self.config.max_context, 8192),
            },
        }

        result = self._post("/api/generate", payload)
        return result.get("response", "")

    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert OpenAI-style messages to a single prompt string."""
        parts = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                parts.append(f"System: {content}\n")
            elif role == "user":
                parts.append(f"User: {content}\n")
            elif role == "assistant":
                parts.append(f"Assistant: {content}\n")
        parts.append("Assistant:")
        return "\n".join(parts)

    def structured_output(
        self,
        messages: List[Dict[str, str]],
        schema: type[BaseModel],
        max_tokens: int = 2048,
    ) -> BaseModel:
        """Get structured JSON output conforming to Pydantic schema."""
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        system_msg = (
            f"Respond with valid JSON matching this schema:\n{schema_json}\n"
            "Respond ONLY with JSON, no other text."
        )
        enhanced_messages = [{"role": "system", "content": system_msg}] + messages
        response = self.chat(enhanced_messages, temperature=0.1, max_tokens=max_tokens)

        try:
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return schema(**data)
            data = json.loads(response)
            return schema(**data)
        except Exception as e:
            print(f"[LLMClient] Failed to parse structured output: {e}")
            return schema()

    def extract_entities(self, text: str, ontology_prompt: str) -> List[Dict[str, Any]]:
        """Extract entities from text (skipped for long text in fast paths)."""
        if len(text) > 2000:
            return []

        class EntityExtraction(BaseModel):
            entities: List[Dict[str, Any]]

        messages = [
            {
                "role": "system",
                "content": (
                    f"You are an entity extraction engine. {ontology_prompt}\n"
                    "Return JSON with extracted entities."
                ),
            },
            {"role": "user", "content": f"Extract entities from:\n\n{text[:1500]}"},
        ]

        try:
            result = self.structured_output(messages, EntityExtraction, max_tokens=1024)
            return result.entities or []
        except Exception as e:
            print(f"[LLMClient] Entity extraction failed: {e}")
            return self._fallback_extraction(text)

    def _fallback_extraction(self, text: str) -> List[Dict[str, Any]]:
        """Fallback extraction using simple prompting."""
        messages = [
            {
                "role": "system",
                "content": (
                    "Extract entities as JSON list with name, type, properties. "
                    "Return only valid JSON."
                ),
            },
            {
                "role": "user",
                "content": f"Text:\n{text[:1500]}\n\nReturn JSON array of entities.",
            },
        ]

        response = self.chat(messages, temperature=0.0, max_tokens=1024)
        try:
            json_match = re.search(r"\[.*\]", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return []
        except json.JSONDecodeError:
            return []

    def analyze(
        self,
        context: str,
        query: str,
        instructions: str = "",
        max_tokens: int = None,
    ) -> str:
        """Deep analytical reasoning over context."""
        max_tokens = max_tokens or self.config.analyze_max_tokens
        max_context = self.config.query_context_chars
        if len(context) > max_context:
            context = context[:max_context] + "\n\n[... context truncated ...]"

        system_msg = f"""You are an intelligence analyst. Analyze the provided context.
{instructions}
Rules:
- Identify patterns, loopholes, and structural weaknesses
- Cite specific evidence from context
- Be concise and structured (bullets ok)
- Flag uncertainties"""

        messages = [
            {"role": "system", "content": system_msg},
            {
                "role": "user",
                "content": (
                    f"Context:\n{context}\n\n"
                    f"Query: {query}\n\n"
                    "Provide a focused analytical response:"
                ),
            },
        ]

        return self.chat(messages, temperature=0.2, max_tokens=max_tokens)

    def critique(self, analysis: str, original_query: str) -> Dict[str, Any]:
        """Critique an analysis for gaps and loopholes."""
        class CritiqueOutput(BaseModel):
            is_sufficient: bool
            confidence: float
            gaps: List[str]
            contradictions: List[str]
            suggested_refinements: List[str]
            feedback: str

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a critical review analyst. "
                    "Identify gaps and weaknesses. Respond in JSON."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Original query: {original_query}\n\n"
                    f"Analysis:\n{analysis[:3000]}\n\nEvaluate."
                ),
            },
        ]

        try:
            result = self.structured_output(messages, CritiqueOutput, max_tokens=1024)
            return result.model_dump()
        except Exception:
            return {
                "is_sufficient": False,
                "confidence": 0.5,
                "gaps": ["Critique engine unavailable"],
                "contradictions": [],
                "suggested_refinements": [],
                "feedback": "Unable to fully critique.",
            }
