from datetime import datetime, timedelta
from enum import Enum
from typing import List

# ============ ENUMS FOR STATUS ============
class AppointmentStatus(Enum):
    """Possible appointment statuses"""
    SCHEDULED = "Scheduled"        # Appointment is booked
    COMPLETED = "Completed"        # Doctor visited patient
    CANCELLED = "Cancelled"        # Appointment was cancelled
    NO_SHOW = "No Show"            # Patient didn't come

class PaymentStatus(Enum):
    """Possible payment statuses"""
    PENDING = "Pending"            # Not paid yet
    PAID = "Paid"                  # Fully paid
    PARTIALLY_PAID = "Partially Paid"  # Part paid
    COVERED = "Insurance Covered"  # Insurance paid

class InsuranceType(Enum):
    """Types of insurance coverage"""
    BASIC = 50          # 50% coverage
    STANDARD = 75       # 75% coverage
    PREMIUM = 90        # 90% coverage
    NONE = 0            # No insurance


# ============ PERSON CLASS (Base Class) ============
class Person:
    """Base class for Doctor and Patient"""
    
    def __init__(self, name, age, contact, address):
        # Person's full name
        self.name = name
        # Person's age in years
        self.age = age
        # Phone number or email
        self.contact = contact
        # Street address
        self.address = address
    
    def __str__(self):
        """Display person information"""
        return f"Name: {self.name} | Age: {self.age} | Contact: {self.contact}"
    
    def __repr__(self):
        """Developer-friendly representation"""
        return f"{self.__class__.__name__}(name='{self.name}', age={self.age})"


# ============ DOCTOR CLASS (Inherits Person) ============
class Doctor(Person):
    """Doctor who treats patients"""
    
    # Class variable: tracks all doctors globally
    all_doctors = []
    # Class variable: total revenue from all doctors
    total_revenue = 0
    
    def __init__(self, doctor_id, name, age, contact, address, specialization, consultation_fee):
        # Call parent constructor to initialize Person attributes
        super().__init__(name, age, contact, address)
        # Unique doctor identifier
        self.doctor_id = doctor_id
        # Medical specialization (Cardiology, Surgery, etc.)
        self.specialization = specialization
        # Consultation fee in dollars
        self.consultation_fee = consultation_fee
        # Available time slots (list of datetime objects)
        self.available_slots = []
        # Appointments scheduled for this doctor (Composition)
        self.appointments = []
        
        # Add this doctor to class list
        Doctor.all_doctors.append(self)
        
        print(f"✅ Doctor {name} registered (ID: {doctor_id})")
    
    def add_available_slots(self, date, start_time, end_time, interval_minutes=30):
        """Create available time slots"""
        # Parse date string (format: "2025-12-15")
        slot_date = datetime.strptime(date, "%Y-%m-%d")
        # Parse start time (format: "09:00")
        start = datetime.strptime(start_time, "%H:%M")
        # Parse end time (format: "17:00")
        end = datetime.strptime(end_time, "%H:%M")
        
        # Start from beginning of day with start time
        current = slot_date.replace(hour=start.hour, minute=start.minute)
        # End at end of day with end time
        end_datetime = slot_date.replace(hour=end.hour, minute=end.minute)
        
        # Create slots every 30 minutes (or specified interval)
        while current <= end_datetime:
            # Add this slot to available slots
            self.available_slots.append(current)
            # Move to next slot
            current += timedelta(minutes=interval_minutes)
        
        print(f"📅 Added {len(self.available_slots)} slots for Dr. {self.name}")
    
    def get_available_slots(self):
        """Get list of available appointment slots"""
        # Filter out slots that are already booked
        booked_times = [apt.appointment_time for apt in self.appointments]
        # Return only slots not in booked_times
        available = [slot for slot in self.available_slots if slot not in booked_times]
        return available
    
    def has_conflict(self, appointment_time):
        """Check if appointment time conflicts with existing appointments"""
        # Loop through doctor's appointments
        for appointment in self.appointments:
            # If appointment time already exists, there's a conflict
            if appointment.appointment_time == appointment_time:
                return True  # Conflict found
        return False  # No conflict
    
    @staticmethod
    def find_doctors_by_specialization(specialization):
        """Static method: find all doctors with specific specialization"""
        # Loop through all doctors
        doctors = []
        for doctor in Doctor.all_doctors:
            # Check if this doctor matches specialization
            if doctor.specialization.lower() == specialization.lower():
                doctors.append(doctor)
        
        return doctors
    
    @classmethod
    def get_total_doctors(cls):
        """Class method: get total number of doctors"""
        # Return length of all_doctors list
        return len(cls.all_doctors)
    
    @classmethod
    def generate_revenue_report(cls):
        """Class method: generate total revenue report"""
        print(f"\n{'='*60}")
        print(f"💰 REVENUE REPORT - All Doctors")
        print(f"{'='*60}")
        print(f"Total Revenue Generated: ${cls.total_revenue:.2f}")
        print(f"Total Doctors: {len(cls.all_doctors)}")
        
        if len(cls.all_doctors) > 0:
            average_revenue = cls.total_revenue / len(cls.all_doctors)
            print(f"Average Revenue per Doctor: ${average_revenue:.2f}")
        
        print(f"{'='*60}\n")
    
    def __str__(self):
        """Display doctor information"""
        parent_str = super().__str__()
        return f"Dr. {parent_str} | ID: {self.doctor_id} | Specialization: {self.specialization} | Fee: ${self.consultation_fee}"


