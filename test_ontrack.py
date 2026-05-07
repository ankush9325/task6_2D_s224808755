# test_ontrack.py
import unittest
from ontrack_functions import OnTrackSystem

class TestOnTrackRightBICEP(unittest.TestCase):
    
    def setUp(self):
        """Set up a fresh system before each test"""
        self.system = OnTrackSystem()

    # ========== R: Right results ==========
    def test_get_inbox_right(self):
        """R - Check get_inbox returns correct tasks for student 101"""
        inbox = self.system.get_inbox(101)
        expected_ids = ["T1", "T2"]
        result_ids = [task["task_id"] for task in inbox]
        self.assertEqual(result_ids, expected_ids)

    def test_view_task_right(self):
        """R - Check view_task returns correct data for existing task"""
        task = self.system.view_task_with_feedback("T1", 101)
        self.assertIsNotNone(task)
        self.assertEqual(task["status"], "submitted")
        self.assertEqual(task["feedback"], "Good work!")

    # ========== B: Boundary conditions ==========
    def test_get_inbox_boundary_invalid_id(self):
        """B - Test boundary: non-existent and negative student IDs"""
        inbox = self.system.get_inbox(9999)
        self.assertEqual(inbox, [])
        inbox_neg = self.system.get_inbox(-1)
        self.assertEqual(inbox_neg, [])

    def test_post_chat_boundary_empty_message(self):
        """B - Test boundary: empty chat message"""
        chat = self.system.post_chat_message("T1", 101, "")
        self.assertTrue(any(":" in msg for msg in chat))
        # Verify empty message was stored
        self.assertIn("Student: ", chat[-1])

    # ========== I: Inverse relationships ==========
    def test_submit_task_inverse(self):
        """I - Submit should change status from pending to submitted"""
        before = self.system.view_task_with_feedback("T2", 101)
        self.assertEqual(before["status"], "pending")
        
        self.system.submit_task("T2", 101, "newfile.py")
        after = self.system.view_task_with_feedback("T2", 101)
        self.assertEqual(after["status"], "submitted")

    # ========== C: Cross-check with different methods ==========
    def test_crosscheck_inbox_and_submit(self):
        """C - Inbox and submit_task should be consistent"""
        before_inbox = self.system.get_inbox(102)
        before_ids = [t["task_id"] for t in before_inbox]
        self.assertNotIn("T3", before_ids)
        
        self.system.submit_task("T3", 102, "file.txt")
        after_inbox = self.system.get_inbox(102)
        after_ids = [t["task_id"] for t in after_inbox]
        self.assertIn("T3", after_ids)

    # ========== E: Error handling ==========
    def test_error_view_task_nonexistent(self):
        """E - View non-existent task should return None"""
        result = self.system.view_task_with_feedback("T99", 101)
        self.assertIsNone(result)

    def test_error_submit_task_empty_file(self):
        """E - Submitting empty file should still work and store empty string"""
        response = self.system.submit_task("T5", 101, "")
        self.assertEqual(response["status"], "submitted")
        
        # Verify the task now exists with empty file
        task = self.system.view_task_with_feedback("T5", 101)
        self.assertIsNotNone(task)
        self.assertEqual(task["file"], "")  # FIXED: now works

    def test_error_submit_task_to_nonexistent_student(self):
        """E - Submit to brand new student ID should create them"""
        response = self.system.submit_task("NEW_TASK", 9999, "newfile.zip")
        self.assertEqual(response["status"], "submitted")
        
        # Student 9999 should now exist
        inbox = self.system.get_inbox(9999)
        self.assertEqual(len(inbox), 1)
        self.assertEqual(inbox[0]["task_id"], "NEW_TASK")

    # ========== P: Performance ==========
    def test_performance_large_input(self):
        """P - Should handle 100 submissions quickly"""
        import time
        start = time.time()
        # Simulate 100 submissions
        for i in range(100):
            self.system.submit_task(f"PERF_{i}", 8888, f"file_{i}.txt")
        elapsed = time.time() - start
        self.assertLess(elapsed, 0.5)  # under 0.5 seconds


if __name__ == "__main__":
    unittest.main()