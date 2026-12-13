import pricing

def test_six_pm_is_peak_hour():
    assert pricing.is_peak(18) is True

def test_five_pm_is_not_peak_hour():
    assert pricing.is_peak(17) is False

def test_nine_pm_one_hour_is_valid():
    assert pricing.check_slot(21, 1) is None

def test_nine_pm_two_hours_is_invalid():
    assert pricing.check_slot(21, 2) == "Arena closes at 22:00"

def test_eight_pm_two_hours_is_valid():
    assert pricing.check_slot(20, 2) is None

def test_gst_rounds_half_up():
    result = pricing.quote(375, "2026-12-14", 7, 1)
    assert result["gst"] == 68

def test_gst_exact_amount():
    result = pricing.quote(3200, "2026-12-14", 7, 1)
    assert result["gst"] == 576     