from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum
import uuid

# Custom Exceptions
class InsufficientBalanceError(Exception):
    """Raised when user has insufficient balance for a transaction"""
    pass

class InvalidOrderError(Exception):
    """Raised when an order is invalid"""
    pass

# Enums for better type safety
class TradeType(Enum):
    BUY = "buy"
    SELL = "sell"

class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"

class OrderStatus(Enum):
    PENDING = "pending"
    EXECUTED = "executed"
    CANCELLED = "cancelled"

# Cryptocurrency Class
class Cryptocurrency:
    """Represents a cryptocurrency with market data"""
    
    def __init__(self, symbol: str, name: str, current_price: float, 
                 market_cap: float, change_24h: float):
        self.symbol = symbol.upper()
        self.name = name
        self.current_price = current_price
        self.market_cap = market_cap
        self.change_24h = change_24h
    
    def update_price(self, new_price: float):
        """Update the current price of the cryptocurrency"""
        self.current_price = new_price
    
    def __repr__(self):
        return (f"Cryptocurrency(symbol={self.symbol}, name={self.name}, "
                f"price=${self.current_price:.2f}, 24h_change={self.change_24h:.2f}%)")

# Wallet Class
class Wallet:
    """Manages cryptocurrency holdings for a user"""
    
    TRADING_FEE = 0.001  # 0.1% trading fee
    
    def __init__(self, wallet_id: str, owner: str):
        self.wallet_id = wallet_id
        self.owner = owner
        self.holdings: Dict[str, Dict[str, float]] = {}
        self.fiat_balance = 0.0
    
    def add_holding(self, crypto_symbol: str, amount: float, purchase_price: float):
        """Add cryptocurrency to wallet with cost averaging"""
        if crypto_symbol not in self.holdings:
            self.holdings[crypto_symbol] = {'amount': 0.0, 'avg_cost': 0.0}
        
        current_amount = self.holdings[crypto_symbol]['amount']
        current_avg = self.holdings[crypto_symbol]['avg_cost']
        
        total_amount = current_amount + amount
        if total_amount > 0:
            new_avg_cost = ((current_amount * current_avg) + 
                           (amount * purchase_price)) / total_amount
            self.holdings[crypto_symbol]['avg_cost'] = new_avg_cost
        
        self.holdings[crypto_symbol]['amount'] = total_amount
    
    def remove_holding(self, crypto_symbol: str, amount: float):
        """Remove cryptocurrency from wallet"""
        if crypto_symbol not in self.holdings:
            raise InsufficientBalanceError(f"No {crypto_symbol} holdings in wallet")
        
        if self.holdings[crypto_symbol]['amount'] < amount:
            raise InsufficientBalanceError(
                f"Insufficient {crypto_symbol}: have {self.holdings[crypto_symbol]['amount']}, need {amount}")
        
        self.holdings[crypto_symbol]['amount'] -= amount
        
        if self.holdings[crypto_symbol]['amount'] == 0:
            del self.holdings[crypto_symbol]
    
    def calculate_total_value(self, crypto_prices: Dict[str, float]) -> float:
        """Calculate real-time portfolio value"""
        total = self.fiat_balance
        for symbol, holding in self.holdings.items():
            if symbol in crypto_prices:
                total += holding['amount'] * crypto_prices[symbol]
        return total
    
    def calculate_profit_loss(self, crypto_prices: Dict[str, float]) -> Dict:
        """Calculate profit/loss for each holding with cost averaging"""
        pnl = {}
        for symbol, holding in self.holdings.items():
            if symbol in crypto_prices:
                amount = holding['amount']
                avg_cost = holding['avg_cost']
                current_price = crypto_prices[symbol]
                
                cost_basis = amount * avg_cost
                current_value = amount * current_price
                profit_loss = current_value - cost_basis
                pnl_percentage = (profit_loss / cost_basis * 100) if cost_basis > 0 else 0
                
                pnl[symbol] = {
                    'amount': amount,
                    'avg_cost': avg_cost,
                    'current_price': current_price,
                    'cost_basis': cost_basis,
                    'current_value': current_value,
                    'profit_loss': profit_loss,
                    'pnl_percentage': pnl_percentage
                }
        return pnl
    
    def add_fiat(self, amount: float):
        """Add fiat currency to wallet"""
        if amount < 0:
            raise ValueError("Cannot add negative amount")
        self.fiat_balance += amount
    
    def remove_fiat(self, amount: float):
        """Remove fiat currency from wallet"""
        if amount > self.fiat_balance:
            raise InsufficientBalanceError(f"Insufficient fiat: have ${self.fiat_balance:.2f}, need ${amount:.2f}")
        self.fiat_balance -= amount

