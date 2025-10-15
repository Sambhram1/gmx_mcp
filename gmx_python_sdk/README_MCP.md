# GMX Trading MCP Server

A Model Context Protocol (MCP) server that provides crypto trading capabilities through the GMX Python SDK. This server enables AI assistants to interact with GMX v2 decentralized exchange on Arbitrum and Avalanche.

## Features

### Position Management
- **Open Position**: Create long or short positions on any GMX market
- **Close Position**: Close or partially close existing positions
- **Swap Tokens**: Swap between supported tokens

### Liquidity Management
- **Add Liquidity**: Deposit tokens to GMX pools and earn GM tokens
- **Remove Liquidity**: Withdraw liquidity from pools

### Market Data & Analytics
- **Get Open Positions**: View all your current positions
- **Get Markets**: List all available trading markets
- **Get Oracle Prices**: Real-time token prices from GMX oracles
- **Get Available Liquidity**: Check liquidity available in each market
- **Get Pool TVL**: Total Value Locked in pools
- **Get Open Interest**: Current open interest statistics
- **Get Funding APR**: Funding rates for each market
- **Get Borrow APR**: Borrowing rates for leveraged positions
- **Get GM Prices**: Current GM token prices
- **Get Claimable Fees**: Check your claimable trading fees

## Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements-mcp.txt
```

2. **Configure GMX SDK:**

Edit the `config.yaml` file with your details:
```yaml
rpcs:
  arbitrum: https://arbitrum.meowrpc.com  # Or your preferred RPC
  avalanche: https://api.avax.network/ext/bc/C/rpc
chain_ids:
  arbitrum: 42161
  avalanche: 43114
private_key: YOUR_PRIVATE_KEY_HERE
user_wallet_address: YOUR_WALLET_ADDRESS_HERE
```

⚠️ **Security Warning**: Never commit your private key to version control. Consider using environment variables or a secrets manager.

3. **Install the GMX Python SDK:**
```bash
pip install gmx-python-sdk
```

Or install from source:
```bash
pip install -e .
```

## Usage

### Running the MCP Server

Run the server directly:
```bash
python mcp_server.py
```

### Configuring with Claude Desktop

Add this configuration to your Claude Desktop config file:

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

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

### Example Commands for AI Assistant

Once configured, you can ask your AI assistant:

**Trading Commands:**
- "Open a long position on ETH with 100 USDC collateral and 500 USD size"
- "Close my short BTC position"
- "Swap 100 USDC to ETH"

**Liquidity Commands:**
- "Add 1 ETH and 2000 USDC to the ETH liquidity pool"
- "Remove 50 GM-ETH tokens from liquidity"

**Query Commands:**
- "Show me my open positions"
- "What are the current oracle prices?"
- "Show me all available markets"
- "What's the funding rate for ETH?"
- "How much liquidity is available in the BTC market?"

## Available Tools

### Position Management Tools

#### `open_position`
Opens a new long or short position.

**Parameters:**
- `market_symbol` (string, required): Market to trade (e.g., "ETH", "BTC")
- `is_long` (boolean, required): True for long, False for short
- `size_delta_usd` (number, required): Position size in USD
- `initial_collateral_amount` (number, required): Collateral amount in tokens
- `collateral_token` (string, required): Collateral token symbol
- `slippage_percent` (number, optional): Slippage tolerance (default: 0.3)

#### `close_position`
Closes or decreases an existing position.

**Parameters:**
- `market_symbol` (string, required): Market of the position
- `is_long` (boolean, required): Position direction
- `size_delta_usd` (number, required): Size to decrease in USD
- `initial_collateral_delta` (number, required): Collateral to withdraw
- `slippage_percent` (number, optional): Slippage tolerance (default: 0.3)

#### `swap_tokens`
Swaps one token for another.

**Parameters:**
- `start_token` (string, required): Token to swap from
- `out_token` (string, required): Token to receive
- `amount` (number, required): Amount to swap
- `slippage_percent` (number, optional): Slippage tolerance (default: 0.3)

### Liquidity Management Tools

#### `add_liquidity`
Adds liquidity to a market pool.

**Parameters:**
- `market_symbol` (string, required): Market to add liquidity to
- `long_token_amount` (number, required): Amount of long token
- `short_token_amount` (number, required): Amount of short token
- `slippage_percent` (number, optional): Slippage tolerance (default: 0.3)

#### `remove_liquidity`
Removes liquidity from a market pool.

**Parameters:**
- `market_symbol` (string, required): Market to remove liquidity from
- `gm_amount` (number, required): Amount of GM tokens to burn
- `slippage_percent` (number, optional): Slippage tolerance (default: 0.3)

### Query Tools

All query tools return current market data and statistics. Most take no parameters:

- `get_open_positions` - Returns all your open positions
- `get_markets` - Lists all available markets
- `get_oracle_prices` - Gets current token prices
- `get_available_liquidity` - Shows available liquidity per market
- `get_pool_tvl` - Returns Total Value Locked
- `get_open_interest` - Shows open interest statistics
- `get_funding_apr` - Returns funding rates
- `get_borrow_apr` - Returns borrowing rates
- `get_gm_prices` - Gets GM token prices
- `get_claimable_fees` - Shows your claimable fees

## Architecture

The MCP server acts as a bridge between AI assistants and the GMX Python SDK:

```
AI Assistant (Claude) <-> MCP Protocol <-> MCP Server <-> GMX Python SDK <-> GMX Smart Contracts
```

## Security Considerations

1. **Private Key Management**: 
   - Never share or commit your private key
   - Consider using hardware wallets or secure key management systems
   - Use environment variables for sensitive data

2. **Transaction Limits**:
   - Start with small amounts to test
   - Always verify transaction details before confirmation
   - Monitor gas prices on Arbitrum/Avalanche

3. **Slippage Protection**:
   - Default slippage is 0.3%
   - Adjust based on market conditions
   - Higher slippage for volatile markets

## Troubleshooting

### Common Issues

**Issue**: `Import "mcp.server" could not be resolved`
**Solution**: Install the MCP SDK: `pip install mcp`

**Issue**: Cannot connect to RPC
**Solution**: Check your RPC URL in `config.yaml` and ensure you have internet connectivity

**Issue**: Transaction fails
**Solution**: 
- Check you have sufficient token balance
- Verify gas token (ETH on Arbitrum, AVAX on Avalanche) balance
- Ensure tokens are approved for spending

**Issue**: Position not appearing
**Solution**: Wait for transaction confirmation (usually 1-2 seconds on Arbitrum)

## Development

### Running in Development Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python mcp_server.py
```

### Testing Tools

You can test individual tools using the MCP inspector:

```bash
npm install -g @modelcontextprotocol/inspector
mcp-inspector python mcp_server.py
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This MCP server follows the same license as the GMX Python SDK (MIT License).

## Links

- [GMX Python SDK Repository](https://github.com/snipermonke01/gmx_python_sdk)
- [GMX v2 Documentation](https://docs.gmx.io/)
- [Model Context Protocol Documentation](https://modelcontextprotocol.io/)
- [Claude Desktop](https://claude.ai/download)

## Disclaimer

This software is provided "as is" without warranty. Trading cryptocurrencies carries significant risk. Always:
- Do your own research
- Start with small amounts
- Understand the risks involved
- Never trade more than you can afford to lose

The authors are not responsible for any financial losses incurred through the use of this software.
