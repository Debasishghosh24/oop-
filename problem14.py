from datetime import datetime, timedelta
from enum import Enum
from typing import List, Optional
import random
import string

# ============ ENUMS FOR STANDARDIZATION ============
class RoomType(Enum):
    """Types of hotel rooms"""
    SINGLE = "Single"              # 1 person bed
    DOUBLE = "Double"              # 1 large bed, 2 people
    SUITE = "Suite"                # Multiple rooms
    LUXURY = "Luxury"              # Premium suite

class BookingStatus(Enum):
    """Possible booking statuses"""
    PENDING = "Pending"            # Awaiting payment
    CONFIRMED = "Confirmed"        # Paid, room reserved
    CHECKED_IN = "Checked In"      # Guest arrived
    CHECKED_OUT = "Checked Out"    # Guest left
    CANCELLED = "Cancelled"        # Booking cancelled

class PaymentStatus(Enum):
    """Payment statuses"""
    PENDING = "Pending"            # Not paid yet
    COMPLETED = "Completed"        # Successfully paid
    FAILED = "Failed"              # Payment failed
    REFUNDED = "Refunded"          # Money returned

class LoyaltyTier(Enum):
    """Customer loyalty levels"""
    BRONZE = "Bronze"              # 0-10 bookings (0% discount)
    SILVER = "Silver"              # 11-25 bookings (5% discount)
    GOLD = "Gold"                  # 26-50 bookings (10% discount)
    PLATINUM = "Platinum"          # 50+ bookings (15% discount)


# ============ RATING CLASS ============
class Rating:
    """Customer review and rating for hotel"""
    
    def __init__(self, customer_name, score, comment):
        # Name of person who left review
        self.customer_name = customer_name
        # Rating score (1-5 stars)
        self.score = score
        # Review comment
        self.comment = comment
        # Hotel's response to review
        self.response = None
        # When review was posted
        self.posted_date = datetime.now()
    
    def add_response(self, response_text):
        """Hotel manager responds to review"""
        # Store manager's response
        self.response = response_text
        print(f"📝 Response added to review")
    
    def __str__(self):
        """Display rating nicely"""
        stars = "⭐" * self.score
        return f"{stars} | {self.customer_name}: {self.comment}\n   Hotel Response: {self.response if self.response else 'No response yet'}"


# ============ ROOM CLASS (Composition) ============
class Room:
    """Represents a single hotel room"""
    
    def __init__(self, room_number, room_type, price_per_night, amenities=None):
        # Unique room number (e.g., "101", "202")
        self.room_number = room_number
        # Type of room (Single, Double, Suite, Luxury)
        self.room_type = room_type
        # Base price per night in dollars
        self.price_per_night = price_per_night
        # List of amenities (WiFi, AC, etc.)
        self.amenities = amenities if amenities else []
        # Is room available for booking?
        self.is_available = True
        # Capacity of room (people)
        self.capacity = 1 if room_type == RoomType.SINGLE else 2
        # Booking history for this room
        self.booking_history = []
    
    def check_availability(self, check_in, check_out):
        """Check if room is available for date range"""
        # check_in and check_out are datetime objects
        
        # Loop through all bookings for this room
        for booking in self.booking_history:
            # Skip cancelled bookings
            if booking.status == BookingStatus.CANCELLED:
                continue
            
            # Check if date ranges overlap
            # Overlap occurs if: requested_start < booking_end AND requested_end > booking_start
            if check_in < booking.check_out_date and check_out > booking.check_in_date:
                return False  # Room not available (date conflict)
        
        return True  # Room available for entire date range
    
    def get_available_dates(self, start_date, num_days):
        """Find available dates starting from start_date"""
        # Loop through each day
        for day_offset in range(num_days):
            # Create date range
            check_in = start_date + timedelta(days=day_offset)
            check_out = check_in + timedelta(days=1)
            
            # Check if available
            if self.check_availability(check_in, check_out):
                return check_in  # Return first available date
        
        return None  # No available dates in range
    
    def __str__(self):
        """Display room information"""
        status = "🟢 Available" if self.is_available else "🔴 Booked"
        return f"Room {self.room_number} | Type: {self.room_type.value} | ${self.price_per_night}/night | {status} | Amenities: {', '.join(self.amenities)}"


