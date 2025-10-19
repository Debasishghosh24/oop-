from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum
import random
import string


class AircraftStatus(Enum):
    """Enum for aircraft operational status"""
    AVAILABLE = "Available"
    IN_FLIGHT = "In Flight"
    MAINTENANCE = "Under Maintenance"
    GROUNDED = "Grounded"


class ClassType(Enum):
    """Enum for passenger class types"""
    ECONOMY = "Economy"
    BUSINESS = "Business"
    FIRST = "First Class"


class FlightStatus(Enum):
    """Enum for flight status"""
    SCHEDULED = "Scheduled"
    BOARDING = "Boarding"
    DEPARTED = "Departed"
    IN_FLIGHT = "In Flight"
    ARRIVED = "Arrived"
    DELAYED = "Delayed"
    CANCELLED = "Cancelled"


class Airport:
    """Represents an airport"""
    
    def __init__(self, airport_code: str, name: str, city: str, 
                 country: str, runways: int, terminals: int):
        self.airport_code = airport_code  # 3-letter code like JFK, LAX
        self.name = name
        self.city = city
        self.country = country
        self.runways = runways
        self.terminals = terminals
    
    def __repr__(self) -> str:
        return f"Airport({self.airport_code}, {self.city}, {self.country})"
    
    def __eq__(self, other):
        """Two airports are equal if they have the same code"""
        if isinstance(other, Airport):
            return self.airport_code == other.airport_code
        return False
    
    def __hash__(self):
        """Make Airport hashable for use in sets and dicts"""
        return hash(self.airport_code)


class Aircraft:
    """Represents an aircraft"""
    
    def __init__(self, aircraft_id: str, model: str, manufacturer: str, 
                 seat_capacity: Dict[ClassType, int], fuel_capacity: float):
        self.aircraft_id = aircraft_id
        self.model = model
        self.manufacturer = manufacturer
        # Seat capacity by class: {ClassType.ECONOMY: 150, ClassType.BUSINESS: 30, ...}
        self.seat_capacity = seat_capacity
        self.fuel_capacity = fuel_capacity
        self._current_status = AircraftStatus.AVAILABLE
        self.assigned_flights: List['Flight'] = []  # Track assigned flights
    
    @property
    def current_status(self) -> AircraftStatus:
        """Property decorator for read-only status"""
        return self._current_status
    
    def update_status(self, new_status: AircraftStatus):
        """Update aircraft status"""
        self._current_status = new_status
    
    def get_total_capacity(self) -> int:
        """Get total seat capacity across all classes"""
        return sum(self.seat_capacity.values())
    
    def is_available_for_flight(self, departure_time: datetime, 
                                arrival_time: datetime) -> bool:
        """Check if aircraft is available for a flight at given time"""
        if self._current_status != AircraftStatus.AVAILABLE:
            return False
        
        # Check for time conflicts with already assigned flights
        for flight in self.assigned_flights:
            # Add buffer time (2 hours before departure and after arrival)
            buffer = timedelta(hours=2)
            flight_start = flight.departure_time - buffer
            flight_end = flight.arrival_time + buffer
            
            # Check if there's a time overlap
            if not (arrival_time < flight_start or departure_time > flight_end):
                return False  # Conflict found
        
        return True
    
    def assign_to_flight(self, flight: 'Flight'):
        """Assign aircraft to a flight"""
        self.assigned_flights.append(flight)
    
    def __repr__(self) -> str:
        return f"Aircraft({self.aircraft_id}, {self.manufacturer} {self.model})"


