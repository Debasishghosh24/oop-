# class  Dog:
#     sound = "bark"
# dog1 = Dog()
# print(dog1.sound)  


# class Dog:
#     species = "canine"
#     def __init__(self, name, age):
#         self.name = name
#         self.age = age
#     def bark(self):
#         print(f"{self.name} is barking")

# dog1 = Dog("Tommy", 6)
# dog1.bark()

# class student:
#     def __init__(self, name, age, grade):
#         self.name = name
#         self.age = age
#         self.grade = grade
#     def study(self, subject):
#         print(f"{self.name} is studying {subject}")
#     def get_info(self):
#         return f"Name: {self.name}, Age: {self.age}, Grade: {self.grade}"



# class Atm:
#     #constructor
#     def __init__(self):
#         self.pin = ''
#         self.balance = 0
#         print("Welcome to the ATM")
#     def menu(self):
#         user_input = input()
#         if user_input == '1':
#             self.set_pin()
#         elif user_input == '2':
#             self.deposit()
#         elif user_input == '3':
#             self.withdraw()
#         elif user_input == '4':
#             self.check_balance()
#         else:
#             print("Invalid option")

# def create_pin():
#     user_pin = input("Create your pin: ")
#     self.pin = user_pin

#     user_balance = int(input('enter balance'))
#     self.balance = user_balance

#     print("Pin created successfully")

#     obj = Atm()

class car:

    wheel = 4   # class variable

    def __init__ (self,brand,model,year):  # constructor
        self.brand = brand     # instance variable
        self.model = model
        self.year = year

        self.speed = 0       
    def accelerate(self, amount):
        self.speed += amount
        print(f"The car has accelerated. Current speed: {self.speed} km/h")

    def brake(self, amount):
        self.speed -= amount
        if self.speed < 0:
            self.speed = 0
        print(f"The car has slowed down. Current speed: {self.speed} km/h")

    def get_info(self):
        return f"{self.year} {self.brand} {self.model} - Current speed: {self.speed} km/h"

car1 = car("bmw", "Camry", 2020)     # creating object first car
car2 = car("audi", "A4", 2021)       # creating object second car

print(car1.get_info())
car1.accelerate(50)
car1.brake(20)

print(car2.get_info())
car2.accelerate(60)
car2.brake(30)

print(f"all cars have {car.wheel} wheels")