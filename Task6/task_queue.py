from collections import deque


class TaskQueue:
    def __init__(self) -> None:
        self._urgent: deque[str] = deque()
        self._normal: deque[str] = deque()

    def add(self, task: str, urgent: bool = False) -> None:
        if not isinstance(task, str) or not task.strip():
            raise ValueError("task must be a non-empty string")
        (self._urgent if urgent else self._normal).append(task)

    def pop(self) -> str:
        if self._urgent:
            return self._urgent.popleft()
        if self._normal:
            return self._normal.popleft()
        raise IndexError("queue is empty")

    def peek(self) -> str:
        if self._urgent:
            return self._urgent[0]
        if self._normal:
            return self._normal[0]
        raise IndexError("queue is empty")

    def is_empty(self) -> bool:
        return not self._urgent and not self._normal

    def __len__(self) -> int:
        return len(self._urgent) + len(self._normal)

    def snapshot(self) -> list[str]:
        return list(self._urgent) + list(self._normal)
