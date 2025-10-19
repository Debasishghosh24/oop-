from abc import ABC, abstractmethod
from datetime import datetime

class Employee(ABC):
    restaurant_name = "Bhai Bhai's Restaurant"
    location = "salboni, paschim medinipur"
    total_employees = 0

    def __init__(self, name, employee_id, salary, hours_worked):
        self.name = name
        self.employee_id = employee_id
        self.salary = salary
        self.hours_worked = hours_worked
        Employee.total_employees += 1

    @abstractmethod
    def calculate_salary(self):
        pass

    @abstractmethod
    def get_employee_details(self):
        pass

    def get_hours_worked(self):
        return self.hours_worked

    def update_hours(self, hours):
        self.hours_worked = hours
        print(f"✓ Updated {self.name}'s hours to {hours}")


class Chef(Employee):
    def __init__(self, name, employee_id, salary, hours_worked, specialization, dishes_prepared=0):
        super().__init__(name, employee_id, salary, hours_worked)
        self.specialization = specialization
        self.dishes_prepared = dishes_prepared
        self.bonus_per_dish = 5

    def prepare_dish(self, quantity=1):
        self.dishes_prepared += quantity
        print(f"✓ {self.name} prepared {quantity} {self.specialization} dish(es)")

    def calculate_salary(self):
        return self.salary + (self.dishes_prepared * self.bonus_per_dish)

    def get_employee_details(self):
        return (
            f"[Chef] Name: {self.name} | ID: {self.employee_id} | "
            f"Specialization: {self.specialization} | Dishes: {self.dishes_prepared} | "
            f"Salary: ${self.calculate_salary():,.2f}"
        )


class Waiter(Employee):
    def __init__(self, name, employee_id, salary, hours_worked, tables_assigned=0, tips_collected=0):
        super().__init__(name, employee_id, salary, hours_worked)
        self.tables_assigned = tables_assigned
        self.tips_collected = tips_collected

    def add_tips(self, tip_amount):
        self.tips_collected += tip_amount
        print(f"✓ {self.name} received ${tip_amount:.2f} in tips")

    def assign_table(self, table_number):
        self.tables_assigned += 1
        print(f"✓ Assigned Table #{table_number} to {self.name}")

    def calculate_salary(self):
        return self.salary + self.tips_collected

    def get_employee_details(self):
        return (
            f"[Waiter] Name: {self.name} | ID: {self.employee_id} | "
            f"Tables: {self.tables_assigned} | Tips: ${self.tips_collected:.2f} | "
            f"Salary: ${self.calculate_salary():,.2f}"
        )


class Manager(Employee):
    def __init__(self, name, employee_id, salary, hours_worked, department, team_size=0, bonus_percentage=0):
        super().__init__(name, employee_id, salary, hours_worked)
        self.department = department
        self.team_size = team_size
        self.bonus_percentage = bonus_percentage

    def set_bonus(self, bonus_percent):
        if 0 <= bonus_percent <= 50:
            self.bonus_percentage = bonus_percent
            print(f"✓ {self.name}'s bonus set to {bonus_percent}%")
        else:
            print("Bonus percentage must be between 0 and 50%")

    def add_team_member(self):
        self.team_size += 1
        print(f"{self.name} now manages {self.team_size} employees")

    def calculate_salary(self):
        bonus_amount = self.salary * (self.bonus_percentage / 100)
        return self.salary + bonus_amount

    def get_employee_details(self):
        return (
            f"[Manager] Name: {self.name} | ID: {self.employee_id} | "
            f"Dept: {self.department} | Team: {self.team_size} | Bonus: {self.bonus_percentage}% | "
            f"Salary: ${self.calculate_salary():,.2f}"
        )


def calculate_total_payroll(employees_list):
    if not employees_list:
        print("No employees to calculate payroll")
        return 0

    total = 0
    for emp in employees_list:
        total += emp.calculate_salary()
    return total

Employee.calculate_total_payroll = staticmethod(calculate_total_payroll)


class Restaurant:
    def __init__(self, name, location):
        Employee.restaurant_name = name
        Employee.location = location
        self.employees = []

    def hire_employee(self, employee):
        self.employees.append(employee)
        print(f"✓ Hired {employee.name} as {employee.__class__.__name__}")

    def display_all_employees(self):
        print("\n" + "=" * 50)
        print(f"EMPLOYEES IN {Employee.restaurant_name}")
        print("=" * 50)
        for emp in self.employees:
            print(emp.get_employee_details())

    def show_payroll_summary(self):
        total = Employee.calculate_total_payroll(self.employees)
        print("\n" + "=" * 50)
        print("PAYROLL SUMMARY")
        print("=" * 50)
        print(f"Restaurant: {Employee.restaurant_name}")
        print(f"Location: {Employee.location}")
        print(f"Total Employees: {Employee.total_employees}")
        print(f"Total Payroll: ${total:,.2f}")
        print("=" * 50)


# ---------------- DEMONSTRATION ----------------

print("=" * 70)
print("RESTAURANT MANAGEMENT SYSTEM - DEMONSTRATION")
print("=" * 70)

restaurant = Restaurant("The Golden Fork", "New York, NY")

# Hire employees
chef_1 = Chef("Debasish Ghosh", "CH001", 3500, 160, "Italian", 25)
chef_2 = Chef("shubhasish ghosh", "CH002", 3500, 160, "Chinese", 30)
chef_3 = Chef("sayantan banerjee", "CH003", 3500, 160, "Indian", 28)
waiter_1 = Waiter("Bodhisattava Das", "W001", 2500, 160, 5, 450)
waiter_2 = Waiter("Tuhin kanti roy", "W002", 2500, 160, 6, 520)
manager_1 = Manager("Souradip Dolai", "M001", 5000, 160, "Kitchen", 3, 15)
manager_2 = Manager("Sourish Pati", "M002", 5000, 160, "Service", 2, 12)

for emp in [chef_1, chef_2, chef_3, waiter_1, waiter_2, manager_1, manager_2]:
    restaurant.hire_employee(emp)

# Simulate work
chef_1.prepare_dish(3)
waiter_1.add_tips(40)
manager_1.set_bonus(18)

# Display and calculate
restaurant.display_all_employees()
restaurant.show_payroll_summary()
