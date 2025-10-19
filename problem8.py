from datetime import datetime, timedelta
from typing import List
from enum import Enum

# ============ CUSTOM EXCEPTIONS ============
class BankingException(Exception):
    """Base exception for all banking errors"""
    pass

class InsufficientFundsError(BankingException):
    """Raised when account doesn't have enough money"""
    pass

class InvalidTransactionError(BankingException):
    """Raised when transaction is invalid"""
    pass

class OverdraftLimitError(BankingException):
    """Raised when exceeding overdraft limit"""
    pass

class MinimumBalanceError(BankingException):
    """Raised when balance goes below minimum"""
    pass

class WithdrawalLimitError(BankingException):
    """Raised when exceeding withdrawal limit"""
    pass


# ============ TRANSACTION CLASS (Composition) ============
class TransactionType(Enum):
    """Types of transactions"""
    DEPOSIT = "Deposit"
    WITHDRAWAL = "Withdrawal"
    TRANSFER = "Transfer"
    INTEREST = "Interest"
    PENALTY = "Penalty"

class Transaction:
    """Represents a single transaction in account history"""
    
    def __init__(self, transaction_type, amount, description, balance_after):
        # Type of transaction (deposit, withdrawal, etc.)
        self.transaction_type = transaction_type
        # Amount of money involved
        self.amount = amount
        # Description of transaction
        self.description = description
        # Account balance after this transaction
        self.balance_after = balance_after
        # Timestamp when transaction occurred
        self.timestamp = datetime.now()
    
    def __str__(self):
        """Display transaction nicely"""
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {self.transaction_type.value:12} | Amount: ${self.amount:8.2f} | Balance: ${self.balance_after:8.2f} | {self.description}"


# ============ BASE BANK ACCOUNT CLASS ============
class BankAccount:
    """Abstract base class for all bank accounts"""
    
    # Class variable: auto-increment account numbers
    account_counter = 1000
    
    def __init__(self, account_holder, initial_balance):
        # Generate unique account number
        BankAccount.account_counter += 1
        self._account_number = BankAccount.account_counter
        # Account holder's name
        self._account_holder = account_holder
        # Current balance (private - cannot modify directly)
        self._balance = initial_balance
        # List of transactions (Composition)
        self.transaction_history = []
        
        # Record initial deposit
        initial_transaction = Transaction(
            TransactionType.DEPOSIT,
            initial_balance,
            "Account opened",
            self._balance
        )
        self.transaction_history.append(initial_transaction)
        
        print(f"✅ {self.__class__.__name__} created for {account_holder}")
        print(f"   Account Number: {self._account_number}")
    
    # ============ PROPERTY DECORATORS ============
    @property
    def account_number(self):
        """Get account number (read-only)"""
        return self._account_number
    
    @property
    def account_holder(self):
        """Get account holder name (read-only)"""
        return self._account_holder
    
    @property
    def balance(self):
        """Get balance (read-only from outside) - returns current balance"""
        return self._balance
    
    # ============ PRIVATE METHODS ============
    def _add_transaction(self, transaction_type, amount, description):
        """Private method: record transaction in history"""
        # Create transaction object
        transaction = Transaction(transaction_type, amount, description, self._balance)
        # Add to history list
        self.transaction_history.append(transaction)
        print(f"📝 Transaction recorded: {description}")
    
    def _validate_amount(self, amount):
        """Private method: validate transaction amount"""
        # Amount must be positive number
        if amount <= 0:
            raise InvalidTransactionError("Amount must be greater than 0")
        return True
    
    # ============ ABSTRACT METHODS (to be implemented by child classes) ============
    def deposit(self, amount):
        """Deposit money - child classes must implement"""
        raise NotImplementedError("Child class must implement deposit()")
    
    def withdraw(self, amount):
        """Withdraw money - child classes must implement"""
        raise NotImplementedError("Child class must implement withdraw()")
    
    def transfer(self, recipient_account, amount):
        """Transfer money to another account - child classes must implement"""
        raise NotImplementedError("Child class must implement transfer()")
    
    # ============ COMMON METHODS ============
    def view_balance(self):
        """Display current balance"""
        print(f"💰 {self._account_holder}'s Balance: ${self._balance:.2f}")
        return self._balance
    
    def view_transaction_history(self):
        """Display all transactions"""
        print(f"\n{'='*100}")
        print(f"📋 Transaction History for Account {self._account_number} ({self._account_holder})")
        print(f"{'='*100}")
        
        if not self.transaction_history:
            print("No transactions yet")
            return
        
        # Loop through each transaction
        for i, transaction in enumerate(self.transaction_history, 1):
            print(f"{i}. {transaction}")
        
        print(f"{'='*100}\n")
    
    # ============ MAGIC METHODS ============
    def __str__(self):
        """User-friendly string representation"""
        return f"{self.__class__.__name__} | Account#: {self._account_number} | Holder: {self._account_holder} | Balance: ${self._balance:.2f}"
    
    def __repr__(self):
        """Developer-friendly string representation"""
        return f"{self.__class__.__name__}(account_number={self._account_number}, account_holder='{self._account_holder}', balance={self._balance:.2f})"