# ============ MEDICAL RECORD CLASS ============
class MedicalRecord:
    """Stores patient's medical history"""
    
    def __init__(self, patient_id):
        # Patient this record belongs to
        self.patient_id = patient_id
        # List of diagnoses (illnesses)
        self.diagnoses = []
        # List of treatments given
        self.treatments = []
        # List of medications prescribed
        self.medications = []
        # Date record was created
        self.created_date = datetime.now()
        # Last update date
        self.last_updated = datetime.now()
    
    def add_diagnosis(self, diagnosis, date):
        """Add a diagnosis to medical record"""
        # Create dictionary with diagnosis info
        record = {
            "diagnosis": diagnosis,
            "date": date,
            "timestamp": datetime.now()
        }
        # Add to diagnoses list
        self.diagnoses.append(record)
        # Update last modified time
        self.last_updated = datetime.now()
        print(f"📝 Added diagnosis: {diagnosis}")
    
    def add_treatment(self, treatment, date):
        """Add treatment to medical record"""
        # Create dictionary with treatment info
        record = {
            "treatment": treatment,
            "date": date,
            "timestamp": datetime.now()
        }
        # Add to treatments list
        self.treatments.append(record)
        # Update last modified time
        self.last_updated = datetime.now()
        print(f"🏥 Added treatment: {treatment}")
    
    def add_medication(self, medication, dosage, duration):
        """Add medication to medical record"""
        # Create dictionary with medication info
        record = {
            "medication": medication,
            "dosage": dosage,
            "duration": duration,
            "date": datetime.now()
        }
        # Add to medications list
        self.medications.append(record)
        # Update last modified time
        self.last_updated = datetime.now()
        print(f"💊 Prescribed: {medication} ({dosage}) for {duration}")
    
    def view_full_history(self):
        """Display complete medical history"""
        print(f"\n{'='*60}")
        print(f"📋 MEDICAL HISTORY - Patient {self.patient_id}")
        print(f"{'='*60}")
        
        # Display diagnoses
        print(f"\n🔍 DIAGNOSES:")
        if self.diagnoses:
            for i, diag in enumerate(self.diagnoses, 1):
                print(f"  {i}. {diag['diagnosis']} (Date: {diag['date']})")
        else:
            print("  No diagnoses recorded")
        
        # Display treatments
        print(f"\n🏥 TREATMENTS:")
        if self.treatments:
            for i, treat in enumerate(self.treatments, 1):
                print(f"  {i}. {treat['treatment']} (Date: {treat['date']})")
        else:
            print("  No treatments recorded")
        
        # Display medications
        print(f"\n💊 MEDICATIONS:")
        if self.medications:
            for i, med in enumerate(self.medications, 1):
                print(f"  {i}. {med['medication']} - {med['dosage']} for {med['duration']}")
        else:
            print("  No medications prescribed")
        
        print(f"\n{'='*60}\n")


