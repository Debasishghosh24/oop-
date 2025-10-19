# class Animal:
#     def __init__(self, name):
#         self.name = name

#     def info(self):
#         print("Animal name:", self.name)

# class Dog(Animal):
#     def sound(self, name, breed):
#         super().__init__(name)
#         self.breed = breed

#            # Inherited method
#     def details(self):
#         print(self.name, "is a", self.breed)

# d = Dog("Buddy", "Golden Retriever")
# d.info()      # Parent method
# d.details()   # Child method


class Animal:
    def __init__(self, name):
        self.name = name

    def info(self):
        print("Animal name:", self.name)


# Child class (inherits from Animal)
class Dog(Animal):
    def __init__(self, name, breed):
        # Call parent constructor
        super().__init__(name)
        self.breed = breed

    # Child-specific method
    def details(self):
        print(self.name, "is a", self.breed)


# Create Dog object
d = Dog("Buddy", "Golden Retriever")

# Access parent and child methods
d.info()      # Parent method
d.details()   # Child method


      