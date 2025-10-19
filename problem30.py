from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import math

# -------------------------------
# Instructor
# -------------------------------
@dataclass
class Instructor:
    # unique id for the instructor (string)
    instructor_id: str
    # instructor's name
    name: str
    # list of subjects instructor can teach
    subjects: List[str] = field(default_factory=list)
    # list of Course objects the instructor is teaching
    courses_teaching: List["Course"] = field(default_factory=list)
    # rating (out of 5)
    rating: float = 5.0
    # years of teaching experience
    experience: int = 0

    def assign_course(self, course: "Course"):
        # add course to instructor's teaching list if not already present
        if course not in self.courses_teaching:
            self.courses_teaching.append(course)
            # keep course.instructor consistent
            course.instructor = self

# -------------------------------
# Submission
# -------------------------------
@dataclass
class Submission:
    # reference to Student who submitted
    student: "Student"
    # timestamp when submitted
    submitted_date: datetime
    # URL or path to submitted file
    file_url: str
    # marks obtained before penalty (float)
    marks_obtained: Optional[float] = None
    # textual feedback from grader/instructor
    feedback: Optional[str] = None

    def days_late(self, deadline: datetime) -> int:
        """
        Calculate days late as integer number of days past deadline.
        If submitted on or before the deadline, return 0.
        We use ceil for partial days to count any partial day as a full late day.
        """
        delta = self.submitted_date - deadline
        # if not late, return 0
        if delta.total_seconds() <= 0:
            return 0
        # calculate days, rounding up any partial day
        return math.ceil(delta.total_seconds() / 86400.0)

    def apply_late_penalty(self, deadline: datetime, per_day_penalty_fraction: float = 0.10) -> Optional[float]:
        """
        Apply late penalty to marks_obtained based on days late and penalty fraction per day.
        Example: 10% per day => per_day_penalty_fraction = 0.10
        If marks_obtained is None, return None.
        Penalty reduces marks; cannot go below 0.
        """
        if self.marks_obtained is None:
            return None
        days = self.days_late(deadline)
        penalty_fraction = per_day_penalty_fraction * days
        penalized = max(0.0, self.marks_obtained * (1.0 - penalty_fraction))
        # record penalized marks as marks_obtained (overwrite)
        self.marks_obtained = round(penalized, 2)
        return self.marks_obtained

# -------------------------------
# Assignment
# -------------------------------
@dataclass
class Assignment:
    # unique id for assignment
    assignment_id: str
    # reference to owning course
    course: "Course"
    # title and description
    title: str
    description: str
    # deadline datetime
    deadline: datetime
    # maximum marks for this assignment
    max_marks: float
    # submissions mapping student_id -> Submission
    submissions: Dict[str, Submission] = field(default_factory=dict)

    def submit(self, student: "Student", file_url: str, submitted_date: Optional[datetime] = None) -> Submission:
        """
        Create a Submission for a student. If student re-submits, overwrite previous submission.
        """
        submitted_date = submitted_date or datetime.now()
        sub = Submission(student=student, submitted_date=submitted_date, file_url=file_url)
        self.submissions[student.student_id] = sub
        # register submission in student's records
        student.submissions.setdefault(self.assignment_id, sub)
        return sub

    def grade_submission(self, student: "Student", raw_marks: float, per_day_penalty_fraction: float = 0.10) -> Optional[float]:
        """
        Grade a student's submission by assigning raw marks (out of max_marks),
        then apply late penalty if late. Return final marks or None if no submission.
        """
        sub = self.submissions.get(student.student_id)
        if not sub:
            return None
        # clamp raw_marks to [0, max_marks]
        raw_marks = max(0.0, min(raw_marks, self.max_marks))
        sub.marks_obtained = raw_marks
        # apply late penalty based on deadline
        final = sub.apply_late_penalty(self.deadline, per_day_penalty_fraction)
        return final

# -------------------------------
# LiveSession
# -------------------------------
@dataclass
class LiveSession:
    # unique session id
    session_id: str
    # course the session belongs to
    course: "Course"
    # scheduled datetime
    date_time: datetime
    # duration in minutes
    duration_minutes: int
    # url to recording (optional until after session)
    recording_url: Optional[str] = None
    # attendees: list of student IDs who attended
    attendees: List[str] = field(default_factory=list)
    # simple chat log (list of (timestamp, student_id, message))
    chat_log: List[tuple] = field(default_factory=list)

    def mark_attendance(self, present_student_ids: List[str]):
        """
        Automatically mark attendance for students who appear in present_student_ids.
        For each student in present_student_ids, record them in session.attendees and
        in course attendance tracking.
        """
        for sid in present_student_ids:
            if sid not in self.attendees:
                self.attendees.append(sid)
            # update course attendance record for student
            self.course.attendance_record.setdefault(sid, []).append(self.session_id)

    def log_chat(self, student_id: str, message: str):
        """
        Append chat message with timestamp and student id to chat_log.
        """
        self.chat_log.append((datetime.now(), student_id, message))

