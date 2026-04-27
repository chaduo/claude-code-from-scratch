import asyncio
import json
from mini_claude.mcp_client import McpManager

async def main():
    with open('.mcp.json', 'r') as f:
        config = json.load(f)
    
    manager = McpManager(config)
    await manager.connect()
    
    tools = manager.get_tools()
    tool_names = [t.name for t in tools]
    print(f"Discovered tool names: {tool_names}")
    
    tool_to_call = "mcp__test__reverse"
    if tool_to_call in tool_names:
        print(f"'{tool_to_call}' is in the discovered list.")
        result = await manager.call_tool(tool_to_call, {"text": "abc123"})
        print(f"Result of {tool_to_call}: {result}")
    else:
        print(f"'{tool_to_call}' NOT found in discovered list.")
    
    await manager.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
