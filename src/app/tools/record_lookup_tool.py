"""
Record Lookup Tool - Checks record status by identifier.

=============================================================================
PATTERN: RECORD LOOKUP (Entity-Driven Data Lookup -> Status Facts)
=============================================================================

This is a REFERENCE IMPLEMENTATION demonstrating:
1. Extracting a record identifier from classification entities
2. Looking up a record from a data store by key
3. Handling found vs. not-found cases
4. Returning STRUCTURED status facts (not natural language)

WHEN TO USE THIS PATTERN:
  - User wants to check the status of something by ID
  - Lookup is deterministic (no LLM needed for the search itself)
  - Response is structured facts about the found record

CUSTOMIZATION GUIDE:
  - Replace sample_records.py with your domain data source
  - Update RecordLookupRequest/Response fields for your domain
  - Add domain-specific status facts to the response

ARCHITECTURAL PATTERN:
  - No LLM call needed for the lookup itself (deterministic)
  - Tool returns STRUCTURED DATA (status_facts, found/not-found)
  - Orchestrator generates NATURAL LANGUAGE from structured data

SET BREAKPOINT in execute() to trace the full flow.
"""
from ..models.context import AgentContext
from ..models.record_lookup import RecordLookupRequest, RecordLookupResponse
from ..services.llm_service import LLMService
from ..services.prompt_template_service import PromptTemplateService
from data.sample_records import get_record_by_id


class RecordLookupTool:
    """
    Handles record status inquiries by identifier.
    
    Looks up records from data store and returns
    structured status facts.
    
    Think of this like a repository.FindById() in C#/Java:
    accepts an ID, returns the entity or null.
    """
    
    def build_request(self, classification) -> RecordLookupRequest:
        """Build RecordLookupRequest from classification entities."""
        entities = {e.type: e.value for e in classification.entities}
        return RecordLookupRequest(
            record_id=entities.get("record_id")
        )
    
    def __init__(self, llm_service: LLMService, template_service: PromptTemplateService):
        """
        Initialize with required services.
        
        Args:
            llm_service: For making LLM calls (available but not used for lookup)
            template_service: For loading prompt templates
        """
        self._llm = llm_service
        self._templates = template_service
        print(f"[RecordLookupTool] Initialized")
    
    def execute(self, request: RecordLookupRequest, context: AgentContext) -> RecordLookupResponse:
        """
        Look up a record by identifier and return status facts.
        
        Args:
            request: Validated RecordLookupRequest with record_id
            context: Shared conversation context
            
        Returns:
            Validated RecordLookupResponse with status information
            
        DEBUGGING:
            Set breakpoints to trace:
            - BREAKPOINT 1: Validate input
            - BREAKPOINT 2: Look up record in data store
            - BREAKPOINT 3: Build status response
        """
        # =================================================================
        # BREAKPOINT 1: VALIDATE STRUCTURED INPUT
        # =================================================================
        assert isinstance(request, RecordLookupRequest), \
            f"Expected RecordLookupRequest, got {type(request)}"
        assert isinstance(context, AgentContext), \
            f"Expected AgentContext, got {type(context)}"
        print(f"[RecordLookupTool] ✓ Received RecordLookupRequest")
        print(f"[RecordLookupTool]   Record ID: {request.record_id}")
        
        # Also check context for record_id if not in request
        lookup_id = request.record_id or context.record_id
        
        # =================================================================
        # BREAKPOINT 2: LOOK UP RECORD IN DATA STORE
        # -----------------------------------------------------------------
        # CUSTOMIZE: Replace get_record_by_id() with your data source
        # (database query, API call, cache lookup, etc.)
        # =================================================================
        record = None
        if lookup_id:
            record = get_record_by_id(lookup_id)
            if record:
                print(f"[RecordLookupTool] Found record by ID: {lookup_id}")
        
        # =================================================================
        # BREAKPOINT 3: BUILD STATUS RESPONSE
        # -----------------------------------------------------------------
        # Return structured facts — the orchestrator converts to NL.
        # Handle both found and not-found cases cleanly.
        # =================================================================
        if not record:
            print(f"[RecordLookupTool] Record not found: {lookup_id}")
            return RecordLookupResponse(
                found=False,
                status_facts=[
                    f"Record '{lookup_id or 'unknown'}' not found in system"
                ],
                reasoning="No matching record found in data store"
            )
        
        # Build status facts from the record
        status_facts = []
        for key, value in record.items():
            status_facts.append(f"{key}: {value}")
        
        response = RecordLookupResponse(
            found=True,
            record_id=lookup_id,
            status=record.get("status", "Unknown"),
            status_facts=status_facts,
            reasoning=f"Record found by ID: {lookup_id}"
        )
        
        print(f"[RecordLookupTool] ✓ Status: {response.status}")
        return response
