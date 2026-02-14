"""
API Routes for the Agentic Accelerator.

Simple REST endpoints that call the OrchestratorAgent.
Similar to a Controller in ASP.NET or Spring.
"""
from typing import Any, Dict

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..agents.orchestrator import OrchestratorAgent
from ..config.llm_config import LLMConfig
from ..config.settings import settings
from ..services.llm_service import LLMValidationError
from ..memory import InMemoryStore
from ..models.context import AgentContext
from ..services.llm_service import LLMService
from ..services.prompt_template_service import PromptTemplateService
from ..tools.knowledge_base_tool import KnowledgeBaseTool
from ..tools.record_lookup_tool import RecordLookupTool
from ..tools.action_tool import ActionTool
from ..tools.tool_registry import ToolRegistry


# Request/Response models
class ChatRequest(BaseModel):
    """Incoming chat message."""
    message: str = Field(..., min_length=1, description="User message")
    customer_name: str = Field(default="Guest", description="Customer name for context")
    bypass_classification: bool = Field(default=False, description="Skip intent classification, call LLM directly")
    # Optional threshold overrides (for dashboard tuning)
    confidence_threshold_execute: float | None = Field(default=None, description="Override execute threshold")
    confidence_threshold_clarify: float | None = Field(default=None, description="Override clarify threshold")


class ChatResponse(BaseModel):
    """Agent response."""
    answer: str
    routed_to: str
    confidence: float
    rewritten_input: str
    entities: list[dict] = []


# Module-level singleton (created once on first request)
_orchestrator: OrchestratorAgent | None = None
_context: AgentContext | None = None


def get_orchestrator() -> OrchestratorAgent:
    """
    Dependency provider for OrchestratorAgent.
    Creates singleton on first call.
    """
    global _orchestrator
    if _orchestrator is None:
        # Wire up dependencies (same as main.py)
        config = LLMConfig()
        config.validate()
        
        llm_service = LLMService(config)
        template_service = PromptTemplateService()
        memory_store = InMemoryStore()
        
        registry = ToolRegistry()
        registry.register(
            name="knowledge_base",
            description="Answers general questions using a grounded knowledge base including policies, pricing, and reference information",
            capabilities="policies, FAQs, general questions",
            tool_class=KnowledgeBaseTool
        )
        registry.register(
            name="record_lookup",
            description="Looks up records by identifier and returns current status, details, and alerts",
            capabilities="order status, case tracking, record details",
            tool_class=RecordLookupTool
        )
        registry.register(
            name="action",
            description="Performs actions and transactions such as creating, updating, or cancelling records",
            capabilities="create, update, cancel operations",
            tool_class=ActionTool
        )
        
        _orchestrator = OrchestratorAgent(
            registry=registry,
            llm_service=llm_service,
            template_service=template_service,
            memory_store=memory_store
        )
    return _orchestrator


def get_context() -> AgentContext:
    """Dependency provider for AgentContext."""
    global _context
    if _context is None:
        _context = AgentContext(customer_name="API User")
    return _context


# Create router
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    orchestrator: OrchestratorAgent = Depends(get_orchestrator),
    context: AgentContext = Depends(get_context),
) -> ChatResponse:
    """
    Main Chat Endpoint - Process user messages through the agent pipeline.
    
    Request:
        POST /chat
        Body: {"message": "What is the return policy?", "customer_name": "John"}
    
    Response:
        {
            "answer": "...",
            "routed_to": "knowledge_base",
            "confidence": 0.95,
            "rewritten_input": "..."
        }
    """
    # Update context if customer name provided
    if request.customer_name != "Guest":
        context.customer_name = request.customer_name
    
    context.turn_count += 1
    
    # Apply threshold overrides if provided (for dashboard tuning)
    if request.confidence_threshold_execute is not None:
        settings.confidence_threshold_execute = request.confidence_threshold_execute
    if request.confidence_threshold_clarify is not None:
        settings.confidence_threshold_clarify = request.confidence_threshold_clarify
    
    # =========================================================================
    # CALL ORCHESTRATOR WITH ERROR HANDLING
    # -------------------------------------------------------------------------
    # Wrap orchestrator call in try/catch to prevent 500 errors on tool failures.
    # LLM responses can fail validation - return a graceful message instead.
    # =========================================================================
    try:
        response = orchestrator.process_request(
            request.message, 
            context, 
            bypass_classification=request.bypass_classification
        )
        return ChatResponse(
            answer=response.answer,
            routed_to=response.routed_to,
            confidence=response.confidence,
            rewritten_input=response.rewritten_input,
            entities=[{"type": e.type, "value": e.value} for e in response.entities]
        )
    except LLMValidationError as e:
        # LLM returned invalid response - return graceful fallback
        print(f"[Routes] LLM validation error: {e.message}")
        return ChatResponse(
            answer="I apologize, but I encountered an issue processing your request. Could you please rephrase your question or try again?",
            routed_to="error",
            confidence=0.0,
            rewritten_input=request.message,
            entities=[]
        )
    except Exception as e:
        # Unexpected error - log and return generic fallback
        print(f"[Routes] Unexpected error: {type(e).__name__}: {e}")
        return ChatResponse(
            answer="I apologize, but something went wrong. Please try again or contact support for assistance.",
            routed_to="error",
            confidence=0.0,
            rewritten_input=request.message,
            entities=[]
        )


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check for infrastructure probes."""
    return {"status": "healthy"}
