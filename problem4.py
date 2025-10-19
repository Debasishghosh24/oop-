from abc import ABC, abstractmethod
from datetime import datetime, timedelta
class Borrowable(ABC):
    
    # Daily fine for overdue items
    FINE_PER_DAY = 0.50  # $0.50 per day late
    BORROW_PERIOD = 14   # Can borrow for 14 days
    
    def __init__(self):
        
        self.is_borrowed = False       # Not borrowed yet
        self.borrower_name = None      # No borrower yet
        self.checkout_date = None      # No checkout date yet
        self.due_date = None           # No due date yet
    
    def check_out(self, borrower_name):
        if self.is_borrowed:
            print(f"✗ Item is already borrowed by {self.borrower_name}")
            return False
        
        # Set borrowing details
        self.is_borrowed = True
        self.borrower_name = borrower_name
        self.checkout_date = datetime.now()
        
        # Due date = today + 14 days
        self.due_date = self.checkout_date + timedelta(days=self.BORROW_PERIOD)
        
        print(f"✓ {self.__class__.__name__} checked out to {borrower_name}")
        print(f"  Due Date: {self.due_date.strftime('%Y-%m-%d')}")
        return True
    
    def return_item(self):
        if not self.is_borrowed:
            print("✗ Item is not borrowed!")
            return False
        
        # Get return date
        return_date = datetime.now()
        
        # Calculate days late
        days_late = (return_date - self.due_date).days
        
        # Show return message
        print(f"✓ {self.__class__.__name__} returned by {self.borrower_name}")
        
        # Calculate fine if overdue
        if days_late > 0:
            fine = days_late * self.FINE_PER_DAY
            print(f"  OVERDUE! {days_late} days late")
            print(f" Fine: ${fine:.2f} (${self.FINE_PER_DAY} per day)")
        else:
            print(f"✓ Returned on time!")
        
        # Reset borrowing data
        self.is_borrowed = False
        self.borrower_name = None
        self.checkout_date = None
        self.due_date = None
        
        return True
    
    def calculate_fine(self):
        
        if not self.is_borrowed:
            return 0.00
        
        # If due date is in past, calculate days late
        today = datetime.now()
        if today > self.due_date:
            days_late = (today - self.due_date).days
            fine = days_late * self.FINE_PER_DAY
            return fine
        
        return 0.00
class Downloadable(ABC):
    
    # Maximum downloads allowed (copy protection)
    MAX_DOWNLOADS = 10
    
    def __init__(self):
       
        self.file_size = 0           # Size in MB
        self.download_count = 0      # Times downloaded so far
        self.download_history = []   # Track who/when downloaded
    
    def download(self, downloader_name):
        # Check if download limit reached
        if self.download_count >= self.MAX_DOWNLOADS:
            print(f"✗ Download limit reached! ({self.MAX_DOWNLOADS} max)")
            return False
        
        # Add to download count
        self.download_count += 1
        download_record = {
            'downloader': downloader_name,
            'timestamp': datetime.now(),
            'file_size': self.file_size
        }
        self.download_history.append(download_record)
        
        print(f"✓ {self.__class__.__name__} downloaded by {downloader_name}")
        print(f"  File Size: {self.file_size} MB")
        print(f"  Downloads used: {self.download_count}/{self.MAX_DOWNLOADS}")
        return True
    
    def get_remaining_downloads(self):
        """Show how many downloads are left"""
        remaining = self.MAX_DOWNLOADS - self.download_count
        return remaining
    
    def show_download_history(self):
        """Display who downloaded and when"""
        print(f"\n Download History ({len(self.download_history)} downloads):")
        for record in self.download_history:
            timestamp = record['timestamp'].strftime('%Y-%m-%d %H:%M')
            print(f"  - {record['downloader']:20} on {timestamp}")
                  
class Physical(ABC):
    
    def __init__(self):
       
        self.shelf_location = "Unknown"  # Where stored
        self.condition = "new"           # Default condition
        self.conditions = ["new", "good", "worn", "damaged"]  # Valid conditions
    
    def set_shelf_location(self, location):
        self.shelf_location = location
        print(f"✓ Set shelf location to: {location}")
    
    def set_condition(self, condition):
        condition_lower = condition.lower()
        
        if condition_lower not in self.conditions:
            print(f"✗ Invalid condition! Must be: {', '.join(self.conditions)}")
            return False
        
        self.condition = condition_lower
        print(f"✓ Updated condition to: {self.condition}")
        return True
    
    def get_condition_emoji(self):
        """Return emoji based on condition"""
        emoji_map = {
            "new": "✨",
            "good": "👍",
            "worn": "⚠️",
            "damaged": "❌"
        }
        return emoji_map.get(self.condition, "?")



class EBook(Borrowable, Downloadable):
    
    def __init__(self, title, author, isbn, file_size):
        # Call both parent class constructors
        Borrowable.__init__(self)      # Initialize borrowable stuff
        Downloadable.__init__(self)    # Initialize downloadable stuff
        
        # EBook-specific attributes
        self.title = title
        self.author = author
        self.isbn = isbn
        self.file_size = file_size
        self.format = "PDF"  # EBook format
    
    def get_details(self):
        """Display EBook information"""
        status = " Available" if not self.is_borrowed else f" Borrowed by {self.borrower_name}"
        downloads_left = self.get_remaining_downloads()

