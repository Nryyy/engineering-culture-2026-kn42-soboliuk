from unittest.mock import patch

from app.archive import WINDOW_SECONDS, RecentWindow


def test_average_includes_every_observation():
    window = RecentWindow()
    assert window.observe(0) is None
    assert window.observe(2) is None
    assert window.observe(8) == 3.33
    assert window.observe(4) is None
    assert window.observe(4) is None
    assert window.observe(6) == 4


def test_rotation_on_third_call_discards_only_expired_samples():
    with patch("app.archive.time") as clock:
        clock.monotonic.return_value = 0
        window = RecentWindow()
        window.observe(100)
        clock.monotonic.return_value = WINDOW_SECONDS - 1
        window.observe(200)
        clock.monotonic.return_value = WINDOW_SECONDS
        assert window.observe(0) == 0
        window.observe(2)
        window.observe(4)
        assert window.observe(6) == 3
        clock.monotonic.return_value = 2 * WINDOW_SECONDS
        window.observe(10)
        window.observe(20)
        assert window.observe(30) == 20