class Passenger:
    """Represents a passenger"""
    
    def __init__(self, passenger_id: str, name: str, passport_number: str, 
                 baggage_weight: float):
        self.passenger_id = passenger_id
        self.name = name
        self.passport_number = passport_number
        self.seat_number: Optional[str] = None  # Assigned during check-in
        self.baggage_weight = baggage_weight
        self.checked_in = False
        self.boarding_pass: Optional['BoardingPass'] = None
    
    def calculate_baggage_fee(self) -> float:
        """
        Calculate baggage fees
        Free allowance: 15kg
        Extra charge: $10 per kg over the limit
        """
        FREE_ALLOWANCE = 15.0
        RATE_PER_KG = 10.0
        
        if self.baggage_weight <= FREE_ALLOWANCE:
            return 0.0
        
        excess_weight = self.baggage_weight - FREE_ALLOWANCE
        return excess_weight * RATE_PER_KG
    
    def __repr__(self) -> str:
        return f"Passenger({self.name}, Passport: {self.passport_number})"
    
    def __eq__(self, other):
        """Two passengers are equal if they have same passport number"""
        if isinstance(other, Passenger):
            return self.passport_number == other.passport_number
        return False
    
    def __hash__(self):
        return hash(self.passport_number)


class BoardingPass:
    """Represents a boarding pass generated during check-in"""
    
    def __init__(self, booking: 'Booking', seat_number: str, gate: str, 
                 boarding_time: datetime):
        self.booking = booking
        self.seat_number = seat_number
        self.gate = gate
        self.boarding_time = boarding_time
        self.barcode = self._generate_barcode()
        self.issue_time = datetime.now()
    
    def _generate_barcode(self) -> str:
        """Generate a unique barcode for the boarding pass"""
        # Simulate barcode as random alphanumeric string
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    
    def print_boarding_pass(self) -> str:
        """Generate a formatted boarding pass"""
        flight = self.booking.flight
        passenger = self.booking.passenger
        
        bp = []
        bp.append("\n" + "=" * 60)
        bp.append("✈️  BOARDING PASS  ✈️".center(60))
        bp.append("=" * 60)
        bp.append(f"Passenger: {passenger.name.upper()}")
        bp.append(f"Flight: {flight.flight_number}")
        bp.append(f"From: {flight.origin.city} ({flight.origin.airport_code})")
        bp.append(f"To: {flight.destination.city} ({flight.destination.airport_code})")
        bp.append(f"Departure: {flight.departure_time.strftime('%d %b %Y %H:%M')}")
        bp.append(f"Seat: {self.seat_number}")
        bp.append(f"Class: {self.booking.class_type.value}")
        bp.append(f"Gate: {self.gate}")
        bp.append(f"Boarding Time: {self.boarding_time.strftime('%H:%M')}")
        bp.append(f"Barcode: {self.barcode}")
        bp.append("=" * 60)
        
        return "\n".join(bp)
    
    def __repr__(self) -> str:
        return f"BoardingPass({self.booking.booking_id}, Seat: {self.seat_number})"


class Booking:
    """Represents a flight booking"""
    
    # Class variable for generating booking IDs
    _booking_counter = 10000
    
    def __init__(self, passenger: Passenger, flight: 'Flight', 
                 class_type: ClassType, meal_preference: str = "Standard"):
        # Generate unique booking ID
        Booking._booking_counter += 1
        self.booking_id = f"BK{Booking._booking_counter}"
        
        self.passenger = passenger
        self.flight = flight
        self.class_type = class_type
        self.meal_preference = meal_preference
        self.booking_date = datetime.now()
        self.is_confirmed = False
        self.on_waitlist = False
    
    def calculate_total_cost(self) -> float:
        """Calculate total booking cost including baggage fees"""
        # Base fare based on class type
        base_fares = {
            ClassType.ECONOMY: 200.0,
            ClassType.BUSINESS: 600.0,
            ClassType.FIRST: 1200.0
        }
        
        base_fare = base_fares.get(self.class_type, 200.0)
        baggage_fee = self.passenger.calculate_baggage_fee()
        
        return base_fare + baggage_fee
    
    def __repr__(self) -> str:
        return f"Booking({self.booking_id}, {self.passenger.name}, {self.class_type.value})"


