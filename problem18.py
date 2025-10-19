from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum
from abc import ABC, abstractmethod


class PropertyStatus(Enum):
    """Enum for property status"""
    AVAILABLE = "Available"
    RENTED = "Rented"
    MAINTENANCE = "Under Maintenance"
    SOLD = "Sold"


class MaintenanceStatus(Enum):
    """Enum for maintenance request status"""
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class Priority(Enum):
    """Enum for maintenance priority"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    URGENT = "Urgent"


class Owner:
    """Represents a property owner"""
    
    def __init__(self, name: str, contact: str, tax_id: str):
        self.name = name
        self.contact = contact
        self.tax_id = tax_id
        self.properties_owned: List['Property'] = []  # List of properties
    
    def add_property(self, property: 'Property'):
        """Add a property to owner's portfolio"""
        if property not in self.properties_owned:
            self.properties_owned.append(property)
    
    def calculate_monthly_income(self) -> float:
        """Calculate total monthly rental income from all properties"""
        total_income = 0.0
        for prop in self.properties_owned:
            # Only count income from rented properties
            if prop.status == PropertyStatus.RENTED and prop.tenant:
                total_income += prop.tenant.rent_amount
        return total_income
    
    def get_property_count(self) -> int:
        """Get total number of properties owned"""
        return len(self.properties_owned)
    
    def __repr__(self) -> str:
        return f"Owner({self.name}, {self.get_property_count()} properties)"


class Tenant:
    """Represents a tenant renting a property"""
    
    def __init__(self, name: str, lease_start_date: datetime, 
                 lease_end_date: datetime, rent_amount: float, deposit: float):
        self.name = name
        self.lease_start_date = lease_start_date
        self.lease_end_date = lease_end_date
        self.rent_amount = rent_amount
        self.deposit = deposit
        # Track rent payments: {month: (paid_date, amount)}
        self.rent_payments: Dict[str, tuple] = {}
        self.late_fees_owed = 0.0
    
    def record_payment(self, month: str, payment_date: datetime, amount: float):
        """Record a rent payment"""
        self.rent_payments[month] = (payment_date, amount)
        
        # Calculate late fee if payment is late (after 5th of the month)
        payment_day = payment_date.day
        if payment_day > 5:
            days_late = payment_day - 5
            late_fee = days_late * 10  # $10 per day late
            self.late_fees_owed += late_fee
    
    def get_outstanding_balance(self) -> float:
        """Get total outstanding rent and late fees"""
        return self.late_fees_owed
    
    def is_lease_active(self) -> bool:
        """Check if lease is currently active"""
        now = datetime.now()
        return self.lease_start_date <= now <= self.lease_end_date
    
    def days_until_lease_end(self) -> int:
        """Get number of days until lease ends"""
        if self.is_lease_active():
            delta = self.lease_end_date - datetime.now()
            return delta.days
        return 0
    
    def __repr__(self) -> str:
        return f"Tenant({self.name}, Rent: ${self.rent_amount}/month)"