# ============ PAYMENT CLASS ============
class Payment:
    """Represents a payment transaction"""
    
    # Class variable: auto-increment transaction ID
    transaction_counter = 5000
    
    def __init__(self, booking, amount, payment_method):
        # Auto-generate transaction ID
        Payment.transaction_counter += 1
        self.transaction_id = Payment.transaction_counter
        # Which booking this payment is for
        self.booking = booking
        # Amount paid in dollars
        self.amount = amount
        # Payment method (Credit Card, Debit Card, etc.)
        self.payment_method = payment_method
        # Status of payment
        self.status = PaymentStatus.PENDING
        # When payment was made
        self.payment_date = datetime.now()
    
    def process_payment(self):
        """Process the payment"""
        # Simulate payment processing
        success = random.choice([True, True, True, False])  # 75% success rate
        
        if success:
            # Mark as completed
            self.status = PaymentStatus.COMPLETED
            # Update booking status
            self.booking.status = BookingStatus.CONFIRMED
            print(f"✅ Payment successful! Transaction ID: {self.transaction_id}")
            return True
        else:
            # Mark as failed
            self.status = PaymentStatus.FAILED
            print(f"❌ Payment failed! Transaction ID: {self.transaction_id}")
            return False
    
    def process_refund(self, refund_amount):
        """Process refund for cancellation"""
        # Mark status as refunded
        self.status = PaymentStatus.REFUNDED
        # Record refund amount
        self.refund_amount = refund_amount
        
        print(f"💰 Refund processed: ${refund_amount:.2f}")
    
    def __str__(self):
        """Display payment information"""
        return f"Payment #{self.transaction_id} | Amount: ${self.amount:.2f} | Method: {self.payment_method} | Status: {self.status.value}"


