from abc import ABC, abstractmethod  # Import ABC for abstract base class
class ShoppingCart:
    def __init__(self):
        self.items = {}  # Empty dictionary to store items
    
    def add_item(self, item_name, price, quantity=1):
        
        # If item already exists, add to its quantity
        if item_name in self.items:
            self.items[item_name]['quantity'] += quantity
        else:
            # Otherwise, create new entry
            self.items[item_name] = {
                'price': price,
                'quantity': quantity
            }
        print(f"✓ Added {quantity}x {item_name} @ ${price} each")
    
    def remove_item(self, item_name):
        """Remove an item from cart"""
        if item_name in self.items:
            del self.items[item_name]  # Delete the item
            print(f"✓ Removed {item_name} from cart")
        else:
            print(f"✗ {item_name} not found in cart")
    
    def get_subtotal(self):
        subtotal = 0
        for item, details in self.items.items():
            subtotal += details['price'] * details['quantity']
        return subtotal
    
    def display_cart(self):
        """Show all items in cart"""
        print("\n SHOPPING CART:")
        print("-" * 60)
        if not self.items:
            print("Cart is empty!")
            return
        
        for item, details in self.items.items():
            total_price = details['price'] * details['quantity']
            print(f"  {item:20} | ${details['price']:6.2f} x {details['quantity']:2} = ${total_price:8.2f}")
        
        print("-" * 60)
        print(f"  {'SUBTOTAL':20} | ${self.get_subtotal():45.2f}")
class PaymentMethod(ABC):
    @abstractmethod
    def process_payment(self, amount):
        pass
    
    @abstractmethod
    def get_fee(self, amount):
       
        pass
    
    def validate_payment(self):
        
        print("✓ Payment validation passed")
class CreditCard(PaymentMethod):
    
    def __init__(self, card_number, cvv, expiry, name):
        self._card_number = card_number     # Private - card number
        self._cvv = cvv                     # Private - security code
        self._expiry = expiry               # Private - expiration date
        self.name = name                    # Public - cardholder name
        self.fee_percentage = 2             # 2% fee for credit cards
    
    def validate_payment(self):
        # Check card number (should be 16 digits)
        if not isinstance(self._card_number, str) or len(self._card_number) != 16:
            raise ValueError("✗ Invalid card number! Must be 16 digits")
        
        # Check if card number contains only numbers
        if not self._card_number.isdigit():
            raise ValueError("✗ Card number must contain only numbers")
        
        # Check CVV (should be 3 digits)
        if not isinstance(self._cvv, str) or len(self._cvv) != 3:
            raise ValueError("✗ Invalid CVV! Must be 3 digits")
        
        # Check if CVV contains only numbers
        if not self._cvv.isdigit():
            raise ValueError("✗ CVV must contain only numbers")
        
        print("✓ Credit card validated successfully")
        print(f"  Cardholder: {self.name}")
        print(f"  Card: ****-****-****-{self._card_number[-4:]}")  # Show last 4 digits only
    
    def get_fee(self, amount):
        
        fee = amount * (self.fee_percentage / 100)
        return round(fee, 2)
    
    def process_payment(self, amount):
        try:
            self.validate_payment()  # Validate card details
            fee = self.get_fee(amount)  # Calculate fee
            total = amount + fee
            print(f"\n✓ Credit Card Payment Processed!")
            print(f"  Amount: ${amount:.2f}")
            print(f"  Processing Fee (2%): ${fee:.2f}")
            print(f"  Total Charged: ${total:.2f}")
            return True
        except ValueError as e:
            print(f"\n✗ Payment failed: {e}")
            return False
class DebitCard(PaymentMethod):
    
    def __init__(self, card_number, pin, name):
        self._card_number = card_number     # Private - card number
        self._pin = pin                     # Private - PIN number
        self.name = name                    # Public - cardholder name
        self.fee_percentage = 1             # 1% fee for debit cards
    
    def validate_payment(self):
        # Check card number (should be 16 digits)
        if not isinstance(self._card_number, str) or len(self._card_number) != 16:
            raise ValueError("✗ Invalid card number! Must be 16 digits")
        
        # Check if card number contains only numbers
        if not self._card_number.isdigit():
            raise ValueError("✗ Card number must contain only numbers")
        
        # Check PIN (should be 4 digits)
        if not isinstance(self._pin, str) or len(self._pin) != 4:
            raise ValueError("✗ Invalid PIN! Must be 4 digits")
        
        # Check if PIN contains only numbers
        if not self._pin.isdigit():
            raise ValueError("✗ PIN must contain only numbers")
        
        print(" Debit card validated successfully")
        print(f"  Cardholder: {self.name}")
        print(f"  Card: ****-****-****-{self._card_number[-4:]}")
    
    def get_fee(self, amount):
        """Calculate 1% processing fee"""
        fee = amount * (self.fee_percentage / 100)
        return round(fee, 2)
    
    def process_payment(self, amount):
        """Process debit card payment"""
        try:
            self.validate_payment()
            fee = self.get_fee(amount)
            total = amount + fee
            print(f"\n Debit Card Payment Processed!")
            print(f"  Amount: ${amount:.2f}")
            print(f"  Processing Fee (1%): ${fee:.2f}")
            print(f"  Total Charged: ${total:.2f}")
            return True
        except ValueError as e:
            print(f"\n Payment failed: {e}")
            return False
