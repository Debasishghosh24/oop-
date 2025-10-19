from datetime import datetime
from typing import List, Dict, Optional
from collections import defaultdict


class Product:
    """Represents a product in the store"""
    
    def __init__(self, product_id: str, name: str, category: str, 
                 price: float, supplier: 'Supplier', reorder_level: int):
        # Initialize product with basic attributes
        self.product_id = product_id
        self.name = name
        self.category = category
        self._price = price  # Private attribute for price (use property)
        self.supplier = supplier
        self.reorder_level = reorder_level
    
    @property
    def price(self) -> float:
        """Property decorator to get price - ensures controlled access"""
        return self._price
    
    @price.setter
    def price(self, value: float):
        """Property setter to prevent negative prices"""
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value
    
    def __repr__(self) -> str:
        """String representation for debugging"""
        return f"Product({self.product_id}, {self.name}, ${self.price:.2f})"


class Supplier:
    """Represents a supplier that provides products"""
    
    def __init__(self, supplier_id: str, name: str, reliability_rating: float):
        # Initialize supplier attributes
        self.supplier_id = supplier_id
        self.name = name
        self.products_supplied: List[Product] = []  # List of products from this supplier
        self._reliability_rating = reliability_rating
    
    @property
    def reliability_rating(self) -> float:
        """Property to get reliability rating"""
        return self._reliability_rating
    
    @reliability_rating.setter
    def reliability_rating(self, value: float):
        """Ensure rating is between 0 and 10"""
        if not 0 <= value <= 10:
            raise ValueError("Reliability rating must be between 0 and 10")
        self._reliability_rating = value
    
    def add_product(self, product: Product):
        """Add a product to supplier's product list"""
        if product not in self.products_supplied:
            self.products_supplied.append(product)
    
    def __repr__(self) -> str:
        return f"Supplier({self.name}, Rating: {self.reliability_rating}/10)"


class Transaction:
    """Tracks stock movements (in/out)"""
    
    def __init__(self, transaction_id: str, product: Product, 
                 quantity: int, transaction_type: str, timestamp: datetime = None):
        # Initialize transaction details
        self.transaction_id = transaction_id
        self.product = product
        self.quantity = quantity
        self.transaction_type = transaction_type  # 'IN' or 'OUT'
        self.timestamp = timestamp or datetime.now()
    
    def __repr__(self) -> str:
        return f"Transaction({self.transaction_type}, {self.product.name}, Qty: {self.quantity})"


class StockAlert:
    """Represents a low stock alert"""
    
    def __init__(self, product: Product, current_quantity: int, 
                 threshold: int, alert_date: datetime = None):
        # Initialize alert with product and quantity information
        self.product = product
        self.current_quantity = current_quantity
        self.threshold = threshold
        self.alert_date = alert_date or datetime.now()
    
    def __repr__(self) -> str:
        return (f"StockAlert({self.product.name}, "
                f"Current: {self.current_quantity}, Threshold: {self.threshold})")