# ============ PATIENT CLASS (Inherits Person) ============
class Patient(Person):
    """Patient who receives treatment"""
    
    # Class variable: auto-increment patient ID
    patient_counter = 1000
    # Class variable: tracks all patients
    all_patients = []
    
    def __init__(self, name, age, contact, address, insurance_type):
        # Call parent constructor
        super().__init__(name, age, contact, address)
        # Auto-generate unique patient ID
        Patient.patient_counter += 1
        self.patient_id = Patient.patient_counter
        # Type of insurance coverage
        self.insurance_type = insurance_type
        # Medical record for this patient (Composition)
        self.medical_record = MedicalRecord(self.patient_id)
        # List of appointments (Composition - has-many)
        self.appointments = []
        # List of bills (Composition)
        self.bills = []
        
        # Add to class list
        Patient.all_patients.append(self)
        
        print(f"✅ Patient registered (ID: {self.patient_id}, Name: {name})")
    
    @classmethod
    def get_total_patients(cls):
        """Class method: get total number of registered patients"""
        return len(cls.all_patients)
    
    @classmethod
    def generate_patient_report(cls):
        """Class method: generate report of all patients"""
        print(f"\n{'='*60}")
        print(f"👥 PATIENT REPORT")
        print(f"{'='*60}")
        print(f"Total Patients: {len(cls.all_patients)}")
        
        # Count patients by insurance type
        insurance_counts = {}
        for patient in cls.all_patients:
            insurance = patient.insurance_type.name
            insurance_counts[insurance] = insurance_counts.get(insurance, 0) + 1
        
        print(f"\nBreakdown by Insurance Type:")
        for insurance, count in insurance_counts.items():
            print(f"  {insurance}: {count} patients")
        
        # Calculate average age
        if len(cls.all_patients) > 0:
            avg_age = sum(p.age for p in cls.all_patients) / len(cls.all_patients)
            print(f"\nAverage Patient Age: {avg_age:.1f} years")
        
        print(f"{'='*60}\n")
    
    def __str__(self):
        """Display patient information"""
        parent_str = super().__str__()
        return f"{parent_str} | Patient ID: {self.patient_id} | Insurance: {self.insurance_type.name}"


# ============ APPOINTMENT CLASS (Composition) ============
class Appointment:
    """Represents a scheduled appointment"""
    
    # Class variable: count all appointments
    total_appointments = 0
    
    def __init__(self, doctor, patient, appointment_time):
        # Which doctor for this appointment
        self.doctor = doctor
        # Which patient needs appointment
        self.patient = patient
        # When appointment is scheduled
        self.appointment_time = appointment_time
        # Current status (Scheduled, Completed, Cancelled, etc.)
        self.status = AppointmentStatus.SCHEDULED
        # Diagnosis after appointment (filled by doctor)
        self.diagnosis = None
        # Bill for this appointment (Composition)
        self.bill = None
        # When appointment was created
        self.created_date = datetime.now()
        
        # Increment appointment counter
        Appointment.total_appointments += 1
        
        print(f"✅ Appointment scheduled (Patient: {patient.name}, Doctor: Dr. {doctor.name})")
    
    def complete_appointment(self, diagnosis):
        """Mark appointment as completed with diagnosis"""
        # Change status to completed
        self.status = AppointmentStatus.COMPLETED
        # Store diagnosis
        self.diagnosis = diagnosis
        
        # Add diagnosis to patient's medical record
        self.patient.medical_record.add_diagnosis(
            diagnosis,
            self.appointment_time.strftime("%Y-%m-%d")
        )
        
        print(f"✅ Appointment completed. Diagnosis: {diagnosis}")
    
    def cancel_appointment(self):
        """Cancel the appointment"""
        # Change status to cancelled
        self.status = AppointmentStatus.CANCELLED
        # Remove from doctor's appointments
        if self in self.doctor.appointments:
            self.doctor.appointments.remove(self)
        # Remove from patient's appointments
        if self in self.patient.appointments:
            self.patient.appointments.remove(self)
        
        print(f"❌ Appointment cancelled")
    
    def generate_bill(self):
        """Create bill for this appointment"""
        # Create Bill object
        bill = Bill(self.patient, self.doctor.consultation_fee, [self.diagnosis])
        # Store bill reference
        self.bill = bill
        # Add bill to patient's bills list
        self.patient.bills.append(bill)
        
        return bill
    
    def __str__(self):
        """Display appointment information"""
        time_str = self.appointment_time.strftime("%Y-%m-%d %H:%M")
        return f"Appointment: {self.patient.name} with Dr. {self.doctor.name} on {time_str} | Status: {self.status.value} | Diagnosis: {self.diagnosis}"


