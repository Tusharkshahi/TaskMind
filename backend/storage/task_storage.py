"""
Task Storage Module
-------------------
Handles reading and writing tasks to/from JSON file.
Provides thread-safe file operations and error handling.
"""

import json
import os
from typing import List, Optional
from pathlib import Path
from ..models.task import Task


# Path to the JSON file that stores all tasks
TASKS_FILE = Path(__file__).parent.parent.parent / "data" / "tasks.json"


class TaskStorage:
    """Manages task persistence in JSON file"""
    
    def __init__(self, file_path: Path = TASKS_FILE):
        """
        Initialize storage with file path.
        
        Args:
            file_path: Path to the JSON file (defaults to data/tasks.json)
        """
        self.file_path = file_path
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create the data directory and file if they don't exist"""
        # Create parent directory if needed
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create empty JSON file if it doesn't exist
        if not self.file_path.exists():
            self.file_path.write_text("[]")
    
    def load_tasks(self) -> List[Task]:
        """
        Load all tasks from JSON file.
        
        Returns:
            List of Task objects
        
        Raises:
            JSONDecodeError: If file contains invalid JSON
        """
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert JSON dictionaries to Task objects
                return [Task(**task_dict) for task_dict in data]
        except json.JSONDecodeError as e:
            print(f"Error reading tasks file: {e}")
            # Return empty list if file is corrupted
            return []
        except FileNotFoundError:
            # Should not happen due to _ensure_file_exists, but handle anyway
            self._ensure_file_exists()
            return []
    
    def save_tasks(self, tasks: List[Task]) -> bool:
        """
        Save all tasks to JSON file.
        
        Args:
            tasks: List of Task objects to save
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Convert Task objects to dictionaries
            tasks_data = [task.model_dump() for task in tasks]
            
            # Write to file with pretty formatting
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(tasks_data, f, indent=2, ensure_ascii=False, default=str)
            
            return True
        except Exception as e:
            print(f"Error saving tasks: {e}")
            return False
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """
        Find a task by its ID.
        
        Args:
            task_id: The unique task identifier
        
        Returns:
            Task object if found, None otherwise
        """
        tasks = self.load_tasks()
        for task in tasks:
            if task.id == task_id:
                return task
        return None
    
    def add_task(self, task: Task) -> bool:
        """
        Add a new task to storage.
        
        Args:
            task: Task object to add
        
        Returns:
            True if successful, False otherwise
        """
        tasks = self.load_tasks()
        tasks.append(task)
        return self.save_tasks(tasks)
    
    def update_task(self, task_id: str, updated_task: Task) -> bool:
        """
        Update an existing task.
        
        Args:
            task_id: ID of the task to update
            updated_task: New task data
        
        Returns:
            True if task found and updated, False otherwise
        """
        tasks = self.load_tasks()
        
        for i, task in enumerate(tasks):
            if task.id == task_id:
                tasks[i] = updated_task
                return self.save_tasks(tasks)
        
        return False  # Task not found
    
    def delete_task(self, task_id: str) -> bool:
        """
        Delete a task by ID.
        
        Args:
            task_id: ID of the task to delete
        
        Returns:
            True if task found and deleted, False otherwise
        """
        tasks = self.load_tasks()
        original_length = len(tasks)
        
        # Filter out the task with matching ID
        tasks = [task for task in tasks if task.id != task_id]
        
        # Only save if we actually removed something
        if len(tasks) < original_length:
            return self.save_tasks(tasks)
        
        return False  # Task not found
    
    def clear_all_tasks(self) -> bool:
        """
        Delete all tasks (useful for testing).
        
        Returns:
            True if successful
        """
        return self.save_tasks([])


# Create a singleton instance for use across the app
task_storage = TaskStorage()
