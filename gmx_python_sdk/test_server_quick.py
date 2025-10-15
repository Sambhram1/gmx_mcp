#!/usr/bin/env python3
"""
Quick test script to verify MCP server functionality
Run this to test the server without needing the full MCP inspector
"""

import asyncio
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from mcp_server import (
    get_config,
    handle_get_markets,
    handle_get_oracle_prices,
    list_tools
)

async def test_config():
    """Test configuration loading"""
    print("\n" + "="*60)
    print("Test 1: Configuration")
    print("="*60)
    try:
        config = get_config()
        print(f"✅ Config loaded successfully")
        print(f"   Chain: {config.chain}")
        print(f"   Wallet: {config.user_wallet_address[:10]}...{config.user_wallet_address[-8:]}")
        return True
    except Exception as e:
        print(f"❌ Config failed: {e}")
        return False

async def test_list_tools():
    """Test tool listing"""
    print("\n" + "="*60)
    print("Test 2: List Tools")
    print("="*60)
    try:
        tools = await list_tools()
        print(f"✅ Found {len(tools)} tools:")
        for i, tool in enumerate(tools[:5], 1):
            print(f"   {i}. {tool.name}")
        if len(tools) > 5:
            print(f"   ... and {len(tools) - 5} more")
        return True
    except Exception as e:
        print(f"❌ List tools failed: {e}")
        return False

async def test_get_markets():
    """Test getting markets"""
    print("\n" + "="*60)
    print("Test 3: Get Markets")
    print("="*60)
    try:
        config = get_config()
        result = await handle_get_markets(config)
        if result.get('status') == 'success':
            markets = result.get('markets', {})
            print(f"✅ Retrieved {len(markets)} markets")
            # Show first 3 markets
            for i, (symbol, _) in enumerate(list(markets.items())[:3], 1):
                print(f"   {i}. {symbol}")
            return True
        else:
            print(f"❌ Markets request returned error: {result.get('message')}")
            return False
    except Exception as e:
        print(f"❌ Get markets failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_get_prices():
    """Test getting oracle prices"""
    print("\n" + "="*60)
    print("Test 4: Get Oracle Prices")
    print("="*60)
    try:
        config = get_config()
        result = await handle_get_oracle_prices(config)
        if result.get('status') == 'success':
            prices = result.get('prices', {})
            print(f"✅ Retrieved prices for {len(prices)} tokens")
            # Show a few prices
            count = 0
            for token, price_data in prices.items():
                if count >= 3:
                    break
                if isinstance(price_data, dict) and 'maxPrice' in price_data:
                    price = price_data['maxPrice']
                    print(f"   {token}: ${price:,.2f}")
                    count += 1
            return True
        else:
            print(f"❌ Prices request returned error: {result.get('message')}")
            return False
    except Exception as e:
        print(f"❌ Get prices failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  GMX MCP Server - Quick Test")
    print("="*60)
    
    tests = [
        ("Configuration", test_config),
        ("List Tools", test_list_tools),
        ("Get Markets", test_get_markets),
        ("Get Oracle Prices", test_get_prices),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Test {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("  Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print()
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your MCP server is ready to use.")
        print("\nNext steps:")
        print("1. Configure Claude Desktop (see mcp_config.json)")
        print("2. Restart Claude Desktop")
        print("3. Start trading with AI!")
    else:
        print("\n⚠️  Some tests failed. Please check:")
        print("1. config.yaml is properly configured")
        print("2. RPC endpoint is accessible")
        print("3. All dependencies are installed")
        print("\nRun: pip install -r requirements-mcp.txt")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
