from catalogue_check.rome import rome_date, rome_time


def test_rome_time_uses_cet_in_winter_and_cest_in_summer():
    assert rome_time("2026-12-17T16:27:38Z") == "17 December 2026, 17:27 CET"
    assert rome_time("2026-10-20T20:13:00+00:00") == "20 October 2026, 22:13 CEST"
    # The changes: 01:00 UTC on the last Sunday of March and of October 2026.
    assert rome_time("2026-03-29T00:59:00Z").endswith("01:59 CET")
    assert rome_time("2026-03-29T01:00:00Z").endswith("03:00 CEST")
    assert rome_time("2026-10-25T00:59:00Z").endswith("02:59 CEST")
    assert rome_time("2026-10-25T01:00:00Z").endswith("02:00 CET")


def test_rome_date_moves_past_midnight_and_keeps_bad_values():
    assert rome_date("2026-10-07T22:53:00Z") == "2026-10-08"
    assert rome_date("2026-12-10T17:33:37+00:00") == "2026-12-10"
    assert rome_time("not a time") == "not a time"
    assert rome_time("") == "" and rome_date(None) == ""