# ============ BOOKING CLASS (Composition) ============
class Booking:
    """Represents a hotel room booking"""
    
    # Class variable: auto-increment booking ID
    booking_counter = 1000
    
    def __init__(self, customer, room, check_in_date, check_out_date):
        # Auto-generate unique booking ID
        Booking.booking_counter += 1
        self.booking_id = Booking.booking_counter
        # Generate confirmation number (unique)
        self.confirmation_number = self.generate_confirmation_number()
        # Which customer
        self.customer = customer
        # Which room
        self.room = room
        # Check-in date
        self.check_in_date = check_in_date
        # Check-out date
        self.check_out_date = check_out_date
        # Number of nights
        self.num_nights = (check_out_date - check_in_date).days
        # Base price before adjustments
        self.base_price = 0
        # Total cost after all adjustments
        self.total_cost = 0
        # Current booking status
        self.status = BookingStatus.PENDING
        # Payment object (when paid)
        self.payment = None
        # Booking date
        self.booking_date = datetime.now()
    
    @staticmethod
    def generate_confirmation_number():
        """Generate unique confirmation number"""
        # Format: 3 letters + 4 numbers (e.g., "ABC1234")
        letters = ''.join(random.choices(string.ascii_uppercase, k=3))
        numbers = ''.join(random.choices(string.digits, k=4))
        confirmation = letters + numbers
        
        return confirmation
    
    def calculate_base_price(self):
        """Calculate base price for room rental"""
        # Base = nightly rate × number of nights
        self.base_price = self.room.price_per_night * self.num_nights
        
        print(f"📊 Base price: ${self.base_price:.2f} ({self.num_nights} nights × ${self.room.price_per_night}/night)")
    
    def apply_weekend_surcharge(self):
        """Add surcharge if booking includes weekend (Fri/Sat)"""
        # Days of week: Monday=0, Friday=4, Saturday=5, Sunday=6
        weekend_surcharge = 0
        
        # Loop through each night of booking
        for i in range(self.num_nights):
            # Get day of week for this night
            night_date = self.check_in_date + timedelta(days=i)
            day_of_week = night_date.weekday()
            
            # If Friday (4) or Saturday (5)
            if day_of_week in [4, 5]:
                # Add 20% surcharge for that night
                night_rate = self.room.price_per_night
                weekend_surcharge += night_rate * 0.20
        
        # Add to base price
        self.base_price += weekend_surcharge
        
        if weekend_surcharge > 0:
            print(f"📈 Weekend surcharge (+20%): ${weekend_surcharge:.2f}")
    
    def apply_seasonal_pricing(self):
        """Apply seasonal multiplier (peak/off-season)"""
        # Get month from check-in date
        month = self.check_in_date.month
        
        # Define seasons
        # Peak: June-August (summer), December (holidays) = 1.3x
        # Regular: September-November, January-May = 1.0x
        
        if month in [6, 7, 8, 12]:  # Peak season
            seasonal_multiplier = 1.3
        else:  # Off-season
            seasonal_multiplier = 1.0
        
        # Apply multiplier
        seasonal_adjustment = self.base_price * (seasonal_multiplier - 1)
        self.base_price *= seasonal_multiplier
        
        if seasonal_adjustment > 0:
            print(f"🌞 Seasonal pricing: {seasonal_multiplier}x (Added: ${seasonal_adjustment:.2f})")
    
    def apply_loyalty_discount(self):
        """Apply discount based on customer loyalty tier"""
        # Get customer's loyalty tier
        loyalty_tier = self.customer.get_loyalty_tier()
        
        # Define discount percentages
        discounts = {
            LoyaltyTier.BRONZE: 0.0,      # 0% discount
            LoyaltyTier.SILVER: 0.05,     # 5% discount
            LoyaltyTier.GOLD: 0.10,       # 10% discount
            LoyaltyTier.PLATINUM: 0.15    # 15% discount
        }
        
        # Get discount for customer's tier
        discount_rate = discounts[loyalty_tier]
        
        # Calculate discount amount
        discount_amount = self.base_price * discount_rate
        
        # Subtract from base price
        self.base_price -= discount_amount
        
        if discount_amount > 0:
            print(f"🎁 Loyalty discount ({loyalty_tier.value}, {discount_rate*100:.0f}%): -${discount_amount:.2f}")
    
    def calculate_total_cost(self):
        """Calculate final total cost"""
        # Calculate base
        self.calculate_base_price()
        
        # Apply adjustments
        self.apply_weekend_surcharge()
        self.apply_seasonal_pricing()
        self.apply_loyalty_discount()
        
        # Final total
        self.total_cost = max(self.base_price, 0)  # Never negative
        
        print(f"💰 TOTAL COST: ${self.total_cost:.2f}")
    
    def cancel_booking(self):
        """Cancel booking with refund based on cancellation policy"""
        # Check if already cancelled
        if self.status == BookingStatus.CANCELLED:
            print(f"⚠️ Booking already cancelled")
            return
        
        # Cancellation policy based on days until check-in
        days_until_checkin = (self.check_in_date - datetime.now()).days
        
        if days_until_checkin > 7:
            # More than 7 days: 100% refund
            refund_percentage = 1.0
            policy = "Full refund (7+ days notice)"
        elif days_until_checkin > 3:
            # 3-7 days: 50% refund
            refund_percentage = 0.5
            policy = "50% refund (3-7 days notice)"
        else:
            # Less than 3 days: no refund
            refund_percentage = 0.0
            policy = "No refund (less than 3 days)"
        
        # Calculate refund
        refund_amount = self.total_cost * refund_percentage
        
        # Update booking status
        self.status = BookingStatus.CANCELLED
        
        # Process refund if payment was made
        if self.payment and self.payment.status == PaymentStatus.COMPLETED:
            self.payment.process_refund(refund_amount)
        
        print(f"❌ Booking {self.confirmation_number} cancelled")
        print(f"   Policy: {policy}")
        print(f"   Refund: ${refund_amount:.2f}")
    
    def __str__(self):
        """Display booking information"""
        return f"""
        {'='*70}
        BOOKING CONFIRMATION #{self.confirmation_number}
        {'='*70}
        Booking ID: {self.booking_id}
        Customer: {self.customer.name}
        Room: {self.room.room_number} ({self.room.room_type.value})
        Check-in: {self.check_in_date.strftime('%Y-%m-%d')}
        Check-out: {self.check_out_date.strftime('%Y-%m-%d')}
        Nights: {self.num_nights}
        Total Cost: ${self.total_cost:.2f}
        Status: {self.status.value}
        {'='*70}
        """


