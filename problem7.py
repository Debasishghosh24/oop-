from datetime import datetime, timedelta
from enum import Enum

# ============ ENUMS FOR VEHICLE STATUS ============
class VehicleStatus(Enum):
    """Possible states of a vehicle"""
    AVAILABLE = "Available"           # Vehicle can be rented
    RENTED = "Rented"                 # Vehicle is currently rented
    MAINTENANCE = "Maintenance"       # Vehicle is being serviced
    RESERVED = "Reserved"             # Vehicle is reserved


class FuelType(Enum):
    """Types of fuel"""
    PETROL = "Petrol"
    DIESEL = "Diesel"
    ELECTRIC = "Electric"
    HYBRID = "Hybrid"


class Transmission(Enum):
    """Types of transmission"""
    AUTOMATIC = "Automatic"
    MANUAL = "Manual"


# ============ BASE VEHICLE CLASS ============
class Vehicle:
    """Base class for all vehicles - abstract template"""
    
    # Class variable: shared by all vehicle instances
    # Tracks total available vehicles of this type
    available_fleet = 0
    
    def __init__(self, vehicle_id, brand, model, rental_rate_per_day):
        # Unique identifier for this vehicle
        self.vehicle_id = vehicle_id
        # Brand name (e.g., "Toyota")
        self.brand = brand
        # Model name (e.g., "Camry")
        self.model = model
        # Daily rental cost in dollars
        self.rental_rate_per_day = rental_rate_per_day
        # Current status of vehicle
        self.status = VehicleStatus.AVAILABLE
        # When the vehicle was last rented
        self.last_rental_date = None
        # Mileage of the vehicle
        self.mileage = 0
        
        # Increment fleet count when new vehicle is created
        Vehicle.available_fleet += 1
    
    def is_available(self):
        """Check if vehicle can be rented"""
        # Can only rent if status is AVAILABLE
        return self.status == VehicleStatus.AVAILABLE
    
    def calculate_rental_cost(self, days, insurance=False):
        """Calculate total rental cost (can be overridden by child classes)"""
        # Base cost = daily rate × number of days
        base_cost = self.rental_rate_per_day * days
        
        # Add insurance if requested (15% of base cost per day)
        if insurance:
            insurance_cost = base_cost * 0.15
            total_cost = base_cost + insurance_cost
            print(f"💰 Base cost: ${base_cost} | Insurance: ${insurance_cost:.2f} | Total: ${total_cost:.2f}")
            return total_cost
        
        print(f"💰 Rental cost for {days} days: ${base_cost:.2f}")
        return base_cost
    
    def set_maintenance(self):
        """Mark vehicle as under maintenance"""
        # Change status to maintenance
        self.status = VehicleStatus.MAINTENANCE
        print(f"🔧 {self.brand} {self.model} ({self.vehicle_id}) is now in maintenance")
    
    def return_to_fleet(self):
        """Return vehicle to available fleet"""
        # Change status back to available
        self.status = VehicleStatus.AVAILABLE
        print(f"✅ {self.brand} {self.model} ({self.vehicle_id}) returned to fleet")
    
    def __str__(self):
        """Display vehicle info nicely"""
        return f"{self.brand} {self.model} (ID: {self.vehicle_id}) - ${self.rental_rate_per_day}/day - Status: {self.status.value}"


# ============ CAR CLASS ============
class Car(Vehicle):
    """Standard car for rent"""
    
    # Class variable: tracks available cars
    available_cars = 0
    # Minimum age to rent a car: 18 years
    MIN_AGE = 18
    
    def __init__(self, vehicle_id, brand, model, rental_rate_per_day, seats, fuel_type, transmission):
        # Call parent constructor to initialize basic vehicle info
        super().__init__(vehicle_id, brand, model, rental_rate_per_day)
        # Number of passenger seats (typically 4-5)
        self.seats = seats
        # Type of fuel (petrol, diesel, electric, etc.)
        self.fuel_type = fuel_type
        # Transmission type (automatic or manual)
        self.transmission = transmission
        
        # Increment car-specific counter
        Car.available_cars += 1
    
    def calculate_rental_cost(self, days, insurance=False):
        """Calculate car rental cost (override parent method)"""
        # Base cost
        base_cost = self.rental_rate_per_day * days
        
        # Add discount if renting for 7+ days (10% off)
        if days >= 7:
            base_cost *= 0.90  # 10% discount
            print(f"🎉 Long-term rental discount applied!")
        
        # Add insurance if requested
        if insurance:
            insurance_cost = base_cost * 0.15
            total_cost = base_cost + insurance_cost
            print(f"💰 Base cost: ${base_cost:.2f} | Insurance: ${insurance_cost:.2f} | Total: ${total_cost:.2f}")
            return total_cost
        
        print(f"💰 Car rental for {days} days: ${base_cost:.2f}")
        return base_cost
    
    def __str__(self):
        """Display car-specific info"""
        parent_str = super().__str__()
        return f"{parent_str} | Seats: {self.seats} | Fuel: {self.fuel_type.value} | Trans: {self.transmission.value}"


