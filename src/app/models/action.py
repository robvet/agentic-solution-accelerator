"""
Action Models - Request/Response schemas for the action tool.

=============================================================================
PATTERN: ACTION / TRANSACTION
=============================================================================

This is a REFERENCE IMPLEMENTATION showing the "perform action and confirm"
pattern. The tool executes a mutation (create, update, cancel), generates
confirmation artifacts (IDs, receipts), and returns structured results —
NOT natural language.

WHEN TO USE THIS PATTERN:
  - User wants to CREATE, UPDATE, or CANCEL something
  - The operation produces a confirmation or transaction ID
  - Success/failure must be clearly communicated with details

REAL-WORLD EXAMPLES:
  - Place an order (e-commerce checkout, booking)
  - Cancel a subscription (refund calculation, confirmation)
  - Submit a request (support ticket, claim, application)
  - Update a record (address change, preference update)

ARCHITECTURAL PATTERN:
  - Tool returns STRUCTURED DATA (action_facts, success/failure)
  - Orchestrator generates NATURAL LANGUAGE from structured data
  - Single point of NL generation for consistency and control
=============================================================================
"""

import random
import string

from pydantic import BaseModel, Field
from typing import Optional, List


class ActionRequest(BaseModel):
    """
    Request to perform an action or transaction.
    
    The LLM extracts relevant parameters from the user's message via
    entity extraction in ClassificationResponse.
    
    Example:
        request = ActionRequest(action_type="create_order", target_id="PROD-100")
        response = action_tool.execute(request, context)
    """
    
    # What action to perform
    # Example: "create_order", "cancel_subscription", "submit_request"
    action_type: Optional[str] = Field(
        default=None,
        description="The type of action to perform"
    )
    
    # Target entity for the action
    # Example: "PROD-100", "SUB-456", "CASE-789"
    target_id: Optional[str] = Field(
        default=None,
        description="The target entity for the action (e.g., product ID, subscription ID)"
    )
    
    # Additional details from the user's request
    details: Optional[str] = Field(
        default=None,
        description="Additional details about the requested action"
    )


class ActionResponse(BaseModel):
    """
    Structured output from the action tool.
    
    NOTE: No 'message' field. The Orchestrator generates natural language
    from the structured action_facts. This ensures consistent NL generation.
    """
    
    # Whether the action was completed successfully
    success: bool = Field(
        description="Whether the action was successful"
    )
    
    # List of structured facts about what happened
    # Example: ["Order created: ORD-ABC12", "Total: $49.99", "ETA: 3-5 days"]
    action_facts: List[str] = Field(
        description="List of details about the completed action"
    )
    
    # Chain-of-thought explanation for debugging and audit
    reasoning: str = Field(
        description="Brief explanation of the action result"
    )
    
    # Generated confirmation/transaction ID
    confirmation_id: Optional[str] = Field(
        default=None,
        description="Generated confirmation or transaction ID"
    )
