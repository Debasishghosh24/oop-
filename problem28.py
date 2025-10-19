from __future__ import annotations
from datetime import datetime, timedelta
from typing import List, Optional
import uuid
import math

# -------------------------
# Vehicle Class
# -------------------------
class Vehicle:
    def __init__(self, model: str, license_plate: str, capacity: int, vehicle_type: str):
        self.vehicle_id = str(uuid.uuid4())
        self.model = model
        self.license_plate = license_plate
        self.capacity = capacity
        self.vehicle_type = vehicle_type  # sedan/suv/bike
    
    def __repr__(self):
        return f"Vehicle({self.model}, {self.license_plate}, {self.vehicle_type})"

# -------------------------
# Rider Class
# -------------------------
class Rider:
    def __init__(self, name: str, home_address: str):
        self.rider_id = str(uuid.uuid4())
        self.name = name
        self.home_address = home_address
        self.rating = 5.0
        self.ride_history: List[Ride] = []
        self.payment_methods: List[str] = ["Card"]
        self.referral_credit = 0.0
    
    def add_ride(self, ride: Ride):
        self.ride_history.append(ride)
    
    def update_rating(self, new_rating: float):
        # Average rating based on rides
        self.rating = round((self.rating + new_rating) / 2, 2)
    
    def __repr__(self):
        return f"Rider({self.name}, Rating:{self.rating})"

# -------------------------
# Driver Class
# -------------------------
class Driver:
    def __init__(self, name: str, vehicle: Vehicle, current_location: tuple):
        self.driver_id = str(uuid.uuid4())
        self.name = name
        self.vehicle = vehicle
        self.rating = 5.0
        self.earnings = 0.0
        self.is_available = True
        self.current_location = current_location  # (lat, lon)
        self.ride_history: List[Ride] = []
    
    def add_ride(self, ride: Ride):
        self.ride_history.append(ride)
        self.earnings += ride.fare
        self.is_available = True  # available after ride completion
    
    def update_rating(self, new_rating: float):
        self.rating = round((self.rating + new_rating) / 2, 2)
    
    def __repr__(self):
        return f"Driver({self.name}, Rating:{self.rating}, Available:{self.is_available})"

# -------------------------
# Route Class
# -------------------------
class Route:
    def __init__(self, start: tuple, end: tuple, distance_km: float, estimated_time_min: float, surge_multiplier: float=1.0):
        self.start = start
        self.end = end
        self.distance = distance_km
        self.estimated_time = estimated_time_min
        self.surge_multiplier = surge_multiplier
    
    def __repr__(self):
        return f"Route({self.start}->{self.end}, {self.distance} km, {self.estimated_time} min, Surge x{self.surge_multiplier})"

# -------------------------
# Ride Class
# -------------------------
class Ride:
    def __init__(self, rider: Rider, driver: Driver, route: Route, shared_riders: Optional[List[Rider]]=None):
        self.ride_id = str(uuid.uuid4())
        self.rider = rider
        self.driver = driver
        self.route = route
        self.shared_riders = shared_riders or []
        self.status = "Requested"  # Requested, Ongoing, Completed, Cancelled
        self.tip = 0.0
        self.cancelled_at: Optional[datetime] = None
        self.base_fare = 50  # fixed base fare
    
    @property
    def fare(self) -> float:
        """
        Calculate dynamic fare:
        base fare + distance*rate + time*rate + surge multiplier
        """
        distance_rate = 10  # per km
        time_rate = 2       # per minute
        total_fare = (self.base_fare +
                      self.route.distance * distance_rate +
                      self.route.estimated_time * time_rate)
        total_fare *= self.route.surge_multiplier
        
        # Shared ride discount
        if self.shared_riders:
            total_fare *= 0.8  # 20% discount for shared rides
        
        return round(total_fare + self.tip, 2)
    
    def start_ride(self):
        self.status = "Ongoing"
        self.driver.is_available = False
        print(f"Ride {self.ride_id} started.")
    
    def complete_ride(self, tip: float = 0.0):
        self.status = "Completed"
        self.tip = tip
        self.driver.add_ride(self)
        self.rider.add_ride(self)
        for sr in self.shared_riders:
            sr.add_ride(self)
        print(f"Ride {self.ride_id} completed. Fare: {self.fare}")
    
    def cancel_ride(self, minutes_before: int):
        self.status = "Cancelled"
        self.cancelled_at = datetime.now()
        # Cancellation charge: 20% if cancelled within 5 minutes, else free
        charge = 0
        if minutes_before < 5:
            charge = self.base_fare * 0.2
        print(f"Ride {self.ride_id} cancelled. Charge: {charge}")
    
    def __repr__(self):
        return f"Ride({self.ride_id}, {self.rider.name}->{self.driver.name}, Status:{self.status})"

# -------------------------
# Helper function: driver matching
# -------------------------
def find_nearest_driver(rider_location: tuple, drivers: List[Driver]) -> Optional[Driver]:
    nearest = None
    min_distance = float('inf')
    for driver in drivers:
        if driver.is_available:
            dx = driver.current_location[0] - rider_location[0]
            dy = driver.current_location[1] - rider_location[1]
            distance = math.sqrt(dx**2 + dy**2)
            if distance < min_distance:
                min_distance = distance
                nearest = driver
    return nearest

# -------------------------
# Demo / Testing
# -------------------------
def demo():
    # Vehicles
    car1 = Vehicle("Toyota Camry", "ABC123", 4, "sedan")
    car2 = Vehicle("Suzuki XL7", "XYZ789", 6, "suv")
    
    # Drivers
    driver1 = Driver("Alice", car1, (10, 10))
    driver2 = Driver("Bob", car2, (20, 20))
    drivers = [driver1, driver2]
    
    # Rider
    rider = Rider("Charlie", "Home Street 12")
    
    # Match driver
    matched_driver = find_nearest_driver((12, 12), drivers)
    print("Nearest driver:", matched_driver)
    
    # Create route
    route = Route(start=(12,12), end=(30,30), distance_km=25, estimated_time_min=40, surge_multiplier=1.5)
    
    # Create ride
    ride = Ride(rider, matched_driver, route)
    print(ride)
    
    # Start ride
    ride.start_ride()
    
    # Complete ride with tip
    ride.complete_ride(tip=20)
    
    # Shared ride example
    rider2 = Rider("Dave", "Another Street 5")
    shared_ride = Ride(rider, matched_driver, route, shared_riders=[rider2])
    shared_ride.start_ride()
    shared_ride.complete_ride(tip=10)
    
    # Cancel ride example
    ride_to_cancel = Ride(rider, driver2, route)
    ride_to_cancel.cancel_ride(minutes_before=3)

if __name__ == "__main__":
    demo()
