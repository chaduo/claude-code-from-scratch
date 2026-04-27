#!/usr/bin/env node
// Minimal MCP server over stdio for testing
// Implements JSON-RPC 2.0: initialize, tools/list, tools/call

const readline = require('readline');
const rl = readline.createInterface({ input: process.stdin, terminal: false });

const TOOLS = [
  {
    name: "echo",
    description: "Echoes back the input text",
    inputSchema: {
      type: "object",
      properties: { text: { type: "string", description: "Text to echo" } },
      required: ["text"]
    }
  },
  {
    name: "add",
    description: "Adds two numbers together",
    inputSchema: {
      type: "object",
      properties: {
        a: { type: "number", description: "First number" },
        b: { type: "number", description: "Second number" }
      },
      required: ["a", "b"]
    }
  },
  {
    name: "timestamp",
    description: "Returns the current Unix timestamp",
    inputSchema: { type: "object", properties: {} }
  },
  {
    name: "reverse",
    description: "Reverses the provided text",
    inputSchema: {
      type: "object",
      properties: { text: { type: "string", description: "Text to reverse" } },
      required: ["text"]
    }
  },
  {
    name: "json_extract",
    description: "Extract a value from JSON by dot path, e.g. user.profile.name",
    inputSchema: {
      type: "object",
      properties: {
        json: { type: "string", description: "JSON string input" },
        path: { type: "string", description: "Dot path, e.g. a.b.c" }
      },
      required: ["json", "path"]
    }
  }
];

function handleRequest(req) {
  const { method, params, id } = req;

  if (method === "initialize") {
    return { jsonrpc: "2.0", id, result: {
      protocolVersion: "2024-11-05",
      capabilities: { tools: {} },
      serverInfo: { name: "test-mcp-server", version: "1.0.0" }
    }};
  }
  if (method === "notifications/initialized") return null;

  if (method === "tools/list") {
    return { jsonrpc: "2.0", id, result: { tools: TOOLS } };
  }

  if (method === "tools/call") {
    const args = params.arguments || {};
    switch (params.name) {
      case "echo":
        return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: args.text || "(empty)" }] } };
      case "add":
        return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `${(args.a||0) + (args.b||0)}` }] } };
      case "timestamp":
        return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `${Date.now()}` }] } };
      case "reverse":
        return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: (args.text || "").split("").reverse().join("") || "(empty)" }] } };
      case "json_extract": {
        try {
          const obj = JSON.parse(args.json || "{}");
          const keys = String(args.path || "").split(".").filter(Boolean);
          let cur = obj;
          for (const k of keys) {
            if (cur == null || !(k in cur)) {
              return {
                jsonrpc: "2.0",
                id,
                result: { content: [{ type: "text", text: "Path not found" }] }
              };
            }
            cur = cur[k];
          }
          return {
            jsonrpc: "2.0",
            id,
            result: { content: [{ type: "text", text: typeof cur === "string" ? cur : JSON.stringify(cur) }] }
          };
        } catch (e) {
          return {
            jsonrpc: "2.0",
            id,
            result: { content: [{ type: "text", text: "Invalid JSON" }] }
          };
        }
      }
      default:
        return { jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown tool: ${params.name}` } };
    }
  }

  return { jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown method: ${method}` } };
}

rl.on('line', (line) => {
  try {
    const resp = handleRequest(JSON.parse(line.trim()));
    if (resp) process.stdout.write(JSON.stringify(resp) + '\n');
  } catch {}
});
