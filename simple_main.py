#!/usr/bin/env python3
import asyncio
import json
import sys
from mcp.server import Server
from mcp.types import Tool, TextContent
import pandas as pd

# Mock classes for testing
class MockAccount:
    def __init__(self, account_id):
        self.account_id = account_id

class MockAssetInfo:
    def __init__(self):
        self.account_id = "test_account"
        self.cash = 100000.0
        self.frozen_cash = 0.0
        self.market_value = 50000.0
        self.total_asset = 150000.0

class MockPosition:
    def __init__(self, stock_code):
        self.stock_code = stock_code
        self.volume = 1000
        self.can_use_volume = 1000
        self.open_price = 10.0
        self.market_value = 11000.0
        self.frozen_volume = 0
        self.on_road_volume = 0
        self.yesterday_volume = 1000
        self.avg_price = 10.5

class MockTrader:
    def query_stock_asset(self, account):
        return MockAssetInfo()
    
    def query_stock_positions(self, account):
        return [MockPosition("000001.SZ"), MockPosition("600000.SH")]
    
    def order_stock(self, account, stock_code, order_type, quantity, price_type, price, order_remark):
        return 12345
    
    def cancel_order_stock(self, account, order_id):
        return 0

class MockContext:
    def __init__(self):
        self.trader = MockTrader()
        self.account = MockAccount("test_account")

# Mock constants
class MockXtConstant:
    STOCK_BUY = 23
    STOCK_SELL = 24
    FIX_PRICE = 11

xtconstant = MockXtConstant()
ctx = MockContext()

# Create server
server = Server("qmt-mcp-server")

@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="query_account_asset",
            description="查询账户资产",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        Tool(
            name="query_account_positions",
            description="查询账户持仓",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        Tool(
            name="create_order",
            description="创建订单",
            inputSchema={
                "type": "object",
                "properties": {
                    "stock_code": {"type": "string", "description": "股票代码"},
                    "price": {"type": "number", "description": "价格"},
                    "quantity": {"type": "integer", "description": "数量"},
                    "side": {"type": "string", "description": "方向 buy或sell"},
                },
                "required": ["stock_code", "price", "quantity", "side"],
            },
        ),
        Tool(
            name="cancel_order",
            description="取消订单",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {"type": "integer", "description": "委托编号"},
                },
                "required": ["order_id"],
            },
        ),
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "query_account_asset":
        account_info = ctx.trader.query_stock_asset(ctx.account)
        result = f"资金账户={account_info.account_id} 可用金额={account_info.cash} 冻结金额={account_info.frozen_cash} 持仓市值={account_info.market_value} 总资产={account_info.total_asset}"
        return [TextContent(type="text", text=result)]
    
    elif name == "query_account_positions":
        positions = ctx.trader.query_stock_positions(ctx.account)
        dct_positions = []
        for p in positions:
            dct_positions.append({
                "股票代码": p.stock_code,
                "数量": p.volume,
                "可用数量": p.can_use_volume,
                "开仓价": p.open_price,
                "市值": p.market_value,
                "冻结数量": p.frozen_volume,
                "在途股份": p.on_road_volume,
                "昨夜拥股": p.yesterday_volume,
                "成本价": p.avg_price
            })
        result = pd.DataFrame(dct_positions).to_string()
        return [TextContent(type="text", text=result)]
    
    elif name == "create_order":
        stock_code = arguments["stock_code"]
        price = arguments["price"]
        quantity = arguments["quantity"]
        side = arguments["side"]
        
        if side == "buy":
            order_type = xtconstant.STOCK_BUY
        elif side == "sell":
            order_type = xtconstant.STOCK_SELL
        else:
            raise ValueError("Invalid side")
            
        resp = ctx.trader.order_stock(ctx.account, stock_code, order_type, quantity, xtconstant.FIX_PRICE, price, order_remark="mcp")
        if resp < 0:
            result = "下单失败"
        else:
            result = f"下单成功，委托编号={resp}"
        return [TextContent(type="text", text=result)]
    
    elif name == "cancel_order":
        order_id = arguments["order_id"]
        resp = ctx.trader.cancel_order_stock(ctx.account, order_id)
        if resp == 0:
            result = "撤单成功"
        else:
            result = "撤单失败"
        return [TextContent(type="text", text=result)]
    
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    from mcp.server.stdio import stdio_server
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())