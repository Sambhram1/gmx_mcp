# GMX MCP Servers - Quick Reference

## Two Server Options

### 1. stdio Server (Claude Desktop)
**File:** `mcp_server.py`
**Use for:** Claude Desktop integration
**Protocol:** MCP over stdio
**Start:** Configured in Claude Desktop settings

### 2. HTTP/SSE Server (Web Apps)
**File:** `mcp_server_http.py`
**Use for:** Web/mobile apps, multiple clients
**Protocol:** HTTP REST + SSE streaming
**Start:** `python mcp_server_http.py`

## Quick Start Comparison

| Feature | stdio Server | HTTP Server |
|---------|-------------|-------------|
| **Usage** | Claude Desktop | Web/Mobile Apps |
| **Start** | Auto (via Claude) | `python mcp_server_http.py` |
| **Access** | stdio pipes | http://localhost:8000 |
| **Clients** | Single (Claude) | Multiple (any HTTP client) |
| **Streaming** | N/A | Server-Sent Events |
| **Documentation** | [README_MCP.md](README_MCP.md) | [README_HTTP.md](README_HTTP.md) |
| **Test** | `test_mcp.py` | Open `dashboard.html` |

## Installation

Both servers use the same dependencies:

```powershell
pip install -r requirements-mcp.txt
```

## stdio Server Setup (Claude Desktop)

1. **Install dependencies:**
```powershell
pip install -r requirements-mcp.txt
```

2. **Configure wallet in `config.yaml`**

3. **Add to Claude config:** `%APPDATA%\Claude\claude_desktop_config.json`
```json
{
  "mcpServers": {
    "gmx-trading": {
      "command": "python",
      "args": ["C:\\path\\to\\mcp_server.py"]
    }
  }
}
```

4. **Restart Claude Desktop**

5. **Start trading:** "Show me my open positions"

## HTTP Server Setup (Web Apps)

1. **Install dependencies:**
```powershell
pip install -r requirements-mcp.txt
```

2. **Configure wallet in `config.yaml`**

3. **Start server:**
```powershell
python mcp_server_http.py
```

4. **Access:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Dashboard: Open `dashboard.html`

5. **Use in your app:**
```javascript
// REST API call
fetch('http://localhost:8000/tools/call', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    name: 'get_markets',
    arguments: {}
  })
});

// SSE Stream
const eventSource = new EventSource('http://localhost:8000/stream/prices');
eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
};
```

## Available Tools (Both Servers)

### Trading (5 tools)
- `open_position` - Open long/short
- `close_position` - Close position
- `swap_tokens` - Swap tokens
- `add_liquidity` - Add to pool
- `remove_liquidity` - Remove from pool

### Data (10 tools)
- `get_open_positions` - Your positions
- `get_markets` - All markets
- `get_oracle_prices` - Token prices
- `get_available_liquidity` - Liquidity
- `get_pool_tvl` - Total Value Locked
- `get_open_interest` - Open interest
- `get_funding_apr` - Funding rates
- `get_borrow_apr` - Borrow rates
- `get_gm_prices` - GM prices
- `get_claimable_fees` - Claimable fees

## HTTP Server Endpoints

### REST Endpoints
- `GET /` - API info
- `GET /health` - Health check
- `GET /tools` - List tools
- `POST /tools/call` - Execute tool (JSON)
- `POST /tools/call/stream` - Execute tool (SSE)

### Streaming Endpoints (SSE)
- `GET /stream/prices` - Live price stream
- `GET /stream/positions` - Live position stream

## Testing

### stdio Server
```powershell
python test_mcp.py
```

### HTTP Server
```powershell
# Terminal 1: Start server
python mcp_server_http.py

# Terminal 2: Test endpoint
curl http://localhost:8000/health

# Or open dashboard.html in browser
```

## Example Commands

### With Claude Desktop (stdio)
Natural language:
- "Show me my positions"
- "What's the ETH price?"
- "Open a long on BTC with 100 USDC"

### With HTTP Server
curl:
```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name":"get_oracle_prices","arguments":{}}'
```

JavaScript:
```javascript
const response = await fetch('http://localhost:8000/tools/call', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    name: 'get_open_positions',
    arguments: {}
  })
});
const data = await response.json();
```

Python:
```python
import requests

response = requests.post(
    'http://localhost:8000/tools/call',
    json={'name': 'get_markets', 'arguments': {}}
)
print(response.json())
```

## Configuration

Both servers use the same `config.yaml`:

```yaml
rpcs:
  arbitrum: https://arbitrum.meowrpc.com
  avalanche: avax_rpc
chain_ids:
  arbitrum: 42161
  avalanche: 43114
private_key: YOUR_PRIVATE_KEY
user_wallet_address: YOUR_WALLET_ADDRESS
```

## Choosing the Right Server

### Use stdio Server (`mcp_server.py`) when:
- ✅ Using Claude Desktop
- ✅ Single user on local machine
- ✅ Want AI natural language interface
- ✅ Don't need web access

### Use HTTP Server (`mcp_server_http.py`) when:
- ✅ Building web application
- ✅ Building mobile app
- ✅ Need multiple clients
- ✅ Want real-time streaming
- ✅ Need remote access
- ✅ Want REST API

### Use Both when:
- ✅ You want Claude Desktop for quick commands
- ✅ AND a web dashboard for monitoring
- ✅ Run both simultaneously (they don't conflict)

## Troubleshooting

### stdio Server Issues
**Problem:** Claude doesn't see the server
- Check `claude_desktop_config.json` path
- Restart Claude Desktop
- Check Python path is correct

**Problem:** Import errors
```powershell
pip install -r requirements-mcp.txt
pip install web3==6.10.0
```

### HTTP Server Issues
**Problem:** Port 8000 already in use
```python
# Change port in mcp_server_http.py
uvicorn.run(app, port=8001)
```

**Problem:** CORS errors
```python
# Update CORS in mcp_server_http.py
allow_origins=["http://localhost:3000"]
```

**Problem:** Server won't start
```powershell
pip install fastapi uvicorn pydantic
```

## Documentation Links

- **[README.md](README.md)** - Main SDK documentation
- **[README_MCP.md](README_MCP.md)** - stdio server details
- **[README_HTTP.md](README_HTTP.md)** - HTTP server details
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System design
- **[TESTING.md](TESTING.md)** - Testing guide

## Support

- **GitHub Issues:** Report bugs and request features
- **GMX Discord:** Community support
- **Documentation:** Check the docs first

---

**Ready to trade with AI! 🚀**

Choose your server and start building!
