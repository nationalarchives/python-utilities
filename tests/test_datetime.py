import datetime
import unittest

from tna_utilities.datetime import (
    get_date_from_string,
    group_by_year_and_month,
    is_today_in_date_range,
    is_today_or_future,
    pretty_age,
    pretty_date,
    pretty_date_range,
    pretty_datetime,
    pretty_datetime_range,
    rfc_822_date_format,
    seconds_to_duration,
    seconds_to_iso_8601_duration,
)


def now():
    return datetime.datetime.now(datetime.UTC)


class TestGetDateFromString(unittest.TestCase):
    def test_happy_dd_mm_yyyy(self):
        self.assertEqual(
            get_date_from_string("2006-05-04"),
            datetime.datetime(2006, 5, 4, 0, 0, 0, tzinfo=datetime.UTC),
        )

    def test_happy_mm_yyyy(self):
        self.assertEqual(
            get_date_from_string("2006-05"),
            datetime.datetime(2006, 5, 1, 0, 0, 0, tzinfo=datetime.UTC),
        )

    def test_happy_yyyy(self):
        self.assertEqual(
            get_date_from_string("2006"),
            datetime.datetime(2006, 1, 1, 0, 0, 0, tzinfo=datetime.UTC),
        )

    def test_happy_iso_8601(self):
        self.assertEqual(
            get_date_from_string("2006-05-04T01:02:03"),
            datetime.datetime(2006, 5, 4, 1, 2, 3, tzinfo=datetime.UTC),
        )

    def test_happy_iso_8601_microseconds(self):
        self.assertEqual(
            get_date_from_string("2006-05-04T01:02:03.999"),
            datetime.datetime(2006, 5, 4, 1, 2, 3, 999000, tzinfo=datetime.UTC),
        )

    def test_happy_iso_8601_timezone(self):
        self.assertEqual(
            get_date_from_string("2006-05-04T01:02:03+01:00"),
            datetime.datetime(
                2006,
                5,
                4,
                1,
                2,
                3,
                tzinfo=datetime.timezone(datetime.timedelta(hours=1)),
            ),
        )

    def test_happy_iso_8601_zulu(self):
        self.assertEqual(
            get_date_from_string("2006-05-04T01:02:03Z"),
            datetime.datetime(2006, 5, 4, 1, 2, 3, tzinfo=datetime.UTC),
        )

    def test_happy_iso_8601_microseconds_zulu(self):
        self.assertEqual(
            get_date_from_string("2006-05-04T01:02:03.999Z"),
            datetime.datetime(2006, 5, 4, 1, 2, 3, 999000, tzinfo=datetime.UTC),
        )

    def test_happy_iso_8601_plain(self):
        self.assertEqual(
            get_date_from_string("1000"),
            datetime.datetime(1000, 1, 1, 0, 0, 0, tzinfo=datetime.UTC),
        )

    def test_unhappy_invalid_day(self):
        with self.assertRaises(ValueError):
            get_date_from_string("2006-12-32")

    def test_unhappy_invalid_month(self):
        with self.assertRaises(ValueError):
            get_date_from_string("2006-13")

    def test_unhappy_invalid_years(self):
        with self.assertRaises(ValueError):
            get_date_from_string("999")
        with self.assertRaises(ValueError):
            get_date_from_string("06")
        with self.assertRaises(ValueError):
            get_date_from_string("00")
        with self.assertRaises(ValueError):
            get_date_from_string("99")
        with self.assertRaises(ValueError):
            get_date_from_string("9")
        with self.assertRaises(ValueError):
            get_date_from_string("abc")

    def test_unhappy_blank_values(self):
        with self.assertRaises(ValueError):
            get_date_from_string("")
        with self.assertRaises(ValueError):
            get_date_from_string(None)  # type: ignore
        with self.assertRaises(ValueError):
            get_date_from_string(False)  # type: ignore


class TestPrettyDate(unittest.TestCase):
    def test_happy_string(self):
        self.assertEqual(pretty_date("2000-01-01T12:00:00Z"), "1 January 2000")
        self.assertEqual(pretty_date("2000-01-01"), "1 January 2000")
        self.assertEqual(pretty_date("2000-12-31"), "31 December 2000")
        self.assertEqual(pretty_date("2000-01"), "January 2000")
        self.assertEqual(pretty_date("2000"), "2000")

    def test_happy_string_show_day(self):
        self.assertEqual(
            pretty_date("2000-01-01T12:00:00Z", show_day=True),
            "Saturday 1 January 2000",
        )
        self.assertEqual(
            pretty_date("2000-01-01", show_day=True), "Saturday 1 January 2000"
        )
        self.assertEqual(
            pretty_date("2000-12-31", show_day=True), "Sunday 31 December 2000"
        )
        self.assertEqual(pretty_date("2000-01", show_day=True), "January 2000")
        self.assertEqual(pretty_date("2000", show_day=True), "2000")
        self.assertEqual(
            pretty_date("2000-01-01T12:30:00Z", show_day=True),
            "Saturday 1 January 2000",
        )

    def test_happy_date(self):
        date = datetime.date(2000, 1, 1)
        self.assertEqual(pretty_date(date), "1 January 2000")
        self.assertEqual(pretty_date(date, show_day=True), "Saturday 1 January 2000")

    def test_happy_datetime(self):
        date = datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC)
        self.assertEqual(pretty_date(date), "1 January 2000")
        self.assertEqual(pretty_date(date, show_day=True), "Saturday 1 January 2000")

    def test_unhappy_none(self):
        with self.assertRaises(ValueError):
            pretty_date(None)  # type: ignore