# ============ CUSTOMER CLASS ============
class Customer:
    """Represents a hotel customer"""
    
    # Class variable: auto-increment customer ID
    customer_counter = 100
    
    def __init__(self, name, email, phone):
        # Auto-generate unique customer ID
        Customer.customer_counter += 1
        self.customer_id = Customer.customer_counter
        # Customer's full name
        self.name = name
        # Email address
        self.email = email
        # Phone number
        self.phone = phone
        # List of bookings (Composition: has-many)
        self.booking_history = []
        # Loyalty tier (Bronze, Silver, Gold, Platinum)
        self.loyalty_tier = LoyaltyTier.BRONZE
    
    def add_booking(self, booking):
        """Add booking to customer's history"""
        # Add to booking history
        self.booking_history.append(booking)
        # Update loyalty tier
        self.update_loyalty_tier()
        
        print(f"✅ Booking added to {self.name}'s history")
    
    def get_loyalty_tier(self):
        """Get customer's loyalty tier based on bookings"""
        # Count completed bookings
        completed_bookings = [b for b in self.booking_history if b.status != BookingStatus.CANCELLED]
        booking_count = len(completed_bookings)
        
        # Determine tier based on booking count
        if booking_count >= 50:
            return LoyaltyTier.PLATINUM
        elif booking_count >= 26:
            return LoyaltyTier.GOLD
        elif booking_count >= 11:
            return LoyaltyTier.SILVER
        else:
            return LoyaltyTier.BRONZE
    
    def update_loyalty_tier(self):
        """Update loyalty tier"""
        self.loyalty_tier = self.get_loyalty_tier()
    
    def view_booking_history(self):
        """Display customer's bookings"""
        print(f"\n{'='*70}")
        print(f"📋 BOOKING HISTORY - {self.name}")
        print(f"{'='*70}")
        
        if not self.booking_history:
            print("No bookings yet")
            return
        
        # Display each booking
        for i, booking in enumerate(self.booking_history, 1):
            status_emoji = "✅" if booking.status == BookingStatus.CONFIRMED else "❌"
            print(f"{i}. {status_emoji} Room {booking.room.room_number} | {booking.check_in_date.strftime('%Y-%m-%d')} to {booking.check_out_date.strftime('%Y-%m-%d')} | ${booking.total_cost:.2f}")
        
        print(f"{'='*70}\n")
    
    def __str__(self):
        """Display customer information"""
        return f"Customer: {self.name} (ID: {self.customer_id}) | Email: {self.email} | Tier: {self.loyalty_tier.value} | Bookings: {len(self.booking_history)}"