class MaintenanceRequest:
    """Represents a maintenance request for a property"""
    
    # Class variable to generate unique IDs
    _request_counter = 1000
    
    def __init__(self, property: 'Property', issue_description: str, 
                 priority: Priority, assigned_to: Optional[str] = None):
        # Generate unique request ID
        MaintenanceRequest._request_counter += 1
        self.request_id = f"MNT-{MaintenanceRequest._request_counter}"
        
        self.property = property
        self.issue_description = issue_description
        self.status = MaintenanceStatus.PENDING
        self.priority = priority
        self.assigned_to = assigned_to
        self.created_date = datetime.now()
        self.completed_date: Optional[datetime] = None
        self.notes: List[str] = []
    
    def update_status(self, new_status: MaintenanceStatus, note: str = ""):
        """Update the status of the maintenance request"""
        self.status = new_status
        if note:
            self.notes.append(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {note}")
        
        # If completed, record completion date
        if new_status == MaintenanceStatus.COMPLETED:
            self.completed_date = datetime.now()
    
    def assign_to(self, technician: str):
        """Assign the request to a technician"""
        self.assigned_to = technician
        self.update_status(MaintenanceStatus.IN_PROGRESS, 
                          f"Assigned to {technician}")
    
    def get_age_days(self) -> int:
        """Get how many days old this request is"""
        delta = datetime.now() - self.created_date
        return delta.days
    
    def __repr__(self) -> str:
        return f"MaintenanceRequest({self.request_id}, {self.priority.value}, {self.status.value})"


class Property(ABC):
    """
    Abstract base class for all property types
    ABC = Abstract Base Class - cannot be instantiated directly
    """
    
    # Class variable to store all properties for market analysis
    _all_properties: List['Property'] = []
    
    def __init__(self, property_id: str, address: str, owner: Owner, 
                 area_sqft: float, price: float):
        self.property_id = property_id
        self.address = address
        self.owner = owner
        self.area_sqft = area_sqft
        self.price = price
        self.status = PropertyStatus.AVAILABLE
        self.tenant: Optional[Tenant] = None
        self.maintenance_requests: List[MaintenanceRequest] = []
        
        # Add to owner's properties
        owner.add_property(self)
        
        # Add to class-level list for market analysis
        Property._all_properties.append(self)
    
    @abstractmethod
    def calculate_valuation(self) -> float:
        """
        Abstract method - must be implemented by all subclasses
        Each property type has different valuation logic
        """
        pass
    
    def assign_tenant(self, tenant: Tenant):
        """Assign a tenant to the property"""
        if self.status == PropertyStatus.AVAILABLE:
            self.tenant = tenant
            self.status = PropertyStatus.RENTED
        else:
            raise ValueError(f"Property {self.property_id} is not available")
    
    def remove_tenant(self):
        """Remove tenant when lease ends"""
        self.tenant = None
        self.status = PropertyStatus.AVAILABLE
    
    def create_maintenance_request(self, issue: str, priority: Priority) -> MaintenanceRequest:
        """Create a new maintenance request"""
        request = MaintenanceRequest(self, issue, priority)
        self.maintenance_requests.append(request)
        return request
    
    def get_pending_maintenance(self) -> List[MaintenanceRequest]:
        """Get all pending maintenance requests"""
        return [req for req in self.maintenance_requests 
                if req.status == MaintenanceStatus.PENDING]
    
    @classmethod
    def get_average_price_by_area(cls, location_keyword: str) -> float:
        """
        Class method for market analysis
        Calculate average price for properties in a specific area
        """
        matching_properties = [
            prop for prop in cls._all_properties 
            if location_keyword.lower() in prop.address.lower()
        ]
        
        if not matching_properties:
            return 0.0
        
        total_price = sum(prop.price for prop in matching_properties)
        return total_price / len(matching_properties)
    
    @classmethod
    def get_market_analysis(cls) -> Dict[str, any]:
        """Get comprehensive market analysis"""
        if not cls._all_properties:
            return {"message": "No properties in database"}
        
        total_properties = len(cls._all_properties)
        total_value = sum(prop.price for prop in cls._all_properties)
        avg_price = total_value / total_properties
        
        # Count by type
        property_types = {}
        for prop in cls._all_properties:
            prop_type = type(prop).__name__
            property_types[prop_type] = property_types.get(prop_type, 0) + 1
        
        # Count by status
        status_count = {}
        for prop in cls._all_properties:
            status = prop.status.value
            status_count[status] = status_count.get(status, 0) + 1
        
        return {
            "total_properties": total_properties,
            "total_market_value": total_value,
            "average_price": avg_price,
            "property_types": property_types,
            "status_distribution": status_count
        }
    
    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.property_id}, ${self.price:,.2f})"


