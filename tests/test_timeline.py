import pytest

from remover.timeline import estimate


def test_twelve_hundred_at_150_is_eight_to_nine_days():
    timeline = estimate(1200, 150)
    assert timeline.paper_days == 8
    assert "8 to 9" in timeline.phrase
    assert "1,200" in timeline.phrase


def test_partial_batch_rounds_up():
    assert estimate(151, 150).paper_days == 2


def test_bad_batch_size():
    with pytest.raises(ValueError):
        estimate(10, 0)