class Flight:
    """
    Represents a flight (COMPOSITION: has-a Aircraft, has-many Passengers)
    """
    
    def __init__(self, flight_number: str, airline: str, origin: Airport, 
                 destination: Airport, departure_time: datetime, 
                 arrival_time: datetime, aircraft: Aircraft):
        self.flight_number = flight_number
        self.airline = airline
        self.origin = origin
        self.destination = destination
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        
        # COMPOSITION: Flight HAS-A Aircraft
        self.aircraft = aircraft
        aircraft.assign_to_flight(self)
        
        # COMPOSITION: Flight HAS-MANY Passengers
        self.passengers: List[Passenger] = []
        self.bookings: List[Booking] = []
        self.waitlist: List[Booking] = []
        
        # Track seat allocation by class
        self.available_seats: Dict[ClassType, int] = aircraft.seat_capacity.copy()
        self.allocated_seats: Dict[ClassType, List[str]] = {
            ClassType.ECONOMY: [],
            ClassType.BUSINESS: [],
            ClassType.FIRST: []
        }
        
        # Flight status (read-only via property)
        self._status = FlightStatus.SCHEDULED
        
        # Delay information
        self.delay_minutes = 0
        self.delay_reason = ""
    
    @property
    def status(self) -> FlightStatus:
        """Read-only property for flight status"""
        return self._status
    
    def update_status(self, new_status: FlightStatus):
        """Update flight status"""
        self._status = new_status
        
        # Update aircraft status based on flight status
        if new_status == FlightStatus.DEPARTED:
            self.aircraft.update_status(AircraftStatus.IN_FLIGHT)
        elif new_status == FlightStatus.ARRIVED:
            self.aircraft.update_status(AircraftStatus.AVAILABLE)
    
    def is_seat_available(self, class_type: ClassType) -> bool:
        """Check if seats are available in a specific class"""
        return self.available_seats.get(class_type, 0) > 0
    
    def _generate_seat_number(self, class_type: ClassType) -> str:
        """Generate a seat number for the given class"""
        # Seat numbering convention:
        # First Class: 1A-4F (rows 1-4)
        # Business: 5A-12F (rows 5-12)
        # Economy: 13A-40F (rows 13-40)
        
        row_ranges = {
            ClassType.FIRST: (1, 4),
            ClassType.BUSINESS: (5, 12),
            ClassType.ECONOMY: (13, 40)
        }
        
        row_start, row_end = row_ranges[class_type]
        seats = ['A', 'B', 'C', 'D', 'E', 'F']
        
        # Find an available seat
        for row in range(row_start, row_end + 1):
            for seat in seats:
                seat_num = f"{row}{seat}"
                if seat_num not in self.allocated_seats[class_type]:
                    return seat_num
        
        return None  # No seats available
    
    def book_flight(self, booking: Booking) -> bool:
        """
        Book a flight for a passenger
        Returns True if booking successful, False if added to waitlist
        """
        class_type = booking.class_type
        
        # Check seat availability
        if not self.is_seat_available(class_type):
            # Add to waitlist
            self.waitlist.append(booking)
            booking.on_waitlist = True
            print(f"Flight full. {booking.passenger.name} added to waitlist.")
            return False
        
        # Allocate seat
        seat_number = self._generate_seat_number(class_type)
        if seat_number:
            booking.passenger.seat_number = seat_number
            self.allocated_seats[class_type].append(seat_number)
            self.available_seats[class_type] -= 1
            
            # Confirm booking
            booking.is_confirmed = True
            self.bookings.append(booking)
            self.passengers.append(booking.passenger)
            
            return True
        
        return False
    
    def cancel_booking(self, booking: Booking):
        """Cancel a booking and move someone from waitlist if possible"""
        if booking in self.bookings:
            # Free up the seat
            class_type = booking.class_type
            if booking.passenger.seat_number:
                self.allocated_seats[class_type].remove(booking.passenger.seat_number)
                self.available_seats[class_type] += 1
            
            # Remove booking
            self.bookings.remove(booking)
            self.passengers.remove(booking.passenger)
            
            # Check waitlist for same class
            for wait_booking in self.waitlist[:]:
                if wait_booking.class_type == class_type:
                    self.waitlist.remove(wait_booking)
                    self.book_flight(wait_booking)
                    print(f"✓ {wait_booking.passenger.name} moved from waitlist to confirmed")
                    break
    
    def check_in_passenger(self, passenger: Passenger, gate: str = "A1") -> Optional[BoardingPass]:
        """Check in a passenger and generate boarding pass"""
        # Find the passenger's booking
        booking = None
        for b in self.bookings:
            if b.passenger == passenger:
                booking = b
                break
        
        if not booking:
            print(f"No booking found for {passenger.name}")
            return None
        
        if not booking.is_confirmed:
            print(f"Booking not confirmed for {passenger.name}")
            return None
        
        # Generate boarding pass
        boarding_time = self.departure_time - timedelta(minutes=30)
        boarding_pass = BoardingPass(booking, passenger.seat_number, gate, boarding_time)
        
        passenger.checked_in = True
        passenger.boarding_pass = boarding_pass
        
        return boarding_pass
    
    def announce_delay(self, delay_minutes: int, reason: str):
        """
        Announce a flight delay and notify passengers
        """
        self.delay_minutes = delay_minutes
        self.delay_reason = reason
        self._status = FlightStatus.DELAYED
        
        # Update departure and arrival times
        delay_delta = timedelta(minutes=delay_minutes)
        self.departure_time += delay_delta
        self.arrival_time += delay_delta
        
        # Generate notification
        self._send_delay_notification()
    
    def _send_delay_notification(self):
        """Send delay notification to all passengers"""
        print("\n" + "!" * 70)
        print("⚠️  FLIGHT DELAY NOTIFICATION  ⚠️".center(70))
        print("!" * 70)
        print(f"Flight: {self.flight_number}")
        print(f"Delay: {self.delay_minutes} minutes")
        print(f"Reason: {self.delay_reason}")
        print(f"New Departure: {self.departure_time.strftime('%d %b %Y %H:%M')}")
        print("\nNotifying passengers:")
        for passenger in self.passengers:
            print(f"  📧 {passenger.name} - {passenger.passenger_id}")
        print("!" * 70 + "\n")
    
    def get_occupancy_rate(self) -> float:
        """Calculate occupancy rate percentage"""
        total_capacity = self.aircraft.get_total_capacity()
        total_booked = len(self.passengers)
        if total_capacity == 0:
            return 0.0
        return (total_booked / total_capacity) * 100
    
    def get_flight_duration(self) -> timedelta:
        """Calculate flight duration"""
        return self.arrival_time - self.departure_time
    
    def __repr__(self) -> str:
        return (f"Flight({self.flight_number}, {self.origin.airport_code} → "
                f"{self.destination.airport_code}, {self.status.value})")