# Trade Class
class Trade:
    """Represents a completed trade transaction"""
    
    def __init__(self, trade_id: str, user, crypto: str, trade_type: TradeType, 
                 amount: float, price: float, timestamp: datetime = None):
        self._trade_id = trade_id
        self._user = user
        self._crypto = crypto
        self._trade_type = trade_type
        self._amount = amount
        self._price = price
        self._timestamp = timestamp or datetime.now()
        self._fee = amount * price * Wallet.TRADING_FEE
        self._total = amount * price + (self._fee if trade_type == TradeType.BUY else -self._fee)
    
    @property
    def trade_id(self):
        return self._trade_id
    
    @property
    def user(self):
        return self._user
    
    @property
    def crypto(self):
        return self._crypto
    
    @property
    def trade_type(self):
        return self._trade_type
    
    @property
    def amount(self):
        return self._amount
    
    @property
    def price(self):
        return self._price
    
    @property
    def timestamp(self):
        return self._timestamp
    
    @property
    def fee(self):
        return self._fee
    
    @property
    def total(self):
        return self._total
    
    def __repr__(self):
        return (f"Trade({self.trade_type.value.upper()} {self.amount} {self.crypto} "
                f"@ ${self.price:.2f}, Fee: ${self.fee:.2f})")

# Order Class
class Order:
    """Represents a buy/sell order"""
    
    def __init__(self, order_id: str, user, crypto: str, order_type: OrderType, 
                 quantity: float, price: Optional[float] = None):
        self.order_id = order_id
        self.user = user
        self.crypto = crypto
        self.order_type = order_type
        self.quantity = quantity
        self.price = price
        self.status = OrderStatus.PENDING
        self.created_at = datetime.now()
        self.executed_at = None
        
        if order_type == OrderType.LIMIT and price is None:
            raise InvalidOrderError("Limit orders must have a price")
    
    def execute(self):
        """Mark order as executed"""
        self.status = OrderStatus.EXECUTED
        self.executed_at = datetime.now()
    
    def cancel(self):
        """Cancel the order"""
        if self.status == OrderStatus.EXECUTED:
            raise InvalidOrderError("Cannot cancel executed order")
        self.status = OrderStatus.CANCELLED
    
    def __repr__(self):
        price_str = f"@ ${self.price:.2f}" if self.price else "MARKET"
        return (f"Order({self.order_type.value.upper()} {self.quantity} {self.crypto} "
                f"{price_str}, Status: {self.status.value})")

