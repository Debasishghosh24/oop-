# import math
# class circle:
#     def __init__(self,radius):
#         self.radius = radius
#         def calculate_area(self):
#             return math.pi * self.radius**2
#         print("Area of circle:",calculate_area(self))
# c = circle(5)       

# c.calculate_area()  

class Student:
    def __init__(self, name, marks, roll_number):   # constructor
        self.name = name
        self.marks = marks
        self.roll_number = roll_number

    # method to display student details
    def display_details(self):
        print(f"Name: {self.name}")
        print(f"Roll No: {self.roll_number}")
        print(f"Marks: {self.marks}")

    # method to check grade
    def grade(self):
        if self.marks >= 90:
            return 'A'
        elif self.marks >= 80:
            return 'B'
        elif self.marks >= 70:
            return 'C'
        elif self.marks >= 60:
            return 'D'
        else:
            return 'F'


# create object(instance) of the Student class
student1 = Student("Debasish", 90, 6)
student2 = Student("Sayantan", 99, 8)
student3 = Student("Sourav", 85, 7)

# Access methods
student1.display_details()
print("Grade:", student1.grade())
print()

student2.display_details()
print("Grade:", student2.grade())
print()

student3.display_details()
print("Grade:", student3.grade())
