"""
Action Tool - Performs actions/transactions and returns confirmation.

=============================================================================
PATTERN: ACTION / TRANSACTION (Perform Mutation -> Confirmation)
=============================================================================

This is a REFERENCE IMPLEMENTATION demonstrating:
1. Extracting action parameters from classification entities
2. Performing a mutation (create, update, cancel)
3. Generating confirmation artifacts (IDs, receipts)
4. Returning STRUCTURED action facts (not natural language)

WHEN TO USE THIS PATTERN:
  - User wants to CREATE, UPDATE, or CANCEL something
  - The operation produces a confirmation/transaction ID
  - Success/failure must be clearly communicated with details

CUSTOMIZATION GUIDE:
  - Replace the simulated action logic with your domain operations
  - Update ActionRequest/Response fields for your domain
  - Add domain-specific confirmation details to action_facts

ARCHITECTURAL PATTERN:
  - Tool performs the action and returns STRUCTURED DATA
  - Orchestrator generates NATURAL LANGUAGE from structured data
  - Single point of NL generation for consistency and control

SET BREAKPOINT in execute() to trace the full flow.
"""
import random
import string

from ..models.context import AgentContext
from ..models.action import ActionRequest, ActionResponse
from ..services.llm_service import LLMService
from ..services.prompt_template_service import PromptTemplateService
from data.sample_records import SAMPLE_RECORDS


class ActionTool:
    """
    Handles action/transaction requests.
    
    Performs mutations and returns structured confirmation data.
    
    Think of this like a command handler in CQRS:
    receives a command, performs the action, returns a result.
    """
    
    def build_request(self, classification) -> ActionRequest:
        """Build ActionRequest from classification entities."""
        entities = {e.type: e.value for e in classification.entities}
        return ActionRequest(
            action_type=entities.get("action_type"),
            target_id=entities.get("target_id") or entities.get("record_id"),
            details=classification.rewritten_prompt
        )
    
    def __init__(self, llm_service: LLMService, template_service: PromptTemplateService):
        """
        Initialize with required services.
        
        Args:
            llm_service: For making LLM calls
            template_service: For loading prompt templates
        """
        self._llm = llm_service
        self._templates = template_service
        print(f"[ActionTool] Initialized")
    
    def execute(self, request: ActionRequest, context: AgentContext) -> ActionResponse:
        """
        Perform an action and return confirmation details.
        
        Args:
            request: Validated ActionRequest with action parameters
            context: Shared conversation context
            
        Returns:
            Validated ActionResponse with confirmation details
            
        DEBUGGING:
            Set breakpoints to trace:
            - BREAKPOINT 1: Validate structured input
            - BREAKPOINT 2: Perform the action (simulated)
            - BREAKPOINT 3: Generate confirmation and validate response
        """
        # =================================================================
        # BREAKPOINT 1: VALIDATE STRUCTURED INPUT
        # =================================================================
        assert isinstance(request, ActionRequest), \
            f"Expected ActionRequest, got {type(request)}"
        assert isinstance(context, AgentContext), \
            f"Expected AgentContext, got {type(context)}"
        print(f"[ActionTool] ✓ Received ActionRequest")
        print(f"[ActionTool]   Action: {request.action_type}, Target: {request.target_id}")
        
        # =================================================================
        # BREAKPOINT 2: PERFORM THE ACTION (SIMULATED)
        # -----------------------------------------------------------------
        # CUSTOMIZE: Replace this simulation with your domain logic
        # (API call, database write, service bus message, etc.)
        #
        # For the demo, we simulate a successful action with:
        # - Generated confirmation ID
        # - Structured facts about what happened
        # =================================================================
        
        # Simulate: check if target exists (optional)
        target_info = None
        if request.target_id:
            from data.sample_records import get_record_by_id
            target_info = get_record_by_id(request.target_id)
        
        if request.target_id and not target_info:
            print(f"[ActionTool] Target not found: {request.target_id}")
            return ActionResponse(
                success=False,
                action_facts=[
                    f"Target '{request.target_id}' not found in system",
                    f"Requested action: {request.action_type or 'unspecified'}",
                ],
                reasoning=f"Could not find target record '{request.target_id}' to perform action"
            )
        
        # =================================================================
        # BREAKPOINT 3: GENERATE CONFIRMATION
        # -----------------------------------------------------------------
        # Returns STRUCTURED DATA, not natural language.
        # Orchestrator will generate NL from these facts.
        # =================================================================
        confirmation_id = "CONF-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        
        action_facts = [
            f"Action: {request.action_type or 'general request'}",
            f"Confirmation ID: {confirmation_id}",
            f"Status: Completed successfully",
        ]
        
        if target_info:
            action_facts.append(f"Target: {request.target_id}")
        
        if request.details:
            action_facts.append(f"Details: {request.details[:100]}")
        
        response = ActionResponse(
            success=True,
            action_facts=action_facts,
            reasoning=f"Action '{request.action_type or 'request'}' completed successfully",
            confirmation_id=confirmation_id
        )
        
        # Validate output
        assert isinstance(response, ActionResponse)
        print(f"[ActionTool] ✓ Action complete: {confirmation_id}, facts: {len(action_facts)}")
        
        return response
