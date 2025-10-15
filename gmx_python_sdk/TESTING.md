# Testing the GMX MCP Server with MCP Inspector

## Using MCP Inspector

The MCP Inspector is a tool for testing and debugging MCP servers interactively.

### Installation

```powershell
npm install -g @modelcontextprotocol/inspector
```

### Running the Inspector with GMX MCP Server

For the GMX Python SDK MCP Server, use this command:

```powershell
# From the project root directory
npx @modelcontextprotocol/inspector python mcp_server.py
```

Or with full path:

```powershell
npx @modelcontextprotocol/inspector python "C:\Users\sambh\OneDrive\Desktop\mcp_web3\gmx_python_sdk\mcp_server.py"
```

### Alternative: Direct Python Execution

Since this is a stdio-based MCP server, you can also test it directly:

```powershell
cd C:\Users\sambh\OneDrive\Desktop\mcp_web3\gmx_python_sdk
python mcp_server.py
```

The server will start and wait for JSON-RPC messages on stdin/stdout.

## Testing Individual Tools

You can test tools programmatically using the examples script:

```powershell
python examples_mcp.py
```

## Using with Claude Desktop

The recommended way to use this server is through Claude Desktop. Add this to your config:

**Config Location:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "gmx-trading": {
      "command": "python",
      "args": [
        "C:\\Users\\sambh\\OneDrive\\Desktop\\mcp_web3\\gmx_python_sdk\\mcp_server.py"
      ],
      "env": {
        "PYTHONPATH": "C:\\Users\\sambh\\OneDrive\\Desktop\\mcp_web3\\gmx_python_sdk"
      }
    }
  }
}
```

## Manual Testing with JSON-RPC

You can send JSON-RPC messages directly to test the server:

### 1. List Available Tools

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

### 2. Call a Tool (Get Markets)

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "get_markets",
    "arguments": {}
  }
}
```

### 3. Call a Tool (Get Oracle Prices)

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_oracle_prices",
    "arguments": {}
  }
}
```

## Debugging

Enable debug logging:

```powershell
$env:LOG_LEVEL="DEBUG"
python mcp_server.py
```

## Quick Test Script

Create a simple test script to verify the server works:

```python
# test_server_quick.py
import asyncio
import sys
sys.path.insert(0, '.')

from mcp_server import get_config, handle_get_markets

async def test():
    config = get_config()
    result = await handle_get_markets(config)
    print(result)

if __name__ == "__main__":
    asyncio.run(test())
```

Run it:
```powershell
python test_server_quick.py
```

## Troubleshooting

### Issue: Server doesn't start
- Check Python version (3.10+)
- Verify all dependencies installed: `pip install -r requirements-mcp.txt`
- Check config.yaml is properly configured

### Issue: Import errors
- Ensure PYTHONPATH includes the project directory
- Check all GMX SDK dependencies are installed

### Issue: Connection errors
- Verify RPC URL in config.yaml
- Check internet connectivity
- Try alternative RPC endpoint

## Next Steps

Once basic testing works:
1. Configure Claude Desktop
2. Restart Claude
3. Test with natural language commands
4. Start trading!
