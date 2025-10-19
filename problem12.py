from datetime import datetime
from enum import Enum
from typing import List, Optional

# ============ ENUMS FOR GRADES ============
class Grade(Enum):
    """Letter grades and their point values"""
    A = 4.0              # Excellent
    B = 3.0              # Good
    C = 2.0              # Satisfactory
    D = 1.0              # Passing
    F = 0.0              # Failing
    INCOMPLETE = None    # Not yet graded

class SemesterType(Enum):
    """Types of semesters"""
    SPRING = "Spring"
    SUMMER = "Summer"
    FALL = "Fall"


# ============ COURSE CLASS ============
class Course:
    """Represents a university course"""
    
    # Class variable: all courses in the system
    all_courses = []
    
    def __init__(self, course_code, name, credits, instructor, max_students, prerequisites=None):
        # Unique course identifier (e.g., "CS101")
        self.course_code = course_code
        # Full course name
        self.name = name
        # Credit hours (typically 3-4)
        self.credits = credits
        # Instructor teaching this course
        self.instructor = instructor
        # Maximum students allowed
        self.max_students = max_students
        # List of courses that must be completed first
        self.prerequisites = prerequisites if prerequisites else []
        # Students currently enrolled (Composition)
        self.enrolled_students = []
        # Waiting list when course is full
        self.waiting_list = []
        # Course description
        self.description = ""
        
        # Add to global courses list
        Course.all_courses.append(self)
        
        print(f"✅ Course '{name}' ({course_code}) created")
    
    def get_available_seats(self):
        """Get number of available seats"""
        # Available = Max - Enrolled
        return self.max_students - len(self.enrolled_students)
    
    def is_full(self):
        """Check if course is at capacity"""
        # Return True if enrolled = max
        return len(self.enrolled_students) >= self.max_students
    
    def add_to_waiting_list(self, student):
        """Add student to waiting list if course full"""
        # Check if already on waiting list
        if student in self.waiting_list:
            print(f"⚠️ {student.name} already on waiting list")
            return False
        
        # Add to waiting list
        self.waiting_list.append(student)
        print(f"📋 {student.name} added to waiting list (Position: {len(self.waiting_list)})")
        
        return True
    
    def process_waiting_list(self):
        """Promote student from waiting list when seat opens"""
        # Check if waiting list has students AND course has space
        if self.waiting_list and not self.is_full():
            # Get first student from waiting list
            student = self.waiting_list.pop(0)
            
            # Add to enrolled students
            self.enrolled_students.append(student)
            
            print(f"✅ {student.name} promoted from waiting list!")
            
            return student
        
        return None
    
    def __str__(self):
        """Display course information"""
        seats_info = f"({self.get_available_seats()}/{self.max_students} seats available)"
        return f"{self.course_code}: {self.name} | Credits: {self.credits} | Instructor: {self.instructor.name} | {seats_info}"


# ============ INSTRUCTOR CLASS ============
class Instructor:
    """Represents a university instructor"""
    
    # Class variable: all instructors
    all_instructors = []
    # Class variable: total instructors
    instructor_counter = 1000
    
    def __init__(self, name, department):
        # Auto-generate unique employee ID
        Instructor.instructor_counter += 1
        self.employee_id = Instructor.instructor_counter
        # Instructor's name
        self.name = name
        # Department (Computer Science, Math, etc.)
        self.department = department
        # List of courses teaching (Composition)
        self.courses_teaching = []
        # Average rating from students (1-5)
        self.ratings = 0
        # Total number of ratings
        self.rating_count = 0
        
        # Add to global list
        Instructor.all_instructors.append(self)
        
        print(f"✅ Instructor '{name}' registered (ID: {self.employee_id})")
    
    def add_course(self, course):
        """Add course to instructor's teaching list"""
        # Check if already teaching
        if course not in self.courses_teaching:
            # Add course
            self.courses_teaching.append(course)
            print(f"📚 {self.name} assigned to teach {course.course_code}")
    
    def update_rating(self, rating):
        """Update instructor rating from student feedback"""
        # rating is 1-5 stars
        # Increment rating count
        self.rating_count += 1
        
        # Calculate new average rating
        self.ratings = (self.ratings * (self.rating_count - 1) + rating) / self.rating_count
        
        print(f"⭐ {self.name}'s rating updated to {self.ratings:.2f}")
    
    def __str__(self):
        """Display instructor information"""
        return f"Dr. {self.name} (ID: {self.employee_id}) | Department: {self.department} | Rating: ⭐{self.ratings:.2f}"