# ============ HOTEL CLASS ============
class Hotel:
    """Represents a hotel"""
    
    # Class variable: all hotels
    all_hotels = []
    
    def __init__(self, name, location, star_rating, amenities_list=None):
        # Hotel name
        self.name = name
        # Location (city/address)
        self.location = location
        # Star rating (1-5)
        self.star_rating = star_rating
        # Hotel amenities (WiFi, Pool, Gym, etc.)
        self.amenities_list = amenities_list if amenities_list else []
        # List of rooms (Composition: has-many)
        self.rooms_list = []
        # Customer reviews (Composition)
        self.reviews = []
        # Overall rating from reviews
        self.overall_rating = 0
        
        # Add to global list
        Hotel.all_hotels.append(self)
        
        print(f"✅ Hotel '{name}' registered")
    
    def add_room(self, room):
        """Add room to hotel"""
        # Add to rooms list
        self.rooms_list.append(room)
        print(f"🛏️ Room {room.room_number} added to {self.name}")
    
    def add_review(self, rating):
        """Add customer review"""
        # Add to reviews list
        self.reviews.append(rating)
        
        # Recalculate overall rating
        self.calculate_overall_rating()
    
    def calculate_overall_rating(self):
        """Calculate average rating from all reviews"""
        if not self.reviews:
            self.overall_rating = 0
            return
        
        # Sum all scores
        total_score = sum([r.score for r in self.reviews])
        
        # Average = total / number of reviews
        self.overall_rating = total_score / len(self.reviews)
        
        print(f"⭐ {self.name} rating updated: {self.overall_rating:.2f}")
    
    def find_available_rooms(self, check_in, check_out, room_type=None):
        """Find available rooms for date range"""
        available_rooms = []
        
        # Loop through all rooms
        for room in self.rooms_list:
            # If specific room type requested, check it
            if room_type and room.room_type != room_type:
                continue
            
            # Check if room available for dates
            if room.check_availability(check_in, check_out):
                available_rooms.append(room)
        
        return available_rooms
    
    @classmethod
    def find_hotels_by_location_and_price(cls, location, min_price, max_price):
        """Class method: find hotels by location and price range"""
        matching_hotels = []
        
        # Loop through all hotels
        for hotel in cls.all_hotels:
            # Check location
            if hotel.location.lower() != location.lower():
                continue
            
            # Get average room price for hotel
            if hotel.rooms_list:
                avg_price = sum([r.price_per_night for r in hotel.rooms_list]) / len(hotel.rooms_list)
            else:
                avg_price = 0
            
            # Check if within price range
            if min_price <= avg_price <= max_price:
                matching_hotels.append(hotel)
        
        return matching_hotels
    
    def display_hotels_summary(self):
        """Display hotel information"""
        print(f"\n{'='*70}")
        print(f"🏨 {self.name}")
        print(f"{'='*70}")
        print(f"Location: {self.location}")
        print(f"Rating: ⭐{self.overall_rating:.2f} ({len(self.reviews)} reviews)")
        print(f"Amenities: {', '.join(self.amenities_list)}")
        print(f"Total Rooms: {len(self.rooms_list)}")
        
        # Show room types and prices
        print(f"\nAvailable Rooms:")
        for room in self.rooms_list:
            print(f"  {room}")
        
        print(f"{'='*70}\n")
    
    def __str__(self):
        """Display hotel info"""
        return f"{self.name} ({self.location}) | ⭐{self.star_rating}/5 | Rooms: {len(self.rooms_list)}"


