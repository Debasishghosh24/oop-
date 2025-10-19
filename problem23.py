from __future__ import annotations
from datetime import datetime, timedelta, date
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import heapq

# ---------------------------
# Simple enums / helpers
# ---------------------------
class Status:
    """Simple status constants used across entities."""
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"
    BLOCKED = "Blocked"
    CANCELLED = "Cancelled"

PRIORITY_HIGH = 1     # lower number -> higher priority
PRIORITY_MEDIUM = 2
PRIORITY_LOW = 3

# ---------------------------
# TeamMember class
# ---------------------------
class TeamMember:
    """
    Represents a team member with hourly rate and availability.
    """
    def __init__(self, member_id: str, name: str, role: str, hourly_rate: float, availability_hours_per_week: float = 40.0):
        self.member_id = member_id                                # unique id
        self.name = name                                          # member name
        self.role = role                                          # role/title
        self.hourly_rate = hourly_rate                            # hourly cost rate
        self.tasks_assigned: List[Task] = []                      # tasks currently assigned (Task objects)
        self.availability_hours_per_week = availability_hours_per_week  # capacity per week

    def assign_task(self, task: "Task") -> None:
        """Assign a task to this member (no duplication)."""
        if task not in self.tasks_assigned:
            self.tasks_assigned.append(task)

    def unassign_task(self, task: "Task") -> None:
        """Remove assignment if present."""
        if task in self.tasks_assigned:
            self.tasks_assigned.remove(task)

    def get_allocated_hours(self) -> float:
        """Return sum of estimated hours of all tasks assigned and not done."""
        total = sum(t.estimated_hours for t in self.tasks_assigned if t.status != Status.DONE)
        return total

    def is_overallocated(self, weeks: int = 1) -> bool:
        
        allocated = self.get_allocated_hours()
        capacity = self.availability_hours_per_week * weeks
        return allocated > capacity

    def __repr__(self) -> str:
        return f"TeamMember({self.member_id}, {self.name}, {self.role})"

# ---------------------------
# Task class
# ---------------------------
class Task:
    
    _counter = 1  # simple auto-increment ID generator

    def __init__(self, title: str, description: str = "", priority: int = PRIORITY_MEDIUM,
                 estimated_hours: float = 0.0, assigned_to: Optional[TeamMember] = None,
                 task_id: Optional[str] = None):
        # auto-generate a task id if not provided
        if task_id:
            self.task_id = task_id
        else:
            self.task_id = f"T{Task._counter:04d}"
            Task._counter += 1

        self.title = title                                # title string
        self.description = description                    # textual description
        self.priority = priority                          # numeric priority (1 highest)
        self.estimated_hours = float(estimated_hours)     # estimated effort
        self.status = Status.TODO                         # initial status
        self.assigned_to = assigned_to                    # TeamMember or None
        self.dependencies: List[Task] = []                # tasks that must be done first
        self.dependents: List[Task] = []                  # tasks that depend on this
        self.created_at = datetime.now()                  # creation timestamp
        self.start_date: Optional[datetime] = None        # optional start
        self.end_date: Optional[datetime] = None          # optional end

        # if assigned to a member, register the assignment
        if assigned_to:
            assigned_to.assign_task(self)

    def add_dependency(self, other: "Task") -> None:
        """Make `other` a dependency of this task. Also adds this to other's dependents list."""
        if other not in self.dependencies:
            self.dependencies.append(other)
            other.dependents.append(self)

    def can_start(self) -> Tuple[bool, Optional[str]]:
       
        for dep in self.dependencies:
            if dep.status != Status.DONE:
                return False, f"Blocked by task {dep.task_id} ({dep.title})"
        return True, None

    def start(self) -> None:
        """Attempt to set task to IN_PROGRESS; raises ValueError if blocked."""
        can, reason = self.can_start()
        if not can:
            self.status = Status.BLOCKED
            raise ValueError(f"Cannot start task {self.task_id}: {reason}")
        self.status = Status.IN_PROGRESS
        self.start_date = datetime.now()

    def complete(self) -> None:
        """Mark task as done and set end_date."""
        self.status = Status.DONE
        self.end_date = datetime.now()

    # Implement comparison by priority (lower numerical value means higher priority)
    def __lt__(self, other: "Task") -> bool:
       
        if self.priority != other.priority:
            return self.priority < other.priority
        return self.created_at < other.created_at

    def __repr__(self) -> str:
        assigned = self.assigned_to.name if self.assigned_to else "Unassigned"
        return f"Task({self.task_id}, {self.title}, Pri:{self.priority}, Est:{self.estimated_hours}h, {assigned}, {self.status})"

