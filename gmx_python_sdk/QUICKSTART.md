# Quick Start Guide - GMX Trading MCP Server

Get up and running with the GMX Trading MCP Server in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- A wallet with some funds on Arbitrum (ETH for gas, tokens for trading)
- Claude Desktop (optional, but recommended)

## Step 1: Install Dependencies

Open PowerShell in the project directory and run:

```powershell
# Install Python packages
pip install -r requirements-mcp.txt

# Or run the automated setup
python setup_mcp.py
```

## Step 2: Configure Your Wallet

Edit `config.yaml` with your details:

```yaml
rpcs:
  arbitrum: https://arbitrum.meowrpc.com  # Or your preferred RPC
  avalanche: avax_rpc
chain_ids:
  arbitrum: 42161
  avalanche: 43114
private_key: YOUR_PRIVATE_KEY_HERE        # ⚠️ KEEP THIS SECRET!
user_wallet_address: YOUR_WALLET_ADDRESS_HERE
```

**Security Tips:**
- ⚠️ **NEVER** commit your private key to git
- Consider using a dedicated trading wallet with limited funds
- Use a `.env` file for sensitive data (see `.env.sample`)

## Step 3: Test the Setup

Run the test script to verify everything works:

```powershell
python test_mcp.py
```

You should see:
```
✅ Configuration
✅ Markets Data
✅ Oracle Prices
✅ Market Info
✅ MCP Server Imports

🎉 All tests passed!
```

## Step 4: Configure Claude Desktop

### Option A: Using the Config File

1. Open Claude Desktop settings
2. Navigate to the MCP servers section
3. Add the configuration from `mcp_config.json`

### Option B: Manual Configuration

Edit your Claude Desktop config file:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "gmx-trading": {
      "command": "python",
      "args": ["C:\\Users\\sambh\\OneDrive\\Desktop\\mcp_web3\\gmx_python_sdk\\mcp_server.py"],
      "env": {
        "PYTHONPATH": "C:\\Users\\sambh\\OneDrive\\Desktop\\mcp_web3\\gmx_python_sdk"
      }
    }
  }
}
```

Replace the path with your actual project path.

## Step 5: Start Trading!

Restart Claude Desktop and start asking questions:

### Example Queries

**Get Market Info:**
```
What are the current markets available on GMX?
```

**Check Prices:**
```
What's the current price of ETH and BTC?
```

**View Your Positions:**
```
Show me my open positions
```

**Open a Position (⚠️ Real transaction!):**
```
Open a long position on ETH with 100 USDC collateral and 500 USD size
```

**Close a Position:**
```
Close my ETH long position
```

**Swap Tokens:**
```
Swap 50 USDC to ETH
```

**Add Liquidity:**
```
Add 1 ETH and 2000 USDC to the ETH liquidity pool
```

## Common Commands

### View Market Data
- "Show me all available markets"
- "What's the funding rate for BTC?"
- "How much liquidity is in the ETH market?"
- "What's the current TVL?"

### Check Your Account
- "What are my open positions?"
- "Do I have any claimable fees?"
- "Show my position on BTC"

### Execute Trades (⚠️ Real money!)
- "Open a [long/short] on [TOKEN] with [X] USDC"
- "Close my [long/short] position on [TOKEN]"
- "Swap [X] [TOKEN1] to [TOKEN2]"

## Troubleshooting

### Issue: "Import mcp.server could not be resolved"

**Solution:** Install the MCP SDK:
```powershell
pip install mcp
```

### Issue: "Failed to load config"

**Solution:** Make sure `config.yaml` is properly filled out:
- RPC URL is valid
- Private key is in correct format (without 0x prefix usually)
- Wallet address is in correct format (with 0x prefix)

### Issue: "Connection refused" or RPC errors

**Solution:**
- Check your internet connection
- Try a different RPC endpoint
- Verify the RPC URL is correct

### Issue: Transaction fails

**Solution:**
- Check you have enough ETH for gas on Arbitrum
- Verify you have enough of the token you're trading
- Make sure tokens are approved for spending (SDK handles this automatically)
- Try increasing slippage if markets are volatile

## Safety Checklist

Before trading real money:

- [ ] Test with small amounts first
- [ ] Verify your wallet address is correct
- [ ] Check you have enough ETH for gas
- [ ] Understand the risks of leveraged trading
- [ ] Never share your private key
- [ ] Use a dedicated trading wallet
- [ ] Start with 1x or 2x leverage
- [ ] Set appropriate stop losses

## Next Steps

### Learn More
- Read the full documentation: `README_MCP.md`
- Check out example scripts in `example_scripts/`
- Review the GMX SDK docs: [GitHub](https://github.com/snipermonke01/gmx_python_sdk)

### Advanced Usage
- Customize slippage settings
- Build automated trading strategies
- Monitor positions programmatically
- Integrate with other tools

### Join the Community
- GMX Discord: [discord.gg/gmx](https://discord.gg/gmx)
- Report issues: [GitHub Issues](https://github.com/snipermonke01/gmx_python_sdk/issues)

## Important Reminders

⚠️ **Trading Risks:**
- Cryptocurrency trading is highly risky
- Leverage amplifies both gains and losses
- Never trade more than you can afford to lose
- Past performance doesn't guarantee future results

⚠️ **Security:**
- Keep your private key secure
- Never commit it to version control
- Use hardware wallets for large amounts
- Be cautious of phishing attempts

⚠️ **Testing:**
- Test with small amounts first
- Verify all parameters before executing
- Monitor your positions regularly
- Have an exit strategy

---

**Happy Trading! 🚀**

Remember: The MCP server is a powerful tool. Use it responsibly and always do your own research before making trading decisions.