class FlightScheduleChecker:
    """Utility class to check for flight schedule conflicts"""
    
    @staticmethod
    def check_aircraft_conflict(aircraft: Aircraft, departure: datetime, 
                               arrival: datetime) -> tuple[bool, Optional[str]]:
        """
        Check if an aircraft has scheduling conflicts
        Returns: (has_conflict, conflict_description)
        """
        if not aircraft.is_available_for_flight(departure, arrival):
            # Find the conflicting flight
            for flight in aircraft.assigned_flights:
                buffer = timedelta(hours=2)
                flight_start = flight.departure_time - buffer
                flight_end = flight.arrival_time + buffer
                
                if not (arrival < flight_start or departure > flight_end):
                    conflict_msg = (
                        f"Conflict with {flight.flight_number} "
                        f"({flight.departure_time.strftime('%H:%M')} - "
                        f"{flight.arrival_time.strftime('%H:%M')})"
                    )
                    return True, conflict_msg
            
            return True, "Aircraft not available (status or unknown conflict)"
        
        return False, None
    
    @staticmethod
    def find_available_aircraft(aircraft_list: List[Aircraft], 
                               departure: datetime, 
                               arrival: datetime) -> List[Aircraft]:
        """Find all aircraft available for a time slot"""
        available = []
        for aircraft in aircraft_list:
            has_conflict, _ = FlightScheduleChecker.check_aircraft_conflict(
                aircraft, departure, arrival
            )
            if not has_conflict:
                available.append(aircraft)
        return available


# =============== DEMONSTRATION ===============

