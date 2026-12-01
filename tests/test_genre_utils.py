"""Tests for src/genre_utils.py. They use small made-up data, not the dataset.

Run from the project folder: python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import genre_utils as gu


def make_raw():
    """A tiny raw dataset with the same problems as the real one."""
    columns = ["type", "title", "director", "cast", "country", "date_added",
               "release_year", "rating", "duration", "listed_in"]
    rows = [
        ["Movie", "A", "D", "C", "US", "September 25, 2021", 2020, "PG", "90 min",
         "Comedies, Romantic Movies"],
        ["Movie", "B", None, None, None, " March 1, 2019", 2015, "74 min", None,
         "Stand-Up Comedy"],
        ["TV Show", "C", None, "C", "US", None, 2021, "TV-14", "2 Seasons",
         "TV Comedies, Romantic TV Shows, TV Dramas"],
        ["TV Show", "D", None, "C", "US", "May 2, 2020", 2018, None, "1 Season",
         "Crime TV Shows, TV Dramas"],
        ["Movie", "E", None, "C", "US", "May 2, 2020", 2021, "R", "100 min", "Movies"],
    ]
    return pd.DataFrame(rows, columns=columns)


class GenreLabelTests(unittest.TestCase):
    def test_split_genres(self):
        self.assertEqual(gu.split_genres("Dramas, Romantic Movies"), ["Dramas", "Romantic Movies"])
        self.assertEqual(gu.split_genres(" Dramas , "), ["Dramas"])
        self.assertEqual(gu.split_genres(None), [])

    def test_normalize_merges_movie_and_tv_labels(self):
        self.assertEqual(gu.normalize_genres(["TV Dramas", "Romantic TV Shows"]), ["Drama", "Romance"])
        self.assertEqual(gu.normalize_genres(["Dramas", "TV Dramas"]), ["Drama"])

    def test_normalize_drops_generic_and_keeps_unknown_labels(self):
        self.assertEqual(gu.normalize_genres(["Movies", "Brand New Label"]), ["Brand New Label"])


class CleaningTests(unittest.TestCase):
    def setUp(self):
        self.raw = make_raw()
        self.df = gu.clean_netflix_data(self.raw)

    def test_misplaced_duration_is_moved(self):
        self.assertEqual(self.df.loc[1, "duration"], "74 min")
        self.assertEqual(self.df.loc[1, "rating"], "Unknown")

    def test_missing_text_becomes_unknown(self):
        for column in ["director", "cast", "country"]:
            self.assertEqual(self.df.loc[1, column], "Unknown")
        self.assertEqual(self.df.loc[3, "rating"], "Unknown")

    def test_dates(self):
        self.assertEqual(self.df.loc[0, "year_added"], 2021)
        self.assertEqual(self.df.loc[1, "date_added"], pd.Timestamp(2019, 3, 1))
        self.assertTrue(pd.isna(self.df.loc[2, "date_added"]))

    def test_duration_is_split(self):
        self.assertEqual(self.df["duration_value"].tolist(), [90, 74, 2, 1, 100])
        self.assertEqual(self.df.loc[0, "duration_unit"], "minutes")
        self.assertEqual(self.df.loc[2, "duration_unit"], "seasons")

    def test_genre_columns(self):
        self.assertEqual(self.df.loc[0, "genres"], ["Comedy", "Romance"])
        self.assertEqual(self.df["num_genres"].tolist(), [2, 1, 3, 2, 0])

    def test_original_is_not_changed(self):
        pd.testing.assert_frame_equal(self.raw, make_raw())


class CountingTests(unittest.TestCase):
    lists = [["Drama", "Comedy"], ["Comedy", "Drama", "International"], ["Horror"], []]

    def test_count_genres(self):
        self.assertEqual(gu.count_genres(self.lists),
                         {"Drama": 2, "Comedy": 2, "International": 1, "Horror": 1})

    def test_pairs_ignore_order(self):
        self.assertEqual(gu.count_genre_pairs(self.lists)[("Comedy", "Drama")], 2)

    def test_pairs_exclude(self):
        self.assertEqual(gu.count_genre_pairs(self.lists, {"International"}), {("Comedy", "Drama"): 2})

    def test_partner_genres(self):
        self.assertEqual(gu.partner_genres(self.lists, "Drama", {"International"}), {"Comedy": 2})

    def test_co_occurrence_matrix(self):
        matrix = gu.co_occurrence_matrix(self.lists, ["Drama", "Comedy"])
        self.assertEqual(matrix.values.tolist(), [[0, 2], [2, 0]])


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.df = gu.clean_netflix_data(make_raw())

    def test_compare_uses_share_of_each_type(self):
        rows = gu.compare_genre_pairs(self.df).to_dict("records")
        row = next(r for r in rows if r["pair"] == ("Comedy", "Romance"))
        self.assertEqual((row["movies"], row["shows"]), (1, 1))
        self.assertAlmostEqual(row["movie_percent"], 100 / 3)
        self.assertAlmostEqual(row["show_percent"], 50)

    def test_compare_handles_a_missing_type(self):
        table = gu.compare_genre_pairs(self.df[self.df["type"] == "Movie"])
        self.assertEqual(table["shows"].tolist(), [0])

    def test_single_type_genres(self):
        self.assertEqual(gu.single_type_genres(self.df),
                         {"Stand-Up Comedy": "Movie", "Drama": "TV Show", "Crime": "TV Show"})


class RecommendTests(unittest.TestCase):
    def setUp(self):
        self.df = gu.clean_netflix_data(make_raw())

    def titles(self, genres, **filters):
        return gu.recommend_titles(self.df, genres, **filters)["title"].tolist()

    def test_best_match_first_then_newest(self):
        self.assertEqual(self.titles(["Comedy", "Romance", "Drama"]), ["C", "A", "D"])
        self.assertEqual(self.titles(["Comedy"]), ["C", "A"])

    def test_filters(self):
        self.assertEqual(self.titles(["Comedy"], content_type="Movie"), ["A"])
        self.assertEqual(self.titles(["Comedy"], ratings=["TV-14"]), ["C"])
        self.assertEqual(self.titles(["Drama"], min_year=2021), ["C"])
        self.assertEqual(self.titles(["Drama"], max_year=2018), ["D"])

    def test_empty_ratings_means_no_filter(self):
        self.assertEqual(self.titles(["Comedy"], ratings=[]), ["C", "A"])

    def test_top_n_and_no_results(self):
        self.assertEqual(self.titles(["Comedy"], top_n=1), ["C"])
        self.assertEqual(self.titles(["Horror"]), [])
        self.assertEqual(self.titles(["Comedy"], min_year=2050), [])


if __name__ == "__main__":
    unittest.main()