# ============ ENROLLMENT CLASS (Composition) ============
class Enrollment:
    """Represents a student's enrollment in a course"""
    
    def __init__(self, student, course, semester):
        # Which student
        self.student = student
        # Which course
        self.course = course
        # Which semester (Fall 2024, Spring 2025, etc.)
        self.semester = semester
        # Grade received (initially incomplete)
        self.grade = Grade.INCOMPLETE
        # Attendance percentage (0-100%)
        self.attendance_percentage = 0
        # When enrollment was created
        self.enrollment_date = datetime.now()
    
    def submit_grade(self, grade):
        """Submit final grade for this enrollment"""
        # grade is a Grade enum
        self.grade = grade
        
        print(f"📝 {self.student.name} received {grade.name} in {self.course.course_code}")
    
    def update_attendance(self, percentage):
        """Update attendance percentage"""
        # Validate percentage (0-100)
        if 0 <= percentage <= 100:
            self.attendance_percentage = percentage
            print(f"📊 {self.student.name}'s attendance: {percentage}%")
        else:
            print(f"❌ Invalid attendance percentage: {percentage}")
    
    def __str__(self):
        """Display enrollment information"""
        return f"{self.course.course_code} - {self.student.name} | Grade: {self.grade.name if self.grade else 'N/A'} | Attendance: {self.attendance_percentage}%"


# ============ SEMESTER CLASS ============
class Semester:
    """Manages all enrollments in a semester"""
    
    def __init__(self, year, semester_type):
        # Academic year (e.g., 2024)
        self.year = year
        # Type of semester (Spring, Summer, Fall)
        self.semester_type = semester_type
        # List of enrollments this semester (Composition)
        self.enrollments = []
        # Maximum credits per student this semester
        self.max_credits_per_student = 20
    
    def add_enrollment(self, enrollment):
        """Add enrollment to semester"""
        # Add to enrollments list
        self.enrollments.append(enrollment)
        print(f"📋 Enrollment added: {enrollment}")
    
    def get_enrollments_for_student(self, student):
        """Get all enrollments for a student this semester"""
        # Filter enrollments for this student
        student_enrollments = [e for e in self.enrollments if e.student == student]
        
        return student_enrollments
    
    def get_total_credits_for_student(self, student):
        """Calculate total credits enrolled by student this semester"""
        # Get all enrollments for student
        enrollments = self.get_enrollments_for_student(student)
        
        # Sum up credits from all courses
        total_credits = sum([e.course.credits for e in enrollments])
        
        return total_credits
    
    def validate_credit_limit(self, student, new_course):
        """Check if adding course exceeds credit limit"""
        # Get current credits
        current_credits = self.get_total_credits_for_student(student)
        
        # Check if adding new course would exceed limit
        if current_credits + new_course.credits > self.max_credits_per_student:
            print(f"❌ Credit limit exceeded! Current: {current_credits}, Limit: {self.max_credits_per_student}")
            return False
        
        return True  # OK to add
    
    def display_enrollments(self):
        """Display all enrollments for this semester"""
        print(f"\n{'='*70}")
        print(f"📚 ENROLLMENTS - {self.semester_type.value} {self.year}")
        print(f"{'='*70}")
        
        if not self.enrollments:
            print("No enrollments")
            return
        
        # Group by student
        student_enrollments = {}
        for enrollment in self.enrollments:
            student_name = enrollment.student.name
            if student_name not in student_enrollments:
                student_enrollments[student_name] = []
            student_enrollments[student_name].append(enrollment)
        
        # Display each student's enrollments
        for student_name, enrollments in student_enrollments.items():
            total_credits = sum([e.course.credits for e in enrollments])
            print(f"\n{student_name} ({total_credits} credits):")
            for enrollment in enrollments:
                print(f"  • {enrollment}")
        
        print(f"{'='*70}\n")
    
    def __str__(self):
        """Display semester information"""
        return f"{self.semester_type.value} {self.year} ({len(self.enrollments)} enrollments)"


