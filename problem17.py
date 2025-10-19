from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from enum import Enum
import time


class QuestionType(Enum):
    """Enum for different question types"""
    MCQ = "MCQ"
    TRUE_FALSE = "True-False"
    DESCRIPTIVE = "Descriptive"


class Question:
    """Represents a single question in an exam"""
    
    def __init__(self, question_text: str, options: List[str], 
                 correct_answer: str, marks: int, question_type: QuestionType):
        # Store question details
        self.question_text = question_text
        self.options = options  # List of possible answers
        self.correct_answer = correct_answer
        self.marks = marks
        self.question_type = question_type
        # Track statistics for analytics
        self.total_attempts = 0
        self.correct_attempts = 0
    
    def check_answer(self, student_answer: str) -> bool:
        """Check if the student's answer is correct"""
        is_correct = student_answer.strip().lower() == self.correct_answer.strip().lower()
        
        # Update statistics for analytics
        self.total_attempts += 1
        if is_correct:
            self.correct_attempts += 1
        
        return is_correct
    
    def get_accuracy(self) -> float:
        """Calculate accuracy percentage for this question"""
        if self.total_attempts == 0:
            return 0.0
        return (self.correct_attempts / self.total_attempts) * 100
    
    def __repr__(self) -> str:
        return f"Question({self.question_type.value}, {self.marks} marks)"


class Exam:
    """Represents an exam with multiple questions (COMPOSITION)"""
    
    def __init__(self, exam_id: str, subject: str, duration: int, 
                 total_marks: int, difficulty: str):
        self.exam_id = exam_id
        self.subject = subject
        self.duration = duration  # Duration in minutes
        self.total_marks = total_marks
        self.difficulty = difficulty  # Easy, Medium, Hard
        # COMPOSITION: Exam HAS-MANY Questions
        self.questions_list: List[Question] = []
        self.attempts: List['ExamAttempt'] = []  # Track all attempts
    
    def add_question(self, question: Question):
        """Add a question to the exam"""
        self.questions_list.append(question)
    
    def get_question_count(self) -> int:
        """Get total number of questions"""
        return len(self.questions_list)
    
    def __repr__(self) -> str:
        return f"Exam({self.subject}, {self.duration}min, {self.get_question_count()} questions)"


class Student:
    """Represents a student taking exams"""
    
    def __init__(self, student_id: str, name: str):
        self.student_id = student_id
        self.name = name
        self.exams_taken: List[Exam] = []  # List of exams attempted
        self.scores_history: Dict[str, List[float]] = {}  # {exam_id: [score1, score2]}
        self.attempt_history: List['ExamAttempt'] = []  # All exam attempts
    
    def can_attempt_exam(self, exam: Exam) -> tuple[bool, str]:
        """Check if student can attempt exam (max 2 attempts with cooling period)"""
        # Count attempts for this exam
        attempts_for_exam = [attempt for attempt in self.attempt_history 
                            if attempt.exam.exam_id == exam.exam_id]
        
        # Check if max attempts reached
        if len(attempts_for_exam) >= 2:
            return False, "Maximum 2 attempts allowed"
        
        # If this is second attempt, check cooling period (24 hours)
        if len(attempts_for_exam) == 1:
            last_attempt = attempts_for_exam[0]
            time_since_last = datetime.now() - last_attempt.end_time
            cooling_period = timedelta(hours=24)
            
            if time_since_last < cooling_period:
                remaining = cooling_period - time_since_last
                hours = remaining.seconds // 3600
                minutes = (remaining.seconds % 3600) // 60
                return False, f"Cooling period: Wait {hours}h {minutes}m before retry"
        
        return True, "You can attempt the exam"
    
    def add_exam_attempt(self, exam_attempt: 'ExamAttempt'):
        """Record an exam attempt"""
        self.attempt_history.append(exam_attempt)
        
        # Add to exams taken if first attempt
        if exam_attempt.exam not in self.exams_taken:
            self.exams_taken.append(exam_attempt.exam)
        
        # Update scores history
        if exam_attempt.exam.exam_id not in self.scores_history:
            self.scores_history[exam_attempt.exam.exam_id] = []
        self.scores_history[exam_attempt.exam.exam_id].append(exam_attempt.score)
    
    def get_best_score(self, exam_id: str) -> Optional[float]:
        """Get student's best score for an exam"""
        if exam_id in self.scores_history:
            return max(self.scores_history[exam_id])
        return None
    
    def __repr__(self) -> str:
        return f"Student({self.student_id}, {self.name})"