# ============ BOOKING SERVICE SYSTEM ============
class BookingService:
    """Main system coordinating all bookings"""
    
    def __init__(self):
        # List of pending bookings
        self.pending_bookings = []
    
    def create_booking(self, customer, room, check_in, check_out):
        """Create a new booking"""
        print(f"\n📋 CREATING BOOKING...")
        
        # Check room availability
        if not room.check_availability(check_in, check_out):
            print(f"❌ Room not available for {check_in.date()} to {check_out.date()}")
            return None
        
        # Create booking
        booking = Booking(customer, room, check_in, check_out)
        
        # Calculate total cost
        booking.calculate_total_cost()
        
        # Add to pending
        self.pending_bookings.append(booking)
        
        # Add to customer's history
        customer.add_booking(booking)
        
        return booking
    
    def process_booking_payment(self, booking, payment_method):
        """Process payment for booking"""
        # Create payment object
        payment = Payment(booking, booking.total_cost, payment_method)
        booking.payment = payment
        
        # Process payment
        success = payment.process_payment()
        
        # Update room booking history
        booking.room.booking_history.append(booking)
        
        return success
    
    def confirm_booking(self, booking):
        """Confirm booking after successful payment"""
        print(f"\n✅ BOOKING CONFIRMED!")
        print(booking)


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 70)
    print("🏨 HOTEL BOOKING SYSTEM DEMO")
    print("=" * 70)
    
    # Create hotels
    print("\n--- Creating Hotels ---")
    hotel1 = Hotel("Luxury Palace", "New York", 5, ["WiFi", "Pool", "Gym", "Spa"])
    hotel2 = Hotel("Budget Inn", "New York", 3, ["WiFi", "Parking"])
    
    # Add rooms to hotels
    print("\n--- Adding Rooms ---")
    room1 = Room("101", RoomType.SINGLE, 100, ["WiFi", "AC"])
    room2 = Room("102", RoomType.DOUBLE, 150, ["WiFi", "AC", "TV"])
    room3 = Room("103", RoomType.SUITE, 250, ["WiFi", "AC", "Jacuzzi", "TV"])
    
    hotel1.add_room(room1)
    hotel1.add_room(room2)
    hotel1.add_room(room3)
    
    room4 = Room("201", RoomType.SINGLE, 50, ["WiFi"])
    room5 = Room("202", RoomType.DOUBLE, 80, ["WiFi", "Parking"])
    hotel2.add_room(room4)
    hotel2.add_room(room5)
    
    # Create customers
    print("\n--- Creating Customers ---")
    customer1 = Customer("Alice Johnson", "alice@email.com", "555-1001")
    customer2 = Customer("Bob Smith", "bob@email.com", "555-1002")
    
    # Simulate customer 1 with multiple bookings
    for i in range(5):
        customer1.booking_history.append(Booking(customer1, room1, datetime.now(), datetime.now() + timedelta(days=1)))
    customer1.update_loyalty_tier()
    
    # Initialize booking service
    service = BookingService()
    
    # Test 1: Search hotels by location and price
    print(f"\n{'='*70}")
    print("TEST 1: FIND HOTELS BY LOCATION & PRICE RANGE")
    print(f"{'='*70}")
    
    results = Hotel.find_hotels_by_location_and_price("New York", 80, 200)
    print(f"\nFound {len(results)} hotel(s) in New York ($80-$200/night):")
    for h in results:
        print(f"  • {h}")
    
    # Test 2: Find available rooms
    print(f"\n{'='*70}")
    print("TEST 2: FIND AVAILABLE ROOMS")
    print(f"{'='*70}")
    
    check_in = datetime.now() + timedelta(days=1)
    check_out = check_in + timedelta(days=3)
    
    available = hotel1.find_available_rooms(check_in, check_out)
    print(f"\nAvailable rooms in {hotel1.name} ({check_in.date()} to {check_out.date()}):")
    for room in available:
        print(f"  • {room}")
    
    # Test 3: Create and calculate booking cost
    print(f"\n{'='*70}")
    print("TEST 3: CREATE BOOKING WITH DYNAMIC PRICING")
    print(f"{'='*70}")
    
    booking1 = service.create_booking(customer1, room2, check_in, check_out)
    
    # Test 4: Process payment
    print(f"\n{'='*70}")
    print("TEST 4: PROCESS PAYMENT")
    print(f"{'='*70}")
    
    if booking1:
        success = service.process_booking_payment(booking1, "Credit Card")
        if success:
            service.confirm_booking(booking1)
    
    # Test 5: Cancellation with refund
    print(f"\n{'='*70}")
    print("TEST 5: CANCELLATION & REFUND POLICY")
    print(f"{'='*70}")
    
    future_check_in = datetime.now() + timedelta(days=10)
    future_check_out = future_check_in + timedelta(days=2)
    
    booking2 = service.create_booking(customer2, room3, future_check_in, future_check_out)
    if booking2:
        service.process_booking_payment(booking2, "Debit Card")
        booking2.cancel_booking()
    
    # Test 6: Customer loyalty discount
    print(f"\n{'='*70}")
    print("TEST 6: LOYALTY DISCOUNT (Gold Member)")
    print(f"{'='*70}")
    
    print(f"\n{customer1}")
    check_in3 = datetime.now() + timedelta(days=5)
    check_out3 = check_in3 + timedelta(days=2)
    booking3 = service.create_booking(customer1, room1, check_in3, check_out3)
    
    # Test 7: Add reviews
    print(f"\n{'='*70}")
    print("TEST 7: CUSTOMER REVIEWS & RATINGS")
    print(f"{'='*70}")
    
    review1 = Rating("Alice Johnson", 5, "Excellent service and clean rooms!")
    review2 = Rating("Bob Smith", 4, "Great location, good breakfast")
    review1.add_response("Thank you for staying with us!")
    
    hotel1.add_review(review1)
    hotel1.add_review(review2)
    
    # Test 8: View booking history
    print(f"\n{'='*70}")
    print("TEST 8: BOOKING HISTORY")
    print(f"{'='*70}")
    
    customer1.view_booking_history()
    
    # Test 9: Display hotel summary
    print(f"\n{'='*70}")
    print("TEST 9: HOTEL INFORMATION & REVIEWS")
    print(f"{'='*70}")
    
    hotel1.display_hotels_summary()
    print(f"Customer Reviews:")
    for review in hotel1.reviews:
        print(f"  {review}")