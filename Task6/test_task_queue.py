import unittest

from task_queue import TaskQueue


class TaskQueueTests(unittest.TestCase):
    def setUp(self):
        self.q = TaskQueue()

    def test_new_queue_is_empty(self):
        self.assertTrue(self.q.is_empty())
        self.assertEqual(len(self.q), 0)

    def test_pop_from_empty_queue_raises(self):
        with self.assertRaises(IndexError):
            self.q.pop()

    def test_peek_on_empty_queue_raises(self):
        with self.assertRaises(IndexError):
            self.q.peek()

    def test_normal_tasks_are_fifo(self):
        for t in ("a", "b", "c"):
            self.q.add(t)
        self.assertEqual([self.q.pop() for _ in range(3)], ["a", "b", "c"])

    def test_urgent_tasks_are_fifo(self):
        for t in ("u1", "u2", "u3"):
            self.q.add(t, urgent=True)
        self.assertEqual([self.q.pop() for _ in range(3)], ["u1", "u2", "u3"])

    def test_urgent_added_later_comes_first(self):
        self.q.add("normal")
        self.q.add("urgent", urgent=True)
        self.assertEqual(self.q.pop(), "urgent")
        self.assertEqual(self.q.pop(), "normal")

    def test_mixed_order(self):
        self.q.add("n1")
        self.q.add("u1", urgent=True)
        self.q.add("n2")
        self.q.add("u2", urgent=True)
        order = [self.q.pop() for _ in range(4)]
        self.assertEqual(order, ["u1", "u2", "n1", "n2"])

    def test_urgent_added_after_normal_was_popped(self):
        self.q.add("n1")
        self.q.add("n2")
        self.assertEqual(self.q.pop(), "n1")
        self.q.add("u1", urgent=True)
        self.assertEqual(self.q.pop(), "u1")
        self.assertEqual(self.q.pop(), "n2")

    def test_peek_does_not_remove(self):
        self.q.add("n1")
        self.q.add("u1", urgent=True)
        self.assertEqual(self.q.peek(), "u1")
        self.assertEqual(len(self.q), 2)

    def test_len_counts_both_priorities(self):
        self.q.add("n1")
        self.q.add("u1", urgent=True)
        self.assertEqual(len(self.q), 2)
        self.assertFalse(self.q.is_empty())

    def test_queue_becomes_empty_after_draining(self):
        self.q.add("n1")
        self.q.add("u1", urgent=True)
        self.q.pop()
        self.q.pop()
        self.assertTrue(self.q.is_empty())

    def test_snapshot_matches_pop_order_and_keeps_queue(self):
        self.q.add("n1")
        self.q.add("u1", urgent=True)
        self.q.add("n2")
        self.assertEqual(self.q.snapshot(), ["u1", "n1", "n2"])
        self.assertEqual(len(self.q), 3)

    def test_add_rejects_invalid_tasks(self):
        for bad in ("", "   ", None, 42):
            with self.subTest(task=bad):
                with self.assertRaises(ValueError):
                    self.q.add(bad)
        self.assertTrue(self.q.is_empty())


if __name__ == "__main__":
    unittest.main()
