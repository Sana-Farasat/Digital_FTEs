#!/usr/bin/env node
/**
 * Email MCP Server - Gmail integration for AI Employee
 * 
 * Provides tools for sending emails via Gmail API.
 * 
 * Usage:
 *   node scripts/email-mcp/index.js
 * 
 * Environment:
 *   GMAIL_CREDENTIALS_PATH: Path to Gmail OAuth credentials.json
 */

const fs = require('fs');
const path = require('path');
const { Server } = require('@modelcontextprotocol/sdk/server/index.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} = require('@modelcontextprotocol/sdk/types.js');

// Gmail API libraries (will be loaded dynamically)
let gmailClient = null;

/**
 * Load Gmail credentials and authenticate
 */
async function getGmailService() {
  if (gmailClient) {
    return gmailClient;
  }

  const credentialsPath = process.env.GMAIL_CREDENTIALS_PATH || './credentials.json';
  const tokenPath = path.join(path.dirname(credentialsPath), 'token.json');

  try {
    const { google } = await import('googleapis');
    const credentials = JSON.parse(fs.readFileSync(credentialsPath, 'utf-8'));

    const auth = new google.auth.OAuth2(
      credentials.client_id,
      credentials.client_secret,
      credentials.redirect_uris[0]
    );

    // Load token if exists
    if (fs.existsSync(tokenPath)) {
      const token = JSON.parse(fs.readFileSync(tokenPath, 'utf-8'));
      auth.setCredentials(token);
    } else {
      console.error('No Gmail token found. Please authenticate first.');
      console.error('Run: node scripts/email-mcp/authenticate.js');
      throw new Error('Gmail authentication required');
    }

    gmailClient = google.gmail({ version: 'v1', auth });
    return gmailClient;
  } catch (error) {
    console.error('Error loading Gmail service:', error.message);
    throw error;
  }
}

/**
 * Send email via Gmail API
 */
async function sendEmail(to, subject, body, cc = null, attachments = []) {
  try {
    const gmail = await getGmailService();

    // Create email message
    const parts = [];
    parts.push(`From: AI Employee\r\n`);
    parts.push(`To: ${to}\r\n`);
    if (cc) {
      parts.push(`CC: ${cc}\r\n`);
    }
    parts.push(`Subject: ${subject}\r\n`);
    parts.push(`MIME-Version: 1.0\r\n`);
    parts.push(`Content-Type: text/plain; charset="UTF-8"\r\n\r\n`);
    parts.push(body);

    const message = parts.join('');
    const encodedMessage = Buffer.from(message).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

    // Send email
    const response = await gmail.users.messages.send({
      userId: 'me',
      requestBody: {
        raw: encodedMessage
      }
    });

    return {
      success: true,
      messageId: response.data.id,
      threadId: response.data.threadId
    };
  } catch (error) {
    console.error('Error sending email:', error.message);
    return {
      success: false,
      error: error.message
    };
  }
}

/**
 * Draft email (save as draft without sending)
 */
async function draftEmail(to, subject, body, cc = null) {
  try {
    const gmail = await getGmailService();

    // Create email message
    const parts = [];
    parts.push(`From: AI Employee\r\n`);
    parts.push(`To: ${to}\r\n`);
    if (cc) {
      parts.push(`CC: ${cc}\r\n`);
    }
    parts.push(`Subject: ${subject}\r\n`);
    parts.push(`MIME-Version: 1.0\r\n`);
    parts.push(`Content-Type: text/plain; charset="UTF-8"\r\n\r\n`);
    parts.push(body);

    const message = parts.join('');
    const encodedMessage = Buffer.from(message).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

    // Create draft
    const response = await gmail.users.drafts.create({
      userId: 'me',
      requestBody: {
        message: {
          raw: encodedMessage
        }
      }
    });

    return {
      success: true,
      draftId: response.data.id,
      message: 'Draft created successfully'
    };
  } catch (error) {
    console.error('Error creating draft:', error.message);
    return {
      success: false,
      error: error.message
    };
  }
}

/**
 * Main MCP Server
 */
async function main() {
  const server = new Server(
    {
      name: 'email-mcp',
      version: '0.1.0',
    },
    {
      capabilities: {
        tools: {},
      },
    }
  );

  // List available tools
  server.setRequestHandler(ListToolsRequestSchema, async () => {
    return {
      tools: [
        {
          name: 'send_email',
          description: 'Send an email via Gmail API. Requires approval for new contacts or bulk emails.',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address'
              },
              subject: {
                type: 'string',
                description: 'Email subject'
              },
              body: {
                type: 'string',
                description: 'Email body text'
              },
              cc: {
                type: 'string',
                description: 'CC recipient (optional)'
              },
              requires_approval: {
                type: 'boolean',
                description: 'Whether this email requires human approval'
              }
            },
            required: ['to', 'subject', 'body']
          }
        },
        {
          name: 'draft_email',
          description: 'Create a Gmail draft without sending. Use for approval workflow.',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address'
              },
              subject: {
                type: 'string',
                description: 'Email subject'
              },
              body: {
                type: 'string',
                description: 'Email body text'
              },
              cc: {
                type: 'string',
                description: 'CC recipient (optional)'
              }
            },
            required: ['to', 'subject', 'body']
          }
        },
        {
          name: 'check_auth',
          description: 'Check if Gmail authentication is set up correctly',
          inputSchema: {
            type: 'object',
            properties: {}
          }
        }
      ]
    };
  });

  // Handle tool calls
  server.setRequestHandler(CallToolRequestSchema, async (request) => {
    const { name, arguments: args } = request.params;

    try {
      if (name === 'send_email') {
        const { to, subject, body, cc, requires_approval } = args;

        // Check if approval is required
        if (requires_approval) {
          return {
            content: [
              {
                type: 'text',
                text: 'Email requires human approval. Please create an approval request file in /Pending_Approval/ folder.'
              }
            ]
          };
        }

        const result = await sendEmail(to, subject, body, cc);
        
        if (result.success) {
          return {
            content: [
              {
                type: 'text',
                text: `Email sent successfully!\nMessage ID: ${result.messageId}\nThread ID: ${result.threadId}`
              }
            ]
          };
        } else {
          throw new Error(result.error);
        }
      }

      if (name === 'draft_email') {
        const { to, subject, body, cc } = args;
        
        const result = await draftEmail(to, subject, body, cc);
        
        if (result.success) {
          return {
            content: [
              {
                type: 'text',
                text: `Draft created successfully!\nDraft ID: ${result.draftId}`
              }
            ]
          };
        } else {
          throw new Error(result.error);
        }
      }

      if (name === 'check_auth') {
        try {
          await getGmailService();
          return {
            content: [
              {
                type: 'text',
                text: 'Gmail authentication successful!'
              }
            ]
          };
        } catch (error) {
          return {
            content: [
              {
                type: 'text',
                text: `Gmail authentication failed: ${error.message}\n\nTo authenticate, run:\nnode scripts/email-mcp/authenticate.js`
              }
            ]
          };
        }
      }

      throw new Error(`Unknown tool: ${name}`);
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error: ${error.message}`
          }
        ],
        isError: true
      };
    }
  });

  // Start server
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('Email MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
