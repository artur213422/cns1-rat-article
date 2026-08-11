from enum import Enum


class ExpType(Enum):
    qPCR = 1,
    LIPS = 2

class TestType(Enum):
    Welch = 1,
    Mann_Whitney = 2,
    Student_t = 3