# User Class
class User:
    """Represents a user of the exchange platform"""
    
    def __init__(self, user_id: str, name: str, email: str, kyc_verified: bool = False):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.wallet = Wallet(f"WALLET-{user_id}", name)
        self.transaction_history: List[Trade] = []
        self.kyc_verified = kyc_verified
        self.two_fa_enabled = False
        self.pending_orders: List[Order] = []
    
    def enable_2fa(self):
        """Enable two-factor authentication"""
        self.two_fa_enabled = True
        print(f"2FA enabled for {self.name}")
    
    def verify_kyc(self):
        """Verify KYC status"""
        self.kyc_verified = True
        print(f"KYC verified for {self.name}")
    
    def deposit_fiat(self, amount: float):
        """Deposit fiat currency into wallet"""
        self.wallet.add_fiat(amount)
        print(f"Deposited ${amount:.2f} into wallet")
    
    def buy_crypto(self, exchange, crypto_symbol: str, amount: float, 
                   order_type: OrderType = OrderType.MARKET, limit_price: Optional[float] = None):
        """Buy cryptocurrency"""
        if order_type == OrderType.MARKET:
            return exchange.execute_market_order(self, crypto_symbol, TradeType.BUY, amount)
        else:
            return exchange.place_limit_order(self, crypto_symbol, TradeType.BUY, amount, limit_price)
    
    def sell_crypto(self, exchange, crypto_symbol: str, amount: float, 
                    order_type: OrderType = OrderType.MARKET, limit_price: Optional[float] = None):
        """Sell cryptocurrency"""
        if order_type == OrderType.MARKET:
            return exchange.execute_market_order(self, crypto_symbol, TradeType.SELL, amount)
        else:
            return exchange.place_limit_order(self, crypto_symbol, TradeType.SELL, amount, limit_price)
    
    def withdraw_fiat(self, amount: float, two_fa_code: str = None):
        """Withdraw fiat with 2FA and KYC verification"""
        if not self.kyc_verified:
            raise InvalidOrderError("KYC verification required for withdrawal")
        
        if self.two_fa_enabled and two_fa_code is None:
            raise InvalidOrderError("2FA code required for withdrawal")
        
        if self.two_fa_enabled:
            if not self._verify_2fa_code(two_fa_code):
                raise InvalidOrderError("Invalid 2FA code")
        
        self.wallet.remove_fiat(amount)
        print(f"Withdrew ${amount:.2f} from wallet")
        return True
    
    def _verify_2fa_code(self, code: str) -> bool:
        """Simulate 2FA verification"""
        return code == "123456"
    
    def get_transaction_history(self, crypto: Optional[str] = None, 
                                trade_type: Optional[TradeType] = None,
                                start_date: Optional[datetime] = None,
                                end_date: Optional[datetime] = None) -> List[Trade]:
        """Filter transaction history"""
        filtered = self.transaction_history
        
        if crypto:
            filtered = [t for t in filtered if t.crypto == crypto]
        
        if trade_type:
            filtered = [t for t in filtered if t.trade_type == trade_type]
        
        if start_date:
            filtered = [t for t in filtered if t.timestamp >= start_date]
        
        if end_date:
            filtered = [t for t in filtered if t.timestamp <= end_date]
        
        return filtered
    
    def get_portfolio_summary(self, crypto_prices: Dict[str, float]):
        """Get complete portfolio summary"""
        total_value = self.wallet.calculate_total_value(crypto_prices)
        pnl = self.wallet.calculate_profit_loss(crypto_prices)
        
        print(f"\n=== Portfolio Summary for {self.name} ===")
        print(f"Fiat Balance: ${self.wallet.fiat_balance:.2f}")
        print(f"Total Portfolio Value: ${total_value:.2f}")
        print(f"\nHoldings:")
        
        for symbol, data in pnl.items():
            print(f"  {symbol}:")
            print(f"    Amount: {data['amount']:.6f}")
            print(f"    Avg Cost: ${data['avg_cost']:.2f}")
            print(f"    Current Price: ${data['current_price']:.2f}")
            print(f"    Cost Basis: ${data['cost_basis']:.2f}")
            print(f"    Current Value: ${data['current_value']:.2f}")
            print(f"    P/L: ${data['profit_loss']:.2f} ({data['pnl_percentage']:.2f}%)")

