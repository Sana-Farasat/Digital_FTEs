#!/usr/bin/env node
/**
 * Gmail OAuth Authentication for Email MCP Server
 * 
 * Run this script once to authenticate with Gmail API.
 * It will open a browser window for you to grant permissions.
 * 
 * Usage:
 *   node scripts/email-mcp/authenticate.js
 * 
 * Prerequisites:
 *   1. Download credentials.json from Google Cloud Console
 *   2. Place it in scripts/ folder
 */

const fs = require('fs');
const path = require('path');
const http = require('http');
const url = require('url');
const { google } = require('googleapis');

const SCOPES = ['https://www.googleapis.com/auth/gmail.send'];
const CREDENTIALS_PATH = path.join(__dirname, '..', 'credentials.json');
const TOKEN_PATH = path.join(__dirname, '..', 'token.json');

/**
 * Load OAuth credentials
 */
function loadCredentials() {
  if (!fs.existsSync(CREDENTIALS_PATH)) {
    console.error('Error: credentials.json not found!');
    console.error('Please download it from Google Cloud Console:');
    console.error('1. Go to https://console.cloud.google.com/');
    console.error('2. Create a new project or select existing');
    console.error('3. Enable Gmail API');
    console.error('4. Create OAuth 2.0 credentials (Desktop app)');
    console.error('5. Download credentials.json');
    console.error('6. Place it in scripts/ folder');
    process.exit(1);
  }

  return JSON.parse(fs.readFileSync(CREDENTIALS_PATH, 'utf-8'));
}

/**
 * Get authorization URL
 */
function getAuthUrl(oAuth2Client) {
  return oAuth2Client.generateAuthUrl({
    access_type: 'offline',
    scope: SCOPES,
    prompt: 'consent'
  });
}

/**
 * Get authorization code from user via local server
 */
function getAuthorizationCode(authUrl) {
  return new Promise((resolve, reject) => {
    console.log('\n=== Gmail OAuth Authentication ===\n');
    console.log('Authorize this app by visiting this url:');
    console.log(authUrl);
    console.log('\n');

    // Try to open browser automatically
    const open = require('open');
    open(authUrl).catch(() => {
      console.log('Browser did not open automatically. Please copy-paste the URL above.');
    });

    // Start local server to receive callback
    const server = http.createServer((req, res) => {
      if (req.url.startsWith('/oauth2callback')) {
        const query = url.parse(req.url, true).query;
        
        if (query.error) {
          res.writeHead(400);
          res.end(`Error: ${query.error}`);
          server.close();
          reject(new Error(query.error));
          return;
        }

        if (query.code) {
          res.writeHead(200);
          res.end('Authentication successful! You can close this window.');
          server.close();
          resolve(query.code);
        } else {
          res.writeHead(400);
          res.end('No code received');
          server.close();
          reject(new Error('No code received'));
        }
      }
    });

    server.listen(3000, () => {
      console.log('Local server listening on port 3000...');
      console.log('Waiting for OAuth callback...\n');
    });

    // Timeout after 5 minutes
    setTimeout(() => {
      server.close();
      reject(new Error('Authorization timeout'));
    }, 5 * 60 * 1000);
  });
}

/**
 * Exchange code for tokens and save
 */
async function getAndStoreToken(oAuth2Client, code) {
  const { tokens } = await oAuth2Client.getToken(code);
  
  // Save token for future use
  fs.writeFileSync(TOKEN_PATH, JSON.stringify(tokens));
  
  console.log('\n✅ Authentication successful!');
  console.log(`Token saved to: ${TOKEN_PATH}`);
  console.log('\nYou can now use the Email MCP server to send emails.');
  
  return tokens;
}

/**
 * Main authentication flow
 */
async function authenticate() {
  try {
    // Load credentials
    const credentials = loadCredentials();
    console.log('✓ Loaded credentials from credentials.json');

    // Create OAuth2 client
    const { client_secret, client_id, redirect_uris } = credentials.web || credentials.installed;
    const oAuth2Client = new google.auth.OAuth2(client_id, client_secret, redirect_uris[0]);
    console.log('✓ Created OAuth2 client');

    // Get authorization URL
    const authUrl = getAuthUrl(oAuth2Client);

    // Get authorization code
    const code = await getAuthorizationCode(authUrl);
    console.log('✓ Received authorization code');

    // Get and save token
    await getAndStoreToken(oAuth2Client, code);

    console.log('\n=== Next Steps ===\n');
    console.log('1. Test the Email MCP server:');
    console.log('   node scripts/email-mcp/index.js');
    console.log('\n2. Or start your AI Employee:');
    console.log('   python scripts/orchestrator.py');
    console.log('   python scripts/gmail_watcher.py');
    console.log('');

  } catch (error) {
    console.error('\n❌ Authentication failed:', error.message);
    console.error('\nPlease try again or check:');
    console.error('- credentials.json is valid');
    console.error('- Gmail API is enabled in Google Cloud Console');
    console.error('- OAuth consent screen is configured');
    process.exit(1);
  }
}

// Run authentication
authenticate();
