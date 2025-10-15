#!/usr/bin/env python3
"""
GMX Trading MCP Server - HTTP/SSE Version

A Model Context Protocol server that provides crypto trading capabilities
through the GMX Python SDK via HTTP with Server-Sent Events (SSE) streaming.

Features:
- RESTful HTTP endpoints
- Server-Sent Events for streaming responses
- CORS support for web clients
- OpenAPI/Swagger documentation
- Health check endpoints
"""

import json
import logging
from typing import Any, Dict, List, Optional
import asyncio
from datetime import datetime

# FastAPI and SSE imports
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# MCP SDK imports
from mcp.server import Server
from mcp.types import Tool, TextContent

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
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("gmx-mcp-http-server")

# Initialize FastAPI app
app = FastAPI(
    title="GMX Trading MCP Server",
    description="Model Context Protocol server for GMX v2 trading via HTTP/SSE",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize MCP server
mcp_server = Server("gmx-trading-server")

# Global config manager
config_manager: Optional[ConfigManager] = None


# Pydantic models for request/response
class ToolCallRequest(BaseModel):
    """Request model for tool calls"""
    name: str = Field(..., description="Name of the tool to call")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="Tool arguments")


class ToolCallResponse(BaseModel):
    """Response model for tool calls"""
    status: str = Field(..., description="Status of the call (success/error)")
    result: Any = Field(..., description="Result data or error message")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: str
    config_loaded: bool


def get_config():
    """Get or initialize the config manager"""
    global config_manager
    if config_manager is None:
        config_manager = ConfigManager("arbitrum")
        config_manager.set_config()
    return config_manager


# Import handler functions from original mcp_server.py
# (We'll reuse the same handler functions)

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


# Tool registry
TOOL_HANDLERS = {
    "open_position": handle_open_position,
    "close_position": handle_close_position,
    "swap_tokens": handle_swap_tokens,
    "add_liquidity": handle_add_liquidity,
    "remove_liquidity": handle_remove_liquidity,
    "get_open_positions": handle_get_open_positions,
    "get_markets": lambda config, _=None: handle_get_markets(config),
    "get_oracle_prices": lambda config, _=None: handle_get_oracle_prices(config),
    "get_available_liquidity": lambda config, _=None: handle_get_available_liquidity(config),
    "get_pool_tvl": lambda config, _=None: handle_get_pool_tvl(config),
    "get_open_interest": lambda config, _=None: handle_get_open_interest(config),
    "get_funding_apr": lambda config, _=None: handle_get_funding_apr(config),
    "get_borrow_apr": lambda config, _=None: handle_get_borrow_apr(config),
    "get_gm_prices": lambda config, _=None: handle_get_gm_prices(config),
    "get_claimable_fees": lambda config, _=None: handle_get_claimable_fees(config),
}


# HTTP Endpoints

@app.get("/")
async def root_get():
    """Root endpoint with API information (GET)"""
    return {
        "name": "GMX Trading MCP Server",
        "version": "1.0.0",
        "description": "HTTP/SSE-based MCP server for GMX v2 trading",
        "docs": "/docs",
        "health": "/health",
        "mcp_endpoint": "/mcp or POST to /"
    }


@app.post("/")
async def root_post(request: Request):
    """Root endpoint also handles MCP protocol (POST)"""
    # Delegate to MCP endpoint handler
    return await mcp_endpoint(request)


@app.options("/mcp")
async def mcp_options():
    """CORS preflight for MCP endpoint"""
    return {"status": "ok"}


