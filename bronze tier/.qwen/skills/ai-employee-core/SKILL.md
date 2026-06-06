---
name: ai-employee-core
description: |
  Core AI Employee skills for managing Obsidian vault, processing tasks,
  and executing autonomous workflows. Use for all Personal AI Employee operations.
---

# AI Employee Core Skills

Core competencies for the Personal AI Employee Bronze Tier.

## Skill: Process Needs Action Folder

**Purpose:** Process all files in the Needs_Action folder and create action plans.

**When to use:**
- New files appear in /Needs_Action
- Scheduled processing time
- Manual trigger from Dashboard

**Steps:**
1. Read Company_Handbook.md for rules and thresholds
2. Read each file in /Needs_Action
3. Categorize by type (email, whatsapp, file_drop, etc.)
4. Create action plan in /Plans/ with checkboxes
5. Execute non-sensitive actions
6. Create approval requests for sensitive actions
7. Update Dashboard.md
8. Move processed files to appropriate folders

**Output:**
- Plan files in /Plans/
- Approval requests in /Pending_Approval/
- Updated Dashboard.md

---

## Skill: Create Action Plan

**Purpose:** Create a structured plan for completing a task.

**Template:**
```markdown
---
created: {{timestamp}}
status: pending
task_type: {{type}}
source_file: {{filename}}
---

## Objective
{{Clear statement of what needs to be accomplished}}

## Steps
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3

## Required Approvals
{{List any approvals needed}}

## Notes
{{Additional context}}
```

---

## Skill: Human-in-the-Loop Approval

**Purpose:** Request human approval for sensitive actions.

**When required:**
- Payments ≥ $100 or to new payees
- Email to unknown contacts
- Any irreversible action
- Actions outside defined rules

**Process:**
1. Create approval file in /Pending_Approval/
2. Include full details of proposed action
3. Wait for human to move to /Approved/ or /Rejected/
4. Execute only if moved to /Approved/
5. Log the action
6. Move approval file to /Done/

**Approval File Template:**
```markdown
---
type: approval_request
action: {{action_type}}
created: {{timestamp}}
expires: {{expiry_timestamp}}
status: pending
---

## Proposed Action
{{Detailed description}}

## Details
- Field 1: Value 1
- Field 2: Value 2

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

---

## Skill: Update Dashboard

**Purpose:** Keep Dashboard.md current with system status.

**What to update:**
- Last updated timestamp
- System status (Running/Stopped)
- Folder counts (Needs_Action, Pending_Approval, etc.)
- Recent activity log
- Completed tasks
- Alerts and bottlenecks

**Frequency:**
- After processing each file
- Every 5 minutes during operation
- On status changes

---

## Skill: Log Actions

**Purpose:** Maintain audit trail of all AI actions.

**Log format (JSON):**
```json
{
  "timestamp": "2026-03-17T10:30:00Z",
  "action_type": "email_send",
  "actor": "ai_employee",
  "target": "client@example.com",
  "parameters": {"subject": "Invoice #123"},
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success"
}
```

**Storage:** /Logs/YYYY-MM-DD.json

---

## Skill: Generate Weekly Briefing

**Purpose:** Create CEO briefing summarizing week's activity.

**When:** Scheduled (e.g., Monday 7 AM) or on demand

**Content:**
- Executive summary
- Revenue this week
- Completed tasks
- Bottlenecks identified
- Proactive suggestions
- Upcoming deadlines

**Output:** /Briefings/YYYY-MM-DD_Briefing.md

---

## Skill: File Movement

**Purpose:** Move files between folders as tasks progress.

**Workflow:**
```
Needs_Action → Plans → Pending_Approval → Approved → Done
                              ↓
                          Rejected → Done (with notes)
```

**Rules:**
- Never delete files without approval
- Keep original filename when moving
- Update Dashboard after moves
- Log all movements

---

## Skill: Read Company Handbook

**Purpose:** Consult rules and thresholds before acting.

**When to consult:**
- Before any action outside routine processing
- When uncertain about approval thresholds
- When handling sensitive categories (payments, legal, medical)
- When error conditions occur

**Key sections:**
- Rules of Engagement
- Financial Rules
- Security Protocols
- Stop Conditions

---

## Skill: Error Recovery

**Purpose:** Handle errors gracefully.

**Process:**
1. Log the error with full context
2. Categorize error (transient, auth, logic, data, system)
3. Apply recovery strategy:
   - Transient: Retry with exponential backoff
   - Auth: Alert human, pause operations
   - Logic: Queue for human review
   - Data: Quarantine and alert
   - System: Attempt restart, alert human
4. Update Dashboard with error status
5. Create incident file in /Needs_Action/ if human action needed

---

## Skill: Ralph Wiggum Persistence

**Purpose:** Continue working until task is complete.

**Pattern:**
1. Receive task prompt
2. Work on task
3. Check if complete (all files in Done, or completion signal output)
4. If incomplete, re-inject prompt with context
5. Repeat until complete or max iterations

**Completion detection:**
- All files moved from Needs_Action to Done
- Output contains completion signal
- Task state file shows 'completed'

---

## Quick Reference: Folder Structure

| Folder | Purpose | AI Can Write | AI Can Delete |
|--------|---------|--------------|---------------|
| /Inbox | Raw incoming | ✅ | ❌ |
| /Needs_Action | Pending processing | ✅ | ❌ (move only) |
| /Plans | Action plans | ✅ | ❌ (move only) |
| /Pending_Approval | Awaiting human | ✅ | ❌ (move only) |
| /Approved | Approved actions | ✅ | ❌ (move only) |
| /Rejected | Declined actions | ✅ | ❌ (move only) |
| /Done | Completed items | ✅ | ❌ |
| /Logs | Audit logs | ✅ | ❌ |
| /Briefings | CEO briefings | ✅ | ❌ |
| /Accounting | Financial records | ✅ | ❌ |

---

## Quick Reference: Approval Thresholds

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email (known contact) | Simple replies | New contacts, bulk |
| Email (unknown) | Never | All |
| Payment (< $50, existing) | ✅ | ❌ |
| Payment (≥ $100 or new) | ❌ | ✅ |
| Social post (scheduled) | ✅ | ❌ |
| Social post (reply/DM) | ❌ | ✅ |
| File delete | ❌ | ✅ |
| Move outside vault | ❌ | ✅ |

---

*AI Employee Core Skills v0.1 - Bronze Tier*
