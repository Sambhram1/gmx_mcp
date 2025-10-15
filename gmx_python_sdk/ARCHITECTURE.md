# GMX Trading MCP Server - Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          End User                               │
│                     (Trader/Investor)                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Natural Language
                             │ "Open long ETH with 100 USDC"
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Claude Desktop                             │
│                     (AI Assistant)                              │
│  • Natural language understanding                               │
│  • Context management                                           │
│  • Response generation                                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ MCP Protocol (JSON-RPC)
                             │ Tool calls & responses
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Server (mcp_server.py)                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Tool Router                                            │   │
│  │  • 15 trading & analytics tools                         │   │
│  │  • Input validation                                     │   │
│  │  • Error handling                                       │   │
│  └────────────────┬────────────────────────────────────────┘   │
│                   │                                             │
│  ┌────────────────▼────────────────────────────────────────┐   │
│  │  Handler Functions                                      │   │
│  │  • handle_open_position()                               │   │
│  │  • handle_close_position()                              │   │
│  │  • handle_swap_tokens()                                 │   │
│  │  • handle_get_markets()                                 │   │
│  │  • handle_get_oracle_prices()                           │   │
│  │  • ... and more                                         │   │
│  └────────────────┬────────────────────────────────────────┘   │
└───────────────────┼─────────────────────────────────────────────┘
                    │
                    │ Python Function Calls
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│              GMX Python SDK (gmx_python_sdk)                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Order Classes                                          │   │
│  │  • IncreaseOrder  • DecreaseOrder                       │   │
│  │  • SwapOrder      • DepositOrder                        │   │
│  │  • WithdrawalOrder                                      │   │
│  └────────────────┬────────────────────────────────────────┘   │
│                   │                                             │
│  ┌────────────────▼────────────────────────────────────────┐   │
│  │  Get/Query Classes                                      │   │
│  │  • GetOpenPositions  • Markets                          │   │
│  │  • OraclePrices      • GetPoolTVL                       │   │
│  │  • OpenInterest      • GetFundingFee                    │   │
│  └────────────────┬────────────────────────────────────────┘   │
│                   │                                             │
│  ┌────────────────▼────────────────────────────────────────┐   │
│  │  Utils & Config                                         │   │
│  │  • ConfigManager  • Contract ABIs                       │   │
│  │  • Gas Utils      • Token Utils                         │   │
│  └────────────────┬────────────────────────────────────────┘   │
└───────────────────┼─────────────────────────────────────────────┘
                    │
                    │ Web3.py
                    │ Contract Calls
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Blockchain Layer                           │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  RPC Node (Arbitrum/Avalanche)                          │   │
│  │  • Read blockchain state                                │   │
│  │  • Submit transactions                                  │   │
│  │  • Monitor events                                       │   │
│  └────────────────┬────────────────────────────────────────┘   │
│                   │                                             │
│  ┌────────────────▼────────────────────────────────────────┐   │
│  │  GMX v2 Smart Contracts                                 │   │
│  │  • ExchangeRouter  • OrderVault                         │   │
│  │  • SyntheticsRouter • Reader                            │   │
│  │  • DataStore       • EventEmitter                       │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Opening a Position

```
1. User: "Open a long ETH position with 100 USDC, 2x leverage"
          ↓
2. Claude: Parses intent → Calls open_position tool with parameters
          ↓
3. MCP Server: Validates input → Calls handle_open_position()
          ↓
4. Handler: Retrieves market info → Creates IncreaseOrder instance
          ↓
5. IncreaseOrder: 
   - Approves token spending
   - Builds transaction parameters
   - Estimates gas
   - Signs transaction
   - Submits to blockchain
          ↓
6. Smart Contract: Executes order logic
          ↓
7. Response: Transaction hash & confirmation ← propagates back
          ↓
8. Claude: "✅ Opened long ETH position. Tx: 0x..."
```

### Querying Market Data

```
1. User: "What's the current ETH price?"
          ↓
2. Claude: Calls get_oracle_prices tool
          ↓
3. MCP Server: Calls handle_get_oracle_prices()
          ↓
4. Handler: Instantiates OraclePrices class
          ↓
5. OraclePrices: 
   - Calls Reader contract
   - Fetches oracle prices
   - Formats response
          ↓
6. Smart Contract: Returns price data
          ↓
7. Response: JSON with all token prices
          ↓
8. Claude: "ETH is currently trading at $2,450"
```