@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """MCP protocol endpoint - handles JSON-RPC style requests"""
    try:
        body = await request.json()
        
        # Handle MCP protocol requests
        if isinstance(body, dict):
            method = body.get("method", "")
            params = body.get("params", {})
            request_id = body.get("id", 1)
            
            # Initialize request
            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {},
                            "prompts": {},
                            "resources": {}
                        },
                        "serverInfo": {
                            "name": "gmx-trading-server",
                            "version": "1.0.0"
                        }
                    }
                }
            
            # List tools
            elif method == "tools/list":
                tools_list = await list_tools()
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "tools": [
                            {
                                "name": tool["name"],
                                "description": tool["description"],
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        param: {"type": "string"} for param in tool["parameters"]
                                    },
                                    "required": tool["parameters"]
                                }
                            }
                            for tool in tools_list["tools"]
                        ]
                    }
                }
            
            # Call tool
            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                
                if not tool_name:
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32602,
                            "message": "Missing tool name"
                        }
                    }
                
                try:
                    config = get_config()
                    
                    if tool_name not in TOOL_HANDLERS:
                        return {
                            "jsonrpc": "2.0",
                            "id": request_id,
                            "error": {
                                "code": -32601,
                                "message": f"Tool '{tool_name}' not found"
                            }
                        }
                    
                    handler = TOOL_HANDLERS[tool_name]
                    
                    # Call the handler
                    if tool_name in ["get_markets", "get_oracle_prices", "get_available_liquidity", 
                                   "get_pool_tvl", "get_open_interest", "get_funding_apr", 
                                   "get_borrow_apr", "get_gm_prices", "get_claimable_fees"]:
                        result = await handler(config)
                    else:
                        result = await handler(config, arguments)
                    
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps(result, indent=2)
                                }
                            ]
                        }
                    }
                    
                except Exception as e:
                    logger.error(f"Error executing {tool_name}: {str(e)}", exc_info=True)
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32603,
                            "message": str(e)
                        }
                    }
            
            # Notifications endpoint
            elif method == "notifications/initialized":
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {}
                }
            
            # Unknown method
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601,
                        "message": f"Method '{method}' not found"
                    }
                }
        
        return {
            "jsonrpc": "2.0",
            "id": 1,
            "error": {
                "code": -32600,
                "message": "Invalid request"
            }
        }
        
    except Exception as e:
        logger.error(f"Error in MCP endpoint: {str(e)}", exc_info=True)
        return {
            "jsonrpc": "2.0",
            "id": 1,
            "error": {
                "code": -32603,
                "message": str(e)
            }
        }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        config = get_config()
        config_loaded = True
    except Exception:
        config_loaded = False
    
    return HealthResponse(
        status="healthy" if config_loaded else "degraded",
        version="1.0.0",
        timestamp=datetime.utcnow().isoformat(),
        config_loaded=config_loaded
    )


@app.get("/tools")
async def list_tools():
    """List all available tools"""
    tools = [
        {
            "name": "open_position",
            "description": "Open a long or short position on GMX",
            "parameters": ["market_symbol", "is_long", "size_delta_usd", "initial_collateral_amount", "collateral_token"]
        },
        {
            "name": "close_position",
            "description": "Close or decrease an existing position",
            "parameters": ["market_symbol", "is_long", "size_delta_usd", "initial_collateral_delta"]
        },
        {
            "name": "swap_tokens",
            "description": "Swap one token for another",
            "parameters": ["start_token", "out_token", "amount"]
        },
        {
            "name": "add_liquidity",
            "description": "Add liquidity to a market pool",
            "parameters": ["market_symbol", "long_token_amount", "short_token_amount"]
        },
        {
            "name": "remove_liquidity",
            "description": "Remove liquidity from a market pool",
            "parameters": ["market_symbol", "gm_amount"]
        },
        {
            "name": "get_open_positions",
            "description": "Get all open positions",
            "parameters": []
        },
        {
            "name": "get_markets",
            "description": "Get all available markets",
            "parameters": []
        },
        {
            "name": "get_oracle_prices",
            "description": "Get current oracle prices",
            "parameters": []
        },
        {
            "name": "get_available_liquidity",
            "description": "Get available liquidity",
            "parameters": []
        },
        {
            "name": "get_pool_tvl",
            "description": "Get pool TVL",
            "parameters": []
        },
        {
            "name": "get_open_interest",
            "description": "Get open interest",
            "parameters": []
        },
        {
            "name": "get_funding_apr",
            "description": "Get funding APR",
            "parameters": []
        },
        {
            "name": "get_borrow_apr",
            "description": "Get borrow APR",
            "parameters": []
        },
        {
            "name": "get_gm_prices",
            "description": "Get GM token prices",
            "parameters": []
        },
        {
            "name": "get_claimable_fees",
            "description": "Get claimable fees",
            "parameters": []
        },
    ]
    
    return {"tools": tools, "count": len(tools)}