# ============ STUDENT CLASS ============
class Student:
    """Represents a university student"""
    
    # Class variable: auto-increment student ID
    student_counter = 100000
    # Class variable: all students
    all_students = []
    
    def __init__(self, name, major):
        # Auto-generate unique student ID
        Student.student_counter += 1
        self.student_id = Student.student_counter
        # Student's name
        self.name = name
        # Major/degree program
        self.major = major
        # List of enrolled courses (Composition)
        self.enrolled_courses = []
        # List of completed courses (Composition)
        self.completed_courses = []
        # Grade point average (1.0 to 4.0)
        self.gpa = 0.0
        # List of all enrollments across semesters
        self.enrollments = []
        
        # Add to global students list
        Student.all_students.append(self)
        
        print(f"✅ Student '{name}' registered (ID: {self.student_id})")
    
    def check_prerequisites(self, course):
        """Check if student has completed prerequisite courses"""
        # If course has no prerequisites, it's always allowed
        if not course.prerequisites:
            print(f"✅ No prerequisites for {course.course_code}")
            return True
        
        # Check if student completed each prerequisite
        for prerequisite in course.prerequisites:
            # Check if prerequisite is in completed courses
            if prerequisite not in self.completed_courses:
                print(f"❌ {self.name} has not completed {prerequisite.course_code}")
                return False
        
        print(f"✅ All prerequisites satisfied for {course.course_code}")
        return True
    
    def enroll_in_course(self, course, semester):
        """Enroll student in a course"""
        # Check prerequisites first
        if not self.check_prerequisites(course):
            return None
        
        # Check credit limit for semester
        if not semester.validate_credit_limit(self, course):
            return None
        
        # Check if already enrolled
        if course in self.enrolled_courses:
            print(f"⚠️ {self.name} already enrolled in {course.course_code}")
            return None
        
        # Check if course has space
        if course.is_full():
            # Add to waiting list
            course.add_to_waiting_list(self)
            print(f"⚠️ Course full! {self.name} added to waiting list")
            return None
        
        # Add to enrolled courses
        self.enrolled_courses.append(course)
        
        # Add to course's student list
        course.enrolled_students.append(self)
        
        # Create enrollment record
        enrollment = Enrollment(self, course, semester)
        self.enrollments.append(enrollment)
        semester.add_enrollment(enrollment)
        
        print(f"✅ {self.name} enrolled in {course.course_code}")
        
        return enrollment
    
    def complete_course(self, course, grade):
        """Mark a course as completed with a grade"""
        # Move from enrolled to completed
        if course in self.enrolled_courses:
            self.enrolled_courses.remove(course)
        
        # Add to completed courses
        if course not in self.completed_courses:
            self.completed_courses.append(course)
        
        # Find enrollment and submit grade
        for enrollment in self.enrollments:
            if enrollment.course == course:
                enrollment.submit_grade(grade)
                break
        
        # Recalculate GPA
        self.calculate_gpa()
        
        print(f"✅ {self.name} completed {course.course_code}")
    
    def calculate_gpa(self):
        """Calculate GPA from all completed courses"""
        if not self.enrollments:
            self.gpa = 0.0
            return
        
        # Sum up grade points and credits
        total_grade_points = 0
        total_credits = 0
        
        # Loop through all enrollments
        for enrollment in self.enrollments:
            # Skip incomplete grades
            if enrollment.grade == Grade.INCOMPLETE:
                continue
            
            # Add: grade_value × course_credits
            total_grade_points += enrollment.grade.value * enrollment.course.credits
            # Add course credits
            total_credits += enrollment.course.credits
        
        # GPA = Total grade points / Total credits
        if total_credits > 0:
            self.gpa = total_grade_points / total_credits
        else:
            self.gpa = 0.0
        
        print(f"📊 {self.name}'s GPA updated: {self.gpa:.2f}")
    
    @classmethod
    def generate_transcript(cls, student):
        """Class method: generate complete transcript for student"""
        print(f"\n{'='*70}")
        print(f"📜 ACADEMIC TRANSCRIPT")
        print(f"{'='*70}")
        print(f"Student: {student.name}")
        print(f"ID: {student.student_id}")
        print(f"Major: {student.major}")
        print(f"{'='*70}")
        
        # Group enrollments by course
        print(f"\nCOURSES COMPLETED:")
        if not student.enrollments:
            print("No courses completed")
        else:
            for enrollment in student.enrollments:
                if enrollment.grade != Grade.INCOMPLETE:
                    print(f"  {enrollment.course.course_code}: {enrollment.course.name}")
                    print(f"    Grade: {enrollment.grade.name} | Credits: {enrollment.course.credits}")
        
        print(f"\n{'='*70}")
        print(f"CUMULATIVE GPA: {student.gpa:.2f}")
        print(f"{'='*70}\n")
    
    def __eq__(self, other):
        """Compare students by GPA (magic method)"""
        # Return True if both have same GPA
        # This allows: if student1 == student2 (compares GPA)
        return self.gpa == other.gpa
    
    def __lt__(self, other):
        """Less than comparison by GPA"""
        # Return True if this student's GPA < other's GPA
        return self.gpa < other.gpa
    
    def __gt__(self, other):
        """Greater than comparison by GPA"""
        # Return True if this student's GPA > other's GPA
        return self.gpa > other.gpa
    
    def __le__(self, other):
        """Less than or equal comparison by GPA"""
        return self.gpa <= other.gpa
    
    def __ge__(self, other):
        """Greater than or equal comparison by GPA"""
        return self.gpa >= other.gpa
    
    def __str__(self):
        """Display student information"""
        return f"Student: {self.name} (ID: {self.student_id}) | Major: {self.major} | GPA: {self.gpa:.2f}"


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 70)
    print("🎓 UNIVERSITY COURSE MANAGEMENT SYSTEM DEMO")
    print("=" * 70)
    
    # Create instructors
    print("\n--- Creating Instructors ---")
    prof_smith = Instructor("Dr. Smith", "Computer Science")
    prof_johnson = Instructor("Dr. Johnson", "Mathematics")
    prof_williams = Instructor("Dr. Williams", "Computer Science")
    
    # Create courses
    print("\n--- Creating Courses ---")
    cs101 = Course("CS101", "Introduction to Programming", 3, prof_smith, max_students=2)
    cs201 = Course("CS201", "Data Structures", 3, prof_williams, max_students=2, prerequisites=[])
    math101 = Course("MATH101", "Calculus I", 4, prof_johnson, max_students=3)
    
    # Add prerequisites (CS201 requires CS101)
    cs201.prerequisites.append(cs101)
    
    # Create semester
    print("\n--- Creating Semester ---")
    fall_2024 = Semester(2024, SemesterType.FALL)
    
    # Create students
    print("\n--- Creating Students ---")
    student1 = Student("Alice Kumar", "Computer Science")
    student2 = Student("Bob Smith", "Computer Science")
    student3 = Student("Charlie Brown", "Mathematics")
    student4 = Student("Diana Prince", "Computer Science")
    
    # Test 1: Basic enrollment
    print(f"\n{'='*70}")
    print("TEST 1: BASIC ENROLLMENT")
    print(f"{'='*70}")
    
    enr1 = student1.enroll_in_course(cs101, fall_2024)
    enr2 = student2.enroll_in_course(cs101, fall_2024)
    enr3 = student1.enroll_in_course(math101, fall_2024)
    
    # Test 2: Waiting list when course is full
    print(f"\n{'='*70}")
    print("TEST 2: WAITING LIST (Course Full)")
    print(f"{'='*70}")
    
    student3.enroll_in_course(cs101, fall_2024)  # Should go to waiting list
    
    # Test 3: Prerequisite checking
    print(f"\n{'='*70}")
    print("TEST 3: PREREQUISITE CHECKING")
    print(f"{'='*70}")
    
    student3.enroll_in_course(cs201, fall_2024)  # Should fail - hasn't completed CS101
    
    # Test 4: Credit limit validation
    print(f"\n{'='*70}")
    print("TEST 4: CREDIT LIMIT VALIDATION (Max 20 credits)")
    print(f"{'='*70}")
    
    student1.enroll_in_course(cs201, fall_2024)  # 3+4+3 = 10 credits (OK)
    cs302 = Course("CS302", "Advanced Programming", 15, prof_smith, max_students=5)
    student1.enroll_in_course(cs302, fall_2024)  # 10+15 = 25 (Exceeds limit)
    
    # Display semester enrollments
    print(f"\n{'='*70}")
    print("TEST 5: SEMESTER ENROLLMENTS")
    print(f"{'='*70}")
    
    fall_2024.display_enrollments()
    
    # Test 6: Grade submission and GPA calculation
    print(f"\n{'='*70}")
    print("TEST 6: GRADE SUBMISSION & GPA CALCULATION")
    print(f"{'='*70}")
    
    if enr1:
        student1.complete_course(cs101, Grade.A)      # A = 4.0
    if enr3:
        student1.complete_course(math101, Grade.B)    # B = 3.0
    
    print(f"\nStudent 1 Grades:")
    print(f"CS101: Grade A (4.0) × 3 credits = 12.0 points")
    print(f"MATH101: Grade B (3.0) × 4 credits = 12.0 points")
    print(f"Total GPA: (12.0 + 12.0) / (3 + 4) = {student1.gpa:.2f}")
    
    # Test 7: Generate transcript
    print(f"\n{'='*70}")
    print("TEST 7: GENERATE TRANSCRIPT (Class Method)")
    print(f"{'='*70}")
    
    Student.generate_transcript(student1)
    
    # Test 8: Compare students by GPA using __eq__, __lt__, __gt__
    print(f"\n{'='*70}")
    print("TEST 8: COMPARE STUDENTS BY GPA (Magic Methods)")
    print(f"{'='*70}")
    
    if enr2:
        student2.complete_course(cs101, Grade.A)
    
    print(f"\n{student1}")
    print(f"{student2}")
    
    # Test __eq__
    if student1 == student2:
        print(f"✅ {student1.name} and {student2.name} have the same GPA")
    else:
        print(f"❌ {student1.name} and {student2.name} have different GPAs")
    
    # Test __gt__
    if student1 > student2:
        print(f"✅ {student1.name}'s GPA ({student1.gpa:.2f}) > {student2.name}'s GPA ({student2.gpa:.2f})")
    elif student1 < student2:
        print(f"❌ {student1.name}'s GPA ({student1.gpa:.2f}) < {student2.name}'s GPA ({student2.gpa:.2f})")
    
    # Test 9: Waiting list promotion
    print(f"\n{'='*70}")
    print("TEST 9: WAITING LIST PROMOTION")
    print(f"{'='*70}")
    
    print(f"\nCourse {cs101.course_code} status:")
    print(f"  Enrolled: {len(cs101.enrolled_students)}/{cs101.max_students}")
    print(f"  Waiting list: {len(cs101.waiting_list)}")
    
    # Remove a student to open a seat
    if student1 in cs101.enrolled_students:
        cs101.enrolled_students.remove(student1)
        print(f"\n{student1.name} dropped from {cs101.course_code}")
        print(f"  Enrolled: {len(cs101.enrolled_students)}/{cs101.max_students}")
    
    # Process waiting list
    promoted = cs101.process_waiting_list()
    if promoted:
        print(f"  Waiting list: {len(cs101.waiting_list)}")
    
    # Test 10: Get all students sorted by GPA
    print(f"\n{'='*70}")
    print("TEST 10: RANKING STUDENTS BY GPA")
    print(f"{'='*70}")
    
    # Get all students with valid GPAs
    students = [s for s in Student.all_students if s.enrollments]
    
    # Sort by GPA (descending)
    students_sorted = sorted(students, key=lambda s: s.gpa, reverse=True)
    
    print(f"\nClass Rankings (by GPA):")
    for rank, student in enumerate(students_sorted, 1):
        print(f"  {rank}. {student}")