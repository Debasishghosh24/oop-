from datetime import datetime, timedelta
from enum import Enum
from typing import List, Tuple
import math

# ============ ENUMS FOR STATUS ============
class OrderStatus(Enum):
    """Possible order statuses"""
    PLACED = "Order Placed"              # Customer just ordered
    CONFIRMED = "Confirmed"              # Restaurant accepted
    PREPARING = "Preparing"              # Restaurant making food
    OUT_FOR_DELIVERY = "Out for Delivery"  # Partner picked up food
    DELIVERED = "Delivered"              # Customer received food
    CANCELLED = "Cancelled"              # Order was cancelled

class VehicleType(Enum):
    """Types of delivery vehicles"""
    BIKE = "Bike"                        # 2-wheeler
    SCOOTER = "Scooter"                 # 2-wheeler
    CAR = "Car"                          # 4-wheeler
    BICYCLE = "Bicycle"                 # Human-powered

class CuisineType(Enum):
    """Types of food cuisines"""
    INDIAN = "Indian"
    CHINESE = "Chinese"
    ITALIAN = "Italian"
    PIZZA = "Pizza"
    FAST_FOOD = "Fast Food"
    DESSERT = "Dessert"


# ============ MENU ITEM CLASS (Composition) ============
class MenuItem:
    """Represents a single menu item in a restaurant"""
    
    def __init__(self, name, price, category, is_vegetarian, preparation_time):
        # Name of the dish
        self.name = name
        # Price in dollars
        self.price = price
        # Category (Appetizer, Main Course, Dessert, etc.)
        self.category = category
        # Whether dish is vegetarian
        self.is_vegetarian = is_vegetarian
        # Time to prepare in minutes
        self.preparation_time = preparation_time
        # Number of times ordered
        self.popularity = 0
    
    def increment_popularity(self):
        """Track how popular this item is"""
        # Increase popularity count
        self.popularity += 1
    
    def __str__(self):
        """Display menu item nicely"""
        veg_symbol = "🥬" if self.is_vegetarian else "🍖"
        return f"{veg_symbol} {self.name} - ${self.price} | Prep: {self.preparation_time}m"


# ============ RESTAURANT CLASS ============
class Restaurant:
    """Represents a restaurant on the platform"""
    
    # Class variable: track all restaurants
    all_restaurants = []
    
    def __init__(self, restaurant_id, name, location, cuisine_type, delivery_range_km):
        # Unique restaurant identifier
        self.restaurant_id = restaurant_id
        # Restaurant name
        self.name = name
        # Location as (latitude, longitude) tuple
        self.location = location
        # Type of food served
        self.cuisine_type = cuisine_type
        # Maximum delivery distance in km
        self.delivery_range_km = delivery_range_km
        # Dictionary of menu items {name: MenuItem}
        self.menu = {}
        # Average rating (1-5 stars)
        self.ratings = 0
        # Number of ratings received
        self.rating_count = 0
        # Is restaurant open?
        self.is_open = True
        # List of active orders
        self.active_orders = []
        
        # Add to global list
        Restaurant.all_restaurants.append(self)
        
        print(f"✅ Restaurant '{name}' registered")
    
    def add_menu_item(self, name, price, category, is_vegetarian, preparation_time):
        """Add a dish to restaurant menu"""
        # Create MenuItem object
        item = MenuItem(name, price, category, is_vegetarian, preparation_time)
        # Add to menu dictionary
        self.menu[name] = item
        print(f"📝 Added '{name}' to {self.name}'s menu")
        
        return item
    
    def is_item_available(self, item_name):
        """Check if item is available in restaurant"""
        # Return True if item exists in menu
        return item_name in self.menu
    
    def can_deliver_to(self, customer_location):
        """Check if restaurant can deliver to customer location"""
        # Calculate distance between restaurant and customer
        distance = self.calculate_distance(self.location, customer_location)
        
        # Check if within delivery range
        if distance <= self.delivery_range_km:
            return True  # Can deliver
        
        return False  # Too far
    
    @staticmethod
    def calculate_distance(loc1, loc2):
        """Calculate distance between two coordinates using Pythagoras"""
        # loc1 and loc2 are tuples: (latitude, longitude)
        lat1, lon1 = loc1
        lat2, lon2 = loc2
        
        # Pythagorean distance formula: sqrt((x2-x1)² + (y2-y1)²)
        distance = math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2)
        
        return distance
    
    def update_rating(self, rating):
        """Update restaurant rating after delivery"""
        # rating is 1-5 stars
        # Update total ratings
        self.rating_count += 1
        # Calculate new average
        self.ratings = (self.ratings * (self.rating_count - 1) + rating) / self.rating_count
        
        print(f"⭐ {self.name} - Rating updated to {self.ratings:.2f} stars")
    
    def __str__(self):
        """Display restaurant information"""
        status = "🟢 Open" if self.is_open else "🔴 Closed"
        return f"{self.name} ({self.cuisine_type.value}) | Location: {self.location} | Range: {self.delivery_range_km}km | Rating: ⭐{self.ratings:.2f} | {status}"


