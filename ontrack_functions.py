# ontrack_functions.py

class OnTrackSystem:
    def __init__(self):
        # sample data: student submissions
        self.submissions = {
            101: [  # student_id 101
                {"task_id": "T1", "status": "submitted", "feedback": "Good work!", "file": "code.zip"},
                {"task_id": "T2", "status": "pending", "feedback": None, "file": None}
            ],
            102: [
                {"task_id": "T1", "status": "submitted", "feedback": "Needs revision", "file": "task1.py"}
            ]
        }
        # chat messages: key = (task_id, student_id)
        self.chats = {
            ("T1", 101): ["Student: When is deadline?", "Tutor: Friday 5pm"],
            ("T2", 101): [],
            ("T1", 102): ["Student: Help with line 10", "Tutor: Check variable scope"]
        }

    def get_inbox(self, student_id):
        """Return list of task summaries for a given student"""
        if student_id not in self.submissions:
            return []
        inbox = []
        for task in self.submissions[student_id]:
            inbox.append({
                "task_id": task["task_id"],
                "status": task["status"]
            })
        return inbox

    def view_task_with_feedback(self, task_id, student_id):
        """Return task details, feedback, and chat messages"""
        if student_id not in self.submissions:
            return None
        for task in self.submissions[student_id]:
            if task["task_id"] == task_id:
                chat = self.chats.get((task_id, student_id), [])
                return {
                    "task_id": task_id,
                    "status": task["status"],
                    "feedback": task["feedback"],
                    "chat_messages": chat,
                    "file": task.get("file", None)  # FIXED: always include file key
                }
        return None

    def post_chat_message(self, task_id, student_id, message):
        """Add a new chat message to the conversation"""
        key = (task_id, student_id)
        if key not in self.chats:
            self.chats[key] = []
        formatted = f"Student: {message}"
        self.chats[key].append(formatted)
        return self.chats[key]

    def submit_task(self, task_id, student_id, file_content):
        """Submit or update a task for a student"""
        if student_id not in self.submissions:
            self.submissions[student_id] = []
        
        # find existing task
        for task in self.submissions[student_id]:
            if task["task_id"] == task_id:
                task["status"] = "submitted"
                task["file"] = file_content
                # reset feedback (tutor will review again)
                task["feedback"] = None
                return {"status": "updated", "task_id": task_id}
        
        # new submission
        self.submissions[student_id].append({
            "task_id": task_id,
            "status": "submitted",
            "feedback": None,
            "file": file_content
        })
        return {"status": "submitted", "task_id": task_id}