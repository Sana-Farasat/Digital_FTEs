---
name: linkedin-automation
description: |
  LinkedIn automation skills using Playwright MCP. Post content, engage with network,
  and generate business leads through automated LinkedIn activities.
---

# LinkedIn Automation Skills

Automate LinkedIn activities for business growth and lead generation.

## Prerequisites

1. LinkedIn account with active session
2. Playwright MCP server running
3. Browser session saved for LinkedIn

## Setup

### Save LinkedIn Session

```bash
# Start Playwright MCP with persistent context
npx @playwright/mcp@latest --port 8808 --shared-browser-context

# Navigate to LinkedIn and log in manually once
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com/login"}'

# After logging in, save the session
# Session will persist in browser context
```

### Verify LinkedIn Access

```bash
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com/feed"}'

# Take snapshot to verify logged-in state
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_snapshot \
  -p '{}'
```

---

## Tool: Post to LinkedIn

**Purpose:** Create and publish a post on LinkedIn.

**Usage:**
```bash
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_post \
  -p '{"content": "Your post content here...", "hashtags": ["AI", "Automation"]}'
```

**Implementation Steps:**
1. Navigate to LinkedIn feed
2. Click "Start a post" button
3. Enter post content in text area
4. Add hashtags
5. Click "Post" button
6. Wait for confirmation
7. Screenshot for audit

**Code:**
```javascript
async (page) => {
  // Navigate to feed
  await page.goto('https://www.linkedin.com/feed');
  await page.waitForSelector('[aria-label="Start a post"]');
  
  // Click start post
  await page.click('[aria-label="Start a post"]');
  await page.waitForSelector('[role="dialog"] [aria-label*="post"]');
  
  // Type content
  const textArea = await page.$('[role="dialog"] [aria-label*="post"]');
  await textArea.click();
  await textArea.type(content, { delay: 50 });
  
  // Click post button
  await page.click('button:has-text("Post")');
  await page.waitForSelector('.share-update-feed-container');
  
  return { success: true, timestamp: new Date().toISOString() };
}
```

---

## Tool: Engage with Post

**Purpose:** Like, comment, or share a post on LinkedIn.

**Usage:**
```bash
# Like a post
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_like \
  -p '{"post_url": "https://www.linkedin.com/feed/update/..."}'

# Comment on post
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_comment \
  -p '{"post_url": "https://www.linkedin.com/feed/update/...", "comment": "Great insights!"}'

# Share/Repost
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_repost \
  -p '{"post_url": "https://www.linkedin.com/feed/update/...", "comment": "Optional comment"}'
```

**Implementation:**
```javascript
// Like post
async (page, postUrl) => {
  await page.goto(postUrl);
  await page.waitForSelector('button[aria-label*="Like"]');
  await page.click('button[aria-label*="Like"]');
  return { liked: true };
}

// Comment on post
async (page, postUrl, comment) => {
  await page.goto(postUrl);
  await page.waitForSelector('[aria-label*="comment"]');
  
  const commentBox = await page.$('[aria-label*="comment"]');
  await commentBox.click();
  await commentBox.type(comment, { delay: 50 });
  
  await page.click('button:has-text("Comment")');
  return { commented: true };
}
```

---

## Tool: Send Connection Request

**Purpose:** Send personalized connection requests to LinkedIn members.

**Usage:**
```bash
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_connect \
  -p '{"profile_url": "https://www.linkedin.com/in/username", "message": "Hi..."}'
```

**Implementation:**
```javascript
async (page, profileUrl, message) => {
  await page.goto(profileUrl);
  
  // Find and click Connect button
  const connectBtn = await page.$('button:has-text("Connect")');
  if (!connectBtn) return { error: 'Already connected or button not found' };
  
  await connectBtn.click();
  
  // Check if "Add a note" option appears
  await page.waitForTimeout(1000);
  const addNoteBtn = await page.$('button:has-text("Add a note")');
  
  if (addNoteBtn) {
    await addNoteBtn.click();
    
    // Type personalized message
    const messageBox = await page.$('textarea');
    await messageBox.click();
    await messageBox.type(message, { delay: 50 });
    
    await page.click('button:has-text("Send")');
  } else {
    // Send without note
    await page.click('button:has-text("Send")');
  }
  
  return { connected: true };
}
```

**Connection Limits:**
- Max 20 requests per day
- Max 100 requests per week
- Always personalize messages

---

## Tool: Search LinkedIn

**Purpose:** Search for people, companies, or jobs on LinkedIn.

**Usage:**
```bash
# Search for people
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_search \
  -p '{"query": "AI consultants", "type": "people"}'

# Search for companies
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_search \
  -p '{"query": "Tech startups", "type": "companies"}'
```

**Implementation:**
```javascript
async (page, query, searchType = 'people') => {
  // Navigate to search
  await page.goto('https://www.linkedin.com/search/results/');
  
  // Enter search query
  const searchBox = await page.$('[aria-label="Search"]');
  await searchBox.click();
  await searchBox.type(query, { delay: 50 });
  await page.keyboard.press('Enter');
  
  // Wait for results
  await page.waitForSelector('.search-results-container');
  
  // Extract results
  const results = await page.evaluate(() => {
    const items = document.querySelectorAll('.search-results-container li');
    return Array.from(items).map(item => ({
      title: item.querySelector('h3')?.textContent || '',
      subtitle: item.querySelector('.sub-title')?.textContent || '',
      link: item.querySelector('a')?.href || ''
    }));
  });
  
  return { results, count: results.length };
}
```

