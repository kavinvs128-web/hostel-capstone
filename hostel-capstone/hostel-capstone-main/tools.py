"""Your solution's tools. A tool is a normal Python function with a clear docstring and typed inputs.
The model reads the docstring to decide when to use it.
SAFETY RULES: a tool may READ, COMPUTE or DRAFT. It must never send, delete, pay or change anything outside the app. Keep results short."""

from datetime import date, timedelta
from langchain_core.tools import tool

MAX_CHARS = 600

def clip(text, limit=MAX_CHARS):
    text = str(text)
    return text if len(text) <= limit else text[:limit] + " ...(cut)"

@tool
def today() -> str:
    """Return today's date as YYYY-MM-DD. Use it when the answer depends on the current date."""
    return date.today().isoformat()

@tool
def add_days(start_date: str, days: int) -> str:
    """Add a number of days to a date written as YYYY-MM-DD and return the new date. Use it for leave return dates, pass expiration, and deadlines."""
    try:
        return (date.fromisoformat(start_date) + timedelta(days=days)).isoformat()
    except ValueError:
        return "Please give the date as YYYY-MM-DD."

# ---- TWO CUSTOM TOOLS FOR HOSTEL HELPDESK ----

@tool
def calculate_late_fee(days_late: int, fee_type: str = "mess") -> str:
    """Calculate the late payment fine in Rupees based on overdue days and fee type ('mess' or 'rent'). Use it when a resident asks how much penalty or late fine they owe."""
    if days_late < 0:
        return "Error: Days late cannot be negative. Please provide 0 or a positive integer."
    
    clean_type = fee_type.strip().lower()
    if clean_type not in ("mess", "rent"):
        return f"Unknown fee type '{fee_type}'. Valid fee types are 'mess' (mess fee) or 'rent' (hostel room rent)."
    
    if days_late == 0:
        return f"No late fee is due for {clean_type} (0 days overdue)."
    
    if clean_type == "mess":
        # Mess rules: Rs 20/day for first 10 days, Rs 50/day thereafter, max cap Rs 1000
        if days_late <= 10:
            fine = days_late * 20
            breakdown = f"Rs 20/day x {days_late} days"
        else:
            base = 10 * 20
            extra_days = days_late - 10
            fine = min(base + (extra_days * 50), 1000)
            breakdown = f"Rs 200 (first 10 days) + Rs 50/day x {extra_days} days (capped at Rs 1000)"
        return clip(f"Mess late fee for {days_late} overdue day(s) is Rs {fine}. Breakdown: {breakdown}.")
    
    else:  # rent
        # Rent rules: Rs 50/day, max cap Rs 2500
        fine = min(days_late * 50, 2500)
        breakdown = f"Rs 50/day x {days_late} days (capped at Rs 2500)"
        return clip(f"Hostel rent late fee for {days_late} overdue day(s) is Rs {fine}. Breakdown: {breakdown}.")

@tool
def draft_maintenance_complaint(room_no: str, category: str, description: str, resident_name: str = "Resident") -> str:
    """Draft a standardized hostel maintenance ticket for repairs. It only returns text for review. It does not send or file tickets."""
    room = room_no.strip()
    cat = category.strip().title()
    desc = description.strip()
    name = resident_name.strip() or "Resident"
    
    if not room or not desc:
        return "Please provide both a valid room number and a description of the maintenance issue."
    
    valid_categories = {
        "Electrical": "Turnaround SLA: 2 to 4 hours (Emergency) / 6 to 12 hours (Standard)",
        "Plumbing": "Turnaround SLA: 2 to 4 hours (Emergency) / 6 to 12 hours (Standard)",
        "Wi-Fi": "Turnaround SLA: 12 to 24 hours (Working days)",
        "Wifi": "Turnaround SLA: 12 to 24 hours (Working days)",
        "Furniture": "Turnaround SLA: 24 to 48 hours",
        "Carpentry": "Turnaround SLA: 24 to 48 hours",
        "Sanitation": "Turnaround SLA: 12 to 24 hours",
        "Cleaning": "Turnaround SLA: 12 to 24 hours",
    }
    
    sla_info = valid_categories.get(cat, "Turnaround SLA: Standard 24 to 48 hours")
    
    ticket_draft = (
        f"--- HOSTEL MAINTENANCE GRIEVANCE DRAFT ---\n"
        f"Resident Name: {name}\n"
        f"Room Number: {room}\n"
        f"Category: {cat}\n"
        f"Expected SLA: {sla_info}\n"
        f"Issue Description: {desc}\n"
        f"Escalation Note: If unaddressed after SLA, contact Assistant Warden at Ext 4401.\n"
        f"Status: DRAFT ONLY (Please copy and submit via the Student Housing Portal)."
    )
    return clip(ticket_draft)

TOOLS = [today, add_days, calculate_late_fee, draft_maintenance_complaint]