class TestPrettyDatetime(unittest.TestCase):
    def test_happy_string(self):
        self.assertEqual(
            pretty_datetime("2000-01-01T12:00:00Z"), "1 January 2000, 12:00"
        )
        self.assertEqual(pretty_datetime("2000-01-01"), "1 January 2000, 00:00")
        self.assertEqual(pretty_datetime("2000-01"), "1 January 2000, 00:00")
        self.assertEqual(pretty_datetime("2000"), "1 January 2000, 00:00")

    def test_happy_string_show_day(self):
        self.assertEqual(
            pretty_datetime("2000-01-01T12:00:00Z", show_day=True),
            "Saturday 1 January 2000, 12:00",
        )
        self.assertEqual(
            pretty_datetime("2000-01-01", show_day=True),
            "Saturday 1 January 2000, 00:00",
        )
        self.assertEqual(
            pretty_datetime("2000-01", show_day=True), "Saturday 1 January 2000, 00:00"
        )
        self.assertEqual(
            pretty_datetime("2000", show_day=True), "Saturday 1 January 2000, 00:00"
        )

    def test_happy_string_show_day_with_seconds(self):
        self.assertEqual(
            pretty_datetime(
                "2000-01-01T12:30:00Z",
                show_day=True,
                show_seconds=True,
            ),
            "Saturday 1 January 2000, 12:30:00",
        )

    def test_happy_datetime(self):
        date = datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC)
        self.assertEqual(pretty_datetime(date), "1 January 2000, 12:30")
        self.assertEqual(
            pretty_datetime(date, show_day=True), "Saturday 1 January 2000, 12:30"
        )

    def test_happy_datetime_with_seconds(self):
        date = datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC)
        self.assertEqual(
            pretty_datetime(date, show_seconds=True), "1 January 2000, 12:30:00"
        )
        self.assertEqual(
            pretty_datetime(date, show_day=True, show_seconds=True),
            "Saturday 1 January 2000, 12:30:00",
        )

    def test_happy_string_with_seconds(self):
        self.assertEqual(
            pretty_datetime("2000-01-01T12:00:00Z", show_seconds=True),
            "1 January 2000, 12:00:00",
        )
        self.assertEqual(
            pretty_datetime("2000-01-01", show_seconds=True), "1 January 2000, 00:00:00"
        )
        self.assertEqual(
            pretty_datetime("2000-01", show_seconds=True), "1 January 2000, 00:00:00"
        )
        self.assertEqual(
            pretty_datetime("2000", show_seconds=True), "1 January 2000, 00:00:00"
        )

    def test_unhappy_date(self):
        date = datetime.date(2000, 1, 1)
        with self.assertRaises(TypeError):
            pretty_datetime(date)  # type: ignore

    def test_unhappy_none(self):
        with self.assertRaises(ValueError):
            pretty_datetime(None)  # type: ignore


