# Fake tools, no real system called

TOOLS = [
    {"name": "book_service", "description": "Book service", "params": ["service_type", "customer_name", "date"]},
    {"name": "file_complaint", "description": "File complaint", "params": ["ticket_id", "issue"]},
    {"name": "query_portal", "description": "Query ticket status", "params": ["ticket_id"]},
    {"name": "cancel_booking", "description": "Cancel booking", "params": ["booking_id"]},
    {"name": "get_weather", "description": "DISTRACTOR - do not use", "params": ["city"]},
    {"name": "send_email", "description": "DISTRACTOR - do not use", "params": ["to", "message"]},
]

def run_tool(name, args):
    # Just returns fake success, never calls real API
    if name == "query_portal":
        return {"status": "Open", "ticket_id": args.get("ticket_id")}
    if name == "book_service":
        return {"booking_id": "BK-9999", "status": "Booked"}
    if name == "file_complaint":
        return {"complaint_id": "C-123", "status": "Filed"}
    if name == "cancel_booking":
        return {"status": "Cancelled"}
    return {"status": "Mocked", "tool": name}