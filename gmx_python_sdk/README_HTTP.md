# GMX MCP Server - HTTP/SSE Version

## Overview

The HTTP version of the GMX MCP Server provides a RESTful API with Server-Sent Events (SSE) for streaming responses. This makes it accessible from web browsers, mobile apps, and any HTTP client.

## Features

✅ **RESTful HTTP API** - Standard HTTP endpoints for all tools
✅ **Server-Sent Events (SSE)** - Real-time streaming responses
✅ **OpenAPI/Swagger** - Interactive API documentation
✅ **CORS Support** - Works with web browsers
✅ **Health Checks** - Monitor server status
✅ **Real-time Streams** - Live price and position updates

## Quick Start

### 1. Install Dependencies

```powershell
pip install -r requirements-mcp.txt
```

### 2. Start the Server

```powershell
python mcp_server_http.py
```

The server will start on `http://localhost:8000`

### 3. Access the API

- **API Root**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Core Endpoints

#### `GET /` - Root
Returns API information

#### `GET /health` - Health Check
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-10-15T14:30:00Z",
  "config_loaded": true
}
```

#### `GET /tools` - List Available Tools
Returns all available trading tools

```json
{
  "tools": [
    {
      "name": "open_position",
      "description": "Open a long or short position on GMX",
      "parameters": ["market_symbol", "is_long", "size_delta_usd", ...]
    },
    ...
  ],
  "count": 15
}
```

#### `POST /tools/call` - Execute a Tool (JSON Response)

**Request:**
```json
{
  "name": "get_oracle_prices",
  "arguments": {}
}
```

**Response:**
```json
{
  "status": "success",
  "result": {
    "status": "success",
    "prices": {
      "ETH": {"maxPrice": 2450.5, ...},
      "BTC": {"maxPrice": 45000.0, ...}
    }
  },
  "timestamp": "2025-10-15T14:30:00Z"
}
```

#### `POST /tools/call/stream` - Execute a Tool (SSE Stream)

Returns a Server-Sent Events stream with progress updates:

```
data: {"type": "start", "tool": "get_markets"}

data: {"type": "progress", "message": "Executing tool..."}

data: {"type": "result", "data": {...}}

data: {"type": "complete"}
```

### Real-Time Streaming Endpoints

#### `GET /stream/prices` - Stream Oracle Prices
Real-time price updates via SSE (updates every 10 seconds)

```
data: {"timestamp": "2025-10-15T14:30:00Z", "prices": {...}}

data: {"timestamp": "2025-10-15T14:30:10Z", "prices": {...}}
```

#### `GET /stream/positions` - Stream User Positions
Real-time position updates via SSE (updates every 5 seconds)

```
data: {"timestamp": "2025-10-15T14:30:00Z", "positions": {...}}

data: {"timestamp": "2025-10-15T14:30:05Z", "positions": {...}}
```

## Usage Examples

### Using curl

#### Get Markets
```bash
curl http://localhost:8000/tools/call \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"name": "get_markets", "arguments": {}}'
```

#### Open a Position
```bash
curl http://localhost:8000/tools/call \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "name": "open_position",
    "arguments": {
      "market_symbol": "ETH",
      "is_long": true,
      "size_delta_usd": 100,
      "initial_collateral_amount": 50,
      "collateral_token": "USDC"
    }
  }'
```

#### Stream Prices (SSE)
```bash
curl -N http://localhost:8000/stream/prices
```

### Using Python

```python
import requests
import json

# Call a tool
response = requests.post(
    "http://localhost:8000/tools/call",
    json={
        "name": "get_oracle_prices",
        "arguments": {}
    }
)
result = response.json()
print(result)

# Stream prices
import sseclient

response = requests.get("http://localhost:8000/stream/prices", stream=True)
client = sseclient.SSEClient(response)

for event in client.events():
    data = json.loads(event.data)
    print(f"Prices updated: {data['timestamp']}")
```

### Using JavaScript/Browser

```javascript
// Call a tool
fetch('http://localhost:8000/tools/call', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    name: 'get_markets',
    arguments: {}
  })
})
.then(response => response.json())
.then(data => console.log(data));

// Stream prices with EventSource
const eventSource = new EventSource('http://localhost:8000/stream/prices');

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Price update:', data);
};