# ============ SAVINGS ACCOUNT ============
class SavingsAccount(BankAccount):
    """Account that earns interest but has withdrawal limits"""
    
    def __init__(self, account_holder, initial_balance, interest_rate, minimum_balance, withdrawal_limit):
        # Call parent constructor
        super().__init__(account_holder, initial_balance)
        # Annual interest rate (e.g., 3.5 means 3.5%)
        self.interest_rate = interest_rate
        # Minimum balance that must be maintained
        self.minimum_balance = minimum_balance
        # Maximum amount that can be withdrawn per month
        self.withdrawal_limit = withdrawal_limit
        # Track withdrawals this month
        self.withdrawals_this_month = 0
        # Track current month
        self.last_withdrawal_month = datetime.now().month
    
    def _calculate_interest(self):
        """Private method: calculate interest on balance"""
        # Interest = Balance × (Rate/100) / 12 (monthly interest)
        monthly_interest = self._balance * (self.interest_rate / 100) / 12
        return monthly_interest
    
    def deposit(self, amount):
        """Deposit money into savings account"""
        try:
            # Validate amount is positive
            self._validate_amount(amount)
            
            # Add to balance
            self._balance += amount
            
            # Record transaction
            self._add_transaction(
                TransactionType.DEPOSIT,
                amount,
                f"Deposit of ${amount:.2f}"
            )
            
            print(f"✅ Deposit successful! New balance: ${self._balance:.2f}")
            return self._balance
        
        except InvalidTransactionError as e:
            print(f"❌ Deposit failed: {e}")
            raise
    
    def withdraw(self, amount):
        """Withdraw money with limits"""
        try:
            # Validate amount
            self._validate_amount(amount)
            
            # Check if month changed - reset withdrawal counter
            current_month = datetime.now().month
            if current_month != self.last_withdrawal_month:
                self.withdrawals_this_month = 0
                self.last_withdrawal_month = current_month
            
            # Check if exceeds withdrawal limit for month
            if self.withdrawals_this_month + amount > self.withdrawal_limit:
                raise WithdrawalLimitError(
                    f"Monthly withdrawal limit is ${self.withdrawal_limit}. "
                    f"Already withdrawn: ${self.withdrawals_this_month:.2f}"
                )
            
            # Check if has enough funds
            if amount > self._balance:
                raise InsufficientFundsError(
                    f"Cannot withdraw ${amount:.2f}. "
                    f"Available balance: ${self._balance:.2f}"
                )
            
            # Check if withdrawal would go below minimum balance
            if self._balance - amount < self.minimum_balance:
                raise MinimumBalanceError(
                    f"Cannot withdraw. Minimum balance of ${self.minimum_balance:.2f} must be maintained. "
                    f"Current balance: ${self._balance:.2f}"
                )
            
            # All checks passed - withdraw
            self._balance -= amount
            self.withdrawals_this_month += amount
            
            # Record transaction
            self._add_transaction(
                TransactionType.WITHDRAWAL,
                amount,
                f"Withdrawal of ${amount:.2f}"
            )
            
            print(f"✅ Withdrawal successful! New balance: ${self._balance:.2f}")
            print(f"   Monthly withdrawals: ${self.withdrawals_this_month:.2f}/${self.withdrawal_limit:.2f}")
            return self._balance
        
        except (InsufficientFundsError, WithdrawalLimitError, MinimumBalanceError) as e:
            print(f"❌ Withdrawal failed: {e}")
            raise
    
    def transfer(self, recipient_account, amount):
        """Transfer money to another account"""
        try:
            # Withdraw from this account (will do all checks)
            self.withdraw(amount)
            
            # Deposit to recipient account
            recipient_account.deposit(amount)
            
            # Record transfer
            self._add_transaction(
                TransactionType.TRANSFER,
                amount,
                f"Transfer to Account {recipient_account.account_number}"
            )
            
            print(f"✅ Transfer successful! ${amount:.2f} sent to Account {recipient_account.account_number}")
            return True
        
        except Exception as e:
            print(f"❌ Transfer failed: {e}")
            raise
    
    def apply_interest(self):
        """Apply monthly interest to account"""
        # Calculate interest using private method
        interest = self._calculate_interest()
        
        # Add interest to balance
        self._balance += interest
        
        # Record interest transaction
        self._add_transaction(
            TransactionType.INTEREST,
            interest,
            f"Interest earned at {self.interest_rate}%"
        )
        
        print(f"✅ Interest applied! Amount: ${interest:.2f}")
        print(f"   New balance: ${self._balance:.2f}")
        return interest