# ============ CUSTOMER CLASS ============
class Customer:
    """Represents a customer using the app"""
    
    # Class variable: auto-increment customer ID
    customer_counter = 1000
    
    def __init__(self, name, address):
        # Auto-generate unique customer ID
        Customer.customer_counter += 1
        self.customer_id = Customer.customer_counter
        # Customer's name
        self.name = name
        # Delivery address as (latitude, longitude)
        self.address = address
        # List of completed orders (Composition)
        self.order_history = []
        # Money in wallet for payments
        self.wallet_balance = 100.00
        # Loyalty points for rewards
        self.loyalty_points = 0
        # Preferred restaurants
        self.favorite_restaurants = []
        
        print(f"✅ Customer '{name}' registered (ID: {self.customer_id})")
    
    def add_wallet_balance(self, amount):
        """Add money to wallet"""
        # Increase wallet balance
        self.wallet_balance += amount
        print(f"💳 Added ${amount:.2f} to wallet. New balance: ${self.wallet_balance:.2f}")
    
    def deduct_wallet_balance(self, amount):
        """Deduct money from wallet for payment"""
        # Check if sufficient balance
        if amount > self.wallet_balance:
            print(f"❌ Insufficient wallet balance! Have: ${self.wallet_balance:.2f}, Need: ${amount:.2f}")
            return False
        
        # Deduct amount
        self.wallet_balance -= amount
        print(f"💳 Payment of ${amount:.2f} made. Remaining: ${self.wallet_balance:.2f}")
        
        return True  # Payment successful
    
    def add_loyalty_points(self, points):
        """Add loyalty points to customer account"""
        # Add points
        self.loyalty_points += points
        print(f"🏆 Earned {points} loyalty points! Total: {self.loyalty_points}")
    
    def redeem_loyalty_points(self, points, discount_amount):
        """Redeem loyalty points for discount"""
        # Check if has enough points
        if points > self.loyalty_points:
            print(f"❌ Not enough points! Have: {self.loyalty_points}, Need: {points}")
            return False
        
        # Deduct points
        self.loyalty_points -= points
        
        # Add discount to wallet
        self.wallet_balance += discount_amount
        print(f"🎁 Redeemed {points} points for ${discount_amount:.2f} discount")
        
        return True  # Redemption successful
    
    def __str__(self):
        """Display customer information"""
        return f"Customer: {self.name} (ID: {self.customer_id}) | Address: {self.address} | Wallet: ${self.wallet_balance:.2f} | Points: {self.loyalty_points}"


