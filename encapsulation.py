class Car:
    def __init__(self, make, model):
        self.make = make
        self.__model = model  # Private attribute

    def display_info(self):
        print(f"Car Make: {self.make}, Model: {self.model}")

    @property
    def model(self):
        return self.__model

    @model.setter
    def model(self, model):
        self.__model = model

# Usage
car = Car("Toyota", "Tata")
car.display_info()
car.model = "Honda"
print(car.model)