# ============ MOTORCYCLE CLASS ============
class Motorcycle(Vehicle):
    """Motorcycle for rent"""
    
    # Class variable: tracks available motorcycles
    available_motorcycles = 0
    # Minimum age to rent: 21 years (stricter than cars)
    MIN_AGE = 21
    
    def __init__(self, vehicle_id, brand, model, rental_rate_per_day, engine_cc, has_sidecar):
        # Call parent constructor
        super().__init__(vehicle_id, brand, model, rental_rate_per_day)
        # Engine size in cubic centimeters
        self.engine_cc = engine_cc
        # Whether this motorcycle has a sidecar
        self.has_sidecar = has_sidecar
        
        # Increment motorcycle counter
        Motorcycle.available_motorcycles += 1
    
    def calculate_rental_cost(self, days, insurance=False):
        """Calculate motorcycle rental cost"""
        # Base cost
        base_cost = self.rental_rate_per_day * days
        
        # If has sidecar, add 20% to base cost
        if self.has_sidecar:
            sidecar_cost = base_cost * 0.20
            base_cost += sidecar_cost
            print(f"⚠️ Sidecar addition: +${sidecar_cost:.2f}")
        
        # Motorcycles have higher insurance (20% instead of 15%)
        if insurance:
            insurance_cost = base_cost * 0.20
            total_cost = base_cost + insurance_cost
            print(f"💰 Base cost: ${base_cost:.2f} | Insurance: ${insurance_cost:.2f} | Total: ${total_cost:.2f}")
            return total_cost
        
        print(f"💰 Motorcycle rental for {days} days: ${base_cost:.2f}")
        return base_cost
    
    def __str__(self):
        """Display motorcycle-specific info"""
        parent_str = super().__str__()
        sidecar = "Yes" if self.has_sidecar else "No"
        return f"{parent_str} | Engine: {self.engine_cc}cc | Sidecar: {sidecar}"


# ============ VAN CLASS ============
class Van(Vehicle):
    """Commercial van for rent"""
    
    # Class variable: tracks available vans
    available_vans = 0
    # Minimum age to rent: 25 years (commercial vehicle)
    MIN_AGE = 25
    
    def __init__(self, vehicle_id, brand, model, rental_rate_per_day, cargo_capacity, passenger_seats):
        # Call parent constructor
        super().__init__(vehicle_id, brand, model, rental_rate_per_day)
        # Maximum cargo capacity in cubic meters
        self.cargo_capacity = cargo_capacity
        # Number of passenger seats
        self.passenger_seats = passenger_seats
        
        # Increment van counter
        Van.available_vans += 1
    
    def calculate_rental_cost(self, days, insurance=False):
        """Calculate van rental cost"""
        # Base cost
        base_cost = self.rental_rate_per_day * days
        
        # Add fuel surcharge for vans (5% per day - vans use more fuel)
        fuel_surcharge = self.rental_rate_per_day * days * 0.05
        base_cost += fuel_surcharge
        print(f"⛽ Fuel surcharge added: +${fuel_surcharge:.2f}")
        
        # Vans require higher insurance (25%)
        if insurance:
            insurance_cost = base_cost * 0.25
            total_cost = base_cost + insurance_cost
            print(f"💰 Base cost: ${base_cost:.2f} | Insurance: ${insurance_cost:.2f} | Total: ${total_cost:.2f}")
            return total_cost
        
        print(f"💰 Van rental for {days} days: ${base_cost:.2f}")
        return base_cost
    
    def __str__(self):
        """Display van-specific info"""
        parent_str = super().__str__()
        return f"{parent_str} | Cargo: {self.cargo_capacity}m³ | Seats: {self.passenger_seats}"