# ============ DELIVERY PARTNER CLASS ============
class DeliveryPartner:
    """Represents a delivery partner/driver"""
    
    # Class variable: auto-increment partner ID
    partner_counter = 5000
    
    def __init__(self, name, vehicle_type):
        # Auto-generate unique partner ID
        DeliveryPartner.partner_counter += 1
        self.partner_id = DeliveryPartner.partner_counter
        # Partner's name
        self.name = name
        # Type of vehicle (Bike, Car, etc.)
        self.vehicle_type = vehicle_type
        # Current location as (latitude, longitude)
        self.current_location = (0, 0)
        # Is partner available for deliveries?
        self.is_available = True
        # Total earnings in dollars
        self.earnings = 0
        # List of completed deliveries
        self.delivery_count = 0
        # Average rating from customers
        self.average_rating = 0
        # Current order being delivered (if any)
        self.current_order = None
    
    def set_location(self, location):
        """Update partner's current location"""
        # location is tuple (latitude, longitude)
        self.current_location = location
        print(f"📍 {self.name} is at {location}")
    
    def get_distance_to(self, destination):
        """Calculate distance to destination"""
        # Use restaurant's distance calculation method
        distance = Restaurant.calculate_distance(self.current_location, destination)
        
        return distance
    
    def pick_order(self, order):
        """Partner picks up an order to deliver"""
        # Mark as unavailable (currently delivering)
        self.is_available = False
        # Store current order
        self.current_order = order
        print(f"🛵 {self.name} picked up order #{order.order_id}")
    
    def complete_delivery(self, delivery_fee):
        """Mark delivery as complete and update earnings"""
        # Mark as available for next order
        self.is_available = True
        # Add earnings
        self.earnings += delivery_fee
        # Increment delivery count
        self.delivery_count += 1
        # Clear current order
        self.current_order = None
        
        print(f"✅ Delivery completed. Earned: ${delivery_fee:.2f} | Total: ${self.earnings:.2f}")
    
    def __str__(self):
        """Display partner information"""
        status = "🟢 Available" if self.is_available else "🔴 Busy"
        return f"{self.name} (ID: {self.partner_id}) | Vehicle: {self.vehicle_type.value} | Deliveries: {self.delivery_count} | Earnings: ${self.earnings:.2f} | {status}"


# ============ DELIVERY TRACKING CLASS ============
class DeliveryTracking:
    """Tracks real-time delivery progress"""
    
    def __init__(self, order):
        # Order being tracked
        self.order = order
        # Partner delivering the order
        self.delivery_partner = order.delivery_partner
        # Timeline of status updates
        self.status_timeline = []
        # When order was placed
        self.order_placed_time = datetime.now()
        # Estimated delivery time
        self.estimated_delivery_time = None
        
        # Record initial status
        self.add_status_update(OrderStatus.PLACED, "Order placed successfully")
    
    def add_status_update(self, status, message):
        """Add a status update to tracking"""
        # Create update dictionary
        update = {
            "status": status,
            "message": message,
            "timestamp": datetime.now()
        }
        
        # Add to timeline
        self.status_timeline.append(update)
        print(f"📍 {status.value}: {message}")
    
    def calculate_eta(self):
        """Calculate estimated time of arrival"""
        if not self.delivery_partner:
            return None
        
        # Get distance from partner to customer
        distance = self.delivery_partner.get_distance_to(self.order.customer.address)
        
        # Assume partner travels at 5 km per minute on average
        travel_time_minutes = distance / 5
        
        # Estimated delivery time
        eta = datetime.now() + timedelta(minutes=travel_time_minutes)
        self.estimated_delivery_time = eta
        
        return eta
    
    def get_current_status(self):
        """Get the current status of delivery"""
        # Return last status in timeline
        if self.status_timeline:
            return self.status_timeline[-1]["status"]
        
        return None
    
    def display_tracking(self):
        """Display complete tracking information"""
        print(f"\n{'='*70}")
        print(f"🚚 DELIVERY TRACKING - Order #{self.order.order_id}")
        print(f"{'='*70}")
        
        # Show order details
        print(f"Restaurant: {self.order.restaurant.name}")
        print(f"Customer: {self.order.customer.name}")
        
        if self.delivery_partner:
            print(f"Delivery Partner: {self.delivery_partner.name}")
            print(f"Vehicle: {self.delivery_partner.vehicle_type.value}")
        
        # Show status timeline
        print(f"\n📍 STATUS UPDATES:")
        for i, update in enumerate(self.status_timeline, 1):
            time_str = update["timestamp"].strftime("%H:%M:%S")
            print(f"  {i}. [{time_str}] {update['status'].value}: {update['message']}")
        
        # Show ETA
        if self.estimated_delivery_time:
            eta_str = self.estimated_delivery_time.strftime("%H:%M")
            print(f"\n⏱️ Estimated Delivery: {eta_str}")
        
        print(f"{'='*70}\n")