class AudioBook(Borrowable, Downloadable):
    
    
    def __init__(self, title, author, isbn, file_size, duration_hours):
        # Call both parent class constructors
        Borrowable.__init__(self)
        Downloadable.__init__(self)
        
        # AudioBook-specific attributes
        self.title = title
        self.author = author
        self.isbn = isbn
        self.file_size = file_size
        self.format = "MP3"  # AudioBook format
        self.duration_hours = duration_hours
    
    def get_details(self):
        """Display AudioBook information"""
        status = " Available" if not self.is_borrowed else f"📥 Borrowed by {self.borrower_name}"
        downloads_left = self.get_remaining_downloads()

class PrintedBook(Borrowable, Physical):
    def __init__(self, title, author, isbn, pages):
        # Call both parent class constructors
        Borrowable.__init__(self)
        Physical.__init__(self)
        
        # Book-specific attributes
        self.title = title
        self.author = author
        self.isbn = isbn
        self.pages = pages
        self.publication_year = 2024
    
    def get_details(self):
        """Display Printed Book information"""
        status = " Available" if not self.is_borrowed else f"📥 Borrowed by {self.borrower_name}"
        condition_emoji = self.get_condition_emoji()

class Magazine(Physical):
    def __init__(self, title, issue_number, publication_date):
        # Call parent constructor
        Physical.__init__(self)
        
        # Magazine-specific attributes
        self.title = title
        self.issue_number = issue_number
        self.publication_date = publication_date
    
    def get_details(self):
        """Display Magazine information"""
        condition_emoji = self.get_condition_emoji()
class Library:
    
    def __init__(self, library_name):
        """Initialize library"""
        self.library_name = library_name
        self.items = []  # List of all items
    
    def add_item(self, item):
        """Add item to library collection"""
        self.items.append(item)
        print(f"✓ Added to {self.library_name}")
    
    def display_all_items(self):
        """Show all items in library"""
        print(f"\n{'='*70}")
        print(f"LIBRARY COLLECTION: {self.library_name}")
        print(f"{'='*70}")
        for item in self.items:
            print(item.get_details())
    
    def show_method_resolution_order(self):
        print(f"\n{'='*70}")
        print("METHOD RESOLUTION ORDER (MRO)")
        print(f"{'='*70}")
        
        mro_dict = {}
        
        for item in self.items:
            class_name = item.__class__.__name__
            if class_name not in mro_dict:
                mro = item.__class__.__mro__
                mro_dict[class_name] = mro
                
                print(f"\n{class_name}:")
                for i, cls in enumerate(mro, 1):
                    print(f"  {i}. {cls.__name__}")


print("=" * 70)
print("LIBRARY MANAGEMENT SYSTEM - MULTIPLE INHERITANCE")
print("=" * 70)

# Create library
library = Library("Central Library")


print("\n" + "=" * 70)
print("STEP 1: CREATING LIBRARY ITEMS")
print("=" * 70)

# Create EBook
print("\n Creating EBook...")
ebook = EBook("Python for Beginners", "John Smith", "EB001", 5)
library.add_item(ebook)

# Create AudioBook
print(" Creating AudioBook...")
audiobook = AudioBook("The Great Gatsby", "F. Scott Fitzgerald", "AB001", 150, 8)
library.add_item(audiobook)

# Create Printed Book
print(" Creating Printed Book...")
printed_book = PrintedBook("1984", "George Orwell", "PB001", 328)
printed_book.set_shelf_location("Aisle A, Shelf 2")
printed_book.set_condition("good")
library.add_item(printed_book)

# Create Magazine
print("  Creating Magazine...")
magazine = Magazine("National Geographic", 45, "2024-01-15")
magazine.set_shelf_location("Aisle C, Shelf 1")
magazine.set_condition("new")
library.add_item(magazine)
print("\n" + "=" * 70)
print("STEP 2: DISPLAYING ALL ITEMS")
print("=" * 70)
library.display_all_items()
print("\n" + "=" * 70)
print("STEP 3: BORROWING ITEMS (Borrowable Feature)")
print("=" * 70)

print("\n Checking out EBook...")
ebook.check_out("Alice Johnson")

print("\n Checking out Printed Book...")
printed_book.check_out("Bob Smith")
print("\n" + "=" * 70)
print("STEP 4: DOWNLOADING ITEMS (Downloadable Feature)")
print("=" * 70)

print("\n  Downloading EBook...")
ebook.download("Charlie Brown")

print("\n  Downloading AudioBook...")
audiobook.download("Diana Prince")

print("\n Download History for AudioBook:")
audiobook.show_download_history()
print("\n" + "=" * 70)
print("STEP 5: PHYSICAL ITEM FEATURES")
print("=" * 70)

print(f"\nPrinted Book Location: {printed_book.shelf_location}")
print(f"Printed Book Condition: {printed_book.condition}")

print(f"\nMagazine Location: {magazine.shelf_location}")
print(f"Magazine Condition: {magazine.condition}")

print("\n" + "=" * 70)
print("STEP 6: FINE CALCULATION FOR OVERDUE ITEMS")
print("=" * 70)

print(f"\nEBook Fine (if overdue): ${ebook.calculate_fine():.2f}")
print(f"Printed Book Fine (if overdue): ${printed_book.calculate_fine():.2f}")
print("\n" + "=" * 70)
print("STEP 7: RETURNING ITEMS")
print("=" * 70)

print("\n Returning EBook...")
ebook.return_item()

print("\n Returning Printed Book...")
printed_book.return_item()
print("\n" + "=" * 70)
print("STEP 8: UPDATED ITEM STATUS")
print("=" * 70)
library.display_all_items()
print("\n" + "=" * 70)
print("STEP 9: METHOD RESOLUTION ORDER (MRO)")
print("=" * 70)
library.show_method_resolution_order()


print("\n" + "=" * 70)
print("KEY CONCEPTS - 12TH GRADE EXPLANATION")
print("=" * 70)
