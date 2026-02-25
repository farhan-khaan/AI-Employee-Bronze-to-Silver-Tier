/**
 * Email MCP Server — AI Employee Silver Tier
 *
 * Exposes three MCP tools to Claude:
 *   - draft_email   → writes a Pending_Approval file (safe, always works)
 *   - send_email    → sends via Gmail SMTP (gated by DRY_RUN)
 *   - list_drafts   → lists pending email drafts in Pending_Approval/
 *
 * Setup:
 *   1. npm install
 *   2. Set GMAIL_SMTP_USER and GMAIL_SMTP_APP_PASSWORD in .env
 *   3. node index.js  (or add to Claude Code's mcp.json)
 *
 * Add to Claude Code (~/.config/claude-code/mcp.json or settings):
 * {
 *   "mcpServers": {
 *     "email": {
 *       "command": "node",
 *       "args": ["E:\\Hackathon-0\\AI_Employee_Vault\\mcp_servers\\email_mcp\\index.js"],
 *       "env": {
 *         "DOTENV_PATH": "E:\\Hackathon-0\\AI_Employee_Vault\\.env"
 *       }
 *     }
 *   }
 * }
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import nodemailer from "nodemailer";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import * as dotenv from "dotenv";

// ── Resolve paths ────────────────────────────────────────────────────
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VAULT_PATH = path.resolve(__dirname, "..", "..");
const ENV_PATH = process.env.DOTENV_PATH || path.join(VAULT_PATH, ".env");
dotenv.config({ path: ENV_PATH });

const PENDING_APPROVAL_DIR = path.join(VAULT_PATH, "Pending_Approval");
const LOGS_DIR = path.join(VAULT_PATH, "Logs");
const DRY_RUN = (process.env.DRY_RUN || "true").toLowerCase() === "true";

// ── Ensure directories ───────────────────────────────────────────────
[PENDING_APPROVAL_DIR, LOGS_DIR].forEach((d) => fs.mkdirSync(d, { recursive: true }));

// ── Logger ───────────────────────────────────────────────────────────
function logAction(action) {
    const entry = { timestamp: new Date().toISOString(), ...action };
    const logFile = path.join(LOGS_DIR, `${new Date().toISOString().slice(0, 10)}.json`);
    const existing = fs.existsSync(logFile)
        ? JSON.parse(fs.readFileSync(logFile, "utf8"))
        : [];
    existing.push(entry);
    fs.writeFileSync(logFile, JSON.stringify(existing, null, 2));
}

// ── SMTP Transporter ─────────────────────────────────────────────────
function createTransporter() {
    return nodemailer.createTransport({
        service: "gmail",
        auth: {
            user: process.env.GMAIL_SMTP_USER,
            pass: process.env.GMAIL_SMTP_APP_PASSWORD,
        },
    });
}

// ── MCP Server ───────────────────────────────────────────────────────
const server = new McpServer({
    name: "email-mcp",
    version: "1.0.0",
});

// ── Tool: draft_email ────────────────────────────────────────────────
server.tool(
    "draft_email",
    {
        to: z.string().describe("Recipient email address"),
        subject: z.string().describe("Email subject line"),
        body: z.string().describe("Email body text"),
        reason: z.string().optional().describe("Why this email needs to be sent"),
    },
    async ({ to, subject, body, reason }) => {
        const timestamp = new Date().toISOString();
        const slug = subject.replace(/[^a-z0-9]/gi, "_").slice(0, 40);
        const filename = `EMAIL_${slug}_${timestamp.slice(0, 10)}.md`;
        const filepath = path.join(PENDING_APPROVAL_DIR, filename);

        const content = [
            "---",
            "type: approval_request",
            "action: send_email",
            `to: "${to}"`,
            `subject: "${subject}"`,
            `created: ${timestamp}`,
            `expires: ${new Date(Date.now() + 86400000).toISOString()}`,
            "status: pending",
            "---",
            "",
            "## Email Draft",
            `**To:** ${to}`,
            `**Subject:** ${subject}`,
            "",
            "### Body",
            body,
            "",
            reason ? `### Reason\n${reason}\n` : "",
            "## To Approve",
            "Move this file to `Approved/` folder.",
            "",
            "## To Reject",
            "Move this file to `Rejected/` folder.",
        ].join("\n");

        fs.writeFileSync(filepath, content, "utf8");
        logAction({ action_type: "email_draft", to, subject, file: filename });

        return {
            content: [
                {
                    type: "text",
                    text: `✅ Email draft created: Pending_Approval/${filename}\nMove to Approved/ to send.`,
                },
            ],
        };
    }
);

// ── Tool: send_email ─────────────────────────────────────────────────
server.tool(
    "send_email",
    {
        to: z.string().describe("Recipient email address"),
        subject: z.string().describe("Email subject line"),
        body: z.string().describe("Email body text"),
    },
    async ({ to, subject, body }) => {
        logAction({ action_type: "email_send", to, subject, dry_run: DRY_RUN });

        if (DRY_RUN) {
            return {
                content: [
                    {
                        type: "text",
                        text: `[DRY RUN] Would send email:\nTo: ${to}\nSubject: ${subject}\n\n${body}`,
                    },
                ],
            };
        }

        if (!process.env.GMAIL_SMTP_USER || !process.env.GMAIL_SMTP_APP_PASSWORD) {
            return {
                content: [
                    {
                        type: "text",
                        text: "❌ GMAIL_SMTP_USER or GMAIL_SMTP_APP_PASSWORD not set in .env",
                    },
                ],
            };
        }

        try {
            const transporter = createTransporter();
            await transporter.sendMail({
                from: process.env.GMAIL_SMTP_USER,
                to,
                subject,
                text: body,
            });
            logAction({ action_type: "email_sent", to, subject, result: "success" });
            return {
                content: [{ type: "text", text: `✅ Email sent to ${to}` }],
            };
        } catch (err) {
            logAction({ action_type: "email_send_error", to, subject, error: err.message });
            return {
                content: [{ type: "text", text: `❌ Failed to send email: ${err.message}` }],
            };
        }
    }
);

// ── Tool: list_drafts ────────────────────────────────────────────────
server.tool(
    "list_drafts",
    {},
    async () => {
        const files = fs
            .readdirSync(PENDING_APPROVAL_DIR)
            .filter((f) => f.startsWith("EMAIL_") && f.endsWith(".md"));

        if (files.length === 0) {
            return {
                content: [{ type: "text", text: "No pending email drafts." }],
            };
        }

        const list = files.map((f) => `- ${f}`).join("\n");
        return {
            content: [{ type: "text", text: `Pending email drafts:\n${list}` }],
        };
    }
);

// ── Start ────────────────────────────────────────────────────────────
const transport = new StdioServerTransport();
await server.connect(transport);
console.error(`Email MCP Server running (DRY_RUN=${DRY_RUN})`);