class ExamAttempt:
    """Represents a student's attempt at an exam"""
    
    def __init__(self, student: Student, exam: Exam):
        self.student = student
        self.exam = exam
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None
        self.answers_submitted: Dict[int, str] = {}  # {question_index: answer}
        self.score = 0.0
        self.is_submitted = False
        self.auto_submitted = False
    
    def submit_answer(self, question_index: int, answer: str):
        """Submit answer for a specific question"""
        if not self.is_submitted:
            self.answers_submitted[question_index] = answer
    
    def calculate_score(self) -> float:
        """Calculate total score by auto-grading MCQ and True-False questions"""
        total_score = 0.0
        
        for question_index, answer in self.answers_submitted.items():
            if question_index < len(self.exam.questions_list):
                question = self.exam.questions_list[question_index]
                
                # Auto-grade only MCQ and True-False questions
                if question.question_type in [QuestionType.MCQ, QuestionType.TRUE_FALSE]:
                    if question.check_answer(answer):
                        total_score += question.marks
        
        self.score = total_score
        return total_score
    
    def submit_exam(self, auto_submit: bool = False):
        """Submit the exam and calculate score"""
        if not self.is_submitted:
            self.end_time = datetime.now()
            self.is_submitted = True
            self.auto_submitted = auto_submit
            self.calculate_score()
            self.student.add_exam_attempt(self)
            self.exam.attempts.append(self)
    
    def get_duration_minutes(self) -> float:
        """Get how long the exam took in minutes"""
        if self.end_time:
            duration = (self.end_time - self.start_time).total_seconds() / 60
            return round(duration, 2)
        return 0.0
    
    def check_time_expired(self) -> bool:
        """Check if exam time has expired"""
        if self.is_submitted:
            return False
        
        elapsed = (datetime.now() - self.start_time).total_seconds() / 60
        return elapsed >= self.exam.duration
    
    def __repr__(self) -> str:
        return f"ExamAttempt({self.student.name}, {self.exam.subject}, Score: {self.score})"


