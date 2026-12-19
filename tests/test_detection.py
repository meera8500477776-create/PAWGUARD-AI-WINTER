"""Synthetic-box unit tests: these do NOT exercise YOLO inference."""
from types import SimpleNamespace
from pocs.poc01.detect import animal_records


class Scalar:
    def __init__(self, value):
        self.value = value

    def item(self):
        return self.value

    def tolist(self):
        return self.value


def box(cls, conf):
    return SimpleNamespace(
        cls=Scalar(cls), conf=Scalar(conf), xyxy=[Scalar([1, 2, 3, 4])]
    )


def test_filter():
    result = SimpleNamespace(
        names={0: "person", 1: "dog"},
        boxes=[box(0, 0.99), box(1, 0.9), box(1, 0.1)],
    )
    assert animal_records(result, 0.35) == [
        {"animal": "dog", "confidence": 0.9, "xyxy": [1.0, 2.0, 3.0, 4.0]}
    ]


def test_empty():
    assert animal_records(SimpleNamespace(boxes=[], names={}), 0.35) == []


def test_threshold():
    result = SimpleNamespace(boxes=[box(1, 0.5)], names={1: "cat"})
    assert len(animal_records(result, 0.5)) == 1