class DigitalWallet(PaymentMethod):
    
    def __init__(self, wallet_id, balance):
        self._wallet_id = wallet_id         # Private - wallet ID
        self._balance = balance             # Private - balance (this can change)
        self.fee_percentage = 0             # 0% fee
    
    def validate_payment(self, amount):
        # Check if wallet has enough money
        if self._balance < amount:
            raise ValueError(f" Insufficient balance! Need ${amount:.2f}, "
                           f"but only have ${self._balance:.2f}")
        
        print(" Digital wallet validated successfully")
        print(f"  Wallet ID: {self._wallet_id}")
        print(f"  Current Balance: ${self._balance:.2f}")
    
    def get_fee(self, amount):
        """Calculate fee (0% for digital wallet)"""
        return 0.00  # No fee
    
    def deduct_balance(self, amount):
        
        self._balance -= amount
    
    def process_payment(self, amount):
        """Process digital wallet payment"""
        try:
            self.validate_payment(amount)  # Check balance BEFORE payment
            fee = self.get_fee(amount)
            total = amount + fee
            self.deduct_balance(total)  # Deduct from balance
            print(f"\n✓ Digital Wallet Payment Processed!")
            print(f"  Amount: ${amount:.2f}")
            print(f"  Processing Fee: ${fee:.2f}")
            print(f"  Total Charged: ${total:.2f}")
            print(f"  New Balance: ${self._balance:.2f}")
            return True
        except ValueError as e:
            print(f"\n Payment failed: {e}")
            return False

class CashOnDelivery(PaymentMethod):
    def __init__(self, address):
        self._address = address             # Private - delivery address
        self.handling_charge = 5            # Flat $5 fee
    
    def validate_payment(self):
        if not self._address or len(self._address.strip()) == 0:
            raise ValueError(" Delivery address cannot be empty!")
        
        print(" Cash on Delivery validated successfully")
        print(f"  Delivery Address: {self._address}")
    
    def get_fee(self, amount):
        
        return self.handling_charge
    
    def process_payment(self, amount):
        try:
            self.validate_payment()
            fee = self.get_fee(amount)
            total = amount + fee
            print(f"\n Cash on Delivery Order Confirmed!")
            print(f"  Amount: ${amount:.2f}")
            print(f"  Handling Charge: ${fee:.2f}")
            print(f"  Total to Pay at Delivery: ${total:.2f}")
            print(f"   Will be delivered to: {self._address}")
            return True
        except ValueError as e:
            print(f"\n Payment failed: {e}")
            return False

class OnlineStore:
    def __init__(self, store_name):
        """Initialize store with a name"""
        self.store_name = store_name
        self.cart = ShoppingCart()
    
    def checkout(self, payment_method):
        self.cart.display_cart()
        subtotal = self.cart.get_subtotal()
        
        if subtotal == 0:
            print("✗ Cart is empty! Cannot checkout.")
            return False
        
        print(f"\n Processing payment using {payment_method.__class__.__name__}...")
        print("=" * 60)
        
        # POLYMORPHISM IN ACTION:
        # Each payment type has its own process_payment() method
        # We don't need to know which type it is!
        return payment_method.process_payment(subtotal)

print("=" * 70)
print("ONLINE SHOPPING CART WITH PAYMENT SYSTEM")
print("=" * 70)

# Create store and add items
store = OnlineStore("TechShop")
store.cart.add_item("Laptop", 999.99, 1)
store.cart.add_item("Mouse", 29.99, 2)
store.cart.add_item("Keyboard", 79.99, 1)


print("\n" + "=" * 70)
print("TEST 1: CREDIT CARD PAYMENT (VALID)")
print("=" * 70)
credit_card = CreditCard("1234567890123456", "123", "12/25", "John Doe")
store.checkout(credit_card)


print("\n" + "=" * 70)
print("TEST 2: DEBIT CARD PAYMENT (VALID)")
print("=" * 70)
debit_card = DebitCard("9876543210987654", "4321", "Jane Smith")
store.checkout(debit_card)


print("\n" + "=" * 70)
print("TEST 3: DIGITAL WALLET (SUFFICIENT BALANCE)")
print("=" * 70)
wallet = DigitalWallet("wallet_john_123", 2000.00)
store.checkout(wallet)


print("\n" + "=" * 70)
print("TEST 4: DIGITAL WALLET (INSUFFICIENT BALANCE)")
print("=" * 70)
poor_wallet = DigitalWallet("wallet_poor_456", 100.00)
store.checkout(poor_wallet)


print("\n" + "=" * 70)
print("TEST 5: CREDIT CARD (INVALID - BAD CARD NUMBER)")
print("=" * 70)
bad_credit_card = CreditCard("123456", "123", "12/25", "Bad Card")
store.checkout(bad_credit_card)


print("\n" + "=" * 70)
print("TEST 6: CASH ON DELIVERY")
print("=" * 70)
cod = CashOnDelivery("123 Main Street, New York, NY 10001")
store.checkout(cod)

print("\n" + "=" * 70)
print("KEY CONCEPTS LEARNED:")
print("=" * 70)
print()