class ExamSession:
    """Context manager for exam session - handles timing and auto-submit"""
    
    def __init__(self, exam_attempt: ExamAttempt):
        self.exam_attempt = exam_attempt
        self.timer_thread = None
    
    def __enter__(self):
        """Called when entering 'with' block - starts the timer"""
        print(f"\n{'='*70}")
        print(f"EXAM SESSION STARTED")
        print(f"{'='*70}")
        print(f"Student: {self.exam_attempt.student.name}")
        print(f"Exam: {self.exam_attempt.exam.subject}")
        print(f"Duration: {self.exam_attempt.exam.duration} minutes")
        print(f"Start Time: {self.exam_attempt.start_time.strftime('%H:%M:%S')}")
        print(f"{'='*70}\n")
        return self.exam_attempt
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Called when exiting 'with' block - auto-submits if not already submitted"""
        if not self.exam_attempt.is_submitted:
            # Check if time expired
            if self.exam_attempt.check_time_expired():
                print("\n⏰ TIME EXPIRED! Auto-submitting exam...")
                self.exam_attempt.submit_exam(auto_submit=True)
            else:
                print("\n✓ Submitting exam...")
                self.exam_attempt.submit_exam(auto_submit=False)
        
        print(f"\n{'='*70}")
        print(f"EXAM SESSION ENDED")
        print(f"{'='*70}")
        print(f"End Time: {self.exam_attempt.end_time.strftime('%H:%M:%S')}")
        print(f"Duration: {self.exam_attempt.get_duration_minutes()} minutes")
        print(f"Score: {self.exam_attempt.score}/{self.exam_attempt.exam.total_marks}")
        print(f"Auto-submitted: {'Yes' if self.exam_attempt.auto_submitted else 'No'}")
        print(f"{'='*70}\n")
        
        # Return False to not suppress any exceptions
        return False


class Result:
    """Represents the result of an exam attempt"""
    
    def __init__(self, exam_attempt: ExamAttempt):
        self.exam_attempt = exam_attempt
        self.marks_obtained = exam_attempt.score
        self.total_marks = exam_attempt.exam.total_marks
        self.percentage = self._calculate_percentage()
        self.grade = self._calculate_grade()
        self.rank = self._calculate_rank()
    
    def _calculate_percentage(self) -> float:
        """Calculate percentage score"""
        if self.total_marks == 0:
            return 0.0
        return (self.marks_obtained / self.total_marks) * 100
    
    def _calculate_grade(self) -> str:
        """Calculate letter grade based on percentage"""
        if self.percentage >= 90:
            return "A+"
        elif self.percentage >= 80:
            return "A"
        elif self.percentage >= 70:
            return "B"
        elif self.percentage >= 60:
            return "C"
        elif self.percentage >= 50:
            return "D"
        else:
            return "F"
    
    def _calculate_rank(self) -> int:
        """Calculate rank among all students who took this exam"""
        # Get all attempts for this exam
        all_attempts = self.exam_attempt.exam.attempts
        
        # Sort by score (highest first)
        sorted_attempts = sorted(all_attempts, key=lambda x: x.score, reverse=True)
        
        # Find rank (1-based index)
        for rank, attempt in enumerate(sorted_attempts, start=1):
            if attempt == self.exam_attempt:
                return rank
        
        return len(sorted_attempts)
    
    def is_passing(self, passing_percentage: float = 50.0) -> bool:
        """Check if student passed the exam"""
        return self.percentage >= passing_percentage
    
    def __repr__(self) -> str:
        return f"Result({self.exam_attempt.student.name}, {self.percentage:.1f}%, Grade: {self.grade}, Rank: {self.rank})"


class Certificate:
    """Certificate generated for passing students"""
    
    def __init__(self, result: Result, certificate_id: str):
        self.certificate_id = certificate_id
        self.result = result
        self.student = result.exam_attempt.student
        self.exam = result.exam_attempt.exam
        self.issue_date = datetime.now()
        self.is_valid = result.is_passing()
    
    def generate_certificate(self) -> str:
        """Generate a formatted certificate"""
        if not self.is_valid:
            return "Certificate cannot be generated - Student did not pass"
        
        cert = []
        cert.append("\n" + "=" * 70)
        cert.append("🏆 CERTIFICATE OF ACHIEVEMENT 🏆".center(70))
        cert.append("=" * 70)
        cert.append("")
        cert.append("This is to certify that".center(70))
        cert.append("")
        cert.append(self.student.name.upper().center(70))
        cert.append("")
        cert.append("has successfully completed".center(70))
        cert.append("")
        cert.append(self.exam.subject.upper().center(70))
        cert.append("")
        cert.append(f"Score: {self.result.marks_obtained}/{self.result.total_marks} ({self.result.percentage:.1f}%)".center(70))
        cert.append(f"Grade: {self.result.grade}".center(70))
        cert.append(f"Rank: {self.result.rank}".center(70))
        cert.append("")
        cert.append(f"Certificate ID: {self.certificate_id}".center(70))
        cert.append(f"Issue Date: {self.issue_date.strftime('%B %d, %Y')}".center(70))
        cert.append("")
        cert.append("=" * 70)
        
        return "\n".join(cert)
    
    def __repr__(self) -> str:
        return f"Certificate({self.certificate_id}, {self.student.name})"


class ExamAnalytics:
    """Provides analytics for exam performance"""
    
    def __init__(self, exam: Exam):
        self.exam = exam
    
    def get_question_wise_accuracy(self) -> List[Dict[str, Any]]:
        """Get accuracy percentage for each question"""
        analytics = []
        for i, question in enumerate(self.exam.questions_list):
            analytics.append({
                'question_number': i + 1,
                'question_text': question.question_text[:50] + "...",
                'accuracy': question.get_accuracy(),
                'attempts': question.total_attempts,
                'correct': question.correct_attempts
            })
        return analytics
    
    def get_difficulty_analysis(self) -> Dict[str, Any]:
        """Analyze if exam difficulty matches actual performance"""
        if not self.exam.attempts:
            return {'status': 'No attempts yet'}
        
        # Calculate average score percentage
        total_percentage = sum(
            (attempt.score / self.exam.total_marks) * 100 
            for attempt in self.exam.attempts
        )
        avg_percentage = total_percentage / len(self.exam.attempts)
        
        # Determine actual difficulty based on performance
        if avg_percentage >= 70:
            actual_difficulty = "Easy"
        elif avg_percentage >= 50:
            actual_difficulty = "Medium"
        else:
            actual_difficulty = "Hard"
        
        return {
            'set_difficulty': self.exam.difficulty,
            'actual_difficulty': actual_difficulty,
            'average_score': avg_percentage,
            'total_attempts': len(self.exam.attempts),
            'matches_expectation': self.exam.difficulty == actual_difficulty
        }
    
    def get_top_performers(self, top_n: int = 3) -> List[Dict[str, Any]]:
        """Get top N performers in the exam"""
        sorted_attempts = sorted(self.exam.attempts, key=lambda x: x.score, reverse=True)
        
        top_performers = []
        for i, attempt in enumerate(sorted_attempts[:top_n], start=1):
            percentage = (attempt.score / self.exam.total_marks) * 100
            top_performers.append({
                'rank': i,
                'student': attempt.student.name,
                'score': attempt.score,
                'percentage': percentage
            })
        
        return top_performers
    
    def generate_report(self) -> str:
        """Generate comprehensive analytics report"""
        report = []
        report.append("\n" + "=" * 70)
        report.append(f"EXAM ANALYTICS: {self.exam.subject}")
        report.append("=" * 70)
        
        # Basic stats
        report.append(f"\nExam ID: {self.exam.exam_id}")
        report.append(f"Difficulty Level: {self.exam.difficulty}")
        report.append(f"Total Questions: {len(self.exam.questions_list)}")
        report.append(f"Total Marks: {self.exam.total_marks}")
        report.append(f"Duration: {self.exam.duration} minutes")
        report.append(f"Total Attempts: {len(self.exam.attempts)}")
        
        # Difficulty Analysis
        report.append("\n" + "-" * 70)
        report.append("DIFFICULTY ANALYSIS")
        report.append("-" * 70)
        diff_analysis = self.get_difficulty_analysis()
        if 'status' not in diff_analysis:
            report.append(f"Set Difficulty: {diff_analysis['set_difficulty']}")
            report.append(f"Actual Difficulty: {diff_analysis['actual_difficulty']}")
            report.append(f"Average Score: {diff_analysis['average_score']:.1f}%")
            report.append(f"Matches Expectation: {'Yes' if diff_analysis['matches_expectation'] else 'No'}")
        
        # Top Performers
        report.append("\n" + "-" * 70)
        report.append("TOP PERFORMERS")
        report.append("-" * 70)
        top_performers = self.get_top_performers()
        for performer in top_performers:
            report.append(f"Rank {performer['rank']}: {performer['student']} - "
                         f"{performer['score']:.1f}/{self.exam.total_marks} "
                         f"({performer['percentage']:.1f}%)")
        
        # Question-wise Accuracy
        report.append("\n" + "-" * 70)
        report.append("QUESTION-WISE ACCURACY")
        report.append("-" * 70)
        question_analytics = self.get_question_wise_accuracy()
        for qa in question_analytics:
            report.append(f"Q{qa['question_number']}: {qa['accuracy']:.1f}% accuracy "
                         f"({qa['correct']}/{qa['attempts']} correct)")
        
        report.append("\n" + "=" * 70)
        
        return "\n".join(report)


# =============== DEMONSTRATION ===============

def main():
    """Demonstrate the Online Examination System"""
    
    print("=" * 70)
    print("ONLINE EXAMINATION SYSTEM DEMONSTRATION")
    print("=" * 70)
    
    # Create an exam
    python_exam = Exam(
        exam_id="EXAM001",
        subject="Python Programming Fundamentals",
        duration=30,  # 30 minutes
        total_marks=50,
        difficulty="Medium"
    )
    
    # Add MCQ questions
    q1 = Question(
        "What is the output of print(2 ** 3)?",
        ["6", "8", "9", "5"],
        "8",
        5,
        QuestionType.MCQ
    )
    python_exam.add_question(q1)
    
    q2 = Question(
        "Which keyword is used to define a function in Python?",
        ["function", "def", "func", "define"],
        "def",
        5,
        QuestionType.MCQ
    )
    python_exam.add_question(q2)
    
    q3 = Question(
        "Is Python case-sensitive?",
        ["True", "False"],
        "True",
        5,
        QuestionType.TRUE_FALSE
    )
    python_exam.add_question(q3)
    
    q4 = Question(
        "What is the correct file extension for Python files?",
        [".python", ".py", ".pt", ".pyt"],
        ".py",
        5,
        QuestionType.MCQ
    )
    python_exam.add_question(q4)
    
    q5 = Question(
        "Python is an interpreted language.",
        ["True", "False"],
        "True",
        5,
        QuestionType.TRUE_FALSE
    )
    python_exam.add_question(q5)
    
    # Add more questions to reach 50 marks
    for i in range(5):
        q = Question(
            f"Sample question {i+6}",
            ["Option A", "Option B", "Option C", "Option D"],
            "Option A",
            5,
            QuestionType.MCQ
        )
        python_exam.add_question(q)
    
    print(f"\n✓ Exam Created: {python_exam.subject}")
    print(f"  Questions: {python_exam.get_question_count()}")
    print(f"  Total Marks: {python_exam.total_marks}")
    print(f"  Duration: {python_exam.duration} minutes")
    
    # Create students
    student1 = Student("STU001", "Alice Johnson")
    student2 = Student("STU002", "Bob Smith")
    student3 = Student("STU003", "Charlie Brown")
    
    print(f"\n✓ Students Created: {student1.name}, {student2.name}, {student3.name}")
    
    # Student 1 takes the exam using context manager
    print("\n" + "=" * 70)
    print("STUDENT 1: TAKING EXAM WITH CONTEXT MANAGER")
    print("=" * 70)
    
    can_attempt, message = student1.can_attempt_exam(python_exam)
    print(f"Can attempt: {can_attempt} - {message}")
    
    if can_attempt:
        attempt1 = ExamAttempt(student1, python_exam)
        
        # Use context manager for exam session
        with ExamSession(attempt1) as exam_session:
            # Submit answers
            exam_session.submit_answer(0, "8")      # Correct
            exam_session.submit_answer(1, "def")    # Correct
            exam_session.submit_answer(2, "True")   # Correct
            exam_session.submit_answer(3, ".py")    # Correct
            exam_session.submit_answer(4, "True")   # Correct
            # Answer remaining questions
            for i in range(5, 10):
                exam_session.submit_answer(i, "Option A")  # Correct
            
            print("Answers submitted during exam session")
        
        # Context manager automatically submits the exam
        # Create result
        result1 = Result(attempt1)
        print(f"\nResult: {result1}")
        print(f"Percentage: {result1.percentage:.1f}%")
        print(f"Grade: {result1.grade}")
        print(f"Rank: {result1.rank}")
        
        # Generate certificate
        if result1.is_passing():
            cert1 = Certificate(result1, "CERT-001")
            print(cert1.generate_certificate())
    
    # Student 2 takes exam
    print("\n" + "=" * 70)
    print("STUDENT 2: TAKING EXAM")
    print("=" * 70)
    
    attempt2 = ExamAttempt(student2, python_exam)
    with ExamSession(attempt2) as exam_session:
        # Submit some correct and some wrong answers
        exam_session.submit_answer(0, "6")       # Wrong
        exam_session.submit_answer(1, "def")     # Correct
        exam_session.submit_answer(2, "False")   # Wrong
        exam_session.submit_answer(3, ".py")     # Correct
        exam_session.submit_answer(4, "True")    # Correct
        for i in range(5, 10):
            exam_session.submit_answer(i, "Option B")  # Wrong
    
    result2 = Result(attempt2)
    print(f"\nResult: {result2}")
    
    # Student 3 takes exam
    print("\n" + "=" * 70)
    print("STUDENT 3: TAKING EXAM")
    print("=" * 70)
    
    attempt3 = ExamAttempt(student3, python_exam)
    with ExamSession(attempt3) as exam_session:
        exam_session.submit_answer(0, "8")       # Correct
        exam_session.submit_answer(1, "function") # Wrong
        exam_session.submit_answer(2, "True")    # Correct
        exam_session.submit_answer(3, ".python") # Wrong
        exam_session.submit_answer(4, "False")   # Wrong
        for i in range(5, 10):
            exam_session.submit_answer(i, "Option A")  # Correct
    
    result3 = Result(attempt3)
    print(f"\nResult: {result3}")
    
    # Test retry policy
    print("\n" + "=" * 70)
    print("TESTING RETRY POLICY")
    print("=" * 70)
    
    # Student 2 tries to retake immediately
    can_retry, msg = student2.can_attempt_exam(python_exam)
    print(f"{student2.name} retry status: {msg}")
    
    # Simulate time passing (for demo, we'll just show the logic)
    print(f"\n{student2.name} has 1 attempt. Can retry after 24-hour cooling period.")
    
    # Show Student 1 trying third attempt (should be blocked)
    if len([a for a in student1.attempt_history if a.exam.exam_id == python_exam.exam_id]) < 2:
        print(f"{student1.name} can attempt again (1 attempt so far)")
    
    # Analytics
    print("\n")
    analytics = ExamAnalytics(python_exam)
    print(analytics.generate_report())
    
    # Show scores history
    print("\n" + "=" * 70)
    print("STUDENT SCORES HISTORY")
    print("=" * 70)
    for student in [student1, student2, student3]:
        best_score = student.get_best_score(python_exam.exam_id)
        if best_score is not None:
            print(f"{student.name}: Best Score = {best_score}/{python_exam.total_marks}")
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()