# ---------------------------
# TimeLog class
# ---------------------------
class TimeLog:
    
    def __init__(self, task: Task, member: TeamMember, hours_worked: float, date_logged: Optional[date] = None, description: str = ""):
        self.task = task                                # Task object
        self.member = member                            # TeamMember who logged hours
        self.hours_worked = float(hours_worked)         # hours (float)
        self.date = date_logged or datetime.now().date()# date (defaults to today)
        self.description = description                  # optional narrative

    def __repr__(self) -> str:
        return f"TimeLog(Task:{self.task.task_id}, Member:{self.member.member_id}, Hours:{self.hours_worked}, Date:{self.date})"

# ---------------------------
# Sprint class
# ---------------------------
class Sprint:
    
    def __init__(self, sprint_id: str, project: "Project", start_date: date, end_date: date, tasks: Optional[List[Task]] = None):
        self.sprint_id = sprint_id                      # unique id
        self.project = project                          # parent Project
        self.start_date = start_date                    # sprint start (date)
        self.end_date = end_date                        # sprint end (date)
        self.tasks: List[Task] = tasks or []            # tasks assigned to this sprint
        self.time_logs: List[TimeLog] = []              # time logs recorded in sprint

    def add_task(self, task: Task) -> None:
        """Add task to sprint (no duplicates)."""
        if task not in self.tasks:
            self.tasks.append(task)

    def add_timelog(self, timelog: TimeLog) -> None:
        """Record a timelog in sprint and on its task."""
        self.time_logs.append(timelog)

    def get_total_estimated_hours(self) -> float:
        """Sum estimated hours for remaining (or all) tasks in sprint."""
        return sum(t.estimated_hours for t in self.tasks)

    def get_completed_estimated_hours(self) -> float:
        """Sum estimated hours of tasks marked DONE in this sprint."""
        return sum(t.estimated_hours for t in self.tasks if t.status == Status.DONE)

    def get_velocity(self) -> float:
        """
        Velocity: could be based on completed estimated hours or sum of actual hours logged.
        Here we use completed estimated hours as velocity.
        """
        return self.get_completed_estimated_hours()

    def burndown_data(self) -> List[Tuple[date, float]]:
       
        # initial remaining is sum of estimated hours at sprint start
        initial = sum(t.estimated_hours for t in self.tasks)
        # build a map of date -> total hours logged on that date
        logs_by_date: Dict[date, float] = defaultdict(float)
        for tl in self.time_logs:
            logs_by_date[tl.date] += tl.hours_worked

        # iterate each day and reduce remaining
        days = (self.end_date - self.start_date).days + 1
        remaining = initial
        data: List[Tuple[date, float]] = []
        for i in range(days):
            current_day = self.start_date + timedelta(days=i)
            # subtract what was logged on current_day
            remaining -= logs_by_date.get(current_day, 0.0)
            if remaining < 0:
                remaining = 0.0
            data.append((current_day, remaining))
        return data

    def __repr__(self) -> str:
        return f"Sprint({self.sprint_id}, {self.start_date} -> {self.end_date}, Tasks:{len(self.tasks)})"