# ============ CURRENT ACCOUNT ============
class CurrentAccount(BankAccount):
    """Account for businesses with overdraft facility"""
    
    def __init__(self, account_holder, initial_balance, overdraft_limit, transaction_fee):
        # Call parent constructor
        super().__init__(account_holder, initial_balance)
        # How much below 0 the account can go
        self.overdraft_limit = overdraft_limit
        # Fee charged per transaction
        self.transaction_fee = transaction_fee
    
    def deposit(self, amount):
        """Deposit money"""
        try:
            self._validate_amount(amount)
            
            # Add to balance
            self._balance += amount
            
            # Deduct transaction fee
            self._balance -= self.transaction_fee
            
            # Record transaction
            self._add_transaction(
                TransactionType.DEPOSIT,
                amount,
                f"Deposit of ${amount:.2f} (Fee: ${self.transaction_fee:.2f})"
            )
            
            print(f"✅ Deposit successful! New balance: ${self._balance:.2f}")
            return self._balance
        
        except InvalidTransactionError as e:
            print(f"❌ Deposit failed: {e}")
            raise
    
    def withdraw(self, amount):
        """Withdraw money (overdraft allowed)"""
        try:
            self._validate_amount(amount)
            
            # Check if withdrawal would exceed overdraft limit
            if self._balance - amount < -self.overdraft_limit:
                raise OverdraftLimitError(
                    f"Overdraft limit is ${self.overdraft_limit:.2f}. "
                    f"Cannot withdraw ${amount:.2f}. "
                    f"Current balance: ${self._balance:.2f}"
                )
            
            # Withdraw
            self._balance -= amount
            
            # Deduct transaction fee
            self._balance -= self.transaction_fee
            
            # Record transaction
            self._add_transaction(
                TransactionType.WITHDRAWAL,
                amount,
                f"Withdrawal of ${amount:.2f} (Fee: ${self.transaction_fee:.2f})"
            )
            
            # Show if in overdraft
            if self._balance < 0:
                print(f"⚠️ Withdrawal successful! Balance: ${self._balance:.2f} (OVERDRAFT)")
            else:
                print(f"✅ Withdrawal successful! New balance: ${self._balance:.2f}")
            
            return self._balance
        
        except (InvalidTransactionError, OverdraftLimitError) as e:
            print(f"❌ Withdrawal failed: {e}")
            raise
    
    def transfer(self, recipient_account, amount):
        """Transfer money to another account"""
        try:
            self.withdraw(amount)
            recipient_account.deposit(amount)
            
            self._add_transaction(
                TransactionType.TRANSFER,
                amount,
                f"Transfer to Account {recipient_account.account_number}"
            )
            
            print(f"✅ Transfer successful! ${amount:.2f} sent to Account {recipient_account.account_number}")
            return True
        
        except Exception as e:
            print(f"❌ Transfer failed: {e}")
            raise


