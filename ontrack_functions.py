# ontrack_functions.py 
# Implements: Inbox, Task View, Feedback, Chat, Submission, Deadline Check

class OnTrackSystem:
    def __init__(self):
        # Student submissions data
        self.submissions = {
            101: [
                {"task_id": "T1", "title": "Week 1 Quiz", "status": "submitted", "feedback": "Good work!", "grade": 85, "file": "quiz1.zip", "deadline": "2026-05-01"},
                {"task_id": "T2", "title": "Week 2 Assignment", "status": "pending", "feedback": None, "grade": None, "file": None, "deadline": "2026-05-08"},
                {"task_id": "T3", "title": "Week 3 Project", "status": "draft", "feedback": None, "grade": None, "file": "draft.docx", "deadline": "2026-05-15"}
            ],
            102: [
                {"task_id": "T1", "title": "Week 1 Quiz", "status": "submitted", "feedback": "Needs revision", "grade": 60, "file": "task1.py", "deadline": "2026-05-01"},
                {"task_id": "T2", "title": "Week 2 Assignment", "status": "submitted", "feedback": "Excellent!", "grade": 92, "file": "assignment2.py", "deadline": "2026-05-08"}
            ],
            103: []  # Student with no tasks
        }
        
        # Chat messages: key = (task_id, student_id)
        self.chats = {
            ("T1", 101): ["Student: When is deadline?", "Tutor: Friday 5pm", "Student: Thank you!"],
            ("T2", 101): [],
            ("T1", 102): ["Student: Help with line 10", "Tutor: Check variable scope", "Student: Got it, thanks!"]
        }
        
        # Task details master list
        self.task_details = {
            "T1": {"title": "Week 1 Quiz", "max_grade": 100, "due_date": "2026-05-01"},
            "T2": {"title": "Week 2 Assignment", "max_grade": 100, "due_date": "2026-05-08"},
            "T3": {"title": "Week 3 Project", "max_grade": 100, "due_date": "2026-05-15"}
        }

    # ========== FUNCTION 1: Get Inbox ==========
    def get_inbox(self, student_id):
        """Return list of all tasks with status for a given student"""
        if student_id not in self.submissions:
            return []
        inbox = []
        for task in self.submissions[student_id]:
            inbox.append({
                "task_id": task["task_id"],
                "title": task["title"],
                "status": task["status"],
                "deadline": task["deadline"]
            })
        return inbox

    # ========== FUNCTION 2: View Task with Feedback ==========
    def view_task_with_feedback(self, task_id, student_id):
        """Return complete task details including feedback and chat"""
        if student_id not in self.submissions:
            return None
        for task in self.submissions[student_id]:
            if task["task_id"] == task_id:
                chat = self.chats.get((task_id, student_id), [])
                return {
                    "task_id": task_id,
                    "title": task["title"],
                    "status": task["status"],
                    "feedback": task["feedback"],
                    "grade": task["grade"],
                    "file": task.get("file", None),
                    "chat_messages": chat,
                    "deadline": task["deadline"]
                }
        return None

    # ========== FUNCTION 3: Post Chat Message ==========
    def post_chat_message(self, task_id, student_id, message):
        """Add a new message to the chat conversation"""
        # Validation: message cannot be None
        if message is None:
            raise ValueError("Message cannot be None")
        
        key = (task_id, student_id)
        if key not in self.chats:
            self.chats[key] = []
        
        formatted = f"Student: {message}"
        self.chats[key].append(formatted)
        return self.chats[key]

    # ========== FUNCTION 4: Submit Task ==========
    def submit_task(self, task_id, student_id, file_content):
        """Submit or update a task submission"""
        # Validation: file cannot be None
        if file_content is None:
            raise ValueError("File content cannot be None")
        
        if student_id not in self.submissions:
            self.submissions[student_id] = []
        
        for task in self.submissions[student_id]:
            if task["task_id"] == task_id:
                task["status"] = "submitted"
                task["file"] = file_content
                task["feedback"] = None
                return {"status": "updated", "task_id": task_id}
        
        # New submission - need task title from master list
        title = self.task_details.get(task_id, {}).get("title", "Unknown Task")
        deadline = self.task_details.get(task_id, {}).get("due_date", "Unknown")
        
        self.submissions[student_id].append({
            "task_id": task_id,
            "title": title,
            "status": "submitted",
            "feedback": None,
            "grade": None,
            "file": file_content,
            "deadline": deadline
        })
        return {"status": "submitted", "task_id": task_id}

    # ========== FUNCTION 5: Get Unread Feedback (BONUS) ==========
    def get_unread_feedback(self, student_id):
        """Return all tasks that have feedback but student hasn't seen"""
        if student_id not in self.submissions:
            return []
        unread = []
        for task in self.submissions[student_id]:
            if task["feedback"] is not None and task["status"] == "submitted":
                unread.append({
                    "task_id": task["task_id"],
                    "title": task["title"],
                    "feedback": task["feedback"],
                    "grade": task["grade"]
                })
        return unread

    # ========== FUNCTION 6: Check Late Submissions ==========
    def check_late_submissions(self, student_id, current_date="2026-05-10"):
        """Check which tasks are past deadline without submission"""
        if student_id not in self.submissions:
            return []
        late = []
        for task in self.submissions[student_id]:
            if task["status"] != "submitted" and task["deadline"] < current_date:
                late.append({
                    "task_id": task["task_id"],
                    "title": task["title"],
                    "deadline": task["deadline"]
                })
        return late