# -------------------------------
# Student
# -------------------------------
@dataclass
class Student:
    # unique student id
    student_id: str
    # student name
    name: str
    # courses the student is enrolled in (course_id -> Course)
    enrolled_courses: Dict[str, "Course"] = field(default_factory=dict)
    # attendance_record mapping course_id -> list of live_session_ids attended
    attendance_record: Dict[str, List[str]] = field(default_factory=dict)
    # grades mapping course_id -> mapping component -> marks
    grades: Dict[str, Dict[str, float]] = field(default_factory=dict)
    # learning progress mapping course_id -> number of lessons completed
    learning_progress: Dict[str, int] = field(default_factory=dict)
    # submissions mapping assignment_id -> Submission
    submissions: Dict[str, Submission] = field(default_factory=dict)

    def enroll(self, course: "Course"):
        """
        Enroll student in course: add to course.enrolled_students and student's enrolled_courses.
        """
        if self.student_id not in course.enrolled_students:
            course.enrolled_students[self.student_id] = self
            self.enrolled_courses[course.course_id] = course
            # initialize attendance and progress entries
            self.attendance_record.setdefault(course.course_id, [])
            self.learning_progress.setdefault(course.course_id, 0)
            self.grades.setdefault(course.course_id, {})

    def complete_lesson(self, course: "Course", lessons: int = 1):
        """
        Mark lessons completed in course by incrementing learning_progress.
        """
        if course.course_id not in self.enrolled_courses:
            raise ValueError("Student not enrolled in course")
        self.learning_progress[course.course_id] = self.learning_progress.get(course.course_id, 0) + lessons

    def attendance_percentage(self, course: "Course") -> float:
        """
        Compute attendance percentage as (attended_sessions / total_live_sessions) * 100.
        If there are no live sessions, returns 0.0.
        """
        total_sessions = len(course.live_sessions)
        if total_sessions == 0:
            return 0.0
        attended = len(self.attendance_record.get(course.course_id, []))
        return round((attended / total_sessions) * 100.0, 2)

    def progress_percentage(self, course: "Course") -> float:
        """
        Calculate learning progress: completed lessons / total lessons * 100.
        If course.total_lessons is zero, return 0.0.
        """
        completed = self.learning_progress.get(course.course_id, 0)
        total = course.total_lessons
        if total == 0:
            return 0.0
        return round((completed / total) * 100.0, 2)

# -------------------------------
# Course
# -------------------------------
@dataclass
class Course:
    # unique course id
    course_id: str
    # course title
    title: str
    # instructor assigned (may be set later)
    instructor: Optional[Instructor] = None
    # enrolled students mapping student_id -> Student
    enrolled_students: Dict[str, Student] = field(default_factory=dict)
    # schedule placeholder (could be list/dict). For simplicity, not enforced
    schedule: Dict = field(default_factory=dict)
    # syllabus text or structure
    syllabus: str = ""
    # assignments mapping assignment_id -> Assignment
    assignments: Dict[str, Assignment] = field(default_factory=dict)
    # live sessions list
    live_sessions: List[LiveSession] = field(default_factory=list)
    # attendance_record mapping student_id -> list of live_session_ids (kept by LiveSession.mark_attendance as well)
    attendance_record: Dict[str, List[str]] = field(default_factory=dict)
    # total number of lessons in the course (for progress)
    total_lessons: int = 0
    # grading_weights: mapping of component name -> fraction (should sum to 1.0)
    # e.g., {"assignments":0.4, "quizzes":0.2, "exams":0.4}
    grading_weights: Dict[str, float] = field(default_factory=lambda: {"assignments": 0.6, "quizzes": 0.0, "exams": 0.4})

    def add_live_session(self, session: LiveSession):
        """
        Add a LiveSession to the course and keep bidirectional link.
        """
        if session not in self.live_sessions:
            self.live_sessions.append(session)

    def add_assignment(self, assignment: Assignment):
        """
        Add an assignment to the course and set its course reference.
        """
        self.assignments[assignment.assignment_id] = assignment
        assignment.course = self

    def calculate_final_grade_for_student(self, student: Student) -> Optional[float]:
        """
        Compute final grade using grading_weights and available marks.
        We support only 'assignments', 'quizzes' and 'exams' as components.
        - For assignments: average of all assignment marks (after penalty) / sum of max marks then scaled.
        - For other components (quizzes/exams) we would expect entries in student.grades[course_id].
        Returns final grade percentage (0-100) or None if no data.
        """
        cid = self.course_id
        if cid not in student.grades:
            return None

        # compute assignment component
        assignment_weight = self.grading_weights.get("assignments", 0.0)
        total_assignment_marks = 0.0
        total_assignment_max = 0.0
        for aid, assign in self.assignments.items():
            sub = assign.submissions.get(student.student_id)
            if sub and sub.marks_obtained is not None:
                total_assignment_marks += sub.marks_obtained
            # accumulate max marks regardless of submission to scale properly
            total_assignment_max += assign.max_marks

        assignment_score_pct = 0.0
        if total_assignment_max > 0:
            # percentage score on assignments (0-100)
            assignment_score_pct = (total_assignment_marks / total_assignment_max) * 100.0

        # other components (quizzes/exams) expected in student.grades[course_id]
        quizzes_pct = student.grades[cid].get("quizzes", 0.0)
        exams_pct = student.grades[cid].get("exams", 0.0)

        # weighted aggregation into final percent
        final_pct = (assignment_score_pct * assignment_weight +
                     quizzes_pct * self.grading_weights.get("quizzes", 0.0) +
                     exams_pct * self.grading_weights.get("exams", 0.0))
        return round(final_pct, 2)

# -------------------------------
# Small demonstration / demo
# -------------------------------
def demo():
    # create instructor
    inst = Instructor(instructor_id="I001", name="Dr. Smith", subjects=["Math", "CS"], experience=10)

    # create course with 10 lessons and grading weights
    course = Course(course_id="C101", title="Intro to Algorithms", total_lessons=10,
                    grading_weights={"assignments": 0.5, "quizzes": 0.1, "exams": 0.4})
    # assign instructor to course
    inst.assign_course(course)

    # create students
    s1 = Student(student_id="S001", name="Alice")
    s2 = Student(student_id="S002", name="Bob")

    # enroll students
    s1.enroll(course)
    s2.enroll(course)

    # create live sessions and auto-mark attendance for s1 only in first session
    sess1 = LiveSession(session_id="L001", course=course, date_time=datetime.now(), duration_minutes=60)
    course.add_live_session(sess1)
    sess1.mark_attendance([s1.student_id])  # only Alice attended

    # second live session: both attend
    sess2 = LiveSession(session_id="L002", course=course, date_time=datetime.now() + timedelta(days=7), duration_minutes=60)
    course.add_live_session(sess2)
    sess2.mark_attendance([s1.student_id, s2.student_id])

    # students complete lessons (Alice completes 6 lessons, Bob completes 3)
    for _ in range(6):
        s1.complete_lesson(course)
    for _ in range(3):
        s2.complete_lesson(course)

    # create assignments with deadlines
    a1 = Assignment(assignment_id="A001", course=course, title="HW1", description="Problem set 1",
                    deadline=datetime.now() + timedelta(days=2), max_marks=100)
    a2 = Assignment(assignment_id="A002", course=course, title="HW2", description="Problem set 2",
                    deadline=datetime.now() + timedelta(days=5), max_marks=100)
    course.add_assignment(a1)
    course.add_assignment(a2)

    # Alice submits HW1 on time
    sub_a1_s1 = a1.submit(s1, file_url="alice_hw1.pdf", submitted_date=datetime.now() + timedelta(days=1))
    # Bob submits HW1 late by 2 days
    sub_a1_s2 = a1.submit(s2, file_url="bob_hw1.pdf", submitted_date=datetime.now() + timedelta(days=4))

    # Grade submissions: Alice gets 90, Bob gets 95 raw but will get late penalty
    a1.grade_submission(s1, raw_marks=90)
    a1.grade_submission(s2, raw_marks=95)  # will be penalized (2 days late => 20% penalty)

    # Simulate quizzes/exams recorded manually into student grades (percentages)
    s1.grades[course.course_id]["quizzes"] = 85.0
    s1.grades[course.course_id]["exams"] = 88.0
    s2.grades[course.course_id]["quizzes"] = 70.0
    s2.grades[course.course_id]["exams"] = 75.0

    # compute attendance and progress
    print(f"{s1.name} attendance %: {s1.attendance_percentage(course)}")
    print(f"{s2.name} attendance %: {s2.attendance_percentage(course)}")
    print(f"{s1.name} progress %: {s1.progress_percentage(course)}")
    print(f"{s2.name} progress %: {s2.progress_percentage(course)}")

    # compute final grades
    final_s1 = course.calculate_final_grade_for_student(s1)
    final_s2 = course.calculate_final_grade_for_student(s2)
    print(f"{s1.name} final grade: {final_s1}%")
    print(f"{s2.name} final grade: {final_s2}%")

    # show submissions and applied penalties
    print("Submissions A1:")
    for sid, sub in a1.submissions.items():
        print(f" Student {sub.student.name}: submitted {sub.submitted_date}, marks {sub.marks_obtained}, feedback {sub.feedback}")

if __name__ == "__main__":
    demo()