class TestPrettyDateRange(unittest.TestCase):
    def test_happy_string(self):
        start_date = "2000-01-01"
        self.assertEqual(pretty_date_range(start_date, "2000-01-01"), "1 January 2000")
        self.assertEqual(
            pretty_date_range(start_date, "2000-01-02"), "1 to 2 January 2000"
        )
        self.assertEqual(
            pretty_date_range(start_date, "2000-01-31"), "1 to 31 January 2000"
        )
        self.assertEqual(
            pretty_date_range(start_date, "2000-02-01"),
            "1 January to 1 February 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, "2000-12-31"), "1 January to 31 December 2000"
        )
        self.assertEqual(
            pretty_date_range(start_date, "2000-12-31", simplify_whole_years=True),
            "2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, "2001-01-01"),
            "1 January 2000 to 1 January 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, "2001-12-31"),
            "1 January 2000 to 31 December 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, "2001-12-31", simplify_whole_years=True),
            "2000 to 2001",
        )
        self.assertEqual(
            pretty_date_range(None, "2001-12-31"), "Now to 31 December 2001"
        )
        self.assertEqual(pretty_date_range(start_date, None), "From 1 January 2000")

    def test_happy_date(self):
        start_date = datetime.date(2000, 1, 1)
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 1, 1)),
            "1 January 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 1, 2)),
            "1 to 2 January 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 1, 31)),
            "1 to 31 January 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 2, 1)),
            "1 January to 1 February 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 12, 31)),
            "1 January to 31 December 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date, datetime.date(2000, 12, 31), simplify_whole_years=True
            ),
            "2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2001, 1, 1)),
            "1 January 2000 to 1 January 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2001, 12, 31)),
            "1 January 2000 to 31 December 2001",
        )
        self.assertEqual(
            pretty_date_range(
                start_date, datetime.date(2001, 12, 31), simplify_whole_years=True
            ),
            "2000 to 2001",
        )
        self.assertEqual(
            pretty_date_range(None, datetime.date(2001, 12, 31)),
            "Now to 31 December 2001",
        )
        self.assertEqual(pretty_date_range(start_date, None), "From 1 January 2000")
        self.assertEqual(
            pretty_date_range(None, datetime.date(2001, 12, 31), lowercase_first=True),
            "now to 31 December 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, None, lowercase_first=True),
            "from 1 January 2000",
        )

    def test_happy_datetime(self):
        start_date = datetime.datetime(2000, 1, 1, tzinfo=datetime.UTC)
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2000, 1, 1, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2000, 1, 2, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 to 2 January 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2000, 1, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 to 31 January 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2000, 2, 1, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January to 1 February 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2000, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January to 31 December 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2000, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                simplify_whole_years=True,
            ),
            "2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2001, 1, 1, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000 to 1 January 2001",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000 to 31 December 2001",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                simplify_whole_years=True,
            ),
            "2000 to 2001",
        )
        self.assertEqual(
            pretty_date_range(
                None,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "Now to 31 December 2001",
        )
        self.assertEqual(pretty_date_range(start_date, None), "From 1 January 2000")
        self.assertEqual(
            pretty_date_range(
                None,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                lowercase_first=True,
            ),
            "now to 31 December 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, None, lowercase_first=True),
            "from 1 January 2000",
        )

    def test_happy_pretty_date_range_no_days(self):
        start_date = datetime.date(2000, 1, 1)
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 1, 1), omit_days=True),
            "January 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 1, 2), omit_days=True),
            "January 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 1, 31), omit_days=True),
            "January 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 2, 1), omit_days=True),
            "January to February 2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2000, 12, 31), omit_days=True),
            "January to December 2000",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.date(2000, 12, 31),
                omit_days=True,
                simplify_whole_years=True,
            ),
            "2000",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2001, 1, 1), omit_days=True),
            "January 2000 to January 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, datetime.date(2001, 12, 31), omit_days=True),
            "January 2000 to December 2001",
        )
        self.assertEqual(
            pretty_date_range(
                start_date,
                datetime.date(2001, 12, 31),
                omit_days=True,
                simplify_whole_years=True,
            ),
            "2000 to 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, None, omit_days=True),
            "From January 2000",
        )
        self.assertEqual(
            pretty_date_range(None, datetime.date(2001, 12, 31), omit_days=True),
            "Now to December 2001",
        )
        self.assertEqual(
            pretty_date_range(start_date, None, omit_days=True, lowercase_first=True),
            "from January 2000",
        )
        self.assertEqual(
            pretty_date_range(
                None, datetime.date(2001, 12, 31), omit_days=True, lowercase_first=True
            ),
            "now to December 2001",
        )

    def test_unhappy_order(self):
        with self.assertRaises(ValueError):
            pretty_date_range(datetime.date(2001, 1, 1), datetime.date(2000, 1, 1))

    def test_unhappy_invalid_string_dates(self):
        with self.assertRaises(ValueError):
            pretty_date_range("invalid", "also-invalid")

    def test_unhappy_none(self):
        with self.assertRaises(ValueError):
            pretty_date_range(None, None)


