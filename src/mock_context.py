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
    def start(self):
        pass
    
    def connect(self):
        return 0
    
    def subscribe(self, account):
        pass
    
    def query_stock_asset(self, account):
        return MockAssetInfo()
    
    def query_stock_positions(self, account):
        return [MockPosition("000001.SZ"), MockPosition("600000.SH")]
    
    def order_stock(self, account, stock_code, order_type, quantity, price_type, price, order_remark):
        return 12345  # 返回委托编号
    
    def cancel_order_stock(self, account, order_id):
        return 0  # 返回成功

class MockContext:
    def __init__(self, config):
        self.trader = MockTrader()
        self.account = MockAccount(config["account_id"])
    
    def setup(self):
        print('Mock QMT connection successful')