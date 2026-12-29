import os
import tempfile
import unittest

from main_files.database import Database, FORMATS


class DatabaseWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(os.path.join(self.temp_dir.name, "test.db"))

    def tearDown(self):
        self.database.close()
        self.temp_dir.cleanup()

    def test_knockout_fixture_and_standings_use_saved_result(self):
        tournament_id = self.database.save_tournament({
            "organization": "Test Club",
            "name": "Cup",
            "format": FORMATS[0],
        })
        home_id = self.database.save_team(tournament_id, "Harbor FC", "HAR")
        away_id = self.database.save_team(tournament_id, "Riverside", "RIV")

        self.assertEqual(self.database.generate_fixtures(tournament_id), 1)
        match = self.database.matches(tournament_id)[0]
        self.database.save_result(match["id"], 2, 1)

        rows = self.database.standings(tournament_id)
        self.assertEqual(rows[0]["team"], "Harbor FC")
        self.assertEqual((rows[0]["mp"], rows[0]["w"], rows[0]["pts"]), (1, 1, 3))
        self.assertEqual((rows[1]["l"], rows[1]["gd"], rows[1]["pts"]), (1, -1, 0))
        self.assertIsNotNone(home_id)
        self.assertIsNotNone(away_id)

    def test_league_home_and_away_generates_both_legs(self):
        tournament_id = self.database.save_tournament({
            "organization": "Test Club",
            "name": "League",
            "format": FORMATS[2],
            "league_rounds": 2,
        })
        home_id = self.database.save_team(tournament_id, "Harbor FC")
        away_id = self.database.save_team(tournament_id, "Riverside")

        self.assertEqual(self.database.generate_fixtures(tournament_id), 2)
        matches = self.database.matches(tournament_id)
        self.assertEqual(
            [(match["home_team_id"], match["away_team_id"]) for match in matches],
            [(home_id, away_id), (away_id, home_id)],
        )

    def test_group_draw_assigns_teams_and_retains_knockout_configuration(self):
        tournament_id = self.database.save_tournament({
            "organization": "Test Club",
            "name": "Group Cup",
            "format": FORMATS[1],
            "groups_count": 2,
            "qualifiers": 1,
            "assignment": "Random draw",
            "knockout_start": "Quarter-finals",
        })
        for name in ("Harbor", "Riverside", "Northside", "Valley"):
            self.database.save_team(tournament_id, name)

        self.assertEqual(self.database.generate_fixtures(tournament_id), 2)
        tournament = self.database.tournament(tournament_id)
        self.assertEqual(tournament["knockout_start"], "Quarter-finals")
        self.assertEqual(tournament["status"], "In progress")
        self.assertEqual({team["group_name"] for team in self.database.teams(tournament_id)}, {"Group A", "Group B"})


if __name__ == "__main__":
    unittest.main()