# ============ ORDER CLASS (Composition) ============
class Order:
    """Represents a customer's order"""
    
    # Class variable: auto-increment order ID
    order_counter = 2000
    
    def __init__(self, restaurant, customer, items_dict):
        # Auto-generate unique order ID
        Order.order_counter += 1
        self.order_id = Order.order_counter
        # Which restaurant
        self.restaurant = restaurant
        # Which customer ordering
        self.customer = customer
        # Dictionary of {item_name: quantity}
        self.items_dict = items_dict
        # List of MenuItem objects (Composition - has many items)
        self.items = []
        # Current status of order
        self.status = OrderStatus.PLACED
        # Base amount before charges
        self.base_amount = 0
        # Delivery fee
        self.delivery_fee = 0
        # Discount applied
        self.discount = 0
        # Total bill amount
        self.total_amount = 0
        # Delivery partner assigned
        self.delivery_partner = None
        # Delivery tracking object
        self.delivery_tracking = DeliveryTracking(self)
        # Time order was placed
        self.order_time = datetime.now()
        # Time order was delivered
        self.delivery_time = None
    
    def add_items_to_order(self):
        """Add menu items to order (Composition)"""
        # Loop through items in order
        for item_name, quantity in self.items_dict.items():
            # Check if restaurant has this item
            if not self.restaurant.is_item_available(item_name):
                print(f"❌ Item '{item_name}' not available at {self.restaurant.name}")
                continue
            
            # Get the MenuItem object
            menu_item = self.restaurant.menu[item_name]
            
            # Add to order multiple times based on quantity
            for _ in range(quantity):
                self.items.append(menu_item)
                menu_item.increment_popularity()
            
            # Add to base amount
            self.base_amount += menu_item.price * quantity
        
        print(f"✅ Items added to order. Base amount: ${self.base_amount:.2f}")
    
    def calculate_delivery_fee(self):
        """Calculate delivery fee based on distance and surge pricing"""
        # Get distance from restaurant to customer
        distance = Restaurant.calculate_distance(
            self.restaurant.location,
            self.customer.address
        )
        
        # Base delivery fee: $2 + $1 per km
        base_fee = 2.00
        distance_fee = distance * 1.00
        
        # Check if peak hours (11 AM - 2 PM, 6 PM - 9 PM)
        current_hour = datetime.now().hour
        if current_hour in [11, 12, 13, 18, 19, 20]:
            # Peak hours: 20% surge
            surge_multiplier = 1.2
        else:
            # Normal hours
            surge_multiplier = 1.0
        
        # Calculate final delivery fee
        self.delivery_fee = (base_fee + distance_fee) * surge_multiplier
        
        print(f"🚚 Delivery fee calculated: ${self.delivery_fee:.2f} (Distance: {distance:.2f}km, Surge: {surge_multiplier}x)")
        
        return self.delivery_fee
    
    def apply_loyalty_discount(self):
        """Apply loyalty points as discount"""
        # 10 loyalty points = $1 discount
        discount_amount = self.customer.loyalty_points / 10
        
        # Cap discount at 20% of total
        max_discount = self.total_amount * 0.20
        
        # Apply smaller of the two
        self.discount = min(discount_amount, max_discount)
        
        if self.discount > 0:
            print(f"🎁 Loyalty discount applied: ${self.discount:.2f}")
        
        return self.discount
    
    def calculate_total(self):
        """Calculate total amount to pay"""
        # Start with base amount
        self.total_amount = self.base_amount
        
        # Add delivery fee
        self.total_amount += self.delivery_fee
        
        # Apply loyalty discount
        self.total_amount -= self.discount
        
        # Make sure not negative
        self.total_amount = max(0, self.total_amount)
        
        print(f"💰 TOTAL: ${self.total_amount:.2f} (Base: ${self.base_amount:.2f} + Delivery: ${self.delivery_fee:.2f} - Discount: ${self.discount:.2f})")
        
        return self.total_amount
    
    def assign_delivery_partner(self, available_partners):
        """Assign nearest available delivery partner"""
        if not available_partners:
            print("❌ No delivery partners available!")
            return None
        
        # Find nearest partner
        nearest_partner = None
        min_distance = float('inf')
        
        # Loop through available partners
        for partner in available_partners:
            # Calculate distance from partner to restaurant
            distance = partner.get_distance_to(self.restaurant.location)
            
            # If closer than previous nearest
            if distance < min_distance:
                min_distance = distance
                nearest_partner = partner
        
        # Assign the partner
        self.delivery_partner = nearest_partner
        nearest_partner.pick_order(self)
        
        print(f"✅ Assigned to {nearest_partner.name} (Distance: {min_distance:.2f}km)")
        
        return nearest_partner
    
    def update_status(self, new_status, message=""):
        """Update order status"""
        # Update status
        self.status = new_status
        
        # Add to delivery tracking
        self.delivery_tracking.add_status_update(new_status, message)
    
    def complete_order(self):
        """Mark order as delivered"""
        # Update status
        self.update_status(OrderStatus.DELIVERED, "Order delivered successfully!")
        
        # Record delivery time
        self.delivery_time = datetime.now()
        
        # Add delivery fee to partner earnings
        if self.delivery_partner:
            self.delivery_partner.complete_delivery(self.delivery_fee)
        
        # Add loyalty points to customer (1 point per dollar spent)
        loyalty_points = int(self.total_amount)
        self.customer.add_loyalty_points(loyalty_points)
        
        # Update restaurant rating
        self.restaurant.update_rating(4.5)  # Placeholder rating
        
        # Add to customer order history
        self.customer.order_history.append(self)
        
        print(f"✅ Order #{self.order_id} completed successfully!")
    
    def __str__(self):
        """Display order information"""
        items_str = ", ".join([item.name for item in self.items])
        return f"""
        {'='*70}
        ORDER #{self.order_id}
        {'='*70}
        Restaurant: {self.restaurant.name}
        Customer: {self.customer.name}
        Items: {items_str}
        Base Amount: ${self.base_amount:.2f}
        Delivery Fee: ${self.delivery_fee:.2f}
        Discount: ${self.discount:.2f}
        TOTAL: ${self.total_amount:.2f}
        Status: {self.status.value}
        {'='*70}
        """