class Apartment(Property):
    """Apartment - inherits from Property"""
    
    def __init__(self, property_id: str, address: str, owner: Owner, 
                 area_sqft: float, price: float, floor_number: int, 
                 building_name: str, parking_slots: int, maintenance_fee: float):
        # Call parent class constructor
        super().__init__(property_id, address, owner, area_sqft, price)
        
        # Apartment-specific attributes
        self.floor_number = floor_number
        self.building_name = building_name
        self.parking_slots = parking_slots
        self.maintenance_fee = maintenance_fee
    
    def calculate_valuation(self) -> float:
        """Calculate apartment valuation based on various factors"""
        base_value = self.price
        
        # Location factor (extract city from address)
        location_multiplier = 1.0
        if "downtown" in self.address.lower() or "city center" in self.address.lower():
            location_multiplier = 1.3
        elif "suburb" in self.address.lower():
            location_multiplier = 1.1
        
        # Floor factor (higher floors are more valuable)
        floor_factor = 1.0 + (self.floor_number * 0.02)  # 2% per floor
        
        # Parking factor
        parking_factor = 1.0 + (self.parking_slots * 0.05)  # 5% per parking slot
        
        # Area factor
        area_factor = self.area_sqft / 1000  # Normalize by 1000 sqft
        
        valuation = base_value * location_multiplier * floor_factor * parking_factor
        
        return valuation
    
    def __repr__(self) -> str:
        return f"Apartment({self.building_name}, Floor {self.floor_number}, ${self.price:,.2f})"


class Villa(Property):
    """Villa - inherits from Property"""
    
    def __init__(self, property_id: str, address: str, owner: Owner, 
                 area_sqft: float, price: float, plot_area: float, 
                 number_of_floors: int, has_garden: bool, has_swimming_pool: bool):
        super().__init__(property_id, address, owner, area_sqft, price)
        
        # Villa-specific attributes
        self.plot_area = plot_area
        self.number_of_floors = number_of_floors
        self.has_garden = has_garden
        self.has_swimming_pool = has_swimming_pool
    
    def calculate_valuation(self) -> float:
        """Calculate villa valuation based on amenities and size"""
        base_value = self.price
        
        # Location factor
        location_multiplier = 1.0
        if "gated" in self.address.lower() or "estate" in self.address.lower():
            location_multiplier = 1.4
        
        # Plot area factor (larger land is more valuable)
        plot_factor = 1.0 + (self.plot_area / 5000 * 0.1)  # 10% per 5000 sqft
        
        # Amenity factors
        amenity_factor = 1.0
        if self.has_garden:
            amenity_factor += 0.15  # 15% for garden
        if self.has_swimming_pool:
            amenity_factor += 0.25  # 25% for pool
        
        # Multi-floor factor
        floor_factor = 1.0 + (self.number_of_floors - 1) * 0.1  # 10% per extra floor
        
        valuation = base_value * location_multiplier * plot_factor * amenity_factor * floor_factor
        
        return valuation
    
    def __repr__(self) -> str:
        return f"Villa({self.number_of_floors}-floor, ${self.price:,.2f})"


class CommercialSpace(Property):
    """Commercial property - inherits from Property"""
    
    def __init__(self, property_id: str, address: str, owner: Owner, 
                 area_sqft: float, price: float, business_type_allowed: str, 
                 parking_capacity: int, floor_load_capacity: float):
        super().__init__(property_id, address, owner, area_sqft, price)
        
        # Commercial-specific attributes
        self.business_type_allowed = business_type_allowed
        self.parking_capacity = parking_capacity
        self.floor_load_capacity = floor_load_capacity  # Weight capacity in kg/sqft
    
    def calculate_valuation(self) -> float:
        """Calculate commercial space valuation"""
        base_value = self.price
        
        # Location is critical for commercial
        location_multiplier = 1.0
        if "main street" in self.address.lower() or "plaza" in self.address.lower():
            location_multiplier = 1.5
        elif "mall" in self.address.lower():
            location_multiplier = 1.4
        
        # Business type factor
        business_factor = 1.0
        if "restaurant" in self.business_type_allowed.lower():
            business_factor = 1.2
        elif "retail" in self.business_type_allowed.lower():
            business_factor = 1.3
        
        # Parking is crucial for commercial
        parking_factor = 1.0 + (self.parking_capacity / 50 * 0.1)  # 10% per 50 spots
        
        # Area factor
        area_factor = 1.0 + (self.area_sqft / 10000 * 0.2)  # 20% per 10,000 sqft
        
        valuation = base_value * location_multiplier * business_factor * parking_factor * area_factor
        
        return valuation
    
    def __repr__(self) -> str:
        return f"CommercialSpace({self.business_type_allowed}, ${self.price:,.2f})"