# ============ TRUCK CLASS ============
class Truck(Vehicle):
    """Heavy truck for rent"""
    
    # Class variable: tracks available trucks
    available_trucks = 0
    # Minimum age to rent: 30 years (requires CDL/special license)
    MIN_AGE = 30
    
    def __init__(self, vehicle_id, brand, model, rental_rate_per_day, load_capacity, requires_special_license):
        # Call parent constructor
        super().__init__(vehicle_id, brand, model, rental_rate_per_day)
        # Maximum load capacity in tons
        self.load_capacity = load_capacity
        # Whether driver needs special commercial license
        self.requires_special_license = requires_special_license
        
        # Increment truck counter
        Truck.available_trucks += 1
    
    def calculate_rental_cost(self, days, insurance=False):
        """Calculate truck rental cost"""
        # Base cost
        base_cost = self.rental_rate_per_day * days
        
        # If requires special license, add 30% to cost (more liability)
        if self.requires_special_license:
            special_license_fee = base_cost * 0.30
            base_cost += special_license_fee
            print(f"📋 Special license fee: +${special_license_fee:.2f}")
        
        # Trucks require highest insurance (30%)
        if insurance:
            insurance_cost = base_cost * 0.30
            total_cost = base_cost + insurance_cost
            print(f"💰 Base cost: ${base_cost:.2f} | Insurance: ${insurance_cost:.2f} | Total: ${total_cost:.2f}")
            return total_cost
        
        print(f"💰 Truck rental for {days} days: ${base_cost:.2f}")
        return base_cost
    
    def __str__(self):
        """Display truck-specific info"""
        parent_str = super().__str__()
        license = "Yes" if self.requires_special_license else "No"
        return f"{parent_str} | Load: {self.load_capacity} tons | Special License: {license}"


# ============ RENTAL AGREEMENT CLASS (Composition) ============
class RentalAgreement:
    """Contract between rental company and customer"""
    
    def __init__(self, customer_name, customer_age, vehicle, rental_days):
        # Customer information
        self.customer_name = customer_name
        self.customer_age = customer_age
        # The vehicle being rented
        self.vehicle = vehicle
        # Number of days for rental
        self.rental_days = rental_days
        # When agreement was created
        self.agreement_date = datetime.now()
        # When customer picks up vehicle
        self.pickup_date = None
        # When customer returns vehicle
        self.return_date = None
        # Total cost of rental
        self.total_cost = 0
        # Starting mileage
        self.start_mileage = vehicle.mileage
        # Ending mileage
        self.end_mileage = None
        # Whether insurance was added
        self.has_insurance = False
    
    def validate_age(self):
        """Check if customer meets minimum age requirement"""
        # Get minimum age for this vehicle type
        min_age = self.vehicle.MIN_AGE
        
        # Compare customer age with minimum
        if self.customer_age < min_age:
            print(f"❌ Customer is {self.customer_age}, but {self.vehicle.__class__.__name__} requires minimum age {min_age}")
            return False
        
        print(f"✅ Age requirement met (Age: {self.customer_age}, Min: {min_age})")
        return True
    
    def add_insurance(self):
        """Add insurance to rental agreement"""
        # Set insurance flag
        self.has_insurance = True
        print(f"🛡️ Insurance added to agreement")
    
    def calculate_cost(self):
        """Calculate total rental cost"""
        # Use vehicle's calculate_rental_cost method
        self.total_cost = self.vehicle.calculate_rental_cost(
            self.rental_days, 
            insurance=self.has_insurance
        )
        return self.total_cost
    
    def __str__(self):
        """Display agreement details"""
        return f"""
        {'='*50}
        RENTAL AGREEMENT
        {'='*50}
        Customer: {self.customer_name} (Age: {self.customer_age})
        Vehicle: {self.vehicle.brand} {self.vehicle.model}
        Rental Days: {self.rental_days}
        Insurance: {"Yes" if self.has_insurance else "No"}
        Total Cost: ${self.total_cost:.2f}
        Agreement Date: {self.agreement_date.strftime('%Y-%m-%d %H:%M')}
        {'='*50}
        """


