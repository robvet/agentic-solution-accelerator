"""
Knowledge Base Models - Request/Response schemas for the knowledge base tool.

=============================================================================
PATTERN: KNOWLEDGE QUERY
=============================================================================

This is a REFERENCE IMPLEMENTATION showing the "LLM + grounding data"
pattern. The tool injects a knowledge base into the LLM prompt, and
the LLM extracts structured facts — NOT natural language.

WHEN TO USE THIS PATTERN:
  - User asks a question that should be answered from curated data
  - You have a knowledge base, FAQ, policy document, or reference data
  - The answer must come from YOUR data, not LLM training data

REAL-WORLD EXAMPLES:
  - FAQ / policy questions (return policies, shipping info, pricing)
  - Product information lookup (specs, compatibility, features)
  - Documentation search (API docs, user guides, how-tos)
  - Compliance / regulatory queries (rules, requirements, procedures)

ARCHITECTURAL PATTERN:
  - Tool returns STRUCTURED DATA (facts, reasoning, confidence)
  - Orchestrator generates NATURAL LANGUAGE from structured data
  - Single point of NL generation for consistency and control
=============================================================================
"""

from pydantic import BaseModel, Field
from typing import List


class KnowledgeBaseRequest(BaseModel):
    """
    Input to the knowledge base tool.
    
    Contains the user's question (typically the rewritten_prompt from classification).
    
    Example:
        request = KnowledgeBaseRequest(question="What is the return policy?")
        response = knowledge_base_tool.execute(request, context)
    
    VALIDATION:
        - question is REQUIRED (no default value)
        - question must be at least 1 character (min_length)
        - If empty string passed -> ValidationError raised
    """
    
    # The user's question to answer from the knowledge base.
    # This is typically the rewritten_prompt from ClassificationResponse,
    # which has been cleaned up and focused by the intent classifier.
    question: str = Field(
        min_length=1,
        description="The user's question to answer from the knowledge base"
    )


class KnowledgeBaseResponse(BaseModel):
    """
    Structured output from the knowledge base tool.
    
    The LLM must return JSON matching this structure:
    {
        "relevant_facts": ["Return window: 30 days", "Refund method: original payment"],
        "confidence": 0.95,
        "source_topic": "returns",
        "reasoning": "User asked about returns, matched to return policy section"
    }
    
    NOTE: No 'answer' field. The Orchestrator generates natural language
    from these structured facts. This ensures consistent NL generation.
    """
    
    # Structured facts extracted from the knowledge base
    # Can be empty if the question is not covered by the knowledge base
    relevant_facts: List[str] = Field(
        default_factory=list,
        description="List of relevant facts from the knowledge base that answer the question"
    )
    
    # LLM self-reported confidence based on knowledge base coverage
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence score from 0.0 (uncertain) to 1.0 (certain)"
    )
    
    # Which topic in the knowledge base was used (for analytics/debugging)
    source_topic: str | None = Field(
        default=None,
        description="Which knowledge base topic the answer came from"
    )
    
    # Chain-of-thought explanation for debugging and audit
    reasoning: str = Field(
        min_length=1,
        description="Brief explanation of why these facts were selected"
    )