class TestPrettyDatetimeRange(unittest.TestCase):
    def test_happy_string(self):
        start_date = "2000-01-01T12:30:00Z"
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-01-01T12:30:00Z"),
            "1 January 2000, 12:30",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-01-01T12:31:00Z"),
            "1 January 2000, 12:30 to 12:31",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-01-01T23:59:59Z"),
            "1 January 2000, 12:30 to 23:59",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-01-02T00:00:00Z"),
            "1 January 2000, 12:30 to 2 January 2000, 00:00",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-01-02T14:45:00Z"),
            "1 January 2000, 12:30 to 2 January 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-01-31T14:45:00Z"),
            "1 January 2000, 12:30 to 31 January 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-02-01T14:45:00Z"),
            "1 January 2000, 12:30 to 1 February 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2000-12-31T14:45:00Z"),
            "1 January 2000, 12:30 to 31 December 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2001-01-01T14:45:00Z"),
            "1 January 2000, 12:30 to 1 January 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, "2001-12-31T14:45:00Z"),
            "1 January 2000, 12:30 to 31 December 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, None),
            "From 1 January 2000, 12:30",
        )
        self.assertEqual(
            pretty_datetime_range(None, "2001-12-31T14:45:00Z"),
            "Now to 31 December 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, None, lowercase_first=True),
            "from 1 January 2000, 12:30",
        )
        self.assertEqual(
            pretty_datetime_range(None, "2001-12-31T14:45:00Z", lowercase_first=True),
            "now to 31 December 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-01T12:30:00Z", hide_date_if_single_day=True
            ),
            "12:30",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-01T12:45:00Z", hide_date_if_single_day=True
            ),
            "12:30 to 12:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-02T00:00:00Z", hide_date_if_single_day=True
            ),
            "1 January 2000, 12:30 to 2 January 2000, 00:00",
        )

    def test_happy_datetime(self):
        start_date = datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC)
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 31, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 12:31",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 23, 59, 59, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 23:59",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 2, 0, 0, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 2 January 2000, 00:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 2, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 2 January 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 31 January 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 2, 1, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 1 February 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 31 December 2000, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2001, 1, 1, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 1 January 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "1 January 2000, 12:30 to 31 December 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, None),
            "From 1 January 2000, 12:30",
        )
        self.assertEqual(
            pretty_datetime_range(
                None,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
            ),
            "Now to 31 December 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, None, lowercase_first=True),
            "from 1 January 2000, 12:30",
        )
        self.assertEqual(
            pretty_datetime_range(
                None,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                lowercase_first=True,
            ),
            "now to 31 December 2001, 14:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC),
                hide_date_if_single_day=True,
            ),
            "12:30",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 45, 0, tzinfo=datetime.UTC),
                hide_date_if_single_day=True,
            ),
            "12:30 to 12:45",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 2, 0, 0, 0, tzinfo=datetime.UTC),
                hide_date_if_single_day=True,
            ),
            "1 January 2000, 12:30 to 2 January 2000, 00:00",
        )

    def test_happy_datetime_with_seconds(self):
        start_date = datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC)
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 31, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 12:31:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 23, 59, 59, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 23:59:59",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 2, 0, 0, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 2 January 2000, 00:00:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 2, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 2 January 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 31, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 31 January 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 2, 1, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 1 February 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 31 December 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2001, 1, 1, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 1 January 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 31 December 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, None, show_seconds=True),
            "From 1 January 2000, 12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                None,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                show_seconds=True,
            ),
            "Now to 31 December 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, None, lowercase_first=True, show_seconds=True
            ),
            "from 1 January 2000, 12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                None,
                datetime.datetime(2001, 12, 31, 14, 45, 0, tzinfo=datetime.UTC),
                lowercase_first=True,
                show_seconds=True,
            ),
            "now to 31 December 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 30, 0, tzinfo=datetime.UTC),
                hide_date_if_single_day=True,
                show_seconds=True,
            ),
            "12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 1, 12, 45, 0, tzinfo=datetime.UTC),
                hide_date_if_single_day=True,
                show_seconds=True,
            ),
            "12:30:00 to 12:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                datetime.datetime(2000, 1, 2, 0, 0, 0, tzinfo=datetime.UTC),
                hide_date_if_single_day=True,
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 2 January 2000, 00:00:00",
        )

    def test_happy_string_with_seconds(self):
        start_date = "2000-01-01T12:30:00Z"
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-01T12:30:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-01T12:31:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 12:31:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-01T23:59:59Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 23:59:59",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-02T00:00:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 2 January 2000, 00:00:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-02T14:45:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 2 January 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-01-31T14:45:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 31 January 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-02-01T14:45:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 1 February 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2000-12-31T14:45:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 31 December 2000, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2001-01-01T14:45:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 1 January 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, "2001-12-31T14:45:00Z", show_seconds=True
            ),
            "1 January 2000, 12:30:00 to 31 December 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(start_date, None, show_seconds=True),
            "From 1 January 2000, 12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(None, "2001-12-31T14:45:00Z", show_seconds=True),
            "Now to 31 December 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date, None, lowercase_first=True, show_seconds=True
            ),
            "from 1 January 2000, 12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                None, "2001-12-31T14:45:00Z", lowercase_first=True, show_seconds=True
            ),
            "now to 31 December 2001, 14:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                "2000-01-01T12:30:00Z",
                hide_date_if_single_day=True,
                show_seconds=True,
            ),
            "12:30:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                "2000-01-01T12:45:00Z",
                hide_date_if_single_day=True,
                show_seconds=True,
            ),
            "12:30:00 to 12:45:00",
        )
        self.assertEqual(
            pretty_datetime_range(
                start_date,
                "2000-01-02T00:00:00Z",
                hide_date_if_single_day=True,
                show_seconds=True,
            ),
            "1 January 2000, 12:30:00 to 2 January 2000, 00:00:00",
        )

    def test_unhappy_date(self):
        with self.assertRaises(TypeError):
            pretty_datetime_range(datetime.date(2000, 1, 1), None)
        with self.assertRaises(TypeError):
            pretty_datetime_range(None, datetime.date(2000, 1, 1))

    def test_unhappy_order(self):
        with self.assertRaises(ValueError):
            pretty_datetime_range(
                datetime.datetime(2001, 1, 1, 0, 0, 0, tzinfo=datetime.UTC),
                datetime.datetime(2000, 1, 1, 0, 0, 0, tzinfo=datetime.UTC),
            )

    def test_unhappy_type(self):
        with self.assertRaises(TypeError):
            pretty_datetime_range(datetime.date(2001, 1, 1), datetime.date(2000, 1, 1))

    def test_unhappy_none(self):
        with self.assertRaises(ValueError):
            pretty_datetime_range(None, None)

    def test_unhappy_invalid_string_dates(self):
        with self.assertRaises(ValueError):
            pretty_datetime_range("invalid", "also-invalid")