# Exchange Platform Class
class CryptoExchange:
    """Main cryptocurrency exchange platform"""
    
    def __init__(self, name: str):
        self.name = name
        self.cryptocurrencies: Dict[str, Cryptocurrency] = {}
        self.users: Dict[str, User] = {}
    
    def add_cryptocurrency(self, crypto: Cryptocurrency):
        """Add a cryptocurrency to the exchange"""
        self.cryptocurrencies[crypto.symbol] = crypto
    
    def register_user(self, name: str, email: str) -> User:
        """Register a new user"""
        user_id = str(uuid.uuid4())[:8]
        user = User(user_id, name, email)
        self.users[user_id] = user
        print(f"User registered: {name} (ID: {user_id})")
        return user
    
    def get_crypto_prices(self) -> Dict[str, float]:
        """Get current prices of all cryptocurrencies"""
        return {symbol: crypto.current_price 
                for symbol, crypto in self.cryptocurrencies.items()}
    
    def execute_market_order(self, user: User, crypto_symbol: str, 
                            trade_type: TradeType, amount: float) -> Trade:
        """Execute a market order immediately"""
        if crypto_symbol not in self.cryptocurrencies:
            raise InvalidOrderError(f"Cryptocurrency {crypto_symbol} not found")
        
        crypto = self.cryptocurrencies[crypto_symbol]
        price = crypto.current_price
        fee = amount * price * Wallet.TRADING_FEE
        
        if trade_type == TradeType.BUY:
            total_cost = amount * price + fee
            if user.wallet.fiat_balance < total_cost:
                raise InsufficientBalanceError(
                    f"Insufficient funds: need ${total_cost:.2f}, have ${user.wallet.fiat_balance:.2f}")
            
            user.wallet.remove_fiat(total_cost)
            user.wallet.add_holding(crypto_symbol, amount, price)
            
        else:  # SELL
            user.wallet.remove_holding(crypto_symbol, amount)
            total_received = amount * price - fee
            user.wallet.add_fiat(total_received)
        
        trade_id = str(uuid.uuid4())[:8]
        trade = Trade(trade_id, user, crypto_symbol, trade_type, amount, price)
        user.transaction_history.append(trade)
        
        print(f"Executed: {trade}")
        return trade
    
    def place_limit_order(self, user: User, crypto_symbol: str, trade_type: TradeType,
                         quantity: float, limit_price: float) -> Order:
        """Place a limit order"""
        order_id = str(uuid.uuid4())[:8]
        order = Order(order_id, user, crypto_symbol, OrderType.LIMIT, quantity, limit_price)
        user.pending_orders.append(order)
        print(f"Placed: {order}")
        return order
    
    def check_limit_orders(self):
        """Check and execute limit orders when price reaches target"""
        for user in self.users.values():
            for order in user.pending_orders[:]:
                if order.status != OrderStatus.PENDING:
                    continue
                
                crypto = self.cryptocurrencies.get(order.crypto)
                if not crypto:
                    continue
                
                # Check if limit price is reached
                should_execute = False
                if order.order_type == OrderType.LIMIT:
                    # For buy orders: execute when current price <= limit price
                    # For sell orders: execute when current price >= limit price
                    should_execute = crypto.current_price <= order.price
                
                if should_execute:
                    try:
                        trade = self.execute_market_order(
                            order.user, order.crypto, 
                            TradeType.BUY if crypto.current_price <= order.price else TradeType.SELL,
                            order.quantity
                        )
                        order.execute()
                        print(f"Limit order executed: {order}")
                    except (InsufficientBalanceError, InvalidOrderError) as e:
                        print(f"Failed to execute limit order: {e}")
                        order.cancel()
    
    def update_crypto_price(self, symbol: str, new_price: float):
        """Update cryptocurrency price and check limit orders"""
        if symbol in self.cryptocurrencies:
            old_price = self.cryptocurrencies[symbol].current_price
            self.cryptocurrencies[symbol].update_price(new_price)
            print(f"{symbol} price updated: ${old_price:.2f} -> ${new_price:.2f}")
            self.check_limit_orders()


# Demo Usage
if __name__ == "__main__":
    # Create exchange
    exchange = CryptoExchange("CryptoTradeX")
    
    # Add cryptocurrencies
    btc = Cryptocurrency("BTC", "Bitcoin", 50000.00, 1000000000000, 2.5)
    eth = Cryptocurrency("ETH", "Ethereum", 3000.00, 350000000000, 1.8)
    ada = Cryptocurrency("ADA", "Cardano", 1.50, 50000000000, -0.5)
    
    exchange.add_cryptocurrency(btc)
    exchange.add_cryptocurrency(eth)
    exchange.add_cryptocurrency(ada)
    
    # Register user
    user1 = exchange.register_user("Alice Johnson", "alice@email.com")
    user1.verify_kyc()
    user1.enable_2fa()
    
    # Deposit funds
    user1.deposit_fiat(100000)
    
    # Buy cryptocurrencies
    print("\n--- Market Orders ---")
    user1.buy_crypto(exchange, "BTC", 0.5, OrderType.MARKET)
    user1.buy_crypto(exchange, "ETH", 2.0, OrderType.MARKET)
    user1.buy_crypto(exchange, "BTC", 0.3, OrderType.MARKET)  # Second purchase for cost averaging
    
    # Place limit order
    print("\n--- Limit Orders ---")
    user1.buy_crypto(exchange, "ADA", 100, OrderType.LIMIT, 1.40)
    
    # Show portfolio
    user1.get_portfolio_summary(exchange.get_crypto_prices())
    
    # Update price and trigger limit order
    print("\n--- Price Update ---")
    exchange.update_crypto_price("ADA", 1.35)
    
    # Sell some crypto
    print("\n--- Sell Order ---")
    user1.sell_crypto(exchange, "BTC", 0.2, OrderType.MARKET)
    
    # Show updated portfolio
    user1.get_portfolio_summary(exchange.get_crypto_prices())
    
    # Filter transaction history
    print("\n--- Transaction History (BTC only) ---")
    btc_trades = user1.get_transaction_history(crypto="BTC")
    for trade in btc_trades:
        print(f"  {trade}")
    
    # Withdraw with 2FA
    print("\n--- Withdrawal ---")
    try:
        user1.withdraw_fiat(5000, "123456")
        print(f"Remaining balance: ${user1.wallet.fiat_balance:.2f}")
    except Exception as e:
        print(f"Withdrawal failed: {e}")