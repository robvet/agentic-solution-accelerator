"""
Agentic Accelerator - Entry Point

This is the main entry point for the demo.
All dependencies are wired up explicitly here - no hidden magic.

TO DEBUG:
1. Set a breakpoint on line "response = orchestrator.process_request(...)"
2. Run with debugger (F5 in VS Code)
3. Step into (F11) to trace the full flow

OBJECTIVES DEMONSTRATED:
1. Tool Discovery - See ToolRegistry.register() and get()
2. Intent Classification - See IntentClassifier with NER and prompt rewriting
3. Prompt Engineering - See prompts/intent_prompt.txt and prompts/knowledge_base_prompt.txt
4. Context Management - See AgentContext passed through the pipeline
5. Structured I/O - See Pydantic models at every step
"""
from app.agents.orchestrator import OrchestratorAgent
from app.config.llm_config import LLMConfig
from app.memory import InMemoryStore
from app.models.context import AgentContext
from app.services.llm_service import LLMService
from app.services.prompt_template_service import PromptTemplateService
from app.tools.knowledge_base_tool import KnowledgeBaseTool
from app.tools.record_lookup_tool import RecordLookupTool
from app.tools.action_tool import ActionTool
from app.tools.tool_registry import ToolRegistry


def main():
    """
    Main entry point - wires dependencies and runs REPL.
    """
    # Load and validate configuration
    print("Loading configuration...")
    config = LLMConfig()
    config.validate()
    print(f"Execution model: {config.azure_deployment}")
    print(f"Classifier model: {config.classifier_deployment}")
    
    # Create core services
    llm_service = LLMService(config)
    template_service = PromptTemplateService()
    memory_store = InMemoryStore()
    
    # Register tools (discovery pattern)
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
    
    # Create orchestrator
    orchestrator = OrchestratorAgent(
        registry=registry,
        llm_service=llm_service,
        template_service=template_service,
        memory_store=memory_store
    )
    
    # Show registered tools
    print("\n--- Registered Tools ---")
    print(registry.get_routing_descriptions())
    
    # Create conversation context
    context = AgentContext(customer_name="Workshop Attendee")
    
    # Run REPL loop
    print("\n" + "=" * 60)
    print("Agentic Accelerator")
    print("Ask any question (policies, orders, actions, etc.)")
    print("Type 'exit' to quit")
    print("=" * 60 + "\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if not user_input:
            continue
            
        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break
        
        context.turn_count += 1
        
        # SET BREAKPOINT HERE - Step into (F11) to trace the full flow
        response = orchestrator.process_request(user_input, context)
        
        print(f"\nAgent: {response.answer}")
        print(f"       [routed: {response.routed_to}, confidence: {response.confidence:.2f}]")
        print(f"       [rewritten: {response.rewritten_input}]\n")


if __name__ == "__main__":
    main()