class TestPrettyAge(unittest.TestCase):
    def test_happy_past(self):
        self.assertEqual(
            pretty_age(now()),
            "Just now",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(seconds=1)),
            "Just now",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(seconds=5)),
            "Just now",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(seconds=6)),
            "6 seconds ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(seconds=60)),
            "1 minute ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(seconds=1337)),
            "22 minutes ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(minutes=1)),
            "1 minute ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(minutes=60)),
            "1 hour ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(hours=1)),
            "1 hour ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(hours=24)),
            "1 day ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(days=1)),
            "1 day ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(days=30)),
            "30 days ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(days=31)),
            "1 month ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(days=365)),
            "12 months ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(days=366)),
            "1 year ago",
        )
        self.assertEqual(
            pretty_age(now() - datetime.timedelta(days=3651)),
            "10 years ago",
        )

    def test_happy_future(self):
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(seconds=1)),
            "In 1 second",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(seconds=5)),
            "In 5 seconds",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(seconds=6)),
            "In 6 seconds",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(seconds=60)),
            "In 1 minute",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(seconds=1337)),
            "In 22 minutes",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(minutes=1)),
            "In 1 minute",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(minutes=60)),
            "In 1 hour",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(hours=1)),
            "In 1 hour",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(hours=24)),
            "In 1 day",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(days=1)),
            "In 1 day",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(days=30)),
            "In 30 days",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(days=31)),
            "In 1 month",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(days=365)),
            "In 12 months",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(days=366)),
            "In 1 year",
        )
        self.assertEqual(
            pretty_age(now() + datetime.timedelta(days=3651)),
            "In 10 years",
        )

    def test_happy_timezone(self):
        self.assertEqual(
            pretty_age(
                datetime.datetime.now(
                    tz=datetime.timezone(datetime.timedelta(hours=-8))
                )
                + datetime.timedelta(seconds=1)
            ),
            "In 1 second",
        )

    def test_happy_just_now(self):
        self.assertEqual(
            pretty_age(
                now() - datetime.timedelta(seconds=1),
                just_now_seconds=1,
            ),
            "Just now",
        )
        self.assertEqual(
            pretty_age(
                now() - datetime.timedelta(seconds=2),
                just_now_seconds=1,
            ),
            "2 seconds ago",
        )

    def test_happy_lowercase(self):
        self.assertEqual(
            pretty_age(
                now() - datetime.timedelta(seconds=1),
                lowercase_first=True,
            ),
            "just now",
        )
        self.assertEqual(
            pretty_age(
                now() + datetime.timedelta(seconds=1),
                lowercase_first=True,
            ),
            "in 1 second",
        )

    def test_unhappy_types(self):
        with self.assertRaises(TypeError):
            pretty_age(datetime.date(2000, 1, 1))  # type: ignore
        with self.assertRaises(ValueError):
            pretty_age("")  # type: ignore

    def test_happy_naive_datetime(self):
        self.assertEqual(
            pretty_age(
                datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
                - datetime.timedelta(seconds=6)
            ),
            "6 seconds ago",
        )


class TestIsTodayOrFuture(unittest.TestCase):
    def test_happy(self):
        self.assertTrue(is_today_or_future(datetime.date(2999, 1, 1)))
        self.assertFalse(is_today_or_future(datetime.date(2000, 1, 1)))
        today = now()
        self.assertTrue(is_today_or_future(today))
        tomorrow = today + datetime.timedelta(days=1)
        self.assertTrue(is_today_or_future(tomorrow))
        yesterday = today + datetime.timedelta(days=-1)
        self.assertFalse(is_today_or_future(yesterday))

    def test_unhappy(self):
        with self.assertRaises(ValueError):
            is_today_or_future(None)  # type: ignore