@app.post("/tools/call", response_model=ToolCallResponse)
async def call_tool(request: ToolCallRequest):
    """Call a tool with the given arguments (JSON response)"""
    try:
        config = get_config()
        
        if request.name not in TOOL_HANDLERS:
            raise HTTPException(status_code=404, detail=f"Tool '{request.name}' not found")
        
        handler = TOOL_HANDLERS[request.name]
        
        # Call the handler
        if request.name in ["get_markets", "get_oracle_prices", "get_available_liquidity", 
                           "get_pool_tvl", "get_open_interest", "get_funding_apr", 
                           "get_borrow_apr", "get_gm_prices", "get_claimable_fees"]:
            result = await handler(config)
        else:
            result = await handler(config, request.arguments)
        
        return ToolCallResponse(
            status="success",
            result=result
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error executing {request.name}: {str(e)}", exc_info=True)
        return ToolCallResponse(
            status="error",
            result={"error": str(e)}
        )


@app.post("/tools/call/stream")
async def call_tool_stream(request: ToolCallRequest):
    """Call a tool with SSE streaming response"""
    
    async def event_generator():
        try:
            # Send initial event
            yield f"data: {json.dumps({'type': 'start', 'tool': request.name})}\n\n"
            
            config = get_config()
            
            if request.name not in TOOL_HANDLERS:
                yield f"data: {json.dumps({'type': 'error', 'message': f'Tool {request.name} not found'})}\n\n"
                return
            
            handler = TOOL_HANDLERS[request.name]
            
            # Send progress event
            yield f"data: {json.dumps({'type': 'progress', 'message': 'Executing tool...'})}\n\n"
            
            # Execute the tool
            if request.name in ["get_markets", "get_oracle_prices", "get_available_liquidity", 
                               "get_pool_tvl", "get_open_interest", "get_funding_apr", 
                               "get_borrow_apr", "get_gm_prices", "get_claimable_fees"]:
                result = await handler(config)
            else:
                result = await handler(config, request.arguments)
            
            # Send result event
            yield f"data: {json.dumps({'type': 'result', 'data': result})}\n\n"
            
            # Send completion event
            yield f"data: {json.dumps({'type': 'complete'})}\n\n"
            
        except Exception as e:
            logger.error(f"Error in stream: {str(e)}", exc_info=True)
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/stream/prices")
async def stream_prices():
    """Stream oracle prices with SSE"""
    
    async def price_generator():
        try:
            config = get_config()
            
            while True:
                try:
                    prices = OraclePrices(config)
                    data = prices.get_recent_prices()
                    
                    yield f"data: {json.dumps({'timestamp': datetime.utcnow().isoformat(), 'prices': data})}\n\n"
                    
                    await asyncio.sleep(10)  # Update every 10 seconds
                    
                except Exception as e:
                    logger.error(f"Error fetching prices: {e}")
                    yield f"data: {json.dumps({'error': str(e)})}\n\n"
                    await asyncio.sleep(30)  # Wait longer on error
                    
        except asyncio.CancelledError:
            logger.info("Price stream cancelled")
            return
    
    return StreamingResponse(
        price_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/stream/positions")
async def stream_positions():
    """Stream user positions with SSE"""
    
    async def position_generator():
        try:
            config = get_config()
            
            while True:
                try:
                    positions = GetOpenPositions(config, config.user_wallet_address)
                    data = positions.get_data()
                    
                    yield f"data: {json.dumps({'timestamp': datetime.utcnow().isoformat(), 'positions': data})}\n\n"
                    
                    await asyncio.sleep(5)  # Update every 5 seconds
                    
                except Exception as e:
                    logger.error(f"Error fetching positions: {e}")
                    yield f"data: {json.dumps({'error': str(e)})}\n\n"
                    await asyncio.sleep(30)
                    
        except asyncio.CancelledError:
            logger.info("Position stream cancelled")
            return
    
    return StreamingResponse(
        position_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


if __name__ == "__main__":
    logger.info("Starting GMX Trading MCP HTTP Server...")
    logger.info("Server will be available at http://localhost:8000")
    logger.info("API Documentation at http://localhost:8000/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )
