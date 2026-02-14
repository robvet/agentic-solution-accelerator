"""
Sample Knowledge Base - Grounding data for the knowledge base tool.

=============================================================================
PLACEHOLDER DATA - Replace with your domain knowledge
=============================================================================

This is the knowledge base that the LLM uses to answer questions.
The LLM can ONLY use information from this data - it cannot make things up.

In a real application, this might come from:
  - A database
  - A vector store / RAG system  
  - An API call to a knowledge management system
  - A CMS or documentation platform

For the accelerator, we use a simple dictionary to keep things clear.
Replace these sample topics with your domain-specific knowledge.
=============================================================================
"""

KNOWLEDGE_BASE = {
    "returns": (
        "Return Policy: "
        "Items can be returned within 30 days of purchase. "
        "Items must be in original condition with tags attached. "
        "Refunds are processed to the original payment method within 5-7 business days. "
        "Sale items are final sale and cannot be returned. "
        "Exchanges are available for size or color changes within the return window."
    ),
    
    "shipping": (
        "Shipping Information: "
        "Standard shipping is 5-7 business days and costs $5.99. "
        "Express shipping is 2-3 business days and costs $14.99. "
        "Free standard shipping on orders over $50. "
        "International shipping available to select countries, 10-15 business days. "
        "Tracking numbers are sent via email once the order ships."
    ),
    
    "account": (
        "Account Information: "
        "Accounts can be created with an email address and password. "
        "Two account tiers: Standard (free) and Premium ($9.99/month). "
        "Premium members get free express shipping and early access to sales. "
        "Account data can be exported or deleted upon request. "
        "Password resets are sent to the registered email address."
    ),
    
    "support": (
        "Support Hours: "
        "Live chat available Monday-Friday 9am-6pm EST. "
        "Email support responds within 24 hours. "
        "Phone support: 1-800-555-0123, Monday-Friday 8am-8pm EST. "
        "Holiday hours may vary - check our website for updates. "
        "For urgent issues outside business hours, use the emergency form on our website."
    ),
    
    "pricing": (
        "Pricing Policy: "
        "All prices are in USD and include applicable taxes. "
        "Price match available within 14 days of purchase if price drops. "
        "Bulk discounts available for orders of 10+ items: 10% off. "
        "Student discount: 15% off with valid .edu email verification. "
        "Seasonal sales occur quarterly with discounts up to 40% off."
    ),
}


def get_formatted_knowledge_base() -> str:
    """
    Format the knowledge base as a readable string for prompt injection.
    
    Returns a string like:
        [RETURNS]: Return Policy: Items can be returned...
        [SHIPPING]: Shipping Information: Standard shipping...
    """
    lines = []
    for topic, content in KNOWLEDGE_BASE.items():
        lines.append(f"[{topic.upper()}]: {content}")
    return "\n\n".join(lines)
