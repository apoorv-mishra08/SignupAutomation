"""
Task Tracker - Monitors and logs all automation tasks and their outcomes
"""
import json
import csv
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any
from enum import Enum
import os

class TaskStatus(Enum):
    """Task status enumeration"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class Task:
    """Represents a single task"""
    task_id: str
    name: str
    description: str
    status: TaskStatus = field(default=TaskStatus.PENDING)
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    end_time: str = ""
    result: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    error: str = ""
    
    def to_dict(self):
        return {
            "task_id": self.task_id,
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "result": self.result,
            "details": self.details,
            "error": self.error
        }

class TaskTracker:
    """Tracks all tasks and their progress"""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.tasks: List[Task] = []
        self.created_at = datetime.now().isoformat()
        
    def add_task(self, task_id: str, name: str, description: str) -> Task:
        """Add a new task to track"""
        task = Task(task_id=task_id, name=name, description=description)
        self.tasks.append(task)
        return task
        
    def update_task(self, task_id: str, status: TaskStatus, result: str = "", error: str = "", details: Dict = None):
        """Update task status"""
        for task in self.tasks:
            if task.task_id == task_id:
                task.status = status
                task.end_time = datetime.now().isoformat()
                task.result = result
                task.error = error
                if details:
                    task.details.update(details)
                break
                
    def get_task(self, task_id: str) -> Task:
        """Get a task by ID"""
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        return None
        
    def get_all_tasks(self) -> List[Task]:
        """Get all tasks"""
        return self.tasks
        
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all tasks"""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in self.tasks if t.status == TaskStatus.FAILED)
        in_progress = sum(1 for t in self.tasks if t.status == TaskStatus.IN_PROGRESS)
        
        return {
            "session_id": self.session_id,
            "created_at": self.created_at,
            "total_tasks": total,
            "completed": completed,
            "failed": failed,
            "in_progress": in_progress,
            "pending": total - completed - failed - in_progress,
            "success_rate": f"{(completed/total*100):.1f}%" if total > 0 else "0%"
        }
        
    def save_report(self, output_dir: str = ".") -> str:
        """Save task report to JSON and CSV files"""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON Report
        json_file = os.path.join(output_dir, f"task_report_{timestamp}.json")
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump({
                "summary": self.get_summary(),
                "tasks": [t.to_dict() for t in self.tasks]
            }, f, indent=2)
        
        # CSV Report
        csv_file = os.path.join(output_dir, f"task_report_{timestamp}.csv")
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Task ID", "Name", "Status", "Start Time", "End Time", "Result", "Error"])
            for task in self.tasks:
                writer.writerow([
                    task.task_id,
                    task.name,
                    task.status.value,
                    task.start_time,
                    task.end_time,
                    task.result,
                    task.error
                ])
        
        return json_file, csv_file
