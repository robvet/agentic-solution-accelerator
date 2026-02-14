"""
Knowledge Base Tool - Extracts relevant facts from knowledge base using LLM reasoning.

=============================================================================
PATTERN: KNOWLEDGE QUERY (LLM + Grounding Data -> Structured Facts)
=============================================================================

This is a REFERENCE IMPLEMENTATION demonstrating:
1. Loading an external prompt template
2. Injecting grounding data (knowledge base) into the prompt
3. Making an LLM call with structured output (Pydantic response model)
4. Returning STRUCTURED DATA (not natural language)

WHEN TO USE THIS PATTERN:
  - User asks questions that must be answered from YOUR curated data
  - You have a knowledge base, FAQ, policy doc, or reference data
  - Answers must come from grounding data, not LLM training data

CUSTOMIZATION GUIDE:
  - Replace sample_knowledge_base.py with your domain data source
  - Update knowledge_base_prompt.txt with your domain instructions
  - Adjust KnowledgeBaseResponse fields for your domain needs

ARCHITECTURAL PATTERN:
  - This tool uses LLM to reason over grounded knowledge
  - It returns structured facts, NOT natural language
  - The Orchestrator is responsible for NL generation

SET BREAKPOINT in execute() to trace the full flow.
"""
from ..models.context import AgentContext
from ..models.knowledge_base import KnowledgeBaseRequest, KnowledgeBaseResponse
from ..services.llm_service import LLMService
from ..services.prompt_template_service import PromptTemplateService
from data.sample_knowledge_base import get_formatted_knowledge_base


class KnowledgeBaseTool:
    """
    Handles knowledge base / FAQ / policy questions.
    
    Uses an LLM to reason over a grounded knowledge base,
    ensuring answers are factual and consistent.
    
    Think of this like a repository pattern in C#/Java:
    the knowledge base is the data store, and this tool
    is the service that queries it with LLM-powered reasoning.
    """
    
    def build_request(self, classification) -> KnowledgeBaseRequest:
        """Build KnowledgeBaseRequest from classification result."""
        return KnowledgeBaseRequest(question=classification.rewritten_prompt)
    
    def __init__(self, llm_service: LLMService, template_service: PromptTemplateService):
        """
        Initialize with required services.
        
        Args:
            llm_service: For making LLM calls
            template_service: For loading prompt templates
        """
        self._llm = llm_service
        self._templates = template_service
        print(f"[KnowledgeBaseTool] Initialized")
    
    def execute(self, request: KnowledgeBaseRequest, context: AgentContext) -> KnowledgeBaseResponse:
        """
        Extract relevant facts from knowledge base using LLM reasoning.
        
        Args:
            request: Validated KnowledgeBaseRequest containing the user's question
            context: Shared conversation context
            
        Returns:
            Validated KnowledgeBaseResponse with structured facts (not NL answer)
            
        DEBUGGING: 
            Set breakpoints and step through to see:
            - BREAKPOINT 1: Validate structured input from caller
            - BREAKPOINT 2: Load grounding data (knowledge base)
            - BREAKPOINT 3: Assemble data for context window
            - BREAKPOINT 4-5: Build context window + LLM call
            - BREAKPOINT 6: Validate structured output before returning
        """
        # =================================================================
        # BREAKPOINT 1: RECEIVE + VALIDATE STRUCTURED INPUT FROM CALLER
        # -----------------------------------------------------------------
        # DETERMINISTIC PATTERN: Validate inputs at tool boundary.
        # Even though orchestrator validated, we validate again.
        # The tool should not trust its caller blindly.
        # =================================================================
        assert isinstance(request, KnowledgeBaseRequest), \
            f"Expected KnowledgeBaseRequest, got {type(request)}"
        assert request.question, "KnowledgeBaseRequest.question cannot be empty"
        assert isinstance(context, AgentContext), \
            f"Expected AgentContext, got {type(context)}"
        print(f"[KnowledgeBaseTool] ✓ Received valid KnowledgeBaseRequest: '{request.question[:50]}...'")
        
        # =================================================================
        # BREAKPOINT 2: LOAD GROUNDING DATA (KNOWLEDGE BASE)
        # -----------------------------------------------------------------
        # Fetch the knowledge base that will be injected into the prompt.
        # This is the "grounding" data - factual content the LLM must use.
        # Without grounding, the LLM would rely on training data (unreliable).
        #
        # CUSTOMIZE: Replace get_formatted_knowledge_base() with your
        # data source (database, vector store, API, etc.)
        # =================================================================
        grounding_data = get_formatted_knowledge_base()
        print(f"[KnowledgeBaseTool] Loaded grounding data ({len(grounding_data)} chars)")
        
        # =================================================================
        # BREAKPOINT 3: ASSEMBLE DATA FOR CONTEXT WINDOW
        # -----------------------------------------------------------------
        # Combine the pieces that will form the system prompt:
        #   - customer_name: for personalization
        #   - question: the user's (rewritten) question
        #   - knowledge_base: grounding data for factual answers
        #
        # The template uses {placeholder} syntax. PromptTemplateService
        # replaces each placeholder with actual values.
        #
        # This is CONTEXT ENGINEERING: deciding what the model sees.
        # =================================================================
        prompt = self._templates.load("knowledge_base_prompt", {
            "customer_name": context.customer_name,
            "question": request.question,
            "knowledge_base": grounding_data
        })
        print(f"[KnowledgeBaseTool] Built prompt ({len(prompt)} chars)")
        
        # =================================================================
        # BREAKPOINT 4-5: BUILD CONTEXT WINDOW + LLM CALL
        # -----------------------------------------------------------------
        # The llm_service.complete() will:
        #   4. Send prompt + question to Azure OpenAI
        #   5a. Receive raw JSON response
        #   5b. Parse JSON to dict
        #   5c. Validate against KnowledgeBaseResponse schema
        # =================================================================
        response = self._llm.complete(
            system_prompt=prompt,
            user_message=request.question,
            response_model=KnowledgeBaseResponse
        )
        
        # =================================================================
        # BREAKPOINT 6: VALIDATE STRUCTURED OUTPUT BEFORE RETURNING
        # -----------------------------------------------------------------
        # DETERMINISTIC PATTERN: Validate outputs before returning.
        # Defense in depth — verify at every boundary.
        #
        # NOTE: Empty relevant_facts is valid — means question not
        # covered by the knowledge base.
        # =================================================================
        assert isinstance(response, KnowledgeBaseResponse), \
            f"Expected KnowledgeBaseResponse, got {type(response)}"
        assert 0.0 <= response.confidence <= 1.0, \
            f"Confidence must be 0.0-1.0, got {response.confidence}"
        
        if response.relevant_facts:
            print(f"[KnowledgeBaseTool] ✓ Validated response with {len(response.relevant_facts)} facts")
            print(f"[KnowledgeBaseTool]   Facts: {response.relevant_facts[:2]}{'...' if len(response.relevant_facts) > 2 else ''}")
        else:
            print(f"[KnowledgeBaseTool] ✓ Validated response - no matching facts (confidence: {response.confidence})")
        print(f"[KnowledgeBaseTool]   Confidence: {response.confidence}, Source: {response.source_topic}")
        print(f"[KnowledgeBaseTool]   Reasoning: {response.reasoning[:80]}...")
        
        return response
