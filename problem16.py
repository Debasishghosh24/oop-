from datetime import datetime, timedelta
from typing import List, Dict, Optional
import random
import string


class Venue:
    """Represents a venue where events can be held"""
    
    def __init__(self, name: str, location: str, capacity: int, 
                 amenities: List[str], rental_cost: float):
        # Basic venue information
        self.name = name
        self.location = location
        self.capacity = capacity  # Maximum number of people
        self.amenities = amenities  # List of facilities like ["WiFi", "Parking", "AC"]
        self.rental_cost = rental_cost
        self.availability: List[datetime] = []  # List of available dates
    
    def add_available_date(self, date: datetime):
        """Add a date when venue is available"""
        if date not in self.availability:
            self.availability.append(date)
    
    def remove_available_date(self, date: datetime):
        """Remove a date from availability (when booked)"""
        if date in self.availability:
            self.availability.remove(date)
    
    def is_available(self, date: datetime) -> bool:
        """Check if venue is available on a specific date"""
        return date in self.availability
    
    def __repr__(self) -> str:
        return f"Venue({self.name}, Capacity: {self.capacity})"


class Organizer:
    """Represents an event organizer"""
    
    def __init__(self, name: str, company: str):
        self.name = name
        self.company = company
        self.events_organized: List['Event'] = []  # List of events this organizer has created
        self._rating = 0.0  # Rating out of 5
        self._total_ratings = 0  # To calculate average
        self._rating_count = 0
    
    @property
    def rating(self) -> float:
        """Get the organizer's average rating"""
        return self._rating
    
    def add_rating(self, new_rating: float):
        """Add a rating and update the average"""
        if 0 <= new_rating <= 5:
            self._total_ratings += new_rating
            self._rating_count += 1
            self._rating = self._total_ratings / self._rating_count
    
    def add_event(self, event: 'Event'):
        """Add an event to organizer's portfolio"""
        if event not in self.events_organized:
            self.events_organized.append(event)
    
    def __repr__(self) -> str:
        return f"Organizer({self.name}, {self.company}, Rating: {self.rating:.1f})"


class Attendee:
    """Represents a person attending an event"""
    
    def __init__(self, name: str, email: str, ticket_type: str, 
                 registration_date: datetime = None):
        self.name = name
        self.email = email
        # Ticket type can be: "VIP", "regular", or "student"
        self.ticket_type = ticket_type.lower()
        self.registration_date = registration_date or datetime.now()
        self.checked_in = False  # Track if attendee has checked in
    
    def check_in(self):
        """Mark attendee as checked in"""
        self.checked_in = True
    
    def __repr__(self) -> str:
        return f"Attendee({self.name}, {self.ticket_type})"
    
    def __eq__(self, other):
        """Check if two attendees are the same (by email)"""
        if isinstance(other, Attendee):
            return self.email == other.email
        return False
    
    def __hash__(self):
        """Make Attendee hashable so it can be used in sets"""
        return hash(self.email)


class Ticket:
    """Represents a ticket for an event"""
    
    def __init__(self, ticket_id: str, event: 'Event', attendee: Attendee, 
                 seat_number: str, purchase_price: float):
        self.ticket_id = ticket_id
        self.event = event
        self.attendee = attendee
        self.seat_number = seat_number
        self.purchase_price = purchase_price
        self.qr_code = self._generate_qr_code()  # Unique QR code for validation
        self.is_valid = True  # Can be set to False if ticket is cancelled
        self.purchase_date = datetime.now()
    
    def _generate_qr_code(self) -> str:
        """Generate a unique QR code (simulated as random string)"""
        # In real system, this would generate actual QR code
        characters = string.ascii_uppercase + string.digits
        return ''.join(random.choices(characters, k=12))
    
    def cancel(self):
        """Cancel/invalidate the ticket"""
        self.is_valid = False
    
    def validate_qr(self, qr_input: str) -> bool:
        """Validate if the QR code matches and ticket is valid"""
        return self.is_valid and self.qr_code == qr_input
    
    def __repr__(self) -> str:
        return f"Ticket({self.ticket_id}, {self.attendee.name}, ${self.purchase_price:.2f})"


