#!/usr/bin/env python3
"""
GMX Trading MCP Server

A Model Context Protocol server that provides crypto trading capabilities
through the GMX Python SDK. This server exposes tools for:
- Opening/closing positions (long/short)
- Swapping tokens
- Managing liquidity (deposits/withdrawals)
- Querying market data and positions
- Getting GMX statistics
"""

import json
import logging
from typing import Any, Dict, List, Optional
import asyncio
from contextlib import asynccontextmanager

# MCP SDK imports
from mcp.server import Server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)
from mcp.server.stdio import stdio_server

# GMX SDK imports
from gmx_python_sdk.scripts.v2.order.create_increase_order import IncreaseOrder
from gmx_python_sdk.scripts.v2.order.create_decrease_order import DecreaseOrder
from gmx_python_sdk.scripts.v2.order.create_swap_order import SwapOrder
from gmx_python_sdk.scripts.v2.order.create_deposit_order import DepositOrder
from gmx_python_sdk.scripts.v2.order.create_withdrawal_order import WithdrawOrder
from gmx_python_sdk.scripts.v2.get.get_open_positions import GetOpenPositions
from gmx_python_sdk.scripts.v2.get.get_available_liquidity import GetAvailableLiquidity
from gmx_python_sdk.scripts.v2.get.get_borrow_apr import GetBorrowAPR
from gmx_python_sdk.scripts.v2.get.get_claimable_fees import GetClaimableFees
from gmx_python_sdk.scripts.v2.get.get_funding_apr import GetFundingFee
from gmx_python_sdk.scripts.v2.get.get_gm_prices import GMPrices
from gmx_python_sdk.scripts.v2.get.get_markets import Markets
from gmx_python_sdk.scripts.v2.get.get_open_interest import OpenInterest
from gmx_python_sdk.scripts.v2.get.get_oracle_prices import OraclePrices
from gmx_python_sdk.scripts.v2.get.get_pool_tvl import GetPoolTVL
from gmx_python_sdk.scripts.v2.gmx_utils import ConfigManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gmx-mcp-server")

# Initialize the MCP server
app = Server("gmx-trading-server")

# Global config manager
config_manager: Optional[ConfigManager] = None


def get_config():
    """Get or initialize the config manager"""
    global config_manager
    if config_manager is None:
        config_manager = ConfigManager("arbitrum")
        config_manager.set_config()
    return config_manager


