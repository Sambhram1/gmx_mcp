#!/usr/bin/env python3
"""
Test script for GMX Trading MCP Server
Tests basic functionality without making real transactions
"""

import json
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from gmx_python_sdk.scripts.v2.gmx_utils import ConfigManager
from gmx_python_sdk.scripts.v2.get.get_markets import Markets
from gmx_python_sdk.scripts.v2.get.get_oracle_prices import OraclePrices


def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")


def test_config():
    """Test configuration loading"""
    print_header("Testing Configuration")
    
    try:
        config = ConfigManager("arbitrum")
        config.set_config()
        print("✅ Config loaded successfully")
        print(f"   Chain: {config.chain}")
        print(f"   Wallet: {config.user_wallet_address[:10]}...{config.user_wallet_address[-8:]}")
        return config
    except Exception as e:
        print(f"❌ Failed to load config: {e}")
        return None


def test_markets(config):
    """Test getting markets data"""
    print_header("Testing Markets Data")
    
    try:
        markets = Markets(config)
        available_markets = markets.get_available_markets()
        
        print("✅ Markets data retrieved successfully")
        print(f"   Found {len(available_markets)} markets")
        
        # Display first 3 markets
        print("\n   Sample markets:")
        for i, (symbol, market) in enumerate(list(available_markets.items())[:3]):
            print(f"   {i+1}. {symbol}")
        
        return True
    except Exception as e:
        print(f"❌ Failed to get markets: {e}")
        return False


def test_oracle_prices(config):
    """Test getting oracle prices"""
    print_header("Testing Oracle Prices")
    
    try:
        oracle = OraclePrices(config)
        prices = oracle.get_recent_prices()
        
        print("✅ Oracle prices retrieved successfully")
        
        # Display a few prices
        print("\n   Sample prices:")
        count = 0
        for token, price_data in prices.items():
            if count >= 5:
                break
            if isinstance(price_data, dict) and 'maxPrice' in price_data:
                max_price = price_data['maxPrice']
                print(f"   {token}: ${max_price:,.2f}")
                count += 1
        
        return True
    except Exception as e:
        print(f"❌ Failed to get oracle prices: {e}")
        return False


def test_market_info(config):
    """Test getting specific market information"""
    print_header("Testing Market Info Retrieval")
    
    try:
        markets = Markets(config)
        
        # Try to get ETH market info
        test_symbols = ['ETH', 'BTC', 'ARB']
        found = False
        
        for symbol in test_symbols:
            try:
                market_info = markets.get_market_info(symbol)
                print(f"✅ Retrieved {symbol} market info")
                print(f"   Market Token: {market_info['market_token_address'][:10]}...")
                print(f"   Index Token: {market_info['index_token_address'][:10]}...")
                found = True
                break
            except Exception:
                continue
        
        if not found:
            print("⚠️  Could not retrieve any test market info")
        
        return found
    except Exception as e:
        print(f"❌ Failed to get market info: {e}")
        return False


async def test_mcp_server_imports():
    """Test that MCP server imports work"""
    print_header("Testing MCP Server Imports")
    
    try:
        # Test MCP imports
        from mcp.server import Server
        from mcp.types import Tool, TextContent
        from mcp.server.stdio import stdio_server
        
        print("✅ MCP SDK imports successful")
        return True
    except ImportError as e:
        print(f"❌ MCP SDK not installed: {e}")
        print("   Run: pip install mcp")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("  GMX Trading MCP Server - Test Suite")
    print("="*60)
    
    # Run tests
    tests = []
    
    # Test config
    config = test_config()
    tests.append(("Configuration", config is not None))
    
    if config:
        # Only run these tests if config loaded
        tests.append(("Markets Data", test_markets(config)))
        tests.append(("Oracle Prices", test_oracle_prices(config)))
        tests.append(("Market Info", test_market_info(config)))
    
    # Test MCP imports
    mcp_test = asyncio.run(test_mcp_server_imports())
    tests.append(("MCP Server Imports", mcp_test))
    
    # Print summary
    print_header("Test Summary")
    
    for test_name, result in tests:
        status = "✅" if result else "❌"
        print(f"{status} {test_name}")
    
    all_passed = all(result for _, result in tests)
    
    print()
    if all_passed:
        print("🎉 All tests passed!")
        print("\nYour MCP server is ready to use!")
        print("\nTo start the server:")
        print("  python mcp_server.py")
    else:
        print("⚠️  Some tests failed.")
        print("\nPlease check:")
        print("  1. config.yaml is properly configured")
        print("  2. You have internet connectivity")
        print("  3. RPC endpoint is accessible")
        print("  4. All dependencies are installed (run setup_mcp.py)")
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