class Land(Property):
    """Land property - inherits from Property"""
    
    def __init__(self, property_id: str, address: str, owner: Owner, 
                 area_sqft: float, price: float, zoning_type: str, road_access: bool):
        super().__init__(property_id, address, owner, area_sqft, price)
        
        # Land-specific attributes
        self.zoning_type = zoning_type  # residential/commercial/agricultural
        self.road_access = road_access
    
    def calculate_valuation(self) -> float:
        """Calculate land valuation based on zoning and access"""
        base_value = self.price
        
        # Zoning factor (commercial is most valuable)
        zoning_multiplier = 1.0
        if "commercial" in self.zoning_type.lower():
            zoning_multiplier = 1.6
        elif "residential" in self.zoning_type.lower():
            zoning_multiplier = 1.3
        elif "agricultural" in self.zoning_type.lower():
            zoning_multiplier = 0.8
        
        # Road access is critical
        access_multiplier = 1.3 if self.road_access else 0.7
        
        # Area factor (larger land needs adjustment)
        area_factor = 1.0 + (self.area_sqft / 50000 * 0.15)  # 15% per 50,000 sqft
        
        valuation = base_value * zoning_multiplier * access_multiplier * area_factor
        
        return valuation
    
    def __repr__(self) -> str:
        return f"Land({self.zoning_type}, {self.area_sqft} sqft, ${self.price:,.2f})"


class PropertySearchEngine:
    """Search and filter properties"""
    
    def __init__(self, properties: List[Property]):
        self.properties = properties
    
    def search(self, price_min: Optional[float] = None, 
               price_max: Optional[float] = None,
               location: Optional[str] = None,
               property_type: Optional[type] = None,
               status: Optional[PropertyStatus] = None) -> List[Property]:
        """
        Search properties with multiple filters
        """
        results = self.properties
        
        # Filter by price range
        if price_min is not None:
            results = [p for p in results if p.price >= price_min]
        
        if price_max is not None:
            results = [p for p in results if p.price <= price_max]
        
        # Filter by location
        if location:
            results = [p for p in results 
                      if location.lower() in p.address.lower()]
        
        # Filter by property type
        if property_type:
            results = [p for p in results if isinstance(p, property_type)]
        
        # Filter by status
        if status:
            results = [p for p in results if p.status == status]
        
        return results
    
    def get_search_summary(self, results: List[Property]) -> str:
        """Generate a summary of search results"""
        if not results:
            return "No properties found matching the criteria"
        
        summary = []
        summary.append(f"\nFound {len(results)} properties:\n")
        summary.append("-" * 70)
        
        for prop in results:
            summary.append(f"ID: {prop.property_id}")
            summary.append(f"Type: {type(prop).__name__}")
            summary.append(f"Address: {prop.address}")
            summary.append(f"Price: ${prop.price:,.2f}")
            summary.append(f"Area: {prop.area_sqft} sqft")
            summary.append(f"Status: {prop.status.value}")
            summary.append(f"Valuation: ${prop.calculate_valuation():,.2f}")
            summary.append("-" * 70)
        
        return "\n".join(summary)


# =============== DEMONSTRATION ===============

