#!/usr/bin/env python3
"""
Example: Using the MCP Server Programmatically

This script demonstrates how to interact with the GMX Trading MCP Server
programmatically without Claude Desktop. Useful for:
- Testing
- Automation
- Custom integrations
- Building your own UI
"""

import asyncio
import json
from mcp_server import (
    handle_get_markets,
    handle_get_oracle_prices,
    handle_get_open_positions,
    handle_open_position,
    handle_swap_tokens,
    get_config
)


async def example_get_market_data():
    """Example: Get current market data"""
    print("\n" + "="*60)
    print("  Example 1: Getting Market Data")
    print("="*60 + "\n")
    
    config = get_config()
    
    # Get all available markets
    markets = await handle_get_markets(config)
    print("Available Markets:")
    print(json.dumps(markets, indent=2))
    
    # Get current oracle prices
    prices = await handle_get_oracle_prices(config)
    print("\nOracle Prices:")
    print(json.dumps(prices, indent=2))


async def example_check_positions():
    """Example: Check your open positions"""
    print("\n" + "="*60)
    print("  Example 2: Checking Open Positions")
    print("="*60 + "\n")
    
    config = get_config()
    
    # Get open positions for the configured wallet
    positions = await handle_get_open_positions(config, {})
    print("Your Open Positions:")
    print(json.dumps(positions, indent=2))


async def example_open_position_dry_run():
    """Example: Simulate opening a position (dry run)"""
    print("\n" + "="*60)
    print("  Example 3: Simulate Opening Position (Dry Run)")
    print("="*60 + "\n")
    
    config = get_config()
    
    # Prepare order parameters
    order_params = {
        "market_symbol": "ETH",
        "is_long": True,
        "size_delta_usd": 100,  # $100 position
        "initial_collateral_amount": 50,  # 50 USDC collateral
        "collateral_token": "USDC",
        "slippage_percent": 0.3
    }
    
    print("Order Parameters:")
    print(json.dumps(order_params, indent=2))
    
    print("\n⚠️  This is a DRY RUN - no actual transaction will be executed")
    print("To execute real trades, set debug_mode=False in the order classes")


async def example_market_analysis():
    """Example: Analyze market conditions"""
    print("\n" + "="*60)
    print("  Example 4: Market Analysis")
    print("="*60 + "\n")
    
    config = get_config()
    
    # Import additional modules for analysis
    from gmx_python_sdk.scripts.v2.get.get_funding_apr import GetFundingFee
    from gmx_python_sdk.scripts.v2.get.get_open_interest import OpenInterest
    from gmx_python_sdk.scripts.v2.get.get_available_liquidity import GetAvailableLiquidity
    
    print("Fetching market data...")
    
    # Get funding rates
    funding = GetFundingFee(config)
    funding_data = funding.get_data()
    print("\n1. Funding APR:")
    print(json.dumps(funding_data, indent=2)[:500] + "...")
    
    # Get open interest
    oi = OpenInterest(config)
    oi_data = oi.get_data()
    print("\n2. Open Interest:")
    print(json.dumps(oi_data, indent=2)[:500] + "...")
    
    # Get available liquidity
    liquidity = GetAvailableLiquidity(config)
    liquidity_data = liquidity.get_data()
    print("\n3. Available Liquidity:")
    print(json.dumps(liquidity_data, indent=2)[:500] + "...")


async def example_trading_strategy():
    """Example: Simple trading strategy logic"""
    print("\n" + "="*60)
    print("  Example 5: Trading Strategy Template")
    print("="*60 + "\n")
    
    config = get_config()
    
    print("This is a template for building automated trading strategies")
    print("\nStrategy Logic:")
    print("1. Monitor market conditions")
    print("2. Check technical indicators")
    print("3. Evaluate risk parameters")
    print("4. Execute trades based on signals")
    
    # Example: Get current prices and positions
    from gmx_python_sdk.scripts.v2.get.get_oracle_prices import OraclePrices
    
    oracle = OraclePrices(config)
    prices = oracle.get_recent_prices()
    
    # Get positions
    positions_result = await handle_get_open_positions(config, {})
    
    print("\nCurrent Market State:")
    print(f"- Total positions: {len(positions_result.get('positions', {}))}")
    print(f"- Price data points: {len(prices)}")
    
    print("\n⚠️  Strategy Template:")
    print("""
    def trading_strategy():
        # 1. Get market data
        prices = get_oracle_prices()
        positions = get_open_positions()
        funding_rates = get_funding_apr()
        
        # 2. Apply your logic
        if should_open_long(prices, funding_rates):
            open_position(...)
        
        if should_close_position(positions, prices):
            close_position(...)
        
        # 3. Risk management
        check_stop_loss(positions, prices)
        manage_position_size()
    """)


async def example_batch_queries():
    """Example: Efficient batch querying"""
    print("\n" + "="*60)
    print("  Example 6: Batch Queries")
    print("="*60 + "\n")
    
    config = get_config()
    
    print("Fetching multiple data sources in parallel...")
    
    # Execute multiple queries concurrently
    results = await asyncio.gather(
        handle_get_markets(config),
        handle_get_oracle_prices(config),
        handle_get_open_positions(config, {}),
        return_exceptions=True
    )
    
    print("\n✅ Fetched all data:")
    for i, result in enumerate(results, 1):
        if isinstance(result, Exception):
            print(f"  {i}. Error: {result}")
        else:
            print(f"  {i}. Success: {len(str(result))} bytes")


async def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("  GMX Trading MCP Server - Examples")
    print("="*60)
    
    examples = [
        ("Market Data", example_get_market_data),
        ("Check Positions", example_check_positions),
        ("Open Position (Dry Run)", example_open_position_dry_run),
        ("Market Analysis", example_market_analysis),
        ("Trading Strategy Template", example_trading_strategy),
        ("Batch Queries", example_batch_queries),
    ]
    
    print("\nAvailable Examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\n" + "-"*60)
    choice = input("\nEnter example number (1-6) or 'all' to run all: ").strip()
    print("-"*60)
    
    if choice.lower() == 'all':
        for name, func in examples:
            try:
                await func()
                await asyncio.sleep(1)  # Small delay between examples
            except Exception as e:
                print(f"\n❌ Error in {name}: {e}")
    elif choice.isdigit() and 1 <= int(choice) <= len(examples):
        name, func = examples[int(choice) - 1]
        try:
            await func()
        except Exception as e:
            print(f"\n❌ Error: {e}")
    else:
        print("Invalid choice")
        return
    
    print("\n" + "="*60)
    print("  Examples Complete!")
    print("="*60)
    print("\n💡 Tips:")
    print("  - Modify these examples for your use case")
    print("  - Build custom trading strategies")
    print("  - Integrate with other tools")
    print("  - Set debug_mode=False for real trades")
    print("\n⚠️  Always test with small amounts first!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