# ============ DELIVERY SERVICE SYSTEM ============
class DeliveryService:
    """Main system coordinating all deliveries"""
    
    def __init__(self):
        # List of active orders
        self.active_orders = []
    
    def place_order(self, restaurant, customer, items_dict):
        """Place a new order"""
        print(f"\n📋 PLACING ORDER...")
        
        # Check if restaurant is open
        if not restaurant.is_open:
            print(f"❌ {restaurant.name} is closed!")
            return None
        
        # Check if restaurant can deliver to customer
        if not restaurant.can_deliver_to(customer.address):
            print(f"❌ {restaurant.name} cannot deliver to {customer.address}")
            return None
        
        # Create order
        order = Order(restaurant, customer, items_dict)
        
        # Add items to order
        order.add_items_to_order()
        
        # Calculate delivery fee (with dynamic pricing)
        order.calculate_delivery_fee()
        
        # Apply loyalty discount if available
        order.apply_loyalty_discount()
        
        # Calculate total
        order.calculate_total()
        
        # Process payment
        if not customer.deduct_wallet_balance(order.total_amount):
            print("❌ Payment failed!")
            return None
        
        # Update order status
        order.update_status(OrderStatus.CONFIRMED, "Restaurant accepted the order")
        
        # Add to active orders
        self.active_orders.append(order)
        
        return order
    
    def assign_partner_to_order(self, order, available_partners):
        """Assign a delivery partner to the order"""
        # Assign nearest partner
        partner = order.assign_delivery_partner(available_partners)
        
        return partner
    
    def start_preparation(self, order):
        """Restaurant starts preparing the order"""
        order.update_status(OrderStatus.PREPARING, "Chef is preparing your food")
    
    def mark_ready_for_delivery(self, order):
        """Mark order ready for pickup"""
        # Calculate max prep time from items
        max_prep_time = max([item.preparation_time for item in order.items]) if order.items else 0
        
        order.update_status(OrderStatus.OUT_FOR_DELIVERY, f"Order ready! Partner is on the way (Prep time: {max_prep_time}m)")
    
    def complete_order(self, order):
        """Complete the order delivery"""
        order.complete_order()


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 70)
    print("🍕 FOOD DELIVERY APP BACKEND DEMO")
    print("=" * 70)
    
    # Create restaurants
    print("\n--- Creating Restaurants ---")
    restaurant1 = Restaurant("R001", "Pizza Palace", (10.0, 20.0), CuisineType.PIZZA, delivery_range_km=5)
    restaurant2 = Restaurant("R002", "Indian Spice", (10.2, 20.5), CuisineType.INDIAN, delivery_range_km=8)
    
    # Add menu items to restaurants
    print("\n--- Adding Menu Items ---")
    restaurant1.add_menu_item("Margherita Pizza", 12.99, "Pizza", True, 15)
    restaurant1.add_menu_item("Pepperoni Pizza", 14.99, "Pizza", False, 15)
    restaurant1.add_menu_item("Garlic Bread", 4.99, "Appetizer", True, 5)
    
    restaurant2.add_menu_item("Butter Chicken", 10.99, "Main Course", False, 20)
    restaurant2.add_menu_item("Dal Makhani", 8.99, "Main Course", True, 18)
    restaurant2.add_menu_item("Naan", 2.99, "Bread", True, 5)
    
    # Create customers
    print("\n--- Creating Customers ---")
    customer1 = Customer("Alice Kumar", (10.5, 20.8))
    customer2 = Customer("Bob Johnson", (10.3, 21.0))
    customer1.add_wallet_balance(50)  # Top up wallet
    customer2.add_wallet_balance(100)
    
    # Create delivery partners
    print("\n--- Creating Delivery Partners ---")
    partner1 = DeliveryPartner("Raj Kumar", VehicleType.BIKE)
    partner2 = DeliveryPartner("Priya Singh", VehicleType.SCOOTER)
    partner1.set_location((10.1, 20.2))
    partner2.set_location((10.4, 20.6))
    
    # Initialize delivery service
    service = DeliveryService()
    
    # Test 1: Place Order
    print(f"\n{'='*70}")
    print("TEST 1: PLACE ORDER WITH DYNAMIC PRICING")
    print(f"{'='*70}")
    
    items = {
        "Margherita Pizza": 2,
        "Garlic Bread": 1
    }
    
    order1 = service.place_order(restaurant1, customer1, items)
    
    if order1:
        print(order1)
    
    # Test 2: Assign delivery partner
    print(f"\n{'='*70}")
    print("TEST 2: ASSIGN DELIVERY PARTNER (Nearest Partner)")
    print(f"{'='*70}")
    
    available_partners = [partner1, partner2]
    service.assign_partner_to_order(order1, available_partners)
    
    # Test 3: Track order progress
    print(f"\n{'='*70}")
    print("TEST 3: ORDER PREPARATION AND DELIVERY TRACKING")
    print(f"{'='*70}")
    
    service.start_preparation(order1)
    service.mark_ready_for_delivery(order1)
    service.complete_order(order1)
    
    # Display tracking
    order1.delivery_tracking.display_tracking()
    
    # Test 4: Second order with loyalty discount
    print(f"\n{'='*70}")
    print("TEST 4: SECOND ORDER WITH LOYALTY DISCOUNT")
    print(f"{'='*70}")
    
    print(f"\nBefore second order - {customer1}")
    
    items2 = {
        "Butter Chicken": 1,
        "Naan": 2
    }
    
    order2 = service.place_order(restaurant2, customer1, items2)
    
    if order2:
        print(order2)
    
    # Test 5: Partner earnings and ratings
    print(f"\n{'='*70}")
    print("TEST 5: DELIVERY PARTNER STATISTICS")
    print(f"{'='*70}")
    
    print(partner1)
    print(partner2)
    
    # Test 6: Customer order history
    print(f"\n{'='*70}")
    print("TEST 6: CUSTOMER ORDER HISTORY")
    print(f"{'='*70}")
    
    print(f"\n{customer1}")
    print(f"\nOrder History for {customer1.name}:")
    for order in customer1.order_history:
        print(f"  • Order #{order.order_id}: {order.restaurant.name} - ${order.total_amount:.2f}")
    
    # Test 7: Search and filter restaurants
    print(f"\n{'='*70}")
    print("TEST 7: RESTAURANT INFORMATION")
    print(f"{'='*70}")
    
    print(f"\nAvailable Restaurants:")
    for restaurant in Restaurant.all_restaurants:
        print(f"  • {restaurant}")