from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum
from abc import ABC, abstractmethod

# --------------------------
# Custom exceptions
# --------------------------
class ClaimRejectedError(Exception):
    """Raised when a claim is rejected for business reasons."""
    def __init__(self, claim_id: str, reason: str):
        self.claim_id = claim_id
        self.reason = reason
        super().__init__(f"Claim {claim_id} rejected: {reason}")

class PolicyExpiredError(Exception):
    """Raised when an operation is attempted on an expired policy."""
    def __init__(self, policy_number: str, expiry_date: datetime):
        self.policy_number = policy_number
        self.expiry_date = expiry_date
        super().__init__(f"Policy {policy_number} expired on {expiry_date.strftime('%Y-%m-%d')}")

# --------------------------
# Enums
# --------------------------
class ClaimStatus(Enum):
    PENDING = "Pending"
    UNDER_REVIEW = "Under Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    SETTLED = "Settled"

class PolicyStatus(Enum):
    ACTIVE = "Active"
    EXPIRED = "Expired"
    CANCELLED = "Cancelled"
    LAPSED = "Lapsed"

class CoverageType(Enum):
    COMPREHENSIVE = "Comprehensive"
    THIRD_PARTY = "Third Party"
    COLLISION = "Collision Only"

# --------------------------
# Supporting classes
# --------------------------
class PolicyHolder:
    """Represents a person who holds policies."""
    def __init__(self, name: str, age: int, medical_history: List[str] = None):
        self.name = name                                  # holder's name
        self.age = age                                    # holder's age
        self.medical_history = medical_history or []      # list of pre-existing conditions
        self.policies_owned: List['InsurancePolicy'] = [] # policies owned by this holder
        self.claim_history: List['Claim'] = []            # claims filed by this holder

    def add_policy(self, policy: 'InsurancePolicy'):
        """Associate a policy with this holder (prevent duplicates)."""
        if policy not in self.policies_owned:
            self.policies_owned.append(policy)

    def file_claim(self, policy: 'InsurancePolicy', amount: float, description: str, documents: List[str]) -> 'Claim':
        """Create a Claim object and register it in claim_history."""
        claim = Claim(policy=policy, holder=self, claim_amount=amount, description=description, documents=documents)
        self.claim_history.append(claim)
        return claim

    def has_no_claims(self, years: int = 1) -> bool:
        """Return True if no claims in the past `years` years."""
        cutoff = datetime.now() - timedelta(days=years * 365)
        recent = [c for c in self.claim_history if c.claim_date >= cutoff]
        return len(recent) == 0

    def __repr__(self):
        return f"PolicyHolder({self.name}, Age: {self.age})"