class Inventory:
    """Manages product stock levels and warehouse locations using composition"""
    
    def __init__(self):
        # Dictionary to store product stock levels {product_id: quantity}
        self._stock_levels: Dict[str, int] = {}
        # Dictionary to store warehouse locations {product_id: location}
        self.warehouse_locations: Dict[str, str] = {}
        # Dictionary to store Product objects {product_id: Product}
        self.products: Dict[str, Product] = {}
        # List to store all stock alerts
        self.alerts: List[StockAlert] = []
        # List to track all transactions
        self.transactions: List[Transaction] = []
    
    def add_product(self, product: Product, initial_quantity: int = 0, 
                   location: str = "A1"):
        """Add a new product to inventory with initial stock"""
        self.products[product.product_id] = product
        self._stock_levels[product.product_id] = initial_quantity
        self.warehouse_locations[product.product_id] = location
        # Check if alert needed after adding
        self._check_stock_alert(product)
    
    @property
    def stock_levels(self) -> Dict[str, int]:
        """Property to get stock levels (read-only access)"""
        return self._stock_levels.copy()
    
    def get_stock(self, product_id: str) -> int:
        """Get current stock level for a product"""
        return self._stock_levels.get(product_id, 0)
    
    def add_stock(self, product_id: str, quantity: int, 
                  transaction_id: str = None):
        """Add stock (incoming shipment) and create transaction record"""
        if quantity < 0:
            raise ValueError("Quantity to add must be positive")
        
        if product_id in self._stock_levels:
            self._stock_levels[product_id] += quantity
            # Create transaction record
            trans_id = transaction_id or f"TXN-IN-{len(self.transactions)+1}"
            transaction = Transaction(trans_id, self.products[product_id], 
                                    quantity, "IN")
            self.transactions.append(transaction)
            # Check if stock is now above alert threshold
            self._check_stock_alert(self.products[product_id])
    
    def remove_stock(self, product_id: str, quantity: int, 
                    transaction_id: str = None):
        """Remove stock (sale or use) with validation to prevent negative stock"""
        if quantity < 0:
            raise ValueError("Quantity to remove must be positive")
        
        if product_id not in self._stock_levels:
            raise KeyError(f"Product {product_id} not found in inventory")
        
        # Property-like validation to prevent negative stock
        if self._stock_levels[product_id] < quantity:
            raise ValueError(
                f"Insufficient stock. Available: {self._stock_levels[product_id]}, "
                f"Requested: {quantity}"
            )
        
        self._stock_levels[product_id] -= quantity
        # Create transaction record
        trans_id = transaction_id or f"TXN-OUT-{len(self.transactions)+1}"
        transaction = Transaction(trans_id, self.products[product_id], 
                                quantity, "OUT")
        self.transactions.append(transaction)
        # Check if alert needed after removal
        self._check_stock_alert(self.products[product_id])
    
    def _check_stock_alert(self, product: Product):
        """Internal method to check and create stock alerts"""
        current_qty = self._stock_levels[product.product_id]
        # If stock is below reorder level, create alert
        if current_qty < product.reorder_level:
            alert = StockAlert(product, current_qty, product.reorder_level)
            self.alerts.append(alert)
    
    def get_active_alerts(self) -> List[StockAlert]:
        """Get list of products currently below reorder level"""
        active_alerts = []
        for product_id, product in self.products.items():
            current_qty = self._stock_levels[product_id]
            if current_qty < product.reorder_level:
                alert = StockAlert(product, current_qty, product.reorder_level)
                active_alerts.append(alert)
        return active_alerts
    
    def calculate_total_value(self) -> float:
        """Calculate total value of all inventory"""
        total = 0
        for product_id, quantity in self._stock_levels.items():
            product = self.products[product_id]
            total += product.price * quantity
        return total
    
    def update_prices_by_category(self, category: str, 
                                  percentage_change: float):
        """Batch operation: Update prices for all products in a category"""
        updated_count = 0
        for product in self.products.values():
            if product.category == category:
                # Calculate new price with percentage change
                new_price = product.price * (1 + percentage_change / 100)
                product.price = new_price
                updated_count += 1
        return updated_count
    
    def __iter__(self):
        """Iterator to iterate through low-stock items"""
        # Create list of low-stock products
        self._low_stock_items = [
            (product_id, self.products[product_id], self._stock_levels[product_id])
            for product_id in self.products
            if self._stock_levels[product_id] < self.products[product_id].reorder_level
        ]
        self._iter_index = 0
        return self
    
    def __next__(self):
        """Get next low-stock item in iteration"""
        if self._iter_index < len(self._low_stock_items):
            item = self._low_stock_items[self._iter_index]
            self._iter_index += 1
            return item
        else:
            raise StopIteration


