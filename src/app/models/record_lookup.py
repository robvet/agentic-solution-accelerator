"""
Record Lookup Models - Request/Response schemas for the record lookup tool.

=============================================================================
PATTERN: RECORD LOOKUP
=============================================================================

This is a REFERENCE IMPLEMENTATION showing the "entity-driven data lookup"
pattern. The tool searches for a record by key (ID, number, code), then
returns structured status facts — NOT natural language.

WHEN TO USE THIS PATTERN:
  - User wants to check the status of something they own/created
  - Lookup is by a unique identifier (order number, case ID, ticket number)
  - Response is structured facts about the found (or not found) record

REAL-WORLD EXAMPLES:
  - Order status lookup (e-commerce, shipping tracking)
  - Case/ticket status (support, claims, incidents)
  - Account information (balance, membership tier, subscription)
  - Appointment/reservation status (scheduled, confirmed, cancelled)

ARCHITECTURAL PATTERN:
  - Tool returns STRUCTURED DATA (status_facts, found/not-found)
  - Orchestrator generates NATURAL LANGUAGE from structured data
  - Single point of NL generation for consistency and control
=============================================================================
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class RecordLookupRequest(BaseModel):
    """
    Request to look up a record by identifier.
    
    The LLM extracts the record ID from the user's message via
    entity extraction in ClassificationResponse.
    
    Example:
        request = RecordLookupRequest(record_id="ORD-12345")
        response = record_lookup_tool.execute(request, context)
    """
    
    # The primary record identifier to look up
    # Example: "ORD-12345", "CASE-789", "ACCT-001"
    record_id: Optional[str] = Field(
        default=None,
        description="The record identifier to look up (e.g., order number, case ID)"
    )


class RecordLookupResponse(BaseModel):
    """
    Structured output from the record lookup tool.
    
    NOTE: No 'message' field. The Orchestrator generates natural language
    from the structured status_facts. This ensures consistent NL generation.
    """
    
    # Whether the record was found in the data store
    found: bool = Field(
        description="Whether the record was found"
    )
    
    # List of structured facts about the record's status
    # Example: ["Order: ORD-12345", "Status: Shipped", "ETA: Dec 15"]
    status_facts: List[str] = Field(
        description="List of status details about the record"
    )
    
    # Chain-of-thought explanation for debugging and audit
    reasoning: str = Field(
        description="Brief explanation of the lookup result"
    )
    
    # The identifier that was looked up (echo back for confirmation)
    record_id: Optional[str] = Field(
        default=None,
        description="The record identifier that was looked up"
    )
    
    # Current status of the record (for structured access)
    status: Optional[str] = Field(
        default=None,
        description="Current status of the record (e.g., Active, Shipped, Pending)"
    )