@app.list_tools()
async def list_tools() -> List[Tool]:
    """List all available GMX trading tools"""
    return [
        # Position Management Tools
        Tool(
            name="open_position",
            description="Open a long or short position on GMX. Creates an increase order for a specific market.",
            inputSchema={
                "type": "object",
                "properties": {
                    "market_symbol": {
                        "type": "string",
                        "description": "Market symbol (e.g., 'ETH', 'BTC', 'ARB')"
                    },
                    "is_long": {
                        "type": "boolean",
                        "description": "True for long position, False for short"
                    },
                    "size_delta_usd": {
                        "type": "number",
                        "description": "Size of position in USD"
                    },
                    "initial_collateral_amount": {
                        "type": "number",
                        "description": "Initial collateral amount in tokens"
                    },
                    "collateral_token": {
                        "type": "string",
                        "description": "Collateral token symbol (e.g., 'USDC', 'ETH')"
                    },
                    "slippage_percent": {
                        "type": "number",
                        "description": "Slippage tolerance in percent (default: 0.3)",
                        "default": 0.3
                    }
                },
                "required": ["market_symbol", "is_long", "size_delta_usd", "initial_collateral_amount", "collateral_token"]
            }
        ),
        Tool(
            name="close_position",
            description="Close or decrease an existing position on GMX. Creates a decrease order.",
            inputSchema={
                "type": "object",
                "properties": {
                    "market_symbol": {
                        "type": "string",
                        "description": "Market symbol (e.g., 'ETH', 'BTC', 'ARB')"
                    },
                    "is_long": {
                        "type": "boolean",
                        "description": "True for long position, False for short"
                    },
                    "size_delta_usd": {
                        "type": "number",
                        "description": "Size to decrease in USD (use full position size to close completely)"
                    },
                    "initial_collateral_delta": {
                        "type": "number",
                        "description": "Collateral to withdraw in tokens"
                    },
                    "slippage_percent": {
                        "type": "number",
                        "description": "Slippage tolerance in percent (default: 0.3)",
                        "default": 0.3
                    }
                },
                "required": ["market_symbol", "is_long", "size_delta_usd", "initial_collateral_delta"]
            }
        ),
        Tool(
            name="swap_tokens",
            description="Swap one token for another on GMX.",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_token": {
                        "type": "string",
                        "description": "Token to swap from (e.g., 'USDC', 'ETH')"
                    },
                    "out_token": {
                        "type": "string",
                        "description": "Token to receive (e.g., 'USDC', 'ETH')"
                    },
                    "amount": {
                        "type": "number",
                        "description": "Amount of start_token to swap"
                    },
                    "slippage_percent": {
                        "type": "number",
                        "description": "Slippage tolerance in percent (default: 0.3)",
                        "default": 0.3
                    }
                },
                "required": ["start_token", "out_token", "amount"]
            }
        ),
        
        # Liquidity Management Tools
        Tool(
            name="add_liquidity",
            description="Add liquidity to a GMX market pool. Deposits tokens to mint GM tokens.",
            inputSchema={
                "type": "object",
                "properties": {
                    "market_symbol": {
                        "type": "string",
                        "description": "Market symbol (e.g., 'ETH', 'BTC')"
                    },
                    "long_token_amount": {
                        "type": "number",
                        "description": "Amount of long token to deposit"
                    },
                    "short_token_amount": {
                        "type": "number",
                        "description": "Amount of short token to deposit"
                    },
                    "slippage_percent": {
                        "type": "number",
                        "description": "Slippage tolerance in percent (default: 0.3)",
                        "default": 0.3
                    }
                },
                "required": ["market_symbol", "long_token_amount", "short_token_amount"]
            }
        ),
        Tool(
            name="remove_liquidity",
            description="Remove liquidity from a GMX market pool. Burns GM tokens to receive underlying tokens.",
            inputSchema={
                "type": "object",
                "properties": {
                    "market_symbol": {
                        "type": "string",
                        "description": "Market symbol (e.g., 'ETH', 'BTC')"
                    },
                    "gm_amount": {
                        "type": "number",
                        "description": "Amount of GM tokens to burn"
                    },
                    "slippage_percent": {
                        "type": "number",
                        "description": "Slippage tolerance in percent (default: 0.3)",
                        "default": 0.3
                    }
                },
                "required": ["market_symbol", "gm_amount"]
            }
        ),
        
        # Query Tools
        Tool(
            name="get_open_positions",
            description="Get all open positions for the configured wallet address.",
            inputSchema={
                "type": "object",
                "properties": {
                    "address": {
                        "type": "string",
                        "description": "Wallet address (optional, uses config address if not provided)"
                    }
                }
            }
        ),
        Tool(
            name="get_markets",
            description="Get information about all available GMX markets.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_oracle_prices",
            description="Get current oracle prices for all tokens.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_available_liquidity",
            description="Get available liquidity for all markets.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_pool_tvl",
            description="Get Total Value Locked (TVL) for all pools.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_open_interest",
            description="Get open interest statistics for all markets.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_funding_apr",
            description="Get funding APR for all markets.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_borrow_apr",
            description="Get borrow APR for all markets.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_gm_prices",
            description="Get GM token prices for all markets.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_claimable_fees",
            description="Get claimable fees for the configured wallet.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[TextContent]:
    """Handle tool calls for GMX trading operations"""
    
    try:
        config = get_config()
        
        # Position Management
        if name == "open_position":
            result = await handle_open_position(config, arguments)
        elif name == "close_position":
            result = await handle_close_position(config, arguments)
        elif name == "swap_tokens":
            result = await handle_swap_tokens(config, arguments)
        
        # Liquidity Management
        elif name == "add_liquidity":
            result = await handle_add_liquidity(config, arguments)
        elif name == "remove_liquidity":
            result = await handle_remove_liquidity(config, arguments)
        
        # Query Operations
        elif name == "get_open_positions":
            result = await handle_get_open_positions(config, arguments)
        elif name == "get_markets":
            result = await handle_get_markets(config)
        elif name == "get_oracle_prices":
            result = await handle_get_oracle_prices(config)
        elif name == "get_available_liquidity":
            result = await handle_get_available_liquidity(config)
        elif name == "get_pool_tvl":
            result = await handle_get_pool_tvl(config)
        elif name == "get_open_interest":
            result = await handle_get_open_interest(config)
        elif name == "get_funding_apr":
            result = await handle_get_funding_apr(config)
        elif name == "get_borrow_apr":
            result = await handle_get_borrow_apr(config)
        elif name == "get_gm_prices":
            result = await handle_get_gm_prices(config)
        elif name == "get_claimable_fees":
            result = await handle_get_claimable_fees(config)
        else:
            result = {"error": f"Unknown tool: {name}"}
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except Exception as e:
        logger.error(f"Error executing {name}: {str(e)}", exc_info=True)
        return [TextContent(
            type="text",
            text=json.dumps({"error": str(e)}, indent=2)
        )]


# Tool Handler Functions

async def handle_open_position(config, args):
    """Open a new position"""
    try:
        markets = Markets(config)
        market_info = markets.get_market_info(args['market_symbol'])
        
        order = IncreaseOrder(
            config=config,
            market_key=market_info['market_token_address'],
            collateral_address=market_info['long_token_address'] if args['is_long'] else market_info['short_token_address'],
            index_token_address=market_info['index_token_address'],
            is_long=args['is_long'],
            size_delta_usd=args['size_delta_usd'],
            initial_collateral_delta_amount=args['initial_collateral_amount'],
            slippage_percent=args.get('slippage_percent', 0.3),
            debug_mode=True
        )
        
        return {
            "status": "success",
            "message": f"Opened {'long' if args['is_long'] else 'short'} position on {args['market_symbol']}",
            "details": {
                "market": args['market_symbol'],
                "direction": "long" if args['is_long'] else "short",
                "size_usd": args['size_delta_usd'],
                "collateral": args['initial_collateral_amount']
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_close_position(config, args):
    """Close or decrease a position"""
    try:
        markets = Markets(config)
        market_info = markets.get_market_info(args['market_symbol'])
        
        order = DecreaseOrder(
            config=config,
            market_key=market_info['market_token_address'],
            collateral_address=market_info['long_token_address'] if args['is_long'] else market_info['short_token_address'],
            index_token_address=market_info['index_token_address'],
            is_long=args['is_long'],
            size_delta_usd=args['size_delta_usd'],
            initial_collateral_delta_amount=args['initial_collateral_delta'],
            slippage_percent=args.get('slippage_percent', 0.3),
            debug_mode=True
        )
        
        return {
            "status": "success",
            "message": f"Closed/decreased {'long' if args['is_long'] else 'short'} position on {args['market_symbol']}",
            "details": {
                "market": args['market_symbol'],
                "direction": "long" if args['is_long'] else "short",
                "size_usd_decreased": args['size_delta_usd'],
                "collateral_withdrawn": args['initial_collateral_delta']
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_swap_tokens(config, args):
    """Execute a token swap"""
    try:
        order = SwapOrder(
            config=config,
            start_token_symbol=args['start_token'],
            out_token_symbol=args['out_token'],
            token_in_amount=args['amount'],
            slippage_percent=args.get('slippage_percent', 0.3),
            debug_mode=True
        )
        
        return {
            "status": "success",
            "message": f"Swapped {args['amount']} {args['start_token']} to {args['out_token']}",
            "details": {
                "from_token": args['start_token'],
                "to_token": args['out_token'],
                "amount": args['amount']
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_add_liquidity(config, args):
    """Add liquidity to a pool"""
    try:
        markets = Markets(config)
        market_info = markets.get_market_info(args['market_symbol'])
        
        order = DepositOrder(
            config=config,
            market_token_address=market_info['market_token_address'],
            initial_long_token_amount=args['long_token_amount'],
            initial_short_token_amount=args['short_token_amount'],
            slippage_percent=args.get('slippage_percent', 0.3),
            debug_mode=True
        )
        
        return {
            "status": "success",
            "message": f"Added liquidity to {args['market_symbol']} pool",
            "details": {
                "market": args['market_symbol'],
                "long_token_amount": args['long_token_amount'],
                "short_token_amount": args['short_token_amount']
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_remove_liquidity(config, args):
    """Remove liquidity from a pool"""
    try:
        markets = Markets(config)
        market_info = markets.get_market_info(args['market_symbol'])
        
        order = WithdrawOrder(
            config=config,
            market_token_address=market_info['market_token_address'],
            gm_amount=args['gm_amount'],
            slippage_percent=args.get('slippage_percent', 0.3),
            debug_mode=True
        )
        
        return {
            "status": "success",
            "message": f"Removed liquidity from {args['market_symbol']} pool",
            "details": {
                "market": args['market_symbol'],
                "gm_amount": args['gm_amount']
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_open_positions(config, args):
    """Get open positions"""
    try:
        address = args.get('address', config.user_wallet_address)
        positions = GetOpenPositions(config, address)
        data = positions.get_data()
        
        return {
            "status": "success",
            "positions": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_markets(config):
    """Get all markets"""
    try:
        markets = Markets(config)
        data = markets.get_available_markets()
        
        return {
            "status": "success",
            "markets": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_oracle_prices(config):
    """Get oracle prices"""
    try:
        prices = OraclePrices(config)
        data = prices.get_recent_prices()
        
        return {
            "status": "success",
            "prices": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_available_liquidity(config):
    """Get available liquidity"""
    try:
        liquidity = GetAvailableLiquidity(config)
        data = liquidity.get_data()
        
        return {
            "status": "success",
            "liquidity": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_pool_tvl(config):
    """Get pool TVL"""
    try:
        tvl = GetPoolTVL(config)
        data = tvl.get_data()
        
        return {
            "status": "success",
            "tvl": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_open_interest(config):
    """Get open interest"""
    try:
        oi = OpenInterest(config)
        data = oi.get_data()
        
        return {
            "status": "success",
            "open_interest": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_funding_apr(config):
    """Get funding APR"""
    try:
        funding = GetFundingFee(config)
        data = funding.get_data()
        
        return {
            "status": "success",
            "funding_apr": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_borrow_apr(config):
    """Get borrow APR"""
    try:
        borrow = GetBorrowAPR(config)
        data = borrow.get_data()
        
        return {
            "status": "success",
            "borrow_apr": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_gm_prices(config):
    """Get GM token prices"""
    try:
        gm_prices = GMPrices(config)
        data = gm_prices.get_price_traders()
        
        return {
            "status": "success",
            "gm_prices": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def handle_get_claimable_fees(config):
    """Get claimable fees"""
    try:
        fees = GetClaimableFees(config)
        data = fees.get_data()
        
        return {
            "status": "success",
            "claimable_fees": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def main():
    """Main entry point for the MCP server"""
    logger.info("Starting GMX Trading MCP Server...")
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