class TestIsTodayInDateRange(unittest.TestCase):
    def test_happy_date(self):
        self.assertFalse(
            is_today_in_date_range(datetime.date(2000, 1, 1), datetime.date(2001, 1, 1))
        )
        self.assertTrue(
            is_today_in_date_range(datetime.date(2000, 1, 1), datetime.date(2999, 1, 1))
        )
        self.assertFalse(
            is_today_in_date_range(datetime.date(2998, 1, 1), datetime.date(2999, 1, 1))
        )

    def test_unhappy_string(self):
        with self.assertRaises(ValueError):
            is_today_in_date_range(None, "2023-10-31")  # type: ignore
        with self.assertRaises(ValueError):
            is_today_in_date_range("2023-10-01", None)  # type: ignore
        with self.assertRaises(ValueError):
            is_today_in_date_range(None, None)  # type: ignore

    def test_unhappy_invalid(self):
        with self.assertRaises(ValueError):
            is_today_in_date_range(None, "foo")  # type: ignore
        with self.assertRaises(ValueError):
            is_today_in_date_range("bar", None)  # type: ignore

    def test_unhappy_date(self):
        with self.assertRaises(ValueError):
            is_today_in_date_range(None, datetime.date(2023, 10, 31))  # type: ignore
        with self.assertRaises(ValueError):
            is_today_in_date_range(datetime.date(2023, 10, 31), None)  # type: ignore
        with self.assertRaises(ValueError):
            is_today_in_date_range(None, None)  # type: ignore


class TestGroupByYearAndMonth(unittest.TestCase):
    def test_happy_strings(self):
        self.maxDiff = None
        input_data = [
            {"id": 1, "date": "2022-05-15"},
            {"id": 2, "date": "2022-05-20"},
            {"id": 3, "date": "2022-06-10"},
            {"id": 4, "date": "2021-12-25"},
            {"id": 5, "date": "2021-11-11"},
            {"id": 6, "date": "2022-06-15"},
            {"id": 7, "date": "foobar"},
        ]
        result = group_by_year_and_month(input_data, "date")
        expected = [
            {
                "heading": "2021",
                "index": 2021,
                "items": [
                    {
                        "heading": "November",
                        "index": 11,
                        "items": [{"id": 5, "date": "2021-11-11"}],
                    },
                    {
                        "heading": "December",
                        "index": 12,
                        "items": [{"id": 4, "date": "2021-12-25"}],
                    },
                ],
            },
            {
                "heading": "2022",
                "index": 2022,
                "items": [
                    {
                        "heading": "May",
                        "index": 5,
                        "items": [
                            {"id": 1, "date": "2022-05-15"},
                            {"id": 2, "date": "2022-05-20"},
                        ],
                    },
                    {
                        "heading": "June",
                        "index": 6,
                        "items": [
                            {"id": 3, "date": "2022-06-10"},
                            {"id": 6, "date": "2022-06-15"},
                        ],
                    },
                ],
            },
        ]
        self.assertEqual(result, expected)

    def test_happy_datetime(self):
        input_data = [
            {"id": 1, "date": datetime.date(2022, 5, 15)},
            {"id": 2, "date": datetime.date(2022, 5, 20)},
            {"id": 3, "date": datetime.date(2022, 6, 10)},
            {"id": 4, "date": datetime.date(2021, 12, 25)},
            {"id": 5, "date": datetime.date(2021, 11, 11)},
            {"id": 6, "date": datetime.date(2022, 6, 15)},
            {"id": 7, "date": None},
        ]
        result = group_by_year_and_month(input_data, "date")
        expected = [
            {
                "heading": "2021",
                "index": 2021,
                "items": [
                    {
                        "heading": "November",
                        "index": 11,
                        "items": [{"id": 5, "date": datetime.date(2021, 11, 11)}],
                    },
                    {
                        "heading": "December",
                        "index": 12,
                        "items": [{"id": 4, "date": datetime.date(2021, 12, 25)}],
                    },
                ],
            },
            {
                "heading": "2022",
                "index": 2022,
                "items": [
                    {
                        "heading": "May",
                        "index": 5,
                        "items": [
                            {"id": 1, "date": datetime.date(2022, 5, 15)},
                            {"id": 2, "date": datetime.date(2022, 5, 20)},
                        ],
                    },
                    {
                        "heading": "June",
                        "index": 6,
                        "items": [
                            {"id": 3, "date": datetime.date(2022, 6, 10)},
                            {"id": 6, "date": datetime.date(2022, 6, 15)},
                        ],
                    },
                ],
            },
        ]
        self.assertEqual(result, expected)

    def test_happy_strings_reverse(self):
        self.maxDiff = None
        input_data = [
            {"id": 1, "date": "2022-05-15"},
            {"id": 2, "date": "2022-05-20"},
            {"id": 3, "date": "2022-06-10"},
            {"id": 4, "date": "2021-12-25"},
            {"id": 5, "date": "2021-11-11"},
            {"id": 6, "date": "2022-06-15"},
            {"id": 7, "date": "foobar"},
        ]
        result = group_by_year_and_month(input_data, "date", reverse=True)
        expected = [
            {
                "heading": "2022",
                "index": 2022,
                "items": [
                    {
                        "heading": "June",
                        "index": 6,
                        "items": [
                            {"id": 6, "date": "2022-06-15"},
                            {"id": 3, "date": "2022-06-10"},
                        ],
                    },
                    {
                        "heading": "May",
                        "index": 5,
                        "items": [
                            {"id": 2, "date": "2022-05-20"},
                            {"id": 1, "date": "2022-05-15"},
                        ],
                    },
                ],
            },
            {
                "heading": "2021",
                "index": 2021,
                "items": [
                    {
                        "heading": "December",
                        "index": 12,
                        "items": [{"id": 4, "date": "2021-12-25"}],
                    },
                    {
                        "heading": "November",
                        "index": 11,
                        "items": [{"id": 5, "date": "2021-11-11"}],
                    },
                ],
            },
        ]
        self.assertEqual(result, expected)

    def test_happy_datetime_reverse(self):
        input_data = [
            {"id": 1, "date": datetime.date(2022, 5, 15)},
            {"id": 2, "date": datetime.date(2022, 5, 20)},
            {"id": 3, "date": datetime.date(2022, 6, 10)},
            {"id": 4, "date": datetime.date(2021, 12, 25)},
            {"id": 5, "date": datetime.date(2021, 11, 11)},
            {"id": 6, "date": datetime.date(2022, 6, 15)},
            {"id": 7, "date": None},
        ]
        result = group_by_year_and_month(input_data, "date", reverse=True)
        expected = [
            {
                "heading": "2022",
                "index": 2022,
                "items": [
                    {
                        "heading": "June",
                        "index": 6,
                        "items": [
                            {"id": 6, "date": datetime.date(2022, 6, 15)},
                            {"id": 3, "date": datetime.date(2022, 6, 10)},
                        ],
                    },
                    {
                        "heading": "May",
                        "index": 5,
                        "items": [
                            {"id": 2, "date": datetime.date(2022, 5, 20)},
                            {"id": 1, "date": datetime.date(2022, 5, 15)},
                        ],
                    },
                ],
            },
            {
                "heading": "2021",
                "index": 2021,
                "items": [
                    {
                        "heading": "December",
                        "index": 12,
                        "items": [{"id": 4, "date": datetime.date(2021, 12, 25)}],
                    },
                    {
                        "heading": "November",
                        "index": 11,
                        "items": [{"id": 5, "date": datetime.date(2021, 11, 11)}],
                    },
                ],
            },
        ]
        self.assertEqual(result, expected)


