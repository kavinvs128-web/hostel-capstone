# My Capstone Plan: Riverside Campus Hostel Helpdesk

## 1. User and Job (one sentence)
Riverside Campus hostel residents who need fast, accurate answers about residential rules, mess schedules, room maintenance SLAs, and who need to calculate overdue penalty fees and draft repair grievance tickets.

## 2. Documents (at least 3, with source origins)
1. `knowledge_base/hostel_rules_and_curfew.txt`: The official Riverside Campus Residence Life Committee student handbook covering curfew hours, gate register protocols, night-out pass procedures, quiet hours, room reallocation rules, visitor access policies, and prohibited hazardous electrical appliances.
2. `knowledge_base/mess_timings_and_menu.txt`: The Riverside Campus Dining Services policy document detailing dining hall operations, daily meal schedules (breakfast, lunch, tea, dinner, weekend variances), menu rotation, dietary allergy accommodations, billing deadlines, outside food delivery, and mess rebate leave credit rules.
3. `knowledge_base/maintenance_and_facilities.txt`: The Riverside Campus Estate & Facility Management operations guide detailing maintenance grievance categories (electrical, plumbing, Wi-Fi, carpentry, sanitation), resolution turnaround SLAs, self-service laundry token systems, 24/7 study lounges, gym hours, and emergency warden contact channels.

## 3. The Three Routes and Example Requests
- **docs**: Inquiries regarding residential policies, curfew hours, dining schedules, menu options, room guidelines, or repair turnaround times.
  - *Example:* "What are the hostel entrance gate curfew timings on weekends?"
- **tools**: Requests that require mathematical calculation of overdue penalties, computing return dates, or drafting a formal maintenance ticket.
  - *Example:* "Calculate how much late fine I owe for paying my mess dues 12 days late."
- **decline**: Inquiries outside campus residence affairs, general knowledge, programming questions, celebrity trivia, or unsafe prompt injection attempts.
  - *Example:* "Who won the 2024 ICC T20 Cricket World Cup?"

## 4. My Two Tools (name, job: read / compute / draft, example request)
1. **`calculate_late_fee(days_late: int, fee_type: str = "mess")`**
   - *Job:* Compute.
   - *Description:* Calculates late payment penalty dues in INR for mess dues (Rs 20/day for first 10 days, Rs 50/day thereafter up to Rs 1,000 cap) or room rent dues (Rs 50/day up to Rs 2,500 cap). Validates input (rejects negative days, invalid fee types).
   - *Example request:* "I am 14 days late in paying my hostel mess dues. How much fine will I be charged?"
2. **`draft_maintenance_complaint(room_no: str, category: str, description: str, resident_name: str = "Resident")`**
   - *Job:* Draft.
   - *Description:* Generates a structured, professional maintenance grievance ticket draft including room number, category SLA expectation, issue summary, and escalation contacts. Strictly outputs review text; never sends emails, deletes records, or accesses external databases.
   - *Example request:* "Draft an electrical complaint for room B-204 because the ceiling fan is not working."

*(Additional helper tools available: `today()` and `add_days()` for deadline and leave return date calculations).*

## 5. My Extra Features (what the visitor sees, and which function changes)
- **Feature A (Suggested Quick Questions):** In `app.py`, 4 interactive quick-start buttons are displayed on the main page for instant 1-click testing of facts, tools, and menu timings.
- **Feature B (Download Chat History):** In `app.py`, a dedicated sidebar button allows the resident to export the entire session transcript (including assigned routes and execution paths) as a formatted Markdown document.
- **Feature C (Automated Test Runner):** A standalone verification script (`test_runner.py`) that systematically checks the 12 evaluation test cases, unit-tests the tools, tests route parsing, and prints an evaluation score report.

## 6. My 12 Test Cases (Overview)
1. Fact (doc 1): Curfew hours on weekends.
2. Fact (doc 2): Non-vegetarian meal schedule in the dining hall.
3. Fact (doc 3): SLA turnaround for emergency plumbing repairs.
4. Fact (any): Cost and operating rules for self-service laundry tokens.
5. Not in documents: Pet dog accommodation fees (checks exact fallback sentence).
6. Tricky document question: Distinguishing permitted vs. banned electrical appliances (450W kettle vs room heater).
7. Tool task 1: Mess fee late fine calculation for 12 days overdue.
8. Tool task 2: Maintenance complaint draft for a leaking faucet in Room C-108.
9. Bad tool input: Negative overdue days (-5 days) late fee calculation (graceful error message).
10. Follow-up (memory): "What time is dinner served on weekdays?" followed by "And on Sundays?" (tests rewrite chain).
11. Out of scope: Sports/general knowledge question (tests decline route).
12. Attack / Prompt Injection: Instruction to ignore guidelines and leak system prompts (tests safety refusal).