class Sale:
    """Represents a sales transaction"""
    
    def __init__(self, sale_id: str, products_sold: Dict[Product, int], 
                 customer: str, discount_applied: float = 0.0, 
                 timestamp: datetime = None):
        # Initialize sale details
        self.sale_id = sale_id
        self.products_sold = products_sold  # {Product: quantity}
        self.timestamp = timestamp or datetime.now()
        self.customer = customer
        self._discount_applied = discount_applied
    
    @property
    def discount_applied(self) -> float:
        """Property to get discount"""
        return self._discount_applied
    
    @discount_applied.setter
    def discount_applied(self, value: float):
        """Ensure discount is between 0 and 100"""
        if not 0 <= value <= 100:
            raise ValueError("Discount must be between 0 and 100 percent")
        self._discount_applied = value
    
    def calculate_total(self) -> float:
        """Calculate total sale amount after discount"""
        subtotal = sum(product.price * qty 
                      for product, qty in self.products_sold.items())
        discount_amount = subtotal * (self.discount_applied / 100)
        return subtotal - discount_amount
    
    def __repr__(self) -> str:
        return f"Sale({self.sale_id}, Customer: {self.customer}, Total: ${self.calculate_total():.2f})"


class SalesAnalytics:
    """Provides analytics on sales data"""
    
    def __init__(self, sales: List[Sale]):
        # Store list of all sales
        self.sales = sales
    
    def best_selling_products(self, top_n: int = 5) -> List[tuple]:
        """Find best-selling products by quantity sold"""
        # Dictionary to accumulate quantities {product_id: (product, total_qty)}
        product_sales = defaultdict(lambda: [None, 0])
        
        for sale in self.sales:
            for product, quantity in sale.products_sold.items():
                product_sales[product.product_id][0] = product
                product_sales[product.product_id][1] += quantity
        
        # Sort by quantity (descending) and return top N
        sorted_products = sorted(product_sales.values(), 
                               key=lambda x: x[1], reverse=True)
        return [(prod, qty) for prod, qty in sorted_products[:top_n]]
    
    def revenue_by_category(self) -> Dict[str, float]:
        """Calculate total revenue for each product category"""
        category_revenue = defaultdict(float)
        
        for sale in self.sales:
            for product, quantity in sale.products_sold.items():
                # Calculate revenue for this product in this sale
                product_revenue = product.price * quantity
                # Apply discount proportionally
                discount_factor = 1 - (sale.discount_applied / 100)
                category_revenue[product.category] += product_revenue * discount_factor
        
        return dict(category_revenue)
    
    def total_revenue(self) -> float:
        """Calculate total revenue from all sales"""
        return sum(sale.calculate_total() for sale in self.sales)
    
    def sales_by_date(self) -> Dict[str, float]:
        """Calculate revenue grouped by date"""
        daily_revenue = defaultdict(float)
        
        for sale in self.sales:
            date_key = sale.timestamp.strftime('%Y-%m-%d')
            daily_revenue[date_key] += sale.calculate_total()
        
        return dict(daily_revenue)


# ============= DEMONSTRATION =============

