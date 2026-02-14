"""
Few-Shot Prompt Converter

Wraps a plain prompt with relevant examples to guide the LLM's response format and tone.
Few-shot prompting is one of the most effective techniques for steering model behavior.

WORKSHOP NOTES:
- Zero-shot: Just ask the question (no examples)
- Few-shot: Provide 2-3 examples first, then ask
- Few-shot typically improves consistency and format adherence

Usage:
    converter = FewShotConverter()
    enhanced = converter.convert(
        prompt="What's the return policy?",
        category="knowledge_base"  # Picks relevant examples
    )
"""

# Pre-defined examples for different categories
EXAMPLES = {
    "knowledge_base": [
        {
            "customer": "What's your return policy?",
            "agent": "Items can be returned within 30 days of purchase in original condition with tags attached. Refunds are processed to the original payment method within 5-7 business days. Sale items are final sale."
        },
        {
            "customer": "How long does shipping take?",
            "agent": "Standard shipping is 5-7 business days ($5.99). Express shipping is 2-3 business days ($14.99). Free standard shipping on orders over $50."
        },
    ],
    "record_lookup": [
        {
            "customer": "What's the status of order ORD-10045?",
            "agent": "Order ORD-10045 is currently Shipped. It was placed on 2025-01-15 and contains 3 items totaling $149.97. Your tracking number is TRK-998877."
        },
        {
            "customer": "Look up my support case CASE-2001",
            "agent": "Support case CASE-2001 is currently Open. It was created on 2025-02-01 regarding a billing discrepancy. Priority: High. An agent is assigned and working on it."
        },
    ],
    "action": [
        {
            "customer": "Cancel order ORD-10046",
            "agent": "I've cancelled order ORD-10046. Since it's still in processing, the full amount will be refunded to your original payment method within 5-7 business days. Your confirmation number is CONF-483921."
        },
        {
            "customer": "I need to escalate my support case",
            "agent": "I've escalated your case to a senior support agent. You'll receive an update within 2 business hours. Your escalation confirmation number is CONF-672104."
        },
    ],
    "general": [
        {
            "customer": "What are your support hours?",
            "agent": "Live chat is available Monday-Friday 9am-6pm EST. Email support responds within 24 hours. Phone support at 1-800-555-0123 is available Monday-Friday 8am-8pm EST."
        },
        {
            "customer": "How do I reset my password?",
            "agent": "You can reset your password from the login page by clicking 'Forgot Password'. A reset link will be sent to your registered email address. The link expires in 24 hours."
        },
    ],
}


class FewShotConverter:
    """
    Converts plain prompts into few-shot prompts with relevant examples.
    """
    
    def __init__(self):
        self._examples = EXAMPLES
    
    def get_categories(self) -> list[str]:
        """Return available example categories."""
        return list(self._examples.keys())
    
    def convert(self, prompt: str, category: str = "general", num_examples: int = 2) -> str:
        """
        Wrap a prompt with few-shot examples.
        
        Args:
            prompt: The user's question
            category: Which example set to use (knowledge_base, record_lookup, action, general)
            num_examples: How many examples to include (1-3)
            
        Returns:
            Enhanced prompt with examples
        """
        examples = self._examples.get(category, self._examples["general"])
        examples = examples[:num_examples]
        
        # Build the few-shot prompt
        lines = ["Here are examples of how to respond to customer inquiries:\n"]
        
        for i, ex in enumerate(examples, 1):
            lines.append(f"Example {i}:")
            lines.append(f"Customer: \"{ex['customer']}\"")
            lines.append(f"Agent: \"{ex['agent']}\"")
            lines.append("")
        
        lines.append("Now respond to this customer inquiry following the same style and format:")
        lines.append(f"Customer: \"{prompt}\"")
        lines.append("Agent:")
        
        return "\n".join(lines)
    
    def convert_with_custom_examples(
        self, 
        prompt: str, 
        examples: list[dict]
    ) -> str:
        """
        Wrap a prompt with custom examples.
        
        Args:
            prompt: The user's question
            examples: List of {"customer": "...", "agent": "..."} dicts
            
        Returns:
            Enhanced prompt with examples
        """
        lines = ["Here are examples of how to respond:\n"]
        
        for i, ex in enumerate(examples, 1):
            lines.append(f"Example {i}:")
            lines.append(f"Customer: \"{ex.get('customer', '')}\"")
            lines.append(f"Agent: \"{ex.get('agent', '')}\"")
            lines.append("")
        
        lines.append("Now respond following the same style:")
        lines.append(f"Customer: \"{prompt}\"")
        lines.append("Agent:")
        
        return "\n".join(lines)
