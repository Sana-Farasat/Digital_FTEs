---
name: ai-employee-core
description: |
  Core AI Employee skills for managing Obsidian vault, processing tasks,
  Gmail/LinkedIn automation, and executing autonomous workflows.
  Use for all Personal AI Employee operations.
---

# AI Employee Core Skills

Core competencies for the Personal AI Employee Silver Tier.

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

## Skill: Gmail Email Triage

**Purpose:** Process incoming emails and draft appropriate responses.

**When to use:**
- New EMAIL_*.md files in /Needs_Action
- Scheduled email processing (every 2 hours)

**Process:**
1. Read email content and headers
2. Categorize email:
   - **Urgent**: Contains keywords (urgent, asap, invoice, payment, deadline)
   - **Important**: From known contacts, business-related
   - **Normal**: Routine correspondence
   - **Low Priority**: Newsletters, promotions

3. For each category:
   - **Urgent**: Create plan, draft response within 1 hour
   - **Important**: Create plan, draft response within 4 hours
   - **Normal**: Create plan, draft response within 24 hours
   - **Low Priority**: Archive or batch process weekly

4. Draft response following Company Handbook tone guidelines
5. For known contacts with simple queries: Auto-draft reply
6. For unknown contacts or complex matters: Create approval request

**Email Response Templates:**

```markdown
### Simple Acknowledgment (known contact)
Dear {{name}},

Thank you for your email. I've received your message and will review it shortly.

Best regards,
{{your_name}}

### Invoice Inquiry
Dear {{name}},

Thank you for reaching out regarding invoice #{{number}}.

I'm reviewing this now and will get back to you with an update within 24 hours.

Best regards,
{{your_name}}

### Meeting Request
Dear {{name}},

Thank you for the meeting request. Let me check my calendar and confirm a time that works.

I'll follow up with available slots shortly.

Best regards,
{{your_name}}
```

**Output:**
- Draft email in /Pending_Approval/ (if approval needed)
- Mark original email as processed
- Log action to /Logs/

---

## Skill: Gmail Send Email

**Purpose:** Send emails via Gmail API or MCP server.

**When to use:**
- Approved email drafts ready to send
- Automated responses within rules

**Process:**
1. Check if email requires approval (see Company_Handbook thresholds)
2. If approval needed:
   - Create file in /Pending_Approval/ with full email content
   - Wait for human to move to /Approved/
3. If no approval needed or approved:
   - Use Gmail MCP or API to send
   - Log the action
   - Move to /Done/

**Email MCP Usage:**
```bash
# Send email via MCP
claude -p "Send email using email-mcp server:
  To: {{recipient}}
  Subject: {{subject}}
  Body: {{body}}
  CC: {{cc if any}}
"
```

**Approval Thresholds:**
- ✅ Auto-send: Simple replies to known contacts
- ⚠️ Require approval: New contacts, bulk emails, emails with attachments

---

## Skill: LinkedIn Profile Management

**Purpose:** Maintain and optimize LinkedIn profile presence.

**When to use:**
- Weekly profile optimization
- After completing major projects
- When generating sales content

**Process:**
1. Use browsing-with-playwright skill to access LinkedIn
2. Navigate to profile page
3. Update sections as needed:
   - **Headline**: Ensure it reflects current role/value proposition
   - **About**: Update with recent achievements
   - **Experience**: Add new positions/projects
   - **Skills**: Add relevant new skills
   - **Featured**: Add recent work samples

**LinkedIn Automation Steps:**
```
1. Navigate to linkedin.com
2. Log in (if session expired)
3. Click "Me" → "View Profile"
4. Click pencil icon to edit sections
5. Update content
6. Save changes
7. Screenshot for audit log
```

**Output:**
- Updated profile sections
- Screenshot in /Logs/
- Entry in Dashboard.md

---

## Skill: LinkedIn Content Posting

**Purpose:** Create and post engaging content on LinkedIn to generate business leads.

**When to use:**
- Scheduled posting (3x per week: Mon/Wed/Fri 9 AM)
- After completing client projects
- When sharing industry insights
- For company announcements

**Content Types:**
1. **Project Completion**: Share success story
2. **Industry Insight**: Share expertise/tips
3. **Thought Leadership**: Opinion on industry trends
4. **Engagement**: Respond to trending topics

**Post Creation Process:**
1. Identify topic from Business_Goals.md or recent achievements
2. Draft post following LinkedIn best practices:
   - Hook in first 2 lines (visible before "see more")
   - Clear value proposition
   - Call-to-action at end
   - 3-5 relevant hashtags
   - Keep under 1,300 characters for optimal engagement

3. Create post file in /Plans/ for review:
```markdown
---
type: linkedin_post
topic: {{topic}}
scheduled_date: {{date}}
status: draft
---

## Post Content

{{post text}}

## Hashtags
#{{hashtag1}} #{{hashtag2}} #{{hashtag3}}

## To Approve
Move to /Approved/ to schedule/post

## To Reject
Move to /Rejected/
```

4. After approval, use browsing-with-playwright to post:
   - Navigate to linkedin.com
   - Click "Start a post"
   - Enter post content
   - Add hashtags
   - Click "Post"
   - Screenshot confirmation

**Post Templates:**

```markdown
### Project Completion Post
🎉 Project Complete!

Just wrapped up {{project_name}} for {{client_name}}.

Key achievements:
✅ {{achievement_1}}
✅ {{achievement_2}}
✅ {{achievement_3}}

Proud of what we accomplished together!

#{{industry}} #{{service}} #Success

### Industry Insight Post
💡 Quick tip for {{target_audience}}:

{{problem_statement}}

Here's what works:
1. {{tip_1}}
2. {{tip_2}}
3. {{tip_3}}

What's your experience been? Share below! 👇

#{{hashtag1}} #{{hashtag2}} #Tips

### Thought Leadership Post
Unpopular opinion: {{contrarian_view}}

Here's why I believe this:

{{reasoning_paragraph_1}}

{{reasoning_paragraph_2}}

Agree or disagree? Let's discuss in the comments.

#{{industry}} #Leadership #Discussion
```

**Output:**
- Posted content on LinkedIn
- Screenshot in /Logs/
- Entry in Dashboard.md under "Social Activity"

---

## Skill: LinkedIn Lead Generation

**Purpose:** Identify and engage potential leads on LinkedIn.

**When to use:**
- Daily engagement (15 min/day)
- When expanding business network
- After posting content (engage with commenters)

**Process:**
1. Search for target audience using LinkedIn search
2. Review profiles of potential leads
3. Engage with their content (like/comment)
4. Send personalized connection requests (max 20/day)
5. Follow up with new connections after 3 days

**Connection Request Template:**
```
Hi {{name}},

I noticed your work in {{industry/field}} and was impressed by {{specific_detail}}.

I'd love to connect and share insights about {{common_interest}}.

Looking forward to connecting!

Best,
{{your_name}}
```

**Engagement Rules:**
- Never send automated messages that feel spammy
- Always personalize based on profile
- Max 20 connection requests/day to avoid LinkedIn restrictions
- Engage genuinely with content before connecting

**Output:**
- New connections logged in /Accounting/Leads.md
- Engagement activity in /Logs/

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