# ---------------------------
# Project class
# ---------------------------
class Project:
    
    _counter = 1

    def __init__(self, name: str, description: str = "", start_date: Optional[date] = None, deadline: Optional[date] = None, budget: float = 0.0):
        self.project_id = f"P{Project._counter:04d}"     # auto id
        Project._counter += 1
        self.name = name                                  # project name
        self.description = description                    # description
        self.start_date = start_date or datetime.now().date()  # default today
        self.deadline = deadline                          # optional deadline
        self.budget = float(budget)                       # budget amount
        self.status = Status.IN_PROGRESS                  # project-level status
        self.sprints: List[Sprint] = []                   # sprints in project
        self.tasks: List[Task] = []                       # tasks (may be also in sprints)
        self.time_logs: List[TimeLog] = []                # all timelogs across project
        self.team_members: Dict[str, TeamMember] = {}     # map id -> member

    # composition helpers
    def add_sprint(self, sprint: Sprint) -> None:
        """Add a sprint to project and ensure sprint.project points back here."""
        if sprint not in self.sprints:
            self.sprints.append(sprint)
            sprint.project = self

    def add_task(self, task: Task) -> None:
        """Add task to project-level task registry if not present."""
        if task not in self.tasks:
            self.tasks.append(task)

    def add_member(self, member: TeamMember) -> None:
        """Register a team member for the project."""
        self.team_members[member.member_id] = member

    def log_time(self, timelog: TimeLog) -> None:
        """Record time and attach to project and sprint (if applicable)."""
        self.time_logs.append(timelog)
        # attach to sprint if the task belongs to one of project's sprints (pick first)
        for s in self.sprints:
            if timelog.task in s.tasks:
                s.add_timelog(timelog)
                break

    # progress calculation
    def progress_percentage(self) -> float:
        """
        Calculate project progress based on completed tasks vs total tasks.
        Returns a percentage 0..100. If no tasks, returns 0.0.
        """
        total = len(self.tasks)
        if total == 0:
            return 0.0
        done = sum(1 for t in self.tasks if t.status == Status.DONE)
        return round((done / total) * 100.0, 2)

    # dependency checking across project
    def check_blockers(self) -> List[Tuple[Task, str]]:
        """
        Return a list of (task, reason) for tasks that are blocked by incomplete dependencies.
        """
        blocked = []
        for t in self.tasks:
            can, reason = t.can_start()
            if not can and t.status != Status.DONE:
                blocked.append((t, reason))
        return blocked

    # cost calculation
    def total_cost(self) -> float:
        """
        Calculate cost based on all timelogs: sum(hours * member.hourly_rate).
        """
        cost = 0.0
        for tl in self.time_logs:
            cost += tl.hours_worked * tl.member.hourly_rate
        return round(cost, 2)

    # workload balancing
    def overloaded_members(self, weeks: int = 1) -> List[TeamMember]:
        """
        Return list of team members who are overallocated for given weeks parameter.
        """
        return [m for m in self.team_members.values() if m.is_overallocated(weeks)]

    # notifications for approaching deadlines
    def approaching_deadlines(self, within_days: int = 7) -> List[str]:
       
        now = datetime.now().date()
        notifications: List[str] = []

        # project-level deadline
        if self.deadline:
            days_left = (self.deadline - now).days
            if days_left < 0:
                notifications.append(f"Project '{self.name}' missed its deadline ({self.deadline}).")
            elif days_left <= within_days:
                notifications.append(f"Project '{self.name}' deadline in {days_left} day(s) on {self.deadline}.")

        # task-level: if task is not done and has an assigned_to but hasn't started and estimated_hours large, warn
        for t in self.tasks:
            if t.status != Status.DONE:
                # if task has no start_date but estimated_hours is large, issue a soft warning if sprint end near
                # find a sprint that contains the task and see if sprint.end_date is near
                for s in self.sprints:
                    if t in s.tasks:
                        days_to_sprint_end = (s.end_date - now).days
                        if days_to_sprint_end <= within_days and t.status != Status.DONE:
                            notifications.append(f"Task {t.task_id} ('{t.title}') in Sprint {s.sprint_id} near sprint end ({s.end_date}).")
        return notifications

    # class method for project report
    @classmethod
    def generate_report(cls, project: "Project") -> Dict[str, object]:
        """
        Generate a report dictionary containing key metrics:
          - id, name, progress, cost, budget, sprint summaries
        """
        sprints_summary = []
        for s in project.sprints:
            sprints_summary.append({
                "sprint_id": s.sprint_id,
                "start": s.start_date,
                "end": s.end_date,
                "tasks_total": len(s.tasks),
                "tasks_done": sum(1 for t in s.tasks if t.status == Status.DONE),
                "velocity": s.get_velocity()
            })
        report = {
            "project_id": project.project_id,
            "name": project.name,
            "progress_pct": project.progress_percentage(),
            "total_cost": project.total_cost(),
            "budget": project.budget,
            "sprints": sprints_summary,
            "overallocated_members": [m.member_id for m in project.overloaded_members()]
        }
        return report

    def __repr__(self) -> str:
        return f"Project({self.project_id}, {self.name}, Progress:{self.progress_percentage()}%)"