class Event:
    """Represents an event (composition: has-a Venue, has-many Attendees)"""
    
    def __init__(self, event_id: str, title: str, date: datetime, 
                 venue: Venue, organizer: Organizer, max_attendees: int, 
                 ticket_price: float):
        self.event_id = event_id
        self.title = title
        self.date = date
        self.venue = venue  # COMPOSITION: Event HAS-A Venue
        self.organizer = organizer
        self.max_attendees = max_attendees
        self._base_ticket_price = ticket_price
        
        # COMPOSITION: Event HAS-MANY Attendees
        self.attendees: List[Attendee] = []  # Registered attendees
        self.tickets: List[Ticket] = []  # All tickets issued
        self.waitlist: List[Attendee] = []  # Waitlist when event is full
        
        # Pricing tiers for different ticket types
        self.ticket_multipliers = {
            'vip': 2.0,      # VIP tickets cost 2x base price
            'regular': 1.0,  # Regular tickets are base price
            'student': 0.7   # Student tickets are 30% off
        }
        
        # Add event to organizer's portfolio
        self.organizer.add_event(self)
        
        # Remove date from venue availability
        if self.venue.is_available(date):
            self.venue.remove_available_date(date)
    
    def calculate_ticket_price(self, ticket_type: str, 
                               registration_date: datetime = None) -> float:
        """Calculate ticket price based on type and early bird discount"""
        # Get base price for ticket type
        multiplier = self.ticket_multipliers.get(ticket_type.lower(), 1.0)
        price = self._base_ticket_price * multiplier
        
        # Apply early bird discount (20% off if registered 30+ days early)
        reg_date = registration_date or datetime.now()
        days_until_event = (self.date - reg_date).days
        
        if days_until_event >= 30:
            price *= 0.8  # 20% discount for early registration
        
        return price
    
    def is_full(self) -> bool:
        """Check if event has reached maximum capacity"""
        return len(self.attendees) >= self.max_attendees
    
    def register_attendee(self, attendee: Attendee) -> Optional[Ticket]:
        """Register an attendee and issue a ticket"""
        # Check if attendee already registered
        if attendee in self.attendees:
            print(f"{attendee.name} is already registered for {self.title}")
            return None
        
        # If event is full, add to waitlist
        if self.is_full():
            if attendee not in self.waitlist:
                self.waitlist.append(attendee)
                print(f"Event is full. {attendee.name} added to waitlist.")
            return None
        
        # Register the attendee
        self.attendees.append(attendee)
        
        # Calculate price and create ticket
        price = self.calculate_ticket_price(attendee.ticket_type, 
                                           attendee.registration_date)
        
        # Generate ticket ID and seat number
        ticket_id = f"TKT-{self.event_id}-{len(self.tickets)+1:04d}"
        seat_number = f"S-{len(self.tickets)+1:03d}"
        
        # Create and store ticket
        ticket = Ticket(ticket_id, self, attendee, seat_number, price)
        self.tickets.append(ticket)
        
        return ticket
    
    def cancel_registration(self, attendee: Attendee) -> Optional[float]:
        """Cancel an attendee's registration and process refund"""
        # Find the attendee's ticket
        ticket = None
        for t in self.tickets:
            if t.attendee == attendee and t.is_valid:
                ticket = t
                break
        
        if not ticket:
            print(f"No valid ticket found for {attendee.name}")
            return None
        
        # Cancel the ticket
        ticket.cancel()
        
        # Remove from attendees list
        if attendee in self.attendees:
            self.attendees.remove(attendee)
        
        # Calculate refund (full refund if more than 7 days before event)
        days_until_event = (self.date - datetime.now()).days
        if days_until_event > 7:
            refund = ticket.purchase_price  # Full refund
        elif days_until_event > 0:
            refund = ticket.purchase_price * 0.5  # 50% refund
        else:
            refund = 0  # No refund after event date
        
        # Check waitlist to fill the spot
        if self.waitlist:
            next_attendee = self.waitlist.pop(0)
            print(f"Spot available! Registering {next_attendee.name} from waitlist.")
            self.register_attendee(next_attendee)
        
        return refund
    
    def check_in_attendee(self, qr_code: str) -> bool:
        """Check in an attendee using QR code validation"""
        # Find ticket with matching QR code
        for ticket in self.tickets:
            if ticket.validate_qr(qr_code):
                # Check in the attendee
                ticket.attendee.check_in()
                print(f"✓ {ticket.attendee.name} checked in successfully!")
                return True
        
        print("✗ Invalid QR code or ticket")
        return False
    
    def calculate_total_revenue(self) -> float:
        """Calculate total revenue from all valid tickets"""
        return sum(ticket.purchase_price for ticket in self.tickets 
                  if ticket.is_valid)
    
    def __contains__(self, attendee: Attendee) -> bool:
        """Implement __contains__ to check if attendee is registered"""
        # This allows: if attendee in event:
        return attendee in self.attendees
    
    def get_attendance_rate(self) -> float:
        """Calculate percentage of attendees who actually checked in"""
        if not self.attendees:
            return 0.0
        checked_in_count = sum(1 for a in self.attendees if a.checked_in)
        return (checked_in_count / len(self.attendees)) * 100
    
    def get_revenue_by_ticket_type(self) -> Dict[str, float]:
        """Calculate revenue breakdown by ticket type"""
        revenue = {'vip': 0.0, 'regular': 0.0, 'student': 0.0}
        for ticket in self.tickets:
            if ticket.is_valid:
                ticket_type = ticket.attendee.ticket_type
                revenue[ticket_type] += ticket.purchase_price
        return revenue
    
    def get_demographics(self) -> Dict[str, int]:
        """Get demographics breakdown of attendees by ticket type"""
        demographics = {'vip': 0, 'regular': 0, 'student': 0}
        for attendee in self.attendees:
            demographics[attendee.ticket_type] += 1
        return demographics
    
    def __repr__(self) -> str:
        return f"Event({self.title}, {self.date.strftime('%Y-%m-%d')}, {len(self.attendees)}/{self.max_attendees})"