def main():
    """Demonstrate the Airport Flight Management System"""
    
    print("=" * 70)
    print("AIRPORT FLIGHT MANAGEMENT SYSTEM")
    print("=" * 70)
    
    # Create airports
    jfk = Airport("JFK", "John F. Kennedy International", "New York", "USA", 4, 6)
    lax = Airport("LAX", "Los Angeles International", "Los Angeles", "USA", 4, 9)
    lhr = Airport("LHR", "London Heathrow", "London", "UK", 2, 5)
    
    print(f"\n✓ Airports Created:")
    print(f"  {jfk}")
    print(f"  {lax}")
    print(f"  {lhr}")
    
    # Create aircraft with seat capacity by class
    aircraft1 = Aircraft(
        aircraft_id="N12345",
        model="Boeing 777",
        manufacturer="Boeing",
        seat_capacity={
            ClassType.FIRST: 8,
            ClassType.BUSINESS: 42,
            ClassType.ECONOMY: 200
        },
        fuel_capacity=145000
    )
    
    aircraft2 = Aircraft(
        aircraft_id="N67890",
        model="Airbus A320",
        manufacturer="Airbus",
        seat_capacity={
            ClassType.FIRST: 0,
            ClassType.BUSINESS: 20,
            ClassType.ECONOMY: 130
        },
        fuel_capacity=24000
    )
    
    print(f"\n✓ Aircraft Created:")
    print(f"  {aircraft1} - Capacity: {aircraft1.get_total_capacity()} seats")
    print(f"  {aircraft2} - Capacity: {aircraft2.get_total_capacity()} seats")
    
    # Create flights (COMPOSITION: Flight HAS-A Aircraft)
    departure1 = datetime(2025, 11, 15, 10, 0)  # 10:00 AM
    arrival1 = departure1 + timedelta(hours=5, minutes=30)
    
    flight1 = Flight(
        flight_number="AA100",
        airline="American Airlines",
        origin=jfk,
        destination=lax,
        departure_time=departure1,
        arrival_time=arrival1,
        aircraft=aircraft1
    )
    
    print(f"\n✓ Flight Created: {flight1}")
    print(f"  Duration: {flight1.get_flight_duration()}")
    print(f"  Aircraft: {flight1.aircraft}")
    print(f"  Status: {flight1.status.value} (Read-only property)")
    
    # Create passengers
    passenger1 = Passenger("P001", "John Smith", "US123456", 20.0)
    passenger2 = Passenger("P002", "Jane Doe", "US789012", 12.0)
    passenger3 = Passenger("P003", "Bob Johnson", "US345678", 25.0)
    
    print(f"\n✓ Passengers Created:")
    for p in [passenger1, passenger2, passenger3]:
        baggage_fee = p.calculate_baggage_fee()
        print(f"  {p.name}: Baggage {p.baggage_weight}kg, Fee: ${baggage_fee:.2f}")
    
    # Create bookings and book flights
    print("\n" + "=" * 70)
    print("BOOKING SYSTEM")
    print("=" * 70)
    
    booking1 = Booking(passenger1, flight1, ClassType.BUSINESS, "Vegetarian")
    success1 = flight1.book_flight(booking1)
    if success1:
        print(f"✓ Booking confirmed: {booking1.booking_id}")
        print(f"  Seat: {passenger1.seat_number}")
        print(f"  Total Cost: ${booking1.calculate_total_cost():.2f}")
    
    booking2 = Booking(passenger2, flight1, ClassType.ECONOMY, "Standard")
    success2 = flight1.book_flight(booking2)
    if success2:
        print(f"\n✓ Booking confirmed: {booking2.booking_id}")
        print(f"  Seat: {passenger2.seat_number}")
        print(f"  Total Cost: ${booking2.calculate_total_cost():.2f}")
    
    booking3 = Booking(passenger3, flight1, ClassType.FIRST, "Kosher")
    success3 = flight1.book_flight(booking3)
    if success3:
        print(f"\n✓ Booking confirmed: {booking3.booking_id}")
        print(f"  Seat: {passenger3.seat_number}")
        print(f"  Total Cost: ${booking3.calculate_total_cost():.2f}")
    
    # Check-in and boarding pass generation
    print("\n" + "=" * 70)
    print("CHECK-IN SYSTEM")
    print("=" * 70)
    
    boarding_pass1 = flight1.check_in_passenger(passenger1, "B12")
    if boarding_pass1:
        print(boarding_pass1.print_boarding_pass())
    
    boarding_pass2 = flight1.check_in_passenger(passenger2, "B12")
    if boarding_pass2:
        print(boarding_pass2.print_boarding_pass())
    
    # Flight status updates
    print("\n" + "=" * 70)
    print("FLIGHT STATUS UPDATES")
    print("=" * 70)
    
    print(f"Current Status: {flight1.status.value}")
    
    flight1.update_status(FlightStatus.BOARDING)
    print(f"Updated Status: {flight1.status.value}")
    print(f"Aircraft Status: {flight1.aircraft.current_status.value}")
    
    # Delay notification
    print("\n" + "=" * 70)
    print("DELAY NOTIFICATION SYSTEM")
    print("=" * 70)
    
    flight1.announce_delay(45, "Weather conditions at destination")
    
    # Waitlist demonstration
    print("\n" + "=" * 70)
    print("WAITLIST SYSTEM")
    print("=" * 70)
    
    # Create a small aircraft for waitlist demo
    small_aircraft = Aircraft(
        "N11111",
        "Cessna Citation",
        "Cessna",
        {ClassType.ECONOMY: 2, ClassType.BUSINESS: 0, ClassType.FIRST: 0},
        5000
    )
    
    departure2 = datetime(2025, 11, 16, 14, 0)
    arrival2 = departure2 + timedelta(hours=2)
    
    small_flight = Flight("UA200", "United Airlines", lax, jfk, 
                         departure2, arrival2, small_aircraft)
    
    # Try to book 4 passengers on 2-seat flight
    passengers = [
        Passenger(f"P{100+i}", f"Person {i}", f"PASS{i}", 15.0) 
        for i in range(4)
    ]
    
    for i, passenger in enumerate(passengers):
        booking = Booking(passenger, small_flight, ClassType.ECONOMY)
        success = small_flight.book_flight(booking)
        if success:
            print(f"✓ Passenger {i+1} booked successfully")
        else:
            print(f"✗ Passenger {i+1} added to waitlist")
    
    print(f"\nWaitlist size: {len(small_flight.waitlist)}")
    
    # Cancel a booking to demonstrate waitlist processing
    print("\n--- Cancelling first booking ---")
    small_flight.cancel_booking(small_flight.bookings[0])
    print(f"Waitlist size now: {len(small_flight.waitlist)}")
    
    # Schedule conflict checker
    print("\n" + "=" * 70)
    print("FLIGHT SCHEDULE CONFLICT CHECKER")
    print("=" * 70)
    
    # Try to schedule another flight with same aircraft (should conflict)
    departure3 = departure1 + timedelta(hours=2)  # Only 2 hours after first flight
    arrival3 = departure3 + timedelta(hours=5)
    
    has_conflict, conflict_msg = FlightScheduleChecker.check_aircraft_conflict(
        aircraft1, departure3, arrival3
    )
    
    if has_conflict:
        print(f"✗ Conflict detected: {conflict_msg}")
    else:
        print("✓ No conflicts - aircraft available")
    
    # Find available aircraft
    all_aircraft = [aircraft1, aircraft2, small_aircraft]
    available = FlightScheduleChecker.find_available_aircraft(
        all_aircraft, departure3, arrival3
    )
    print(f"\nAvailable aircraft for time slot: {len(available)}")
    for ac in available:
        print(f"  ✓ {ac}")
    
    # Flight statistics
    print("\n" + "=" * 70)
    print("FLIGHT STATISTICS")
    print("=" * 70)
    print(f"Flight: {flight1.flight_number}")
    print(f"Total Passengers: {len(flight1.passengers)}")
    print(f"Occupancy Rate: {flight1.get_occupancy_rate():.1f}%")
    print(f"Checked In: {sum(1 for p in flight1.passengers if p.checked_in)}")
    print(f"\nSeat Availability:")
    for class_type, available in flight1.available_seats.items():
        total = flight1.aircraft.seat_capacity[class_type]
        booked = total - available
        print(f"  {class_type.value}: {booked}/{total} booked")
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()