# ============ RENTAL CHECKOUT CONTEXT MANAGER ============
class RentalCheckout:
    """Context manager for rental checkout process"""
    
    def __init__(self, rental_agreement):
        # The rental agreement for this checkout
        self.rental_agreement = rental_agreement
        # Track whether checkout was successful
        self.checkout_success = False
    
    def __enter__(self):
        """Enter context - start the rental"""
        print(f"\n🚗 CHECKOUT STARTED")
        print(f"{'='*50}")
        
        # Validate customer age first
        if not self.rental_agreement.validate_age():
            print("❌ Checkout failed: Age requirement not met")
            return None
        
        # Check if vehicle is available
        if not self.rental_agreement.vehicle.is_available():
            print(f"❌ Vehicle {self.rental_agreement.vehicle.vehicle_id} is not available")
            return None
        
        # Record pickup date
        self.rental_agreement.pickup_date = datetime.now()
        
        # Change vehicle status to rented
        self.rental_agreement.vehicle.status = VehicleStatus.RENTED
        
        # Record starting mileage
        self.rental_agreement.start_mileage = self.rental_agreement.vehicle.mileage
        
        # Calculate total cost
        self.rental_agreement.calculate_cost()
        
        # Print agreement details
        print(self.rental_agreement)
        
        # Mark checkout as successful
        self.checkout_success = True
        
        print(f"✅ Vehicle checked out successfully")
        print(f"📅 Pickup Date: {self.rental_agreement.pickup_date.strftime('%Y-%m-%d %H:%M')}")
        print(f"📅 Return By: {(self.rental_agreement.pickup_date + timedelta(days=self.rental_agreement.rental_days)).strftime('%Y-%m-%d')}")
        
        # Return the agreement object
        return self.rental_agreement
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context - complete the rental return"""
        print(f"\n🔙 RETURN STARTED")
        print(f"{'='*50}")
        
        # Only process if checkout was successful
        if not self.checkout_success:
            print("⚠️ No active rental to return")
            return False
        
        # Record return date
        self.rental_agreement.return_date = datetime.now()
        
        # Simulate mileage increase (add random miles for demo)
        self.rental_agreement.end_mileage = self.rental_agreement.vehicle.mileage + 150
        self.rental_agreement.vehicle.mileage = self.rental_agreement.end_mileage
        
        # Calculate miles driven
        miles_driven = self.rental_agreement.end_mileage - self.rental_agreement.start_mileage
        
        # Change vehicle status back to available
        self.rental_agreement.vehicle.status = VehicleStatus.AVAILABLE
        
        # Print return details
        print(f"Customer: {self.rental_agreement.customer_name}")
        print(f"Vehicle: {self.rental_agreement.vehicle.brand} {self.rental_agreement.vehicle.model}")
        print(f"Return Date: {self.rental_agreement.return_date.strftime('%Y-%m-%d %H:%M')}")
        print(f"Miles Driven: {miles_driven} miles")
        print(f"Total Cost: ${self.rental_agreement.total_cost:.2f}")
        print(f"✅ Vehicle returned successfully")
        print(f"{'='*50}")
        
        # Return False means no exception was raised (normal completion)
        return False


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 60)
    print("🚗 VEHICLE RENTAL SYSTEM DEMO")
    print("=" * 60)
    
    # Create different types of vehicles
    print("\n--- Creating Vehicles ---")
    car = Car("C001", "Toyota", "Camry", 50, 5, FuelType.PETROL, Transmission.AUTOMATIC)
    motorcycle = Motorcycle("M001", "Harley", "Street 750", 40, 750, has_sidecar=False)
    van = Van("V001", "Mercedes", "Sprinter", 80, 12, 8)
    truck = Truck("T001", "Volvo", "FH16", 150, 20, requires_special_license=True)
    
    # Display fleet info
    print(f"\n{car}")
    print(f"{motorcycle}")
    print(f"{van}")
    print(f"{truck}")
    
    # Test class variables
    print(f"\n--- Fleet Counts (Class Variables) ---")
    print(f"Total vehicles: {Vehicle.available_fleet}")
    print(f"Available cars: {Car.available_cars}")
    print(f"Available motorcycles: {Motorcycle.available_motorcycles}")
    print(f"Available vans: {Van.available_vans}")
    print(f"Available trucks: {Truck.available_trucks}")
    
    # Test rental cost calculation with different insurance
    print(f"\n--- Testing Rental Cost Calculations ---")
    car.calculate_rental_cost(7, insurance=True)  # 7 days gets discount
    motorcycle.calculate_rental_cost(3, insurance=True)
    van.calculate_rental_cost(2)
    truck.calculate_rental_cost(5, insurance=True)
    
    # Test context manager with valid customer
    print(f"\n--- Test 1: Valid Customer Age (Car) ---")
    agreement1 = RentalAgreement("John Doe", 25, car, 3)
    with RentalCheckout(agreement1) as rental:
        if rental:
            print("✅ Rental active")
    
    # Test context manager with young customer (should fail)
    print(f"\n--- Test 2: Too Young for Truck ---")
    agreement2 = RentalAgreement("Jane Smith", 20, truck, 2)
    with RentalCheckout(agreement2) as rental:
        if rental:
            print("✅ Rental active")
        else:
            print("❌ Rental failed")
    
    # Test motorcycle rental
    print(f"\n--- Test 3: Valid Motorcycle Rental ---")
    agreement3 = RentalAgreement("Bob Johnson", 30, motorcycle, 2)
    agreement3.add_insurance()
    with RentalCheckout(agreement3) as rental:
        if rental:
            print("✅ Rental active")
    
    # Test vehicle availability tracking
    print(f"\n--- Testing Vehicle Availability ---")
    print(f"Car status: {car.status.value}")
    print(f"Motorcycle status: {motorcycle.status.value}")
    print(f"Van status: {van.status.value}")
    
    # Test maintenance status
    print(f"\n--- Testing Maintenance ---")
    van.set_maintenance()
    print(f"Van status: {van.status.value}")
    van.return_to_fleet()
    print(f"Van status: {van.status.value}")