class EventAnalytics:
    """Provides comprehensive analytics for an event"""
    
    def __init__(self, event: Event):
        self.event = event
    
    def generate_report(self) -> str:
        """Generate a comprehensive analytics report"""
        report = []
        report.append("=" * 70)
        report.append(f"EVENT ANALYTICS REPORT: {self.event.title}")
        report.append("=" * 70)
        
        # Basic Information
        report.append(f"\nEvent ID: {self.event.event_id}")
        report.append(f"Date: {self.event.date.strftime('%B %d, %Y at %I:%M %p')}")
        report.append(f"Venue: {self.event.venue.name} ({self.event.venue.location})")
        report.append(f"Organizer: {self.event.organizer.name} - {self.event.organizer.company}")
        
        # Attendance Statistics
        report.append("\n" + "-" * 70)
        report.append("ATTENDANCE STATISTICS")
        report.append("-" * 70)
        report.append(f"Registered Attendees: {len(self.event.attendees)}/{self.event.max_attendees}")
        report.append(f"Capacity Utilization: {(len(self.event.attendees)/self.event.max_attendees)*100:.1f}%")
        report.append(f"Waitlist Count: {len(self.event.waitlist)}")
        report.append(f"Check-in Rate: {self.event.get_attendance_rate():.1f}%")
        
        # Demographics
        report.append("\n" + "-" * 70)
        report.append("ATTENDEE DEMOGRAPHICS")
        report.append("-" * 70)
        demographics = self.event.get_demographics()
        for ticket_type, count in demographics.items():
            percentage = (count / len(self.event.attendees) * 100) if self.event.attendees else 0
            report.append(f"{ticket_type.upper():10s}: {count:3d} attendees ({percentage:.1f}%)")
        
        # Revenue Analysis
        report.append("\n" + "-" * 70)
        report.append("REVENUE ANALYSIS")
        report.append("-" * 70)
        total_revenue = self.event.calculate_total_revenue()
        report.append(f"Total Revenue: ${total_revenue:,.2f}")
        
        revenue_by_type = self.event.get_revenue_by_ticket_type()
        for ticket_type, revenue in revenue_by_type.items():
            percentage = (revenue / total_revenue * 100) if total_revenue > 0 else 0
            report.append(f"{ticket_type.upper():10s}: ${revenue:8,.2f} ({percentage:.1f}%)")
        
        # Venue costs
        report.append(f"\nVenue Rental Cost: ${self.event.venue.rental_cost:,.2f}")
        profit = total_revenue - self.event.venue.rental_cost
        report.append(f"Net Profit: ${profit:,.2f}")
        
        # Ticket Pricing
        report.append("\n" + "-" * 70)
        report.append("TICKET PRICING")
        report.append("-" * 70)
        report.append(f"Base Price: ${self.event._base_ticket_price:.2f}")
        for ticket_type, multiplier in self.event.ticket_multipliers.items():
            price = self.event._base_ticket_price * multiplier
            report.append(f"{ticket_type.upper():10s}: ${price:.2f}")
        report.append(f"Early Bird Discount: 20% off (30+ days in advance)")
        
        report.append("\n" + "=" * 70)
        
        return "\n".join(report)


# =============== DEMONSTRATION ===============