class TestSecondsToIso8601Duration(unittest.TestCase):
    def test_happy(self):
        self.assertEqual(seconds_to_iso_8601_duration(0), "PT0S")
        self.assertEqual(seconds_to_iso_8601_duration(1), "PT1S")
        self.assertEqual(seconds_to_iso_8601_duration(59), "PT59S")
        self.assertEqual(seconds_to_iso_8601_duration(60), "PT1M0S")
        self.assertEqual(seconds_to_iso_8601_duration(61), "PT1M1S")
        self.assertEqual(seconds_to_iso_8601_duration(1337), "PT22M17S")
        self.assertEqual(seconds_to_iso_8601_duration(3599), "PT59M59S")
        self.assertEqual(seconds_to_iso_8601_duration(3600), "PT1H0M0S")
        self.assertEqual(seconds_to_iso_8601_duration(3601), "PT1H0M1S")

    def test_unhappy_negative(self):
        with self.assertRaises(ValueError):
            seconds_to_iso_8601_duration(-1)


class TestSecondsToTime(unittest.TestCase):
    def test_happy(self):
        self.assertEqual(seconds_to_duration(0), "00h 00m 00s")
        self.assertEqual(seconds_to_duration(1), "00h 00m 01s")
        self.assertEqual(seconds_to_duration(59), "00h 00m 59s")
        self.assertEqual(seconds_to_duration(60), "00h 01m 00s")
        self.assertEqual(seconds_to_duration(61), "00h 01m 01s")
        self.assertEqual(seconds_to_duration(1337), "00h 22m 17s")
        self.assertEqual(seconds_to_duration(3599), "00h 59m 59s")
        self.assertEqual(seconds_to_duration(3600), "01h 00m 00s")
        self.assertEqual(seconds_to_duration(3601), "01h 00m 01s")

    def test_happy_simplified(self):
        self.assertEqual(seconds_to_duration(0, simplify=True), "00s")
        self.assertEqual(seconds_to_duration(1, simplify=True), "01s")
        self.assertEqual(seconds_to_duration(59, simplify=True), "59s")
        self.assertEqual(seconds_to_duration(60, simplify=True), "01m 00s")
        self.assertEqual(seconds_to_duration(61, simplify=True), "01m 01s")
        self.assertEqual(seconds_to_duration(1337, simplify=True), "22m 17s")
        self.assertEqual(seconds_to_duration(3599, simplify=True), "59m 59s")
        self.assertEqual(seconds_to_duration(3600, simplify=True), "01h 00m 00s")
        self.assertEqual(seconds_to_duration(3601, simplify=True), "01h 00m 01s")

    def test_unhappy_negative(self):
        with self.assertRaises(ValueError):
            seconds_to_duration(-1)