class Claim:
    """Represents an insurance claim."""
    _counter = 1000  # class-level counter for unique claim IDs

    def __init__(self, policy: 'InsurancePolicy', holder: PolicyHolder, claim_amount: float, description: str, documents: List[str]):
        Claim._counter += 1
        self.claim_id = f"CLM-{Claim._counter}"   # auto-generated claim id
        self.policy = policy                      # reference to the policy object
        self.holder = holder                      # who filed the claim
        self.claim_amount = claim_amount          # amount requested
        self.description = description            # textual description of claim
        self.claim_date = datetime.now()          # timestamp
        self.documents = documents                # list of supporting document names
        self.status = ClaimStatus.PENDING         # initial status
        self.settlement_amount = 0.0              # finalized amount after approval
        self.rejection_reason = ""                # if rejected, explanation
        self.review_notes: List[str] = []         # audit notes

    def add_review_note(self, note: str):
        """Append a timestamped review note."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.review_notes.append(f"[{ts}] {note}")

    def approve(self, settlement_amount: float):
        """Mark claim approved and record settlement."""
        self.status = ClaimStatus.APPROVED
        self.settlement_amount = settlement_amount
        self.add_review_note(f"Approved for ${settlement_amount:,.2f}")

    def reject(self, reason: str):
        """Mark claim rejected with reason."""
        self.status = ClaimStatus.REJECTED
        self.rejection_reason = reason
        self.add_review_note(f"Rejected: {reason}")

    def settle(self):
        """Mark claim as settled (payment done); only allowed if approved."""
        if self.status != ClaimStatus.APPROVED:
            raise ValueError("Only approved claims can be settled")
        self.status = ClaimStatus.SETTLED
        self.add_review_note("Settled (payment processed)")

    def __repr__(self):
        return f"Claim({self.claim_id}, ${self.claim_amount:,.2f}, {self.status.value})"

class Agent:
    """Agent that manages multiple policies and earns commission."""
    def __init__(self, agent_id: str, name: str, commission_rate: float):
        self.agent_id = agent_id
        self.name = name
        self.commission_rate = commission_rate  # percentage, e.g., 5.0 for 5%
        self.policies_managed: List['InsurancePolicy'] = []

    def add_policy(self, policy: 'InsurancePolicy'):
        """Assign a policy to this agent (also set policy.agent)."""
        if policy not in self.policies_managed:
            self.policies_managed.append(policy)
            policy.agent = self

    def calculate_total_commission(self) -> float:
        """Sum commissions for all active policies (simple annual commission = premium * rate)."""
        total = 0.0
        for p in self.policies_managed:
            if p.status == PolicyStatus.ACTIVE:
                total += p.premium * (self.commission_rate / 100)
        return total

    def __repr__(self):
        return f"Agent({self.name}, {len(self.policies_managed)} policies)"

# --------------------------
# Abstract base policy class
# --------------------------
class InsurancePolicy(ABC):
    """
    Abstract base representing shared attributes and behavior of all policies.
    Stores policy_number, holder (PolicyHolder), premium (float), coverage_amount (float).
    """
    _all_policies: List['InsurancePolicy'] = []  # class-level registry (optional)

    def __init__(self, policy_number: str, holder: PolicyHolder, coverage_amount: float, start_date: datetime, term_years: int):
        self.policy_number = policy_number
        self.holder = holder
        self.start_date = start_date
        self.term_years = term_years
        self.end_date = start_date + timedelta(days=term_years * 365)
        self.coverage_amount = coverage_amount
        self._premium = 0.0            # concrete classes set this via calculate_premium
        self.status = PolicyStatus.ACTIVE
        self.claims: List[Claim] = []
        self.agent: Optional[Agent] = None

        # link to holder and registry
        holder.add_policy(self)
        InsurancePolicy._all_policies.append(self)

    @property
    def premium(self) -> float:
        """Public read-only premium property."""
        return self._premium

    @abstractmethod
    def calculate_premium(self) -> float:
        """Subclasses implement specific premium calculations."""
        pass

    def is_active(self) -> bool:
        """Check if policy is currently active and within dates."""
        now = datetime.now()
        return self.status == PolicyStatus.ACTIVE and self.start_date <= now <= self.end_date

    def check_expiry(self):
        """Update status to EXPIRED if past end_date."""
        if datetime.now() > self.end_date and self.status == PolicyStatus.ACTIVE:
            self.status = PolicyStatus.EXPIRED

    def process_claim(self, claim: Claim) -> bool:
     
        # 1. active check
        if not self.is_active():
            claim.reject("Policy not active")
            raise PolicyExpiredError(self.policy_number, self.end_date)

        # 2. coverage amount check
        if claim.claim_amount > self.coverage_amount:
            claim.reject("Claim amount exceeds coverage")
            raise ClaimRejectedError(claim.claim_id, "Exceeds coverage amount")

        # 3. basic document check
        if not claim.documents or len(claim.documents) == 0:
            claim.reject("No supporting documents provided")
            raise ClaimRejectedError(claim.claim_id, "Insufficient documentation")

        # 4. set under review
        claim.status = ClaimStatus.UNDER_REVIEW
        claim.add_review_note("Initial validation passed")

        # 5. delegate to subclass for domain validation and settlement calculation
        valid, message = self._validate_claim(claim)
        if not valid:
            claim.reject(message)
            raise ClaimRejectedError(claim.claim_id, message)

        settlement = self._calculate_settlement(claim)
        claim.approve(settlement)
        self.claims.append(claim)
        return True

    @abstractmethod
    def _validate_claim(self, claim: Claim) -> Tuple[bool, str]:
        """Subclass should implement validation logic and return (True, msg) or (False, reason)."""
        pass

    @abstractmethod
    def _calculate_settlement(self, claim: Claim) -> float:
        """Subclass should implement settlement calculation logic."""
        pass

    def renew_policy(self, years: int = 1) -> float:
        """
        Renew policy for `years`. Extends end_date and recalculates premium.
        Also allows subclasses to apply no-claim bonus if implemented.
        Returns new premium.
        """
        self.end_date += timedelta(days=years * 365)
        self.term_years += years
        new_premium = self.calculate_premium()

        # if subclass implements a no-claim bonus method, apply it
        if hasattr(self, "calculate_no_claim_bonus"):
            bonus = self.calculate_no_claim_bonus()
            new_premium *= (1 - bonus)

        self._premium = round(new_premium, 2)
        self.status = PolicyStatus.ACTIVE
        return self._premium

    def __repr__(self):
        return f"{self.__class__.__name__}({self.policy_number}, Premium: ${self.premium:,.2f}, Coverage: ${self.coverage_amount:,.2f})"

# --------------------------
# Concrete policy types
# --------------------------
class HealthInsurance(InsurancePolicy):
    def __init__(self, policy_number: str, holder: PolicyHolder, coverage_amount: float, start_date: datetime, term_years: int,
                 covered_diseases: List[str], hospital_network: List[str], co_pay_percentage: float):
        # call base initializer
        super().__init__(policy_number, holder, coverage_amount, start_date, term_years)
        # health-specific fields
        self.covered_diseases = covered_diseases
        self.hospital_network = hospital_network
        self.co_pay_percentage = co_pay_percentage  # e.g., 20 == patient pays 20%
        # compute premium immediately
        self._premium = round(self.calculate_premium(), 2)

    def calculate_premium(self) -> float:
        """Premium: base on coverage, age multiplier, medical history loading and copay."""
        base_rate_per_1000 = 2.0
        base = (self.coverage_amount / 1000) * base_rate_per_1000

        # age multiplier: older patients cost more
        age = self.holder.age
        if age < 30:
            age_mul = 1.0
        elif age < 45:
            age_mul = 1.3
        elif age < 60:
            age_mul = 1.7
        else:
            age_mul = 2.2

        # medical history loading: 10% per condition
        med_factor = 1.0 + (0.1 * len(self.holder.medical_history))

        # copay: lower copay increases premium
        copay_factor = 1.0 + ((100 - self.co_pay_percentage) / 100)

        return base * age_mul * med_factor * copay_factor

    def _validate_claim(self, claim: Claim) -> Tuple[bool, str]:
        """Check required medical docs exist (medical_report, bills, prescriptions)."""
        required = ["medical_report", "bills", "prescriptions"]
        has_all = all(any(req in doc.lower() for doc in claim.documents) for req in required)
        if not has_all:
            return False, "Missing required medical documentation"
        return True, "Validated"

    def _calculate_settlement(self, claim: Claim) -> float:
        """Insurance pays (100 - co_pay_percentage)% up to coverage_amount."""
        insured_portion = claim.claim_amount * ((100 - self.co_pay_percentage) / 100)
        return min(insured_portion, self.coverage_amount)

class VehicleInsurance(InsurancePolicy):
    def __init__(self, policy_number: str, holder: PolicyHolder, coverage_amount: float, start_date: datetime, term_years: int,
                 vehicle_details: Dict[str, any], coverage_type: CoverageType):
        super().__init__(policy_number, holder, coverage_amount, start_date, term_years)
        self.vehicle_details = vehicle_details
        self.coverage_type = coverage_type
        self.no_claim_years = 0  # tracked for bonus calculation
        self._premium = round(self.calculate_premium(), 2)

    def calculate_premium(self) -> float:
        """Premium based mainly on vehicle value, vehicle age, coverage type and driver age."""
        vehicle_value = self.vehicle_details.get("value", 10000)
        vehicle_year = self.vehicle_details.get("year", datetime.now().year)
        vehicle_age = max(0, datetime.now().year - vehicle_year)

        base = vehicle_value * 0.02  # 2% of value

        coverage_factor = {
            CoverageType.THIRD_PARTY: 0.5,
            CoverageType.COLLISION: 0.8,
            CoverageType.COMPREHENSIVE: 1.2
        }.get(self.coverage_type, 1.0)

        age_factor = max(0.7, 1.0 - (vehicle_age * 0.02))  # older vehicles slightly cheaper

        driver_age = self.holder.age
        if driver_age < 25:
            driver_factor = 1.5
        elif driver_age < 65:
            driver_factor = 1.0
        else:
            driver_factor = 1.2

        return base * coverage_factor * age_factor * driver_factor

    def calculate_no_claim_bonus(self) -> float:
        
        bonus = 0.0
        if self.holder.has_no_claims(1):
            bonus = 0.10
        if self.holder.has_no_claims(2):
            bonus = 0.20
        if self.holder.has_no_claims(3):
            bonus = 0.30
        return bonus

    def _validate_claim(self, claim: Claim) -> Tuple[bool, str]:
        """Comprehensive needs police_report, photos, estimate; TP needs police report."""
        if self.coverage_type == CoverageType.COMPREHENSIVE:
            required = ["police_report", "photos", "estimate"]
            has_all = all(any(req in doc.lower() for doc in claim.documents) for req in required)
            if not has_all:
                return False, "Comprehensive: require police_report, photos, and repair estimate"
        elif self.coverage_type == CoverageType.THIRD_PARTY:
            has_police = any("police" in doc.lower() for doc in claim.documents)
            if not has_police:
                return False, "Third-party: police report required"
        # Collision has looser checks in this demo
        return True, "Validated"

    def _calculate_settlement(self, claim: Claim) -> float:
        """Deduct small fixed deductible for comprehensive; cap at coverage."""
        if self.coverage_type == CoverageType.COMPREHENSIVE:
            deductible = 500.0
            settlement = max(0.0, claim.claim_amount - deductible)
            return min(settlement, self.coverage_amount)
        else:
            return min(claim.claim_amount, self.coverage_amount)

class LifeInsurance(InsurancePolicy):
    def __init__(self, policy_number: str, holder: PolicyHolder, coverage_amount: float, start_date: datetime, term_years: int,
                 beneficiaries: List[Dict[str, any]], maturity_amount: float, riders: List[str]):
        super().__init__(policy_number, holder, coverage_amount, start_date, term_years)
        self.beneficiaries = beneficiaries
        self.maturity_amount = maturity_amount
        self.riders = riders
        self._premium = round(self.calculate_premium(), 2)

    def calculate_premium(self) -> float:
        """Premium based on age bands, coverage, term and riders."""
        age = self.holder.age
        if age < 30:
            rate = 0.5
        elif age < 45:
            rate = 1.0
        elif age < 60:
            rate = 2.5
        else:
            rate = 5.0
        base = (self.coverage_amount / 1000) * rate
        medical_loading = 1.0 + (0.15 * len(self.holder.medical_history))
        term_factor = 1.0 + (self.term_years / 100)
        rider_factor = 1.0 + (0.1 * len(self.riders))
        return base * medical_loading * term_factor * rider_factor

    def _validate_claim(self, claim: Claim) -> Tuple[bool, str]:
        """
        Life claims require death_certificate and policy must have been active for at least 2 years (example).
        """
        has_death_cert = any("death_certificate" in doc.lower() or "death cert" in doc.lower() for doc in claim.documents)
        if not has_death_cert:
            return False, "Death certificate required"
        policy_age = (datetime.now() - self.start_date).days / 365.0
        if policy_age < 2.0:
            return False, "Policy must be active for at least 2 years for life claims"
        return True, "Validated"

    def _calculate_settlement(self, claim: Claim) -> float:
        """Life pays full coverage amount (in this simplified model)."""
        return self.coverage_amount

    def calculate_maturity_benefit(self) -> float:
        """Return maturity amount if policy completed."""
        if datetime.now() >= self.end_date:
            return self.maturity_amount
        return 0.0

class HomeInsurance(InsurancePolicy):
    def __init__(self, policy_number: str, holder: PolicyHolder, coverage_amount: float, start_date: datetime, term_years: int,
                 property_value: float, covered_risks: List[str], deductible_amount: float):
        super().__init__(policy_number, holder, coverage_amount, start_date, term_years)
        self.property_value = property_value
        self.covered_risks = [r.lower() for r in covered_risks]
        self.deductible_amount = deductible_amount
        self._premium = round(self.calculate_premium(), 2)

    def calculate_premium(self) -> float:
        """Premium based on property value and set of risks and deductible."""
        base = self.property_value * 0.005  # 0.5% of property value
        risk_weights = {
            "fire": 1.0,
            "theft": 0.5,
            "flood": 0.8,
            "earthquake": 1.2,
            "storm": 0.7
        }
        total_risk = sum(risk_weights.get(r, 0.5) for r in self.covered_risks)
        deductible_factor = max(0.6, 1.0 - (self.deductible_amount / 20000.0))
        return base * total_risk * deductible_factor

    def _validate_claim(self, claim: Claim) -> Tuple[bool, str]:
        """Validate that the described risk is covered and documents exist (photos/estimate/police_report)."""
        desc = claim.description.lower()
        # check risk mentioned in description
        if not any(risk in desc for risk in self.covered_risks):
            return False, f"Risk not covered. Covered: {', '.join(self.covered_risks)}"
        required = ["photos", "estimate", "police_report"]
        has_doc = any(any(req in doc.lower() for doc in claim.documents) for req in required)
        if not has_doc:
            return False, "Require photos or repair estimate or police report"
        return True, "Validated"

    def _calculate_settlement(self, claim: Claim) -> float:
        """Subtract deductible and cap by coverage."""
        settlement = max(0.0, claim.claim_amount - self.deductible_amount)
        return min(settlement, self.coverage_amount)

# --------------------------
# Demonstration main()
# --------------------------
def main():
    # create holders
    alice = PolicyHolder("Alice Johnson", 35, ["Diabetes"])
    bob = PolicyHolder("Bob Smith", 28, [])
    charlie = PolicyHolder("Charlie Brown", 55, ["Hypertension"])

    # create agent
    agent = Agent("AG001", "Sarah Williams", 5.0)

    # create policies
    health = HealthInsurance("HP-001", alice, 500000, datetime(2024,1,1), 1, ["All"], ["City Hospital"], 20.0)
    vehicle = VehicleInsurance("VI-001", bob, 50000, datetime(2024,1,1), 1, {"make":"Toyota","model":"Camry","year":2020,"value":25000}, CoverageType.COMPREHENSIVE)
    life = LifeInsurance("LI-001", charlie, 1000000, datetime(2022,1,1), 20, [{"name":"Jane","pct":60}], 1200000, ["Critical Illness"])
    home = HomeInsurance("HI-001", bob, 300000, datetime(2024,1,1), 1, 400000, ["fire","theft","flood"], 2000)

    # assign to agent
    for p in (health, vehicle, life, home):
        agent.add_policy(p)

    # print premiums
    print("Policies created and premiums calculated:")
    for p in (health, vehicle, life, home):
        print(f" - {p.policy_number}: {p} (Holder: {p.holder.name})")

    # file & process a correct health claim
    hc = alice.file_claim(health, 25000, "Appendectomy hospitalization", ["medical_report.pdf","bills.pdf","prescriptions.pdf"])
    try:
        health.process_claim(hc)
        print(f"\nHealth claim processed: {hc.claim_id} -> {hc.status.value}, settlement ${hc.settlement_amount:,.2f}")
    except Exception as e:
        print(f"\nHealth claim failed: {e}")

    # file & process a vehicle claim missing docs (should reject)
    vc = bob.file_claim(vehicle, 12000, "Rear-end collision", ["photos1.jpg"])  # missing police_report and estimate
    try:
        vehicle.process_claim(vc)
        print(f"Vehicle claim processed: {vc.claim_id} -> {vc.status.value}")
    except Exception as e:
        print(f"Vehicle claim failed: {e}")

    # file a life claim for Charlie (should pass if policy age >=2 and doc present)
    lc = charlie.file_claim(life, 1000000, "Death claim - natural causes", ["death_certificate.pdf"])
    try:
        life.process_claim(lc)
        print(f"Life claim processed: {lc.claim_id} -> {lc.status.value}, settlement ${lc.settlement_amount:,.2f}")
    except Exception as e:
        print(f"Life claim failed: {e}")

    # show agent commission
    print(f"\nAgent {agent.name} total commission: ${agent.calculate_total_commission():,.2f}")

    # demonstrate renewal with no-claim bonus for vehicle (bob had a vehicle claim fail, but assume no claims)
    new_premium = vehicle.renew_policy(years=1)
    print(f"\nVehicle policy renewed. New premium: ${new_premium:,.2f} (after any no-claim bonus)")

if __name__ == "__main__":
    main()