def main():
    """Demonstrate the Event Management System"""
    
    print("=" * 70)
    print("EVENT MANAGEMENT SYSTEM DEMONSTRATION")
    print("=" * 70)
    
    # Create venue
    convention_center = Venue(
        name="Grand Convention Center",
        location="Downtown, New York",
        capacity=200,
        amenities=["WiFi", "Parking", "AC", "Stage", "Sound System"],
        rental_cost=5000.00
    )
    
    # Add available dates
    event_date = datetime(2025, 12, 15, 18, 0)  # Dec 15, 2025 at 6 PM
    convention_center.add_available_date(event_date)
    
    # Create organizer
    organizer = Organizer("Sarah Johnson", "TechEvents Inc.")
    organizer.add_rating(4.5)
    organizer.add_rating(4.8)
    
    # Create event (COMPOSITION: Event has-a Venue)
    tech_conference = Event(
        event_id="EVT001",
        title="Annual Tech Conference 2025",
        date=event_date,
        venue=convention_center,
        organizer=organizer,
        max_attendees=10,  # Small limit for demo
        ticket_price=100.00
    )
    
    print(f"\n✓ Event Created: {tech_conference.title}")
    print(f"  Venue: {tech_conference.venue.name}")
    print(f"  Capacity: {tech_conference.max_attendees} attendees")
    print(f"  Base Ticket Price: ${tech_conference._base_ticket_price:.2f}")
    
    # Create attendees with different registration dates
    print("\n" + "-" * 70)
    print("REGISTERING ATTENDEES")
    print("-" * 70)
    
    # Early bird registration (40 days before event)
    early_date = event_date - timedelta(days=40)
    attendee1 = Attendee("John Smith", "john@email.com", "regular", early_date)
    ticket1 = tech_conference.register_attendee(attendee1)
    if ticket1:
        print(f"✓ {attendee1.name} registered (Early Bird)")
        print(f"  Ticket: {ticket1.ticket_id}, Price: ${ticket1.purchase_price:.2f}")
        print(f"  QR Code: {ticket1.qr_code}")
    
    # VIP registration
    attendee2 = Attendee("Emma Davis", "emma@email.com", "VIP", early_date)
    ticket2 = tech_conference.register_attendee(attendee2)
    if ticket2:
        print(f"\n✓ {attendee2.name} registered (VIP, Early Bird)")
        print(f"  Ticket: {ticket2.ticket_id}, Price: ${ticket2.purchase_price:.2f}")
    
    # Student registration
    attendee3 = Attendee("Alex Chen", "alex@email.com", "student")
    ticket3 = tech_conference.register_attendee(attendee3)
    if ticket3:
        print(f"\n✓ {attendee3.name} registered (Student, Regular Price)")
        print(f"  Ticket: {ticket3.ticket_id}, Price: ${ticket3.purchase_price:.2f}")
    
    # Register more attendees to fill capacity
    attendees = [
        Attendee("Mike Wilson", "mike@email.com", "regular"),
        Attendee("Lisa Brown", "lisa@email.com", "regular"),
        Attendee("Tom Anderson", "tom@email.com", "student"),
        Attendee("Sarah White", "sarah@email.com", "VIP"),
        Attendee("David Lee", "david@email.com", "regular"),
        Attendee("Jennifer Taylor", "jennifer@email.com", "student"),
        Attendee("Robert Martin", "robert@email.com", "regular"),
    ]
    
    for attendee in attendees:
        tech_conference.register_attendee(attendee)
    
    print(f"\n✓ Event Status: {len(tech_conference.attendees)}/{tech_conference.max_attendees} registered")
    
    # Try to register when full (should go to waitlist)
    print("\n" + "-" * 70)
    print("TESTING WAITLIST")
    print("-" * 70)
    waitlist1 = Attendee("Wait Person 1", "wait1@email.com", "regular")
    waitlist2 = Attendee("Wait Person 2", "wait2@email.com", "VIP")
    tech_conference.register_attendee(waitlist1)
    tech_conference.register_attendee(waitlist2)
    print(f"Waitlist: {len(tech_conference.waitlist)} people")
    
    # Test __contains__ method
    print("\n" + "-" * 70)
    print("TESTING __contains__ METHOD")
    print("-" * 70)
    if attendee1 in tech_conference:
        print(f"✓ {attendee1.name} is registered for the event")
    if waitlist1 in tech_conference:
        print(f"✓ {waitlist1.name} is registered")
    else:
        print(f"✗ {waitlist1.name} is NOT registered (on waitlist)")
    
    # Test cancellation and refund
    print("\n" + "-" * 70)
    print("TESTING CANCELLATION & REFUND")
    print("-" * 70)
    refund = tech_conference.cancel_registration(attendee3)
    if refund:
        print(f"✓ {attendee3.name}'s registration cancelled")
        print(f"  Refund Amount: ${refund:.2f}")
    
    # Check-in simulation
    print("\n" + "-" * 70)
    print("CHECK-IN SIMULATION")
    print("-" * 70)
    tech_conference.check_in_attendee(ticket1.qr_code)
    tech_conference.check_in_attendee(ticket2.qr_code)
    tech_conference.check_in_attendee("INVALID123")  # Invalid QR
    
    # Manually check in a few more for demo
    for ticket in tech_conference.tickets[2:6]:
        if ticket.is_valid:
            ticket.attendee.check_in()
    
    # Generate analytics report
    print("\n")
    analytics = EventAnalytics(tech_conference)
    print(analytics.generate_report())
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()