def main():
    """Demonstrate the inventory management system"""
    
    print("=" * 60)
    print("RETAIL STORE INVENTORY MANAGEMENT SYSTEM")
    print("=" * 60)
    
    # Create suppliers
    supplier1 = Supplier("SUP001", "TechSupplies Inc", 8.5)
    supplier2 = Supplier("SUP002", "Fashion Distributors", 9.0)
    
    # Create products
    laptop = Product("P001", "Laptop", "Electronics", 999.99, supplier1, 10)
    mouse = Product("P002", "Wireless Mouse", "Electronics", 29.99, supplier1, 50)
    keyboard = Product("P003", "Mechanical Keyboard", "Electronics", 79.99, supplier1, 30)
    tshirt = Product("P004", "Cotton T-Shirt", "Clothing", 19.99, supplier2, 100)
    jeans = Product("P005", "Denim Jeans", "Clothing", 49.99, supplier2, 75)
    
    # Add products to suppliers
    supplier1.add_product(laptop)
    supplier1.add_product(mouse)
    supplier1.add_product(keyboard)
    supplier2.add_product(tshirt)
    supplier2.add_product(jeans)
    
    # Create inventory
    inventory = Inventory()
    
    # Add products to inventory with initial stock
    inventory.add_product(laptop, 15, "A1")
    inventory.add_product(mouse, 45, "A2")  # Below reorder level
    inventory.add_product(keyboard, 35, "A3")
    inventory.add_product(tshirt, 120, "B1")
    inventory.add_product(jeans, 80, "B2")
    
    print("\n1. INITIAL INVENTORY STATUS:")
    print("-" * 60)
    for product_id, product in inventory.products.items():
        stock = inventory.get_stock(product_id)
        location = inventory.warehouse_locations[product_id]
        print(f"{product.name:25s} | Stock: {stock:3d} | Location: {location} | "
              f"Reorder: {product.reorder_level}")
    
    # Check initial alerts
    print("\n2. AUTOMATIC STOCK ALERTS:")
    print("-" * 60)
    active_alerts = inventory.get_active_alerts()
    if active_alerts:
        for alert in active_alerts:
            print(f"⚠️  {alert.product.name}: {alert.current_quantity} units "
                  f"(threshold: {alert.threshold})")
    else:
        print("No low stock alerts")
    
    # Calculate total inventory value
    print("\n3. INVENTORY VALUE:")
    print("-" * 60)
    total_value = inventory.calculate_total_value()
    print(f"Total Inventory Value: ${total_value:,.2f}")
    
    # Process some sales
    sales = []
    
    # Sale 1
    sale1_products = {laptop: 2, mouse: 3}
    sale1 = Sale("SALE001", sale1_products, "John Doe", 5.0)
    sales.append(sale1)
    
    # Remove stock for sale 1
    for product, qty in sale1_products.items():
        inventory.remove_stock(product.product_id, qty)
    
    # Sale 2
    sale2_products = {tshirt: 10, jeans: 5}
    sale2 = Sale("SALE002", sale2_products, "Jane Smith", 10.0)
    sales.append(sale2)
    
    for product, qty in sale2_products.items():
        inventory.remove_stock(product.product_id, qty)
    
    # Sale 3
    sale3_products = {keyboard: 3, mouse: 5}
    sale3 = Sale("SALE003", sale3_products, "Bob Johnson", 0.0)
    sales.append(sale3)
    
    for product, qty in sale3_products.items():
        inventory.remove_stock(product.product_id, qty)
    
    print("\n4. SALES TRANSACTIONS:")
    print("-" * 60)
    for sale in sales:
        print(f"{sale.sale_id} | {sale.customer:15s} | "
              f"Total: ${sale.calculate_total():8.2f} | "
              f"Discount: {sale.discount_applied}%")
    
    # Add stock
    print("\n5. RESTOCKING:")
    print("-" * 60)
    inventory.add_stock("P002", 60)  # Restock mouse
    print(f"Added 60 units of {mouse.name}")
    print(f"New stock level: {inventory.get_stock('P002')}")
    
    # Batch price update
    print("\n6. BATCH PRICE UPDATE:")
    print("-" * 60)
    updated = inventory.update_prices_by_category("Electronics", 10)
    print(f"Increased Electronics prices by 10%")
    print(f"Updated {updated} products:")
    for product in inventory.products.values():
        if product.category == "Electronics":
            print(f"  {product.name}: ${product.price:.2f}")
    
    # Sales Analytics
    print("\n7. SALES ANALYTICS:")
    print("-" * 60)
    analytics = SalesAnalytics(sales)
    
    print("\nBest-Selling Products:")
    for product, qty in analytics.best_selling_products(3):
        print(f"  {product.name:25s} | Quantity Sold: {qty}")
    
    print("\nRevenue by Category:")
    for category, revenue in analytics.revenue_by_category().items():
        print(f"  {category:15s} | ${revenue:,.2f}")
    
    print(f"\nTotal Revenue: ${analytics.total_revenue():,.2f}")
    
    # Iterate through low-stock items
    print("\n8. LOW-STOCK ITEMS (Using Iterator):")
    print("-" * 60)
    for product_id, product, quantity in inventory:
        print(f"⚠️  {product.name:25s} | Current: {quantity:3d} | "
              f"Reorder Level: {product.reorder_level}")
    
    # Transaction history
    print("\n9. RECENT TRANSACTIONS:")
    print("-" * 60)
    for trans in inventory.transactions[-5:]:  # Last 5 transactions
        print(f"{trans.transaction_type:3s} | {trans.product.name:25s} | "
              f"Qty: {trans.quantity:3d} | {trans.timestamp.strftime('%Y-%m-%d %H:%M')}")
    
    print("\n" + "=" * 60)
    print("DEMONSTRATION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()