eventSource.onerror = (error) => {
  console.error('Stream error:', error);
};
```

## Available Tools

### Trading Operations

1. **open_position** - Open long/short position
   - Parameters: `market_symbol`, `is_long`, `size_delta_usd`, `initial_collateral_amount`, `collateral_token`

2. **close_position** - Close/decrease position
   - Parameters: `market_symbol`, `is_long`, `size_delta_usd`, `initial_collateral_delta`

3. **swap_tokens** - Swap tokens
   - Parameters: `start_token`, `out_token`, `amount`

4. **add_liquidity** - Add liquidity to pool
   - Parameters: `market_symbol`, `long_token_amount`, `short_token_amount`

5. **remove_liquidity** - Remove liquidity from pool
   - Parameters: `market_symbol`, `gm_amount`

### Query Operations

6. **get_open_positions** - Get your open positions
7. **get_markets** - Get all available markets
8. **get_oracle_prices** - Get current token prices
9. **get_available_liquidity** - Get available liquidity per market
10. **get_pool_tvl** - Get Total Value Locked
11. **get_open_interest** - Get open interest statistics
12. **get_funding_apr** - Get funding rates
13. **get_borrow_apr** - Get borrow rates
14. **get_gm_prices** - Get GM token prices
15. **get_claimable_fees** - Get claimable fees

## Streaming API

### How SSE Works

Server-Sent Events (SSE) provides a unidirectional stream from server to client over HTTP:

1. Client opens connection with `GET` request
2. Server keeps connection open
3. Server sends data as `data: {...}\n\n` events
4. Client receives events in real-time
5. Connection auto-reconnects if dropped

### Event Types

For `/tools/call/stream`:
- `start` - Tool execution started
- `progress` - Progress update
- `result` - Final result
- `complete` - Execution complete
- `error` - Error occurred

## Configuration

### Server Settings

Edit `mcp_server_http.py` to customize:

```python
# Port and host
uvicorn.run(
    app,
    host="0.0.0.0",  # Listen on all interfaces
    port=8000,       # Change port here
    log_level="info"
)

# CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Stream Update Intervals

```python
# In stream_prices()
await asyncio.sleep(10)  # Update every 10 seconds

# In stream_positions()
await asyncio.sleep(5)   # Update every 5 seconds
```

## Deployment

### Development
```powershell
python mcp_server_http.py
```

### Production with Gunicorn
```bash
pip install gunicorn
gunicorn mcp_server_http:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements-mcp.txt .
RUN pip install -r requirements-mcp.txt

COPY . .
EXPOSE 8000

CMD ["python", "mcp_server_http.py"]
```

### Environment Variables
```bash
export GMX_RPC_URL="https://arbitrum.meowrpc.com"
export GMX_PRIVATE_KEY="your_key"
export GMX_WALLET_ADDRESS="your_address"
```

## Security Considerations

### For Production

1. **CORS Configuration**
   ```python
   allow_origins=["https://yourdomain.com"]  # Specific domains only
   ```

2. **API Authentication**
   Add API key or JWT authentication:
   ```python
   from fastapi.security import APIKeyHeader
   
   api_key_header = APIKeyHeader(name="X-API-Key")
   ```

3. **Rate Limiting**
   ```python
   from slowapi import Limiter
   
   limiter = Limiter(key_func=lambda: "global")
   app.state.limiter = limiter
   ```

4. **HTTPS**
   Use reverse proxy (nginx) with SSL:
   ```nginx
   server {
       listen 443 ssl;
       server_name api.yourdomain.com;
       
       ssl_certificate /path/to/cert.pem;
       ssl_certificate_key /path/to/key.pem;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

## Monitoring

### Health Checks
```bash
curl http://localhost:8000/health
```

### Logs
Server logs to stdout with timestamps:
```
2025-10-15 14:30:00 - gmx-mcp-http-server - INFO - Starting server...
2025-10-15 14:30:01 - uvicorn - INFO - Server started at http://0.0.0.0:8000
```

### Metrics
Add Prometheus metrics:
```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

## Advantages Over stdio Version

✅ **Web Compatible** - Works with browsers and web apps
✅ **Multiple Clients** - Many clients can connect simultaneously
✅ **Real-time Updates** - SSE provides live data streams
✅ **Easy Testing** - Use browser or curl for testing
✅ **Network Accessible** - Can run on separate server
✅ **API Documentation** - Auto-generated Swagger docs
✅ **Better Debugging** - HTTP tools widely available

## When to Use Each Version

### Use HTTP Version (`mcp_server_http.py`) for:
- Web applications
- Mobile apps
- Multiple simultaneous clients
- Real-time data streaming
- Remote server deployment
- API integration

### Use stdio Version (`mcp_server.py`) for:
- Claude Desktop integration
- Command-line tools
- Single-user scenarios
- Local development
- Lower latency
- Standard MCP protocol

## Troubleshooting

### Port Already in Use
```powershell
# Change port in mcp_server_http.py
uvicorn.run(app, port=8001)
```

### CORS Errors
```python
# Update CORS settings
allow_origins=["http://localhost:3000"]  # Add your frontend URL
```

### Connection Timeouts
```python
# Increase timeout for long operations
@app.post("/tools/call")
async def call_tool(request: ToolCallRequest, timeout: int = 300):
    ...
```

## Next Steps

1. Start the server: `python mcp_server_http.py`
2. Open docs: http://localhost:8000/docs
3. Try the interactive API explorer
4. Build your web/mobile app!

---

**Ready for production HTTP/SSE streaming! 🚀**