class TestRfc822DateFormat(unittest.TestCase):
    def test_happy(self):
        self.assertEqual(
            rfc_822_date_format(
                datetime.datetime(2000, 1, 1, 12, 30, 45, tzinfo=datetime.UTC)
            ),
            "Sat, 1 Jan 2000 12:30:45 GMT",
        )

    def test_happy_naive_datetime(self):
        self.assertEqual(
            rfc_822_date_format(datetime.datetime(2000, 1, 1, 12, 30, 45)),
            "Sat, 1 Jan 2000 12:30:45 GMT",
        )

    def test_happy_date(self):
        self.assertEqual(
            rfc_822_date_format(datetime.date(2000, 1, 1)),
            "Sat, 1 Jan 2000 00:00:00 GMT",
        )

    def test_unhappy_none(self):
        with self.assertRaises(ValueError):
            rfc_822_date_format(None)


class TestTimezoneAwareDates(unittest.TestCase):
    positive_offset = datetime.timezone(datetime.timedelta(hours=1))
    negative_offset = datetime.timezone(datetime.timedelta(hours=-8))

    def test_parses_negative_offset(self):
        self.assertEqual(
            get_date_from_string("2000-01-01T12:30:45-08:00"),
            datetime.datetime(2000, 1, 1, 12, 30, 45, tzinfo=self.negative_offset),
        )

    def test_formats_timezone_aware_date_and_datetime(self):
        date = datetime.datetime(2000, 1, 1, 12, 30, 45, tzinfo=self.positive_offset)
        self.assertEqual(pretty_date(date, show_day=True), "Saturday 1 January 2000")
        self.assertEqual(
            pretty_datetime(date, show_day=True, show_seconds=True),
            "Saturday 1 January 2000, 12:30:45",
        )

    def test_formats_timezone_aware_ranges(self):
        date_from = datetime.datetime(2000, 1, 1, 12, 30, tzinfo=self.positive_offset)
        date_to = datetime.datetime(2000, 1, 1, 12, 45, tzinfo=self.negative_offset)
        self.assertEqual(pretty_date_range(date_from, date_to), "1 January 2000")
        self.assertEqual(
            pretty_datetime_range(date_from, date_to, show_seconds=True),
            "1 January 2000, 12:30:00 to 12:45:00",
        )

    def test_formats_past_age_in_negative_offset(self):
        self.assertEqual(
            pretty_age(
                datetime.datetime.now(self.negative_offset)
                - datetime.timedelta(seconds=6)
            ),
            "6 seconds ago",
        )

    def test_date_predicates_accept_timezone_aware_datetimes(self):
        today = datetime.datetime.now(datetime.UTC).date()
        self.assertTrue(
            is_today_or_future(
                datetime.datetime.combine(
                    today, datetime.time.min, self.positive_offset
                )
            )
        )
        self.assertTrue(
            is_today_in_date_range(
                datetime.datetime.combine(
                    today - datetime.timedelta(days=1),
                    datetime.time.min,
                    self.negative_offset,
                ),
                datetime.datetime.combine(
                    today + datetime.timedelta(days=1),
                    datetime.time.min,
                    self.positive_offset,
                ),
            )
        )

    def test_groups_timezone_aware_datetimes(self):
        items = [
            {
                "id": 1,
                "date": datetime.datetime(2022, 5, 20, tzinfo=self.positive_offset),
            },
            {
                "id": 2,
                "date": datetime.datetime(2022, 5, 15, tzinfo=self.negative_offset),
            },
        ]
        self.assertEqual(
            group_by_year_and_month(items, "date", reverse=True)[0]["items"][0][
                "items"
            ],
            [items[0], items[1]],
        )

    def test_converts_timezone_aware_datetime_to_gmt_for_rfc_822(self):
        self.assertEqual(
            rfc_822_date_format(
                datetime.datetime(2000, 1, 1, 12, 30, 45, tzinfo=self.positive_offset)
            ),
            "Sat, 1 Jan 2000 11:30:45 GMT",
        )