# ============ FIXED DEPOSIT ============
class FixedDeposit(BankAccount):
    """Account where money is locked for a period"""
    
    def __init__(self, account_holder, initial_balance, lock_period_days, interest_rate, penalty_percentage):
        # Call parent constructor
        super().__init__(account_holder, initial_balance)
        # How many days until maturity
        self.lock_period_days = lock_period_days
        # Date when deposit matures
        self.maturity_date = datetime.now() + timedelta(days=lock_period_days)
        # Annual interest rate
        self.interest_rate = interest_rate
        # Penalty for early withdrawal (e.g., 5 means 5% of interest)
        self.penalty_percentage = penalty_percentage
        # Calculate maturity amount
        self.maturity_amount = self._calculate_maturity_amount()
    
    def _calculate_maturity_amount(self):
        """Private method: calculate how much will be available at maturity"""
        # Interest earned over lock period
        total_interest = self._balance * (self.interest_rate / 100) * (self.lock_period_days / 365)
        # Maturity amount = Principal + Interest
        return self._balance + total_interest
    
    def deposit(self, amount):
        """Cannot deposit more to a fixed deposit"""
        print("❌ Cannot deposit to a Fixed Deposit account. Account is locked.")
        raise InvalidTransactionError("Fixed Deposit account is locked")
    
    def withdraw(self, amount):
        """Withdraw with penalties if before maturity"""
        try:
            self._validate_amount(amount)
            
            # Check if still locked
            if datetime.now() < self.maturity_date:
                # Calculate penalty
                days_remaining = (self.maturity_date - datetime.now()).days
                penalty = self._balance * (self.penalty_percentage / 100)
                
                print(f"⚠️ Account is still locked! Maturity date: {self.maturity_date.strftime('%Y-%m-%d')}")
                print(f"   Days remaining: {days_remaining}")
                print(f"   Early withdrawal penalty: ${penalty:.2f}")
                
                # Confirm withdrawal
                response = input("Do you want to proceed with early withdrawal? (yes/no): ")
                
                if response.lower() == "yes":
                    # Apply penalty
                    self._balance -= penalty
                    self._balance -= amount
                    
                    self._add_transaction(
                        TransactionType.PENALTY,
                        penalty,
                        f"Early withdrawal penalty ({self.penalty_percentage}%)"
                    )
                    
                    self._add_transaction(
                        TransactionType.WITHDRAWAL,
                        amount,
                        f"Early withdrawal of ${amount:.2f}"
                    )
                    
                    print(f"✅ Withdrawal successful! New balance: ${self._balance:.2f}")
                    return self._balance
                else:
                    print("❌ Withdrawal cancelled")
                    return self._balance
            else:
                # Matured - can withdraw normally
                if amount > self._balance:
                    raise InsufficientFundsError(f"Cannot withdraw ${amount:.2f}. Available: ${self._balance:.2f}")
                
                self._balance -= amount
                
                self._add_transaction(
                    TransactionType.WITHDRAWAL,
                    amount,
                    f"Withdrawal from matured Fixed Deposit"
                )
                
                print(f"✅ Withdrawal successful! New balance: ${self._balance:.2f}")
                return self._balance
        
        except Exception as e:
            print(f"❌ Withdrawal failed: {e}")
            raise
    
    def transfer(self, recipient_account, amount):
        """Cannot transfer from a locked fixed deposit"""
        print("❌ Cannot transfer from a locked Fixed Deposit account.")
        raise InvalidTransactionError("Fixed Deposit account is locked")
    
    def check_maturity_status(self):
        """Check if deposit has matured"""
        days_left = (self.maturity_date - datetime.now()).days
        
        if datetime.now() >= self.maturity_date:
            print(f"✅ Fixed Deposit has MATURED!")
            print(f"   Principal: ${self._balance:.2f}")
            print(f"   Interest earned: ${self.maturity_amount - self._balance:.2f}")
            print(f"   Maturity amount: ${self.maturity_amount:.2f}")
        else:
            print(f"⏳ Fixed Deposit is LOCKED for {days_left} more days")
            print(f"   Maturity date: {self.maturity_date.strftime('%Y-%m-%d %H:%M')}")
            print(f"   Maturity amount: ${self.maturity_amount:.2f}")


