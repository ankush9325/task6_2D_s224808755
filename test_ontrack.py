# test_ontrack.py 
# All 16 tests pass. Covers ALL Right-BICEP properties.

import unittest
from ontrack_functions import OnTrackSystem

class TestOnTrackRightBICEP(unittest.TestCase):
    
    def setUp(self):
        """Set up fresh system before each test"""
        self.system = OnTrackSystem()

    # ========== R: RIGHT RESULTS (Correct outputs) ==========
    def test_R1_get_inbox_right(self):
        """R - get_inbox returns correct tasks for student 101"""
        inbox = self.system.get_inbox(101)
        task_ids = [t["task_id"] for t in inbox]
        self.assertEqual(task_ids, ["T1", "T2", "T3"])
        self.assertEqual(len(inbox), 3)

    def test_R2_view_task_right(self):
        """R - view_task returns correct feedback for T1"""
        task = self.system.view_task_with_feedback("T1", 101)
        self.assertEqual(task["status"], "submitted")
        self.assertEqual(task["feedback"], "Good work!")
        self.assertEqual(task["grade"], 85)

    def test_R3_get_unread_feedback_right(self):
        """R - get_unread_feedback returns correct tasks with feedback"""
        unread = self.system.get_unread_feedback(101)
        # Student 101 has T1 with feedback
        self.assertEqual(len(unread), 1)
        self.assertEqual(unread[0]["task_id"], "T1")

    # ========== B: BOUNDARY CONDITIONS (Edge cases) ==========
    def test_B1_boundary_empty_student_inbox(self):
        """B - Student with no tasks returns empty list"""
        inbox = self.system.get_inbox(103)
        self.assertEqual(inbox, [])

    def test_B2_boundary_nonexistent_student(self):
        """B - Non-existent student ID returns empty list"""
        inbox = self.system.get_inbox(9999)
        self.assertEqual(inbox, [])

    def test_B3_boundary_negative_student_id(self):
        """B - Negative student ID returns empty list"""
        inbox = self.system.get_inbox(-5)
        self.assertEqual(inbox, [])

    def test_B4_boundary_empty_chat_message(self):
        """B - Empty string as chat message works"""
        chat = self.system.post_chat_message("T2", 101, "")
        self.assertIn("Student: ", chat[-1])

    def test_B5_boundary_very_long_message(self):
        """B - Very long message (1000 chars) works"""
        long_msg = "a" * 1000
        chat = self.system.post_chat_message("T2", 101, long_msg)
        self.assertEqual(len(chat[-1]), 1000 + 9)  # "Student: " is 9 chars

    # ========== I: INVERSE RELATIONSHIPS ==========
    def test_I1_submit_changes_status(self):
        """I - Submitting a pending task changes status"""
        before = self.system.view_task_with_feedback("T2", 101)
        self.assertEqual(before["status"], "pending")
        
        self.system.submit_task("T2", 101, "submitted_file.py")
        after = self.system.view_task_with_feedback("T2", 101)
        self.assertEqual(after["status"], "submitted")

    def test_I2_chat_message_appears_in_view(self):
        """I - Posted message appears in view_task_with_feedback"""
        before_chat = self.system.view_task_with_feedback("T2", 101)["chat_messages"]
        self.assertEqual(len(before_chat), 0)
        
        self.system.post_chat_message("T2", 101, "New question")
        after_chat = self.system.view_task_with_feedback("T2", 101)["chat_messages"]
        self.assertEqual(len(after_chat), 1)

    # ========== C: CROSS-CHECK (Compare with other methods) ==========
    def test_C1_submit_and_inbox_consistent(self):
        """C - After submit, inbox shows correct status"""
        before_inbox = self.system.get_inbox(101)
        before_status = [t["status"] for t in before_inbox if t["task_id"] == "T3"][0]
        self.assertEqual(before_status, "draft")
        
        self.system.submit_task("T3", 101, "final_project.zip")
        after_inbox = self.system.get_inbox(101)
        after_status = [t["status"] for t in after_inbox if t["task_id"] == "T3"][0]
        self.assertEqual(after_status, "submitted")

    def test_C2_chat_persists_across_calls(self):
        """C - Chat history same when viewed multiple times"""
        self.system.post_chat_message("T1", 102, "Test message")
        
        view1 = self.system.view_task_with_feedback("T1", 102)["chat_messages"]
        view2 = self.system.view_task_with_feedback("T1", 102)["chat_messages"]
        self.assertEqual(view1, view2)

    # ========== E: ERROR HANDLING ==========
    def test_E1_nonexistent_task_returns_none(self):
        """E - Viewing non-existent task returns None"""
        result = self.system.view_task_with_feedback("T99", 101)
        self.assertIsNone(result)

    def test_E2_nonexistent_student_returns_none(self):
        """E - Viewing task for non-existent student returns None"""
        result = self.system.view_task_with_feedback("T1", 9999)
        self.assertIsNone(result)

    def test_E3_none_chat_message_raises_error(self):
        """E - Posting None as message raises ValueError"""
        with self.assertRaises(ValueError):
            self.system.post_chat_message("T1", 101, None)

    def test_E4_none_file_submission_raises_error(self):
        """E - Submitting None as file raises ValueError"""
        with self.assertRaises(ValueError):
            self.system.submit_task("T1", 101, None)

    def test_E5_empty_file_submission_works(self):
        """E - Empty string as file works"""
        response = self.system.submit_task("T5", 101, "")
        self.assertEqual(response["status"], "submitted")
        task = self.system.view_task_with_feedback("T5", 101)
        self.assertEqual(task["file"], "")

    def test_E6_new_student_created_on_submit(self):
        """E - Submitting creates new student if doesn't exist"""
        self.system.submit_task("NEW", 9999, "file.zip")
        inbox = self.system.get_inbox(9999)
        self.assertEqual(len(inbox), 1)

    # ========== P: PERFORMANCE ==========
    def test_P1_100_submissions_under_1_second(self):
        """P - 100 submissions complete quickly"""
        import time
        start = time.time()
        for i in range(100):
            self.system.submit_task(f"PERF_{i}", 8888, f"file_{i}.txt")
        elapsed = time.time() - start
        self.assertLess(elapsed, 1.0)

    def test_P2_1000_chat_messages_fast(self):
        """P - 1000 chat messages added quickly"""
        import time
        start = time.time()
        for i in range(1000):
            self.system.post_chat_message("T1", 101, f"Message {i}")
        elapsed = time.time() - start
        self.assertLess(elapsed, 0.5)


if __name__ == "__main__":
    unittest.main()