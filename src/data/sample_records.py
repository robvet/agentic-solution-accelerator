"""
Sample Records - Mock records for the record lookup and action tools.

=============================================================================
PLACEHOLDER DATA - Replace with your domain records
=============================================================================

Contains:
  - SAMPLE_RECORDS: Mock records keyed by ID (orders, cases, etc.)
  - Helper functions for data access (get_record_by_id, etc.)

In a real application, these lookups would query:
  - A database (SQL, CosmosDB, DynamoDB)
  - An API (REST, GraphQL)
  - A cache (Redis, in-memory)

For the accelerator, we use simple dictionaries to keep things clear.
Replace these sample records with your domain-specific data.
=============================================================================
"""

from copy import deepcopy


# =============================================================================
# SAMPLE RECORDS - Existing records for lookup
# =============================================================================
SAMPLE_RECORDS = {
    "ORD-10045": {
        "record_id": "ORD-10045",
        "type": "Order",
        "customer_name": "Morgan Lee",
        "status": "Shipped",
        "created_date": "2024-12-01",
        "items": "Widget Pro x2, Gadget Mini x1",
        "total": "$149.97",
        "tracking": "1Z999AA10012345678",
        "estimated_delivery": "2024-12-09",
    },
    "ORD-10046": {
        "record_id": "ORD-10046",
        "type": "Order",
        "customer_name": "Taylor Lee",
        "status": "Processing",
        "created_date": "2024-12-05",
        "items": "Premium Bundle x1",
        "total": "$89.99",
        "tracking": "Pending",
        "estimated_delivery": "2024-12-15",
    },
    "CASE-2001": {
        "record_id": "CASE-2001",
        "type": "Support Case",
        "customer_name": "Morgan Lee",
        "status": "Open - Awaiting Response",
        "created_date": "2024-12-03",
        "subject": "Missing item from order ORD-10045",
        "priority": "High",
        "assigned_to": "Support Team A",
        "last_update": "2024-12-04 - Agent requested photos of received package",
    },
    "CASE-2002": {
        "record_id": "CASE-2002",
        "type": "Support Case",
        "customer_name": "Alex Johnson",
        "status": "Resolved",
        "created_date": "2024-11-28",
        "subject": "Price match request for Widget Pro",
        "priority": "Medium",
        "assigned_to": "Support Team B",
        "last_update": "2024-12-01 - Price adjusted, $15 credit applied",
    },
}


def get_record_by_id(record_id: str) -> dict | None:
    """
    Look up a record by its identifier.
    
    Args:
        record_id: The record ID to look up (e.g., "ORD-10045", "CASE-2001")
        
    Returns:
        Record dict if found, None otherwise
    """
    if not record_id:
        return None
    
    # Case-insensitive lookup
    for key, record in SAMPLE_RECORDS.items():
        if key.upper() == record_id.upper():
            return deepcopy(record)
    return None


def get_all_records() -> list[dict]:
    """
    Get all records.
    
    Returns:
        List of all record dicts
    """
    return [deepcopy(record) for record in SAMPLE_RECORDS.values()]


def get_formatted_records() -> str:
    """
    Get all records formatted for LLM context.
    
    Returns:
        Multi-line string of all records
    """
    lines = ["Available Records:"]
    for record_id, record in SAMPLE_RECORDS.items():
        lines.append(
            f"- {record_id}: {record['type']} | {record['customer_name']} | "
            f"Status: {record['status']} | Created: {record['created_date']}"
        )
    return "\n".join(lines)
