class Animal:
    def speak(self):
        print("generic sound")
class Dog(Animal):
    def speak(self):
        print("bark")
class Cat(Animal):
    def speak(self):
        print("meow")
# Create instances
dog = Dog()
cat = Cat() 