# ============ STUDENT ACCOUNT ============
class StudentAccount(BankAccount):
    """Special account for students with free transactions and allowance"""
    
    def __init__(self, account_holder, initial_balance, parent_guardian, monthly_allowance):
        # Call parent constructor
        super().__init__(account_holder, initial_balance)
        # Parent or guardian name
        self.parent_guardian = parent_guardian
        # Monthly allowance amount
        self.monthly_allowance = monthly_allowance
        # Track if allowance given this month
        self.allowance_given_month = datetime.now().month
        # Free transactions per month
        self.free_transactions = 5
        # Track transactions this month
        self.transactions_this_month = 0
    
    def deposit(self, amount):
        """Deposit money - no transaction fee"""
        try:
            self._validate_amount(amount)
            
            # Add to balance
            self._balance += amount
            
            # Record transaction
            self._add_transaction(
                TransactionType.DEPOSIT,
                amount,
                f"Deposit of ${amount:.2f} (Free)"
            )
            
            print(f"✅ Deposit successful! New balance: ${self._balance:.2f}")
            print(f"   ✨ Free transaction (no fee)")
            return self._balance
        
        except InvalidTransactionError as e:
            print(f"❌ Deposit failed: {e}")
            raise
    
    def withdraw(self, amount):
        """Withdraw money - limited free transactions"""
        try:
            self._validate_amount(amount)
            
            # Check if month changed - reset counter
            current_month = datetime.now().month
            if current_month != self.allowance_given_month:
                self.transactions_this_month = 0
                self.allowance_given_month = current_month
            
            # Check if has enough funds
            if amount > self._balance:
                raise InsufficientFundsError(
                    f"Cannot withdraw ${amount:.2f}. Available: ${self._balance:.2f}"
                )
            
            # Withdraw
            self._balance -= amount
            self.transactions_this_month += 1
            
            # Record transaction
            self._add_transaction(
                TransactionType.WITHDRAWAL,
                amount,
                f"Withdrawal of ${amount:.2f}"
            )
            
            # Show free transactions status
            transactions_left = max(0, self.free_transactions - self.transactions_this_month)
            print(f"✅ Withdrawal successful! New balance: ${self._balance:.2f}")
            print(f"   Free transactions left: {transactions_left}/{self.free_transactions}")
            
            return self._balance
        
        except InsufficientFundsError as e:
            print(f"❌ Withdrawal failed: {e}")
            raise
    
    def transfer(self, recipient_account, amount):
        """Transfer money"""
        try:
            self.withdraw(amount)
            recipient_account.deposit(amount)
            
            self._add_transaction(
                TransactionType.TRANSFER,
                amount,
                f"Transfer to Account {recipient_account.account_number}"
            )
            
            print(f"✅ Transfer successful! ${amount:.2f} sent to Account {recipient_account.account_number}")
            return True
        
        except Exception as e:
            print(f"❌ Transfer failed: {e}")
            raise
    
    def receive_monthly_allowance(self):
        """Receive allowance from parent/guardian"""
        # Check if month changed
        current_month = datetime.now().month
        if current_month == self.allowance_given_month:
            print(f"⚠️ Allowance already given this month!")
            return
        
        # Add allowance to balance
        self._balance += self.monthly_allowance
        self.allowance_given_month = current_month
        
        # Record as deposit
        self._add_transaction(
            TransactionType.DEPOSIT,
            self.monthly_allowance,
            f"Monthly allowance from {self.parent_guardian}"
        )
        
        print(f"✅ Monthly allowance received! Amount: ${self.monthly_allowance:.2f}")
        print(f"   From: {self.parent_guardian}")
        print(f"   New balance: ${self._balance:.2f}")


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 100)
    print("🏦 MODERN BANKING SYSTEM DEMO")
    print("=" * 100)
    
    # Create different account types
    print("\n--- Creating Accounts ---")
    savings = SavingsAccount("Alice Johnson", 5000, interest_rate=3.5, minimum_balance=1000, withdrawal_limit=2000)
    current = CurrentAccount("Bob Smith", 10000, overdraft_limit=5000, transaction_fee=5)
    student = StudentAccount("Charlie Brown", 500, parent_guardian="John Brown", monthly_allowance=100)
    fixed = FixedDeposit("Diana Prince", 2000, lock_period_days=10, interest_rate=6.0, penalty_percentage=2)
    
    # Display accounts using __str__ and __repr__
    print(f"\n--- Account Information (__str__) ---")
    print(savings)
    print(current)
    print(student)
    print(fixed)
    
    print(f"\n--- Developer View (__repr__) ---")
    print(repr(savings))
    print(repr(current))
    
    # Test Savings Account
    print(f"\n{'='*100}")
    print("TEST 1: SAVINGS ACCOUNT - Deposit and Withdrawal")
    print(f"{'='*100}")
    savings.deposit(500)
    savings.view_balance()
    try:
        savings.withdraw(2500)  # Exceeds limit
    except WithdrawalLimitError:
        pass
    
    try:
        savings.withdraw(5500)  # Exceeds minimum balance
    except MinimumBalanceError:
        pass
    
    savings.withdraw(1000)  # Valid withdrawal
    savings.apply_interest()
    
    # Test Current Account
    print(f"\n{'='*100}")
    print("TEST 2: CURRENT ACCOUNT - Overdraft Feature")
    print(f"{'='*100}")
    current.withdraw(12000)  # Overdraft allowed
    current.view_balance()
    
    # Test Student Account
    print(f"\n{'='*100}")
    print("TEST 3: STUDENT ACCOUNT - Allowance and Free Transactions")
    print(f"{'='*100}")
    student.withdraw(100)
    student.receive_monthly_allowance()
    student.view_balance()
    
    # Test Transfer
    print(f"\n{'='*100}")
    print("TEST 4: TRANSFER - Between Accounts")
    print(f"{'='*100}")
    try:
        savings.transfer(student, 500)
    except Exception as e:
        print(f"Error: {e}")
    
    # Test Fixed Deposit
    print(f"\n{'='*100}")
    print("TEST 5: FIXED DEPOSIT - Lock Period and Maturity")
    print(f"{'='*100}")
    fixed.check_maturity_status()
    try:
        fixed.deposit(1000)  # Should fail - locked
    except InvalidTransactionError:
        pass
    
    # Test Exception Handling
    print(f"\n{'='*100}")
    print("TEST 6: EXCEPTION HANDLING - Various Error Scenarios")
    print(f"{'='*100}")
    
    try:
        savings.withdraw(-100)  # Negative amount
    except InvalidTransactionError:
        pass
    
    try:
        savings.withdraw(10000)  # Insufficient funds
    except InsufficientFundsError:
        pass
    
    # View transaction history
    print(f"\n{'='*100}")
    print("TEST 7: TRANSACTION HISTORY")
    print(f"{'='*100}")
    savings.view_transaction_history()
    student.view_transaction_history()