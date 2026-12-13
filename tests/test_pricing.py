import pricing

def test_six_pm_is_peak_hour():
    assert pricing.is_peak(18) is True

def test_five_pm_is_not_peak_hour():
    assert pricing.is_peak(17) is False