# ============ BILL CLASS ============
class Bill:
    """Stores billing information for patient"""
    
    # Class variable: bill counter
    bill_counter = 5000
    # Class variable: total revenue
    total_revenue = 0
    
    def __init__(self, patient, service_cost, services_list):
        # Auto-increment bill number
        Bill.bill_counter += 1
        self.bill_id = Bill.bill_counter
        # Patient who needs to pay
        self.patient = patient
        # List of services provided
        self.services_list = services_list
        # Cost of services
        self.service_cost = service_cost
        # Insurance coverage percentage (50%, 75%, 90%, or 0%)
        self.insurance_coverage = patient.insurance_type.value
        # Amount paid by insurance
        self.insurance_claim = self._calculate_insurance_claim()
        # Amount patient needs to pay
        self.patient_share = self.service_cost - self.insurance_claim
        # Total bill amount
        self.total_amount = self.service_cost
        # Payment status
        self.payment_status = PaymentStatus.PENDING
        # When bill was created
        self.bill_date = datetime.now()
    
    def _calculate_insurance_claim(self):
        """Private method: calculate how much insurance will pay"""
        # Insurance pays: service_cost × (coverage_percentage / 100)
        claim = self.service_cost * (self.insurance_coverage / 100)
        return claim
    
    def process_payment(self, amount_paid):
        """Record payment from patient"""
        # Check if payment is enough
        if amount_paid < self.patient_share:
            # Mark as partially paid
            self.payment_status = PaymentStatus.PARTIALLY_PAID
            self.patient_share -= amount_paid
            print(f"⚠️ Partial payment received: ${amount_paid:.2f}")
            print(f"   Remaining balance: ${self.patient_share:.2f}")
        else:
            # Payment covers the bill
            self.payment_status = PaymentStatus.PAID
            # Add to total hospital revenue
            Bill.total_revenue += self.total_amount
            Doctor.total_revenue += self.service_cost
            print(f"✅ Payment received: ${amount_paid:.2f}")
            print(f"   Bill status: PAID")
    
    def apply_insurance(self):
        """Apply insurance coverage to bill"""
        # Update payment status
        self.payment_status = PaymentStatus.COVERED
        # Add to total revenue (insurance company pays)
        Bill.total_revenue += self.total_amount
        Doctor.total_revenue += self.service_cost
        print(f"✅ Insurance claim processed: ${self.insurance_claim:.2f}")
        print(f"   Patient share: ${self.patient_share:.2f}")
    
    @classmethod
    def generate_revenue_report(cls):
        """Class method: generate total revenue report"""
        print(f"\n{'='*60}")
        print(f"💰 HOSPITAL REVENUE REPORT")
        print(f"{'='*60}")
        print(f"Total Revenue: ${cls.total_revenue:.2f}")
        print(f"Total Bills: {cls.bill_counter - 5000}")
        
        if cls.bill_counter > 5000:
            avg_bill = cls.total_revenue / (cls.bill_counter - 5000)
            print(f"Average Bill Amount: ${avg_bill:.2f}")
        
        print(f"{'='*60}\n")
    
    def __str__(self):
        """Display bill information"""
        return f"""
        {'='*60}
        BILL #{self.bill_id}
        {'='*60}
        Patient: {self.patient.name} (ID: {self.patient.patient_id})
        Insurance: {self.patient.insurance_type.name}
        Services: {', '.join(self.services_list)}
        
        Service Cost: ${self.service_cost:.2f}
        Insurance Coverage ({self.insurance_coverage}%): ${self.insurance_claim:.2f}
        Patient Share: ${self.patient_share:.2f}
        Total Amount: ${self.total_amount:.2f}
        
        Payment Status: {self.payment_status.value}
        Bill Date: {self.bill_date.strftime('%Y-%m-%d %H:%M')}
        {'='*60}
        """


