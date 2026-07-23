from app.services.gdd import daily_gdd


def test_daily_gdd_never_negative():
    assert daily_gdd(8, 4, 7) == 0


def test_daily_gdd_uses_average_temperature_above_base():
    assert daily_gdd(24, 10, 7) == 10
