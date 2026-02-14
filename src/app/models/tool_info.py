"""
Tool Info Model - Metadata schema for registered tools.

=============================================================================
TOOL REGISTRATION SCHEMA
=============================================================================

Defines the metadata stored for each tool in the ToolRegistry.
Each registered tool carries:
  - name: Unique identifier used for routing (e.g., "knowledge_base")
  - description: Verbose text injected into LLM prompts for intent routing
  - capabilities: Short human-readable summary for fallback messages and UI
  - tool_class: The Python class to instantiate when the tool is selected

This model is used by ToolRegistry and can be imported anywhere that
needs to inspect tool metadata (orchestrator, UI, tests, etc.).

DESIGN DECISIONS:
  - Pydantic BaseModel for consistency with all other models in the project
  - arbitrary_types_allowed=True because Type[Any] is not a standard JSON type
  - Separate 'description' (for LLM) vs 'capabilities' (for humans)
=============================================================================
"""

from typing import Type, Any
from pydantic import BaseModel, Field


class ToolInfo(BaseModel):
    """
    Metadata about a registered tool.
    
    Think of this like a ServiceDescriptor in .NET DI:
    it holds the class type and metadata, but doesn't instantiate it
    until the registry's get() method is called.
    """
    model_config = {"arbitrary_types_allowed": True}
    
    # Unique identifier — must match intent classification output
    # Example: "knowledge_base", "record_lookup", "action"
    name: str = Field(
        min_length=1,
        description="Unique tool identifier used for routing"
    )
    
    # Verbose description injected into LLM routing prompt
    # The LLM reads this to decide which tool handles a request
    # Example: "Answers general questions using a grounded knowledge base"
    description: str = Field(
        min_length=1,
        description="Detailed description for LLM intent routing"
    )
    
    # Short human-readable summary for fallback messages and UI display
    # Example: "policies, FAQs, general questions"
    capabilities: str = Field(
        min_length=1,
        description="Short capability summary for display in fallback messages and dashboards"
    )
    
    # The Python class to instantiate when this tool is selected
    # Stored as a type reference, instantiated on demand by ToolRegistry.get()
    tool_class: Type[Any] = Field(
        description="The tool class to instantiate when selected"
    )