# ---------------------------
# Small demonstration (usage example)
# ---------------------------
def demo():
    """Create a small project, team, tasks, sprints, logs and show outputs."""
    # create team members
    alice = TeamMember("M001", "Alice", "Developer", hourly_rate=50.0, availability_hours_per_week=40)
    bob = TeamMember("M002", "Bob", "Developer", hourly_rate=45.0, availability_hours_per_week=30)
    carol = TeamMember("M003", "Carol", "QA", hourly_rate=40.0, availability_hours_per_week=20)

    # create project
    proj = Project("Website Redesign", "Redesign corporate site", start_date=date(2025,9,1), deadline=date(2025,10,15), budget=50000)

    # register members to project
    for m in (alice, bob, carol):
        proj.add_member(m)

    # create tasks
    t1 = Task("Design Homepage", estimated_hours=40, priority=PRIORITY_HIGH, assigned_to=alice)
    t2 = Task("Implement Homepage", estimated_hours=80, priority=PRIORITY_HIGH, assigned_to=bob)
    t3 = Task("QA Homepage", estimated_hours=30, priority=PRIORITY_MEDIUM, assigned_to=carol)
    t4 = Task("SEO Review", estimated_hours=10, priority=PRIORITY_LOW, assigned_to=alice)

    # dependencies: implementation depends on design; QA depends on implementation
    t2.add_dependency(t1)
    t3.add_dependency(t2)

    # add tasks to project
    for t in (t1, t2, t3, t4):
        proj.add_task(t)

    # create sprint
    sprint1 = Sprint("S001", proj, start_date=date(2025,9,1), end_date=date(2025,9,14), tasks=[t1, t2, t3])
    proj.add_sprint(sprint1)

    # simulate some time logs
    tl1 = TimeLog(task=t1, member=alice, hours_worked=8.0, date_logged=date(2025,9,1))
    tl2 = TimeLog(task=t1, member=alice, hours_worked=8.0, date_logged=date(2025,9,2))
    tl3 = TimeLog(task=t2, member=bob, hours_worked=5.0, date_logged=date(2025,9,3))
    tl4 = TimeLog(task=t3, member=carol, hours_worked=3.0, date_logged=date(2025,9,10))

    # record logs in project (which attaches to sprint)
    for tl in (tl1, tl2, tl3, tl4):
        proj.log_time(tl)

    # complete task t1 (Design)
    t1.complete()

    # attempt to start t2 (should be allowed now since t1 DONE)
    try:
        t2.start()
    except ValueError as e:
        print("Start error:", e)

    # show progress
    print("Project progress (%) ->", proj.progress_percentage())

    # show blockers (t3 depends on t2 which is not done)
    blockers = proj.check_blockers()
    print("Blocked tasks:")
    for tk, reason in blockers:
        print(" ", tk.task_id, tk.title, "->", reason)

    # burndown data for sprint1
    print("Burndown data (date, remaining_hours):")
    for day, rem in sprint1.burndown_data():
        print(" ", day, rem)

    # overloaded members (check weekly)
    print("Overloaded members:", [m.name for m in proj.overloaded_members()])

    # notifications for approaching deadlines (within 14 days)
    print("Notifications:", proj.approaching_deadlines(within_days=14))

    # project cost
    print("Total project cost so far:", proj.total_cost())

    # generate report
    report = Project.generate_report(proj)
    print("Project report:", report)


if __name__ == "__main__":
    demo()