## Component Responsibilities

### MCP Server (`mcp_server.py`)
- **Protocol handling:** Implements MCP specification
- **Tool registration:** Defines available tools with schemas
- **Request routing:** Routes calls to appropriate handlers
- **Response formatting:** Converts results to MCP format
- **Error handling:** Catches and reports errors gracefully

### Handler Functions
- **Parameter extraction:** Gets args from tool call
- **SDK integration:** Instantiates SDK classes
- **Result processing:** Formats SDK output
- **Error translation:** Converts SDK errors to user messages

### GMX Python SDK
- **Contract interaction:** Web3.py wrapper for GMX contracts
- **Transaction building:** Creates properly formatted txns
- **Data processing:** Parses blockchain responses
- **Token management:** Handles approvals and transfers

### Configuration Layer
- **Wallet management:** Stores private key & address
- **Network config:** RPC URLs and chain IDs
- **Contract addresses:** GMX contract addresses per chain

## Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Security Layers                            │
├─────────────────────────────────────────────────────────────────┤
│  1. User Authentication                                         │
│     • Private key stored locally                                │
│     • Never transmitted over network                            │
│     • User controls config.yaml                                 │
├─────────────────────────────────────────────────────────────────┤
│  2. Input Validation                                            │
│     • JSON schema validation (MCP)                              │
│     • Parameter type checking                                   │
│     • Range validation                                          │
├─────────────────────────────────────────────────────────────────┤
│  3. Transaction Safety                                          │
│     • Debug mode available (no real txns)                       │
│     • Slippage protection                                       │
│     • Gas estimation                                            │
├─────────────────────────────────────────────────────────────────┤
│  4. Error Handling                                              │
│     • Try-catch blocks                                          │
│     • Graceful degradation                                      │
│     • Detailed error messages                                   │
├─────────────────────────────────────────────────────────────────┤
│  5. Network Security                                            │
│     • HTTPS RPC connections                                     │
│     • Transaction signing client-side                           │
│     • No sensitive data in logs                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Scalability Considerations

### Horizontal Scaling
- Multiple MCP server instances
- Load balancing across RPC nodes
- Separate read/write operations

### Performance Optimization
- Batch queries where possible
- Cache market data
- Async operations
- Connection pooling

### Rate Limiting
- RPC request throttling
- Transaction queue management
- Exponential backoff on errors

## Extension Points

### Adding New Tools
```python
# 1. Define tool in list_tools()
Tool(
    name="new_tool",
    description="...",
    inputSchema={...}
)

# 2. Add handler in call_tool()
elif name == "new_tool":
    result = await handle_new_tool(config, arguments)

# 3. Implement handler function
async def handle_new_tool(config, args):
    # Your logic here
    pass
```

### Supporting New Chains
```python
# 1. Add chain to config.yaml
rpcs:
  polygon: https://polygon-rpc.com

# 2. Add contract addresses
# contracts/polygon/...

# 3. Update ConfigManager
# May need chain-specific logic
```

### Custom Analytics
```python
# Implement custom analysis tools
# Use existing SDK classes as building blocks
# Add to MCP server as new tools
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Interface | Claude Desktop | User interaction |
| Protocol | MCP | Standardized communication |
| Server | Python 3.10+ | MCP server implementation |
| SDK | GMX Python SDK | Blockchain interaction |
| Blockchain | Web3.py | Contract calls |
| Network | Arbitrum/Avalanche | Execution layer |
| Contracts | GMX v2 | Trading logic |

## Deployment Options

### Local Development
- Run on developer machine
- Direct connection to Claude Desktop
- Easy debugging

### Server Deployment
- Deploy on cloud VM
- Multiple users can connect
- Centralized configuration

### Docker Container
- Containerized deployment
- Consistent environment
- Easy scaling

### Production Considerations
- Use environment variables for secrets
- Implement proper logging
- Add monitoring and alerts
- Set up backup RPC endpoints
- Implement rate limiting
- Add authentication if multi-user

---

**Architecture designed for:**
- ✅ Ease of use
- ✅ Security
- ✅ Extensibility
- ✅ Performance
- ✅ Maintainability