---

## Tool: Extract Profile Data

**Purpose:** Extract data from LinkedIn profiles for lead qualification.

**Usage:**
```bash
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t linkedin_profile_extract \
  -p '{"profile_url": "https://www.linkedin.com/in/username"}'
```

**Implementation:**
```javascript
async (page, profileUrl) => {
  await page.goto(profileUrl);
  await page.waitForSelector('.pv-text-details');
  
  const profile = await page.evaluate(() => {
    return {
      name: document.querySelector('.text-heading-xlarge')?.textContent || '',
      headline: document.querySelector('.text-body-medium')?.textContent || '',
      location: document.querySelector('.pv-text-details__separator')?.textContent || '',
      connections: document.querySelector('.pv-social-proof-summary')?.textContent || '',
      about: document.querySelector('#about p')?.textContent || '',
      experience: Array.from(document.querySelectorAll('#experience li')).map(exp => ({
        title: exp.querySelector('h3')?.textContent || '',
        company: exp.querySelector('h4')?.textContent || '',
        duration: exp.querySelector('.pv-entity__date-range')?.textContent || ''
      }))
    };
  });
  
  return profile;
}
```

**Output:** Save to `/Accounting/Leads.md`

---

## Workflow: Daily LinkedIn Engagement

**Purpose:** Automated daily LinkedIn routine for lead generation.

**Duration:** 15 minutes

**Steps:**
1. **Post Content** (if scheduled)
   - Check `/Plans/` for approved LinkedIn posts
   - Post to LinkedIn
   - Screenshot confirmation
   - Log to `/Logs/`

2. **Engage with Network** (5 min)
   - Scroll through feed
   - Like 5 posts from connections
   - Comment on 2 relevant posts
   - Screenshot activities

3. **Search New Leads** (5 min)
   - Search for target audience
   - Extract 10 profile data
   - Save to `/Accounting/Leads.md`

4. **Send Connection Requests** (5 min)
   - Select 5 qualified leads
   - Send personalized connection requests
   - Log to `/Accounting/Leads.md`

**Daily Limits:**
- Posts: 1-2 per day
- Likes: 20 per day
- Comments: 10 per day
- Connection requests: 20 per day

---

## Workflow: Weekly Content Schedule

**Purpose:** Maintain consistent LinkedIn presence.

**Schedule:**
| Day | Time | Content Type |
|-----|------|--------------|
| Monday | 9:00 AM | Industry insight/tip |
| Wednesday | 9:00 AM | Project completion/case study |
| Friday | 9:00 AM | Thought leadership/opinion |

**Process:**
1. Sunday evening: Review Business_Goals.md
2. Draft 3 posts for the week
3. Save to `/Plans/LinkedIn/`
4. Schedule or set reminder for posting

**Content Calendar Template:**
```markdown
---
week: 2026-W14
posts_planned: 3
---

## Monday Post
**Type:** Industry Insight
**Topic:** {{topic}}
**Status:** Draft/Approved/Scheduled
**Content:** {{post_text}}

## Wednesday Post
**Type:** Project Completion
**Topic:** {{topic}}
**Status:** Draft/Approved/Scheduled
**Content:** {{post_text}}

## Friday Post
**Type:** Thought Leadership
**Topic:** {{topic}}
**Status:** Draft/Approved/Scheduled
**Content:** {{post_text}}
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login required | Re-authenticate manually, save session |
| Post button not found | Refresh page, check for LinkedIn UI updates |
| Connection limit reached | Wait 24 hours, reduce daily requests |
| Search not working | Clear browser cache, re-login |
| Rate limit warning | Pause automation for 1-2 hours |

---

## Best Practices

1. **Human-Like Behavior:**
   - Add random delays between actions (2-5 seconds)
   - Don't exceed daily limits
   - Mix different types of activities

2. **Content Quality:**
   - Always proofread before posting
   - Use relevant hashtags (3-5)
   - Include call-to-action
   - Engage with comments on your posts

3. **Compliance:**
   - Follow LinkedIn User Agreement
   - Don't spam or send generic messages
   - Respect connection
   - Disclose AI assistance if asked

4. **Audit Trail:**
   - Screenshot all automated actions
   - Log to `/Logs/YYYY-MM-DD.json`
   - Update Dashboard.md daily

---

## Example: Complete LinkedIn Automation Script

```javascript
// Full workflow: Post + Engage + Connect
async function dailyLinkedinRoutine(page, postContent) {
  const results = {
    post: null,
    engagements: [],
    connections: []
  };
  
  try {
    // 1. Post content
    if (postContent) {
      results.post = await postToLinkedIn(page, postContent);
      console.log('Posted:', results.post);
    }
    
    // 2. Engage with feed
    await page.goto('https://www.linkedin.com/feed');
    const posts = await page.$$('ul.mn-news-feed li');
    
    for (let i = 0; i < Math.min(posts.length, 5); i++) {
      await likePost(page, posts[i]);
      results.engagements.push({ type: 'like', index: i });
    }
    
    // 3. Search and connect
    const leads = await searchLeads(page, 'AI consultants');
    for (let i = 0; i < Math.min(leads.length, 5); i++) {
      await sendConnectionRequest(page, leads[i].url, personalizedMessage);
      results.connections.push(leads[i].name);
    }
    
    return { success: true, ...results };
  } catch (error) {
    return { success: false, error: error.message };
  }
}
```

---

*LinkedIn Automation Skills v0.1 - Silver Tier*