def main():
    """Demonstrate the Real Estate Property Management System"""
    
    print("=" * 70)
    print("REAL ESTATE PROPERTY MANAGEMENT SYSTEM")
    print("=" * 70)
    
    # Create owners
    owner1 = Owner("John Smith", "555-1234", "TAX-001")
    owner2 = Owner("Sarah Johnson", "555-5678", "TAX-002")
    
    print(f"\n✓ Owners Created: {owner1.name}, {owner2.name}")
    
    # Create properties using INHERITANCE
    print("\n" + "=" * 70)
    print("CREATING PROPERTIES (DEMONSTRATING INHERITANCE)")
    print("=" * 70)
    
    # Apartment
    apt1 = Apartment(
        property_id="APT001",
        address="123 Downtown Street, New York",
        owner=owner1,
        area_sqft=1200,
        price=500000,
        floor_number=15,
        building_name="Skyline Towers",
        parking_slots=2,
        maintenance_fee=300
    )
    print(f"✓ Created: {apt1}")
    
    # Villa
    villa1 = Villa(
        property_id="VIL001",
        address="456 Gated Estate Road, Beverly Hills",
        owner=owner1,
        area_sqft=4500,
        price=2500000,
        plot_area=8000,
        number_of_floors=2,
        has_garden=True,
        has_swimming_pool=True
    )
    print(f"✓ Created: {villa1}")
    
    # Commercial Space
    commercial1 = CommercialSpace(
        property_id="COM001",
        address="789 Main Street Plaza, Manhattan",
        owner=owner2,
        area_sqft=3000,
        price=1200000,
        business_type_allowed="Retail/Restaurant",
        parking_capacity=50,
        floor_load_capacity=500
    )
    print(f"✓ Created: {commercial1}")
    
    # Land
    land1 = Land(
        property_id="LND001",
        address="1000 Highway 101, California",
        owner=owner2,
        area_sqft=100000,
        price=800000,
        zoning_type="Commercial",
        road_access=True
    )
    print(f"✓ Created: {land1}")
    
    # Create more properties for search demo
    apt2 = Apartment("APT002", "200 Suburb Lane, Queens", owner1, 900, 350000, 
                     5, "Green Valley", 1, 250)
    villa2 = Villa("VIL002", "500 Beach Road, Miami", owner2, 3500, 1800000, 
                   6000, 2, True, False)
    
    # Property Valuation
    print("\n" + "=" * 70)
    print("PROPERTY VALUATION")
    print("=" * 70)
    properties = [apt1, villa1, commercial1, land1]
    for prop in properties:
        print(f"\n{type(prop).__name__}: {prop.property_id}")
        print(f"  Base Price: ${prop.price:,.2f}")
        print(f"  Calculated Valuation: ${prop.calculate_valuation():,.2f}")
        increase = ((prop.calculate_valuation() - prop.price) / prop.price) * 100
        print(f"  Value Increase: {increase:.1f}%")
    
    # Tenant Management
    print("\n" + "=" * 70)
    print("TENANT MANAGEMENT")
    print("=" * 70)
    
    # Create tenant
    lease_start = datetime.now()
    lease_end = lease_start + timedelta(days=365)  # 1 year lease
    tenant1 = Tenant("Alice Brown", lease_start, lease_end, 2500, 5000)
    
    print(f"✓ Tenant Created: {tenant1.name}")
    print(f"  Rent: ${tenant1.rent_amount}/month")
    print(f"  Deposit: ${tenant1.deposit}")
    print(f"  Lease Period: {(lease_end - lease_start).days} days")
    
    # Assign tenant to apartment
    apt1.assign_tenant(tenant1)
    print(f"\n✓ {tenant1.name} assigned to {apt1.property_id}")
    print(f"  Property Status: {apt1.status.value}")
    
    # Record rent payments
    print("\n" + "-" * 70)
    print("RENT PAYMENT TRACKING")
    print("-" * 70)
    
    # On-time payment
    tenant1.record_payment("2025-01", datetime(2025, 1, 3), 2500)
    print("✓ January payment recorded (On time - Day 3)")
    
    # Late payment
    tenant1.record_payment("2025-02", datetime(2025, 2, 12), 2500)
    print("✓ February payment recorded (Late - Day 12)")
    print(f"  Late fees incurred: ${tenant1.late_fees_owed:.2f}")
    
    # Calculate owner's monthly income
    print("\n" + "=" * 70)
    print("OWNER RENTAL INCOME")
    print("=" * 70)
    print(f"{owner1.name}:")
    print(f"  Properties Owned: {owner1.get_property_count()}")
    print(f"  Monthly Rental Income: ${owner1.calculate_monthly_income():,.2f}")
    
    # Maintenance Tracking
    print("\n" + "=" * 70)
    print("MAINTENANCE TRACKING")
    print("=" * 70)
    
    # Create maintenance requests
    req1 = apt1.create_maintenance_request(
        "Air conditioning not working",
        Priority.HIGH
    )
    print(f"✓ Created: {req1.request_id}")
    print(f"  Issue: {req1.issue_description}")
    print(f"  Priority: {req1.priority.value}")
    print(f"  Status: {req1.status.value}")
    
    # Assign and update
    req1.assign_to("Mike the Technician")
    print(f"\n✓ Assigned to: {req1.assigned_to}")
    print(f"  Status: {req1.status.value}")
    
    req1.update_status(MaintenanceStatus.COMPLETED, "AC unit repaired")
    print(f"\n✓ Status Updated: {req1.status.value}")
    print(f"  Notes: {req1.notes}")
    
    # Create more requests for demo
    req2 = villa1.create_maintenance_request(
        "Pool cleaning required",
        Priority.MEDIUM
    )
    req3 = commercial1.create_maintenance_request(
        "Parking lot lights not working",
        Priority.URGENT
    )
    
    # Property Search
    print("\n" + "=" * 70)
    print("PROPERTY SEARCH ENGINE")
    print("=" * 70)
    
    all_properties = Property._all_properties
    search_engine = PropertySearchEngine(all_properties)
    
    # Search 1: Properties under $1M
    print("\nSearch 1: Properties under $1,000,000")
    results = search_engine.search(price_max=1000000)
    print(search_engine.get_search_summary(results))
    
    # Search 2: Available apartments
    print("\nSearch 2: Available Apartments")
    results = search_engine.search(property_type=Apartment, 
                                   status=PropertyStatus.AVAILABLE)
    print(f"Found {len(results)} available apartments")
    
    # Search 3: Properties in specific location
    print("\nSearch 3: Properties in New York")
    results = search_engine.search(location="New York")
    print(f"Found {len(results)} properties in New York")
    
    # Market Analysis (Class Method)
    print("\n" + "=" * 70)
    print("MARKET ANALYSIS (CLASS METHOD)")
    print("=" * 70)
    
    analysis = Property.get_market_analysis()
    print(f"Total Properties in Database: {analysis['total_properties']}")
    print(f"Total Market Value: ${analysis['total_market_value']:,.2f}")
    print(f"Average Property Price: ${analysis['average_price']:,.2f}")
    
    print("\nProperty Types:")
    for prop_type, count in analysis['property_types'].items():
        print(f"  {prop_type}: {count}")
    
    print("\nStatus Distribution:")
    for status, count in analysis['status_distribution'].items():
        print(f"  {status}: {count}")
    
    # Average price by area
    print("\n" + "-" * 70)
    print("AVERAGE PRICES BY AREA")
    print("-" * 70)
    avg_ny = Property.get_average_price_by_area("New York")
    print(f"Average price in New York: ${avg_ny:,.2f}")
    
    avg_miami = Property.get_average_price_by_area("Miami")
    print(f"Average price in Miami: ${avg_miami:,.2f}")
    
    avg_california = Property.get_average_price_by_area("California")
    print(f"Average price in California: ${avg_california:,.2f}")
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()