from __future__ import annotations
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import uuid

# -------------------------
# JobSeeker Class
# -------------------------
class JobSeeker:
    """
    Represents a job seeker with profile, resume, skills, experience, education, applications.
    """
    def __init__(self, name: str, resume: str, skills_list: List[str], experience: int, education: str):
        self.user_id = str(uuid.uuid4())  # Unique ID for each user
        self.name = name
        self.resume = resume  # Resume text or file path
        self.skills_list = skills_list  # List of skills
        self.experience = experience  # Years of experience
        self.education = education
        self.applications: List[Application] = []  # Track applications
        self.saved_jobs: List[JobPosting] = []  # Jobs saved by user
    
    def apply_for_job(self, job: JobPosting, cover_letter: str) -> Application:
        """
        Apply for a job posting. Creates an Application instance and adds to job and seeker.
        """
        application = Application(job, self, self.resume, cover_letter)
        self.applications.append(application)
        job.applications.append(application)
        return application
    
    def save_job(self, job: JobPosting):
        """Save a job to saved jobs list."""
        if job not in self.saved_jobs:
            self.saved_jobs.append(job)
    
    def match_job(self, job: JobPosting) -> float:
        """
        Calculate match percentage between job and seeker profile.
        Uses skills overlap and experience match.
        """
        # Skills match
        matched_skills = set(self.skills_list) & set(job.requirements.get("skills", []))
        skills_score = len(matched_skills) / max(len(job.requirements.get("skills", [])), 1)
        
        # Experience match (if seeker experience >= job required)
        exp_required = job.requirements.get("experience", 0)
        exp_score = min(self.experience / exp_required, 1.0) if exp_required > 0 else 1.0
        
        # Location match (1 if same city, else 0)
        loc_score = 1.0 if getattr(job, "location", "").lower() in getattr(self, "preferred_location", "").lower() else 0.5
        
        # Weighted average
        match_percentage = round((skills_score * 0.5 + exp_score * 0.3 + loc_score * 0.2) * 100, 2)
        return match_percentage
    
    def __repr__(self):
        return f"JobSeeker({self.name}, {self.experience} yrs exp, Skills: {len(self.skills_list)})"

# -------------------------
# Employer Class
# -------------------------
class Employer:
    """
    Represents a company/employer posting jobs.
    """
    def __init__(self, company_name: str, industry: str, employees_count: int):
        self.company_id = str(uuid.uuid4())
        self.company_name = company_name
        self.industry = industry
        self.employees_count = employees_count
        self.jobs_posted: List[JobPosting] = []
    
    def post_job(self, title: str, description: str, requirements: Dict, salary_range: tuple, location: str) -> JobPosting:
        """Create a new JobPosting and add to employer's list."""
        job = JobPosting(self, title, description, requirements, salary_range, location)
        self.jobs_posted.append(job)
        return job
    
    def __repr__(self):
        return f"Employer({self.company_name}, {self.industry}, Jobs Posted: {len(self.jobs_posted)})"

# -------------------------
# JobPosting Class
# -------------------------
class JobPosting:
    """
    Represents a job opening posted by an employer.
    """
    def __init__(self, employer: Employer, title: str, description: str, requirements: Dict, salary_range: tuple, location: str):
        self.job_id = str(uuid.uuid4())
        self.employer = employer
        self.title = title
        self.description = description
        self.requirements = requirements  # Dict with skills, experience, education
        self.salary_range = salary_range
        self.location = location
        self.posted_date = datetime.now()
        self.applications: List[Application] = []  # Applications received
    
    def get_application_status_count(self) -> Dict[str, int]:
        """
        Return number of applications per status.
        """
        status_count = {}
        for app in self.applications:
            status_count[app.status] = status_count.get(app.status, 0) + 1
        return status_count
    
    def __repr__(self):
        return f"JobPosting({self.title} at {self.employer.company_name})"

# -------------------------
# Application Class
# -------------------------
class Application:
    """
    Represents a job application by a JobSeeker.
    """
    def __init__(self, job: JobPosting, candidate: JobSeeker, resume: str, cover_letter: str):
        self.application_id = str(uuid.uuid4())
        self.job = job
        self.candidate = candidate
        self.resume = resume
        self.cover_letter = cover_letter
        self.status = "Applied"  # Applied, Reviewed, Interview, Rejected, Offered
        self.applied_date = datetime.now()
        self.interview: Optional[Interview] = None
    
    def update_status(self, new_status: str):
        """Update application status and notify candidate."""
        self.status = new_status
        print(f"Notification: {self.candidate.name}, your application for '{self.job.title}' is now '{self.status}'.")
    
    def schedule_interview(self, scheduled_date: datetime, interviewer: str):
        """Create Interview object linked to application."""
        self.interview = Interview(self, scheduled_date, interviewer)
        self.update_status("Interview")
    
    def __repr__(self):
        return f"Application({self.candidate.name} -> {self.job.title}, Status:{self.status})"

# -------------------------
# Interview Class
# -------------------------
class Interview:
    """
    Represents a scheduled interview for an application.
    """
    def __init__(self, application: Application, scheduled_date: datetime, interviewer: str):
        self.application = application
        self.scheduled_date = scheduled_date
        self.interviewer = interviewer
        self.feedback: Optional[str] = None
        self.result: Optional[str] = None  # Pass / Fail / Pending
    
    def provide_feedback(self, feedback: str, result: str):
        self.feedback = feedback
        self.result = result
        # Update application status based on result
        if result.lower() == "pass":
            self.application.update_status("Offered")
        else:
            self.application.update_status("Rejected")
    
    def __repr__(self):
        return f"Interview({self.application.candidate.name}, Scheduled:{self.scheduled_date}, Interviewer:{self.interviewer})"

# -------------------------
# Demo / Testing
# -------------------------
def demo():
    # Create job seekers
    seeker1 = JobSeeker("Alice", "alice_resume.pdf", ["Python", "Django", "SQL"], 3, "B.Tech")
    seeker2 = JobSeeker("Bob", "bob_resume.pdf", ["Java", "Spring", "SQL"], 5, "B.Sc")
    
    # Create employer
    employer = Employer("TechCorp", "Software", 200)
    
    # Post job
    job1 = employer.post_job(
        title="Backend Developer",
        description="Work on backend APIs and database",
        requirements={"skills": ["Python", "Django", "SQL"], "experience": 2},
        salary_range=(50000, 70000),
        location="New York"
    )
    
    # JobSeeker applies
    app1 = seeker1.apply_for_job(job1, "I am interested in this job")
    
    # Schedule interview
    app1.schedule_interview(datetime.now() + timedelta(days=2), "Manager John")
    
    # Provide feedback
    app1.interview.provide_feedback("Good technical skills", "Pass")
    
    # Match percentage
    match_percent = seeker2.match_job(job1)
    print(f"Job match for {seeker2.name}: {match_percent}%")
    
    # Show applications status count
    print("Applications per status:", job1.get_application_status_count())
    
    # Print demo objects
    print(seeker1)
    print(employer)
    print(job1)
    print(app1)
    print(app1.interview)

if __name__ == "__main__":
    demo()