# ============ HOSPITAL CLASS (Coordination) ============
class Hospital:
    """Main hospital system that coordinates everything"""
    
    def __init__(self, hospital_name):
        # Name of the hospital
        self.hospital_name = hospital_name
        # List of doctors
        self.doctors = []
        # List of patients
        self.patients = []
    
    def schedule_appointment(self, doctor, patient, appointment_time):
        """Schedule appointment with conflict checking"""
        # Check if doctor has conflict
        if doctor.has_conflict(appointment_time):
            print(f"❌ Cannot schedule: Doctor {doctor.name} is already booked at this time")
            return None
        
        # Check if appointment time is in available slots
        if appointment_time not in doctor.get_available_slots():
            print(f"❌ Cannot schedule: Time slot not available")
            return None
        
        # Create appointment
        appointment = Appointment(doctor, patient, appointment_time)
        
        # Add to doctor's appointments
        doctor.appointments.append(appointment)
        
        # Add to patient's appointments (Composition: patient has-many appointments)
        patient.appointments.append(appointment)
        
        print(f"✅ Appointment successfully scheduled!")
        
        return appointment
    
    @staticmethod
    def find_available_doctors(specialization):
        """Static method: find doctors by specialization"""
        doctors = Doctor.find_doctors_by_specialization(specialization)
        
        if doctors:
            print(f"\n✅ Found {len(doctors)} doctor(s) specializing in {specialization}:")
            for doctor in doctors:
                print(f"   • Dr. {doctor.name} (ID: {doctor.doctor_id}, Fee: ${doctor.consultation_fee})")
        else:
            print(f"❌ No doctors found specializing in {specialization}")
        
        return doctors
    
    @classmethod
    def generate_hospital_report(cls):
        """Class method: generate comprehensive hospital report"""
        print(f"\n{'='*60}")
        print(f"🏥 HOSPITAL ANNUAL REPORT")
        print(f"{'='*60}")
        
        # Call static methods to get data
        total_doctors = Doctor.get_total_doctors()
        total_patients = Patient.get_total_patients()
        total_appointments = Appointment.total_appointments
        total_revenue = Bill.total_revenue
        
        print(f"Total Doctors: {total_doctors}")
        print(f"Total Patients: {total_patients}")
        print(f"Total Appointments: {total_appointments}")
        print(f"Total Revenue: ${total_revenue:.2f}")
        
        if total_appointments > 0:
            avg_revenue_per_appointment = total_revenue / total_appointments
            print(f"Average Revenue per Appointment: ${avg_revenue_per_appointment:.2f}")
        
        print(f"{'='*60}\n")


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 60)
    print("🏥 HOSPITAL MANAGEMENT SYSTEM DEMO")
    print("=" * 60)
    
    # Create hospital
    hospital = Hospital("Central Medical Hospital")
    
    # Create doctors
    print("\n--- Creating Doctors ---")
    doc1 = Doctor("D001", "Sarah Johnson", 45, "555-1001", "123 Medical Ave", "Cardiology", 150)
    doc2 = Doctor("D002", "Mike Chen", 38, "555-1002", "124 Medical Ave", "Cardiology", 150)
    doc3 = Doctor("D003", "Emily Davis", 42, "555-1003", "125 Medical Ave", "Surgery", 200)
    
    # Create patients
    print("\n--- Creating Patients ---")
    pat1 = Patient("John Smith", 55, "555-2001", "456 Oak St", InsuranceType.PREMIUM)
    pat2 = Patient("Jane Doe", 32, "555-2002", "457 Oak St", InsuranceType.STANDARD)
    pat3 = Patient("Bob Wilson", 68, "555-2003", "458 Oak St", InsuranceType.BASIC)
    pat4 = Patient("Alice Brown", 28, "555-2004", "459 Oak St", InsuranceType.NONE)
    
    # Add available slots to doctors
    print("\n--- Adding Doctor Availability ---")
    doc1.add_available_slots("2025-12-15", "09:00", "17:00", interval_minutes=30)
    doc3.add_available_slots("2025-12-16", "09:00", "17:00", interval_minutes=60)
    
    # Test: Find doctors by specialization (Static method)
    print("\n--- Finding Cardiologists (Static Method) ---")
    cardiologists = Hospital.find_available_doctors("Cardiology")
    
    # Schedule appointments
    print("\n--- Scheduling Appointments ---")
    slot1 = doc1.available_slots[0]
    apt1 = hospital.schedule_appointment(doc1, pat1, slot1)
    
    slot2 = doc1.available_slots[1]
    apt2 = hospital.schedule_appointment(doc1, pat2, slot2)
    
    # Try to schedule conflict (should fail)
    print("\n--- Testing Conflict Detection ---")
    apt_conflict = hospital.schedule_appointment(doc1, pat3, slot1)  # Same time as apt1
    
    # Complete appointments
    print("\n--- Completing Appointments ---")
    if apt1:
        apt1.complete_appointment("Heart Condition - Stage 2")
    if apt2:
        apt2.complete_appointment("Regular Checkup - All Clear")
    
    # Generate bills
    print("\n--- Generating Bills ---")
    if apt1:
        bill1 = apt1.generate_bill()
        print(bill1)
    
    if apt2:
        bill2 = apt2.generate_bill()
        print(bill2)
    
    # Process payments
    print("\n--- Processing Payments ---")
    if apt1 and apt1.bill:
        apt1.bill.apply_insurance()
    
    if apt2 and apt2.bill:
        apt2.bill.process_payment(50)  # Partial payment
        apt2.bill.process_payment(150)  # Complete payment
    
    # View patient records
    print("\n--- Viewing Patient Medical Records ---")
    pat1.medical_record.view_full_history()
    
    # View patient appointments
    print("\n--- Patient Appointment History ---")
    print(f"\n📅 {pat1.name}'s Appointments:")
    for apt in pat1.appointments:
        print(f"  • {apt}")
    
    # Generate reports (Class methods)
    print("\n--- Generating Reports (Class Methods) ---")
    Patient.generate_patient_report()
    Doctor.generate_revenue_report()
    Bill.generate_revenue_report()
    Hospital.generate_hospital_report()