import os
import random
import sqlite3
from datetime import date

from PyQt5.QtCore import QStandardPaths


FORMATS = ("Knockout", "Group Stage + Knockout", "League + Knockout")


class Database:
    def __init__(self, path=None):
        if path is None:
            data_dir = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
            os.makedirs(data_dir, exist_ok=True)
            path = os.path.join(data_dir, "matchpoint.db")
        self.path = os.path.abspath(path)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def close(self):
        self.connection.close()

    def _initialize(self):
        with self.connection:
            self.connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS tournaments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    organization TEXT NOT NULL,
                    name TEXT NOT NULL,
                    format TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Draft',
                    groups_count INTEGER NOT NULL DEFAULT 2,
                    qualifiers INTEGER NOT NULL DEFAULT 2,
                    assignment TEXT NOT NULL DEFAULT 'Random draw',
                    league_rounds INTEGER NOT NULL DEFAULT 1,
                    knockout_start TEXT NOT NULL DEFAULT 'Semi-finals',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS teams (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tournament_id INTEGER NOT NULL REFERENCES tournaments(id) ON DELETE CASCADE,
                    name TEXT NOT NULL,
                    abbreviation TEXT NOT NULL DEFAULT '',
                    group_name TEXT NOT NULL DEFAULT ''
                );
                CREATE TABLE IF NOT EXISTS matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tournament_id INTEGER NOT NULL REFERENCES tournaments(id) ON DELETE CASCADE,
                    number INTEGER NOT NULL,
                    home_team_id INTEGER REFERENCES teams(id) ON DELETE SET NULL,
                    away_team_id INTEGER REFERENCES teams(id) ON DELETE SET NULL,
                    match_date TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'Scheduled',
                    home_score INTEGER,
                    away_score INTEGER,
                    round_name TEXT NOT NULL DEFAULT 'Group stage'
                );
                """
            )
            tournament_columns = {
                row["name"] for row in self.connection.execute("PRAGMA table_info(tournaments)")
            }
            if "knockout_start" not in tournament_columns:
                self.connection.execute(
                    "ALTER TABLE tournaments ADD COLUMN knockout_start TEXT NOT NULL DEFAULT 'Semi-finals'"
                )
        if not self.connection.execute("SELECT 1 FROM tournaments LIMIT 1").fetchone():
            self._seed()

    def _seed(self):
        with self.connection:
            tournaments = [
                ("Metro Sports Club", "City Champions Cup", FORMATS[1], "In progress", 2, 2, "Random draw", 1),
                ("Metro Sports Club", "Winter Knockout Trophy", FORMATS[0], "Completed", 2, 2, "Random draw", 1),
                ("District Schools Board", "Spring Schools League", FORMATS[2], "Draft", 2, 2, "Manual", 1),
            ]
            tournament_ids = []
            for item in tournaments:
                cursor = self.connection.execute(
                    """INSERT INTO tournaments
                    (organization, name, format, status, groups_count, qualifiers, assignment, league_rounds)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    item,
                )
                tournament_ids.append(cursor.lastrowid)

            city_names = [
                ("Riverside FC", "RIV", "Group A"), ("Harbor United", "HAR", "Group A"),
                ("Northgate", "NOR", "Group A"), ("Oakfield", "OAK", "Group A"),
                ("Summit FC", "SUM", "Group B"), ("Ironwood", "IRN", "Group B"),
                ("Lakeside", "LAK", "Group B"), ("Redbridge", "RED", "Group B"),
            ]
            winter_names = [
                ("Falcons", "FAL", ""), ("Comets", "COM", ""),
                ("United City", "UTC", ""), ("Wanderers", "WAN", ""),
                ("Athletic Club", "ATH", ""), ("Rovers", "ROV", ""),
                ("Eastside FC", "EAS", ""), ("West End", "WES", ""),
            ]
            spring_names = [
                ("Lincoln School", "LIN", ""), ("Central Academy", "CEN", ""),
                ("Valley High", "VAL", ""), ("Eastfield Prep", "EAS", ""),
                ("Northside School", "NOR", ""), ("Brookside Academy", "BRO", ""),
            ]
            team_ids = {}
            for tournament_id, teams in zip(tournament_ids, (city_names, winter_names, spring_names)):
                for name, abbr, group_name in teams:
                    cursor = self.connection.execute(
                        "INSERT INTO teams (tournament_id, name, abbreviation, group_name) VALUES (?, ?, ?, ?)",
                        (tournament_id, name, abbr, group_name),
                    )
                    team_ids[(tournament_id, name)] = cursor.lastrowid

            city_id, winter_id, _ = tournament_ids
            sample_matches = [
                (city_id, 1, "Riverside FC", "Harbor United", "2026-12-12", "Completed", 2, 1, "Group A"),
                (city_id, 2, "Northgate", "Oakfield", "2026-12-12", "Completed", 0, 0, "Group A"),
                (city_id, 3, "Riverside FC", "Oakfield", "2026-12-19", "Completed", 3, 0, "Group A"),
                (city_id, 4, "Harbor United", "Northgate", "2026-12-19", "Completed", 2, 0, "Group A"),
                (city_id, 5, "Riverside FC", "Northgate", "2026-12-26", "Completed", 1, 1, "Group A"),
                (city_id, 6, "Harbor United", "Oakfield", "2026-12-26", "Completed", 3, 1, "Group A"),
                (city_id, 11, "Summit FC", "Ironwood", "2027-01-02", "Scheduled", None, None, "Group B"),
                (city_id, 12, "Lakeside", "Redbridge", "2027-01-02", "Scheduled", None, None, "Group B"),
                (winter_id, 1, "Falcons", "Comets", "2026-12-10", "Completed", 2, 0, "Quarter-finals"),
                (winter_id, 2, "United City", "Wanderers", "2026-12-10", "Completed", 1, 3, "Quarter-finals"),
                (winter_id, 3, "Athletic Club", "Rovers", "2026-12-11", "Completed", 0, 2, "Quarter-finals"),
                (winter_id, 4, "Eastside FC", "West End", "2026-12-11", "Completed", 4, 1, "Quarter-finals"),
                (winter_id, 5, "Falcons", "Wanderers", "2026-12-17", "Completed", 1, 0, "Semi-finals"),
                (winter_id, 6, "Rovers", "Eastside FC", "2026-12-17", "Completed", 2, 1, "Semi-finals"),
                (winter_id, 7, "Falcons", "Rovers", "2026-12-20", "Completed", 3, 2, "Final"),
            ]
            for tournament_id, number, home, away, match_date, status, home_score, away_score, round_name in sample_matches:
                self.connection.execute(
                    """INSERT INTO matches
                    (tournament_id, number, home_team_id, away_team_id, match_date, status, home_score, away_score, round_name)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        tournament_id, number, team_ids[(tournament_id, home)], team_ids[(tournament_id, away)],
                        match_date, status, home_score, away_score, round_name,
                    ),
                )

    def tournaments(self, search=""):
        query = """
            SELECT t.*, COUNT(DISTINCT tm.id) AS team_count,
                   COUNT(DISTINCT m.id) AS match_count,
                   COUNT(DISTINCT CASE WHEN m.status = 'Completed' THEN m.id END) AS completed_count
            FROM tournaments t
            LEFT JOIN teams tm ON tm.tournament_id = t.id
            LEFT JOIN matches m ON m.tournament_id = t.id
        """
        params = ()
        if search.strip():
            query += " WHERE t.name LIKE ? OR t.organization LIKE ?"
            term = "%" + search.strip() + "%"
            params = (term, term)
        query += " GROUP BY t.id ORDER BY t.created_at DESC, t.id DESC"
        return [dict(row) for row in self.connection.execute(query, params)]

    def tournament(self, tournament_id):
        row = self.connection.execute(
            """SELECT t.*, COUNT(DISTINCT tm.id) AS team_count,
               COUNT(DISTINCT m.id) AS match_count,
               COUNT(DISTINCT CASE WHEN m.status = 'Completed' THEN m.id END) AS completed_count
               FROM tournaments t
               LEFT JOIN teams tm ON tm.tournament_id = t.id
               LEFT JOIN matches m ON m.tournament_id = t.id
               WHERE t.id = ? GROUP BY t.id""",
            (tournament_id,),
        ).fetchone()
        return dict(row) if row else None

    def save_tournament(self, values, tournament_id=None):
        fields = (
            values["organization"], values["name"], values["format"], values.get("status", "Draft"),
            values.get("groups_count", 2), values.get("qualifiers", 2),
            values.get("assignment", "Random draw"), values.get("league_rounds", 1),
            values.get("knockout_start", "Semi-finals"),
        )
        with self.connection:
            if tournament_id is None:
                cursor = self.connection.execute(
                    """INSERT INTO tournaments
                    (organization, name, format, status, groups_count, qualifiers, assignment, league_rounds, knockout_start)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    fields,
                )
                return cursor.lastrowid
            self.connection.execute(
                """UPDATE tournaments SET organization=?, name=?, format=?, status=?,
                groups_count=?, qualifiers=?, assignment=?, league_rounds=?, knockout_start=? WHERE id=?""",
                fields + (tournament_id,),
            )
            return tournament_id

    def delete_tournament(self, tournament_id):
        with self.connection:
            self.connection.execute("DELETE FROM tournaments WHERE id = ?", (tournament_id,))

    def teams(self, tournament_id=None, search=""):
        query = """
            SELECT tm.*, t.name AS tournament_name
            FROM teams tm JOIN tournaments t ON t.id = tm.tournament_id
            WHERE 1=1
        """
        params = []
        if tournament_id is not None:
            query += " AND tm.tournament_id = ?"
            params.append(tournament_id)
        if search.strip():
            query += " AND (tm.name LIKE ? OR tm.abbreviation LIKE ?)"
            term = "%" + search.strip() + "%"
            params.extend((term, term))
        query += " ORDER BY tm.name COLLATE NOCASE"
        return [dict(row) for row in self.connection.execute(query, params)]

    def save_team(self, tournament_id, name, abbreviation="", group_name="", team_id=None):
        with self.connection:
            if team_id is None:
                cursor = self.connection.execute(
                    "INSERT INTO teams (tournament_id, name, abbreviation, group_name) VALUES (?, ?, ?, ?)",
                    (tournament_id, name, abbreviation, group_name),
                )
                return cursor.lastrowid
            self.connection.execute(
                "UPDATE teams SET name=?, abbreviation=?, group_name=? WHERE id=?",
                (name, abbreviation, group_name, team_id),
            )
            return team_id

    def delete_team(self, team_id):
        with self.connection:
            self.connection.execute("DELETE FROM teams WHERE id = ?", (team_id,))

    def matches(self, tournament_id=None, limit=None):
        query = """
            SELECT m.*, home.name AS home_name, away.name AS away_name,
                   t.name AS tournament_name
            FROM matches m
            LEFT JOIN teams home ON home.id = m.home_team_id
            LEFT JOIN teams away ON away.id = m.away_team_id
            JOIN tournaments t ON t.id = m.tournament_id
        """
        params = []
        if tournament_id is not None:
            query += " WHERE m.tournament_id = ?"
            params.append(tournament_id)
        query += " ORDER BY CASE WHEN m.status = 'Scheduled' THEN 0 ELSE 1 END, m.match_date, m.number"
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
        return [dict(row) for row in self.connection.execute(query, params)]

    def save_match(self, tournament_id, number, home_team_id, away_team_id, match_date, round_name="Group stage", match_id=None):
        with self.connection:
            if match_id is None:
                cursor = self.connection.execute(
                    """INSERT INTO matches (tournament_id, number, home_team_id, away_team_id, match_date, round_name)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (tournament_id, number, home_team_id, away_team_id, match_date, round_name),
                )
                self.connection.execute(
                    "UPDATE tournaments SET status='In progress' WHERE id=? AND status='Draft'",
                    (tournament_id,),
                )
                return cursor.lastrowid
            self.connection.execute(
                """UPDATE matches SET number=?, home_team_id=?, away_team_id=?, match_date=?, round_name=?
                WHERE id=?""",
                (number, home_team_id, away_team_id, match_date, round_name, match_id),
            )
            self.connection.execute(
                "UPDATE tournaments SET status='In progress' WHERE id=? AND status='Draft'",
                (tournament_id,),
            )
            return match_id

    def save_result(self, match_id, home_score, away_score):
        with self.connection:
            self.connection.execute(
                "UPDATE matches SET home_score=?, away_score=?, status='Completed' WHERE id=?",
                (home_score, away_score, match_id),
            )
            self.connection.execute(
                """UPDATE tournaments SET status='In progress'
                WHERE id=(SELECT tournament_id FROM matches WHERE id=?) AND status='Draft'""",
                (match_id,),
            )

    def delete_match(self, match_id):
        with self.connection:
            self.connection.execute("DELETE FROM matches WHERE id = ?", (match_id,))

    def generate_fixtures(self, tournament_id):
        tournament = self.tournament(tournament_id)
        teams = self.teams(tournament_id)
        if len(teams) < 2:
            raise ValueError("Register at least two teams before generating fixtures.")
        if self.connection.execute("SELECT 1 FROM matches WHERE tournament_id=? LIMIT 1", (tournament_id,)).fetchone():
            raise ValueError("Fixtures already exist. Delete the current fixtures before generating a new schedule.")
        matches = []
        if tournament["format"] == FORMATS[0]:
            for index in range(0, len(teams) - 1, 2):
                matches.append((teams[index]["id"], teams[index + 1]["id"], "Round of " + str(len(teams))))
        elif tournament["format"] == FORMATS[1]:
            group_count = tournament["groups_count"]
            if len(teams) < group_count:
                raise ValueError("Register at least one team per group before generating fixtures.")
            if tournament["assignment"] == "Random draw":
                draw = list(teams)
                random.shuffle(draw)
                with self.connection:
                    for index, team in enumerate(draw):
                        group_name = "Group " + chr(65 + (index % group_count))
                        self.connection.execute("UPDATE teams SET group_name=? WHERE id=?", (group_name, team["id"]))
                        team["group_name"] = group_name
            elif any(not team["group_name"] for team in teams):
                raise ValueError("Assign every team to a group before generating fixtures.")
            pools = {}
            for team in teams:
                pools.setdefault(team["group_name"], []).append(team)
            for group_name, group_teams in pools.items():
                for home_index in range(len(group_teams)):
                    for away_index in range(home_index + 1, len(group_teams)):
                        matches.append((group_teams[home_index]["id"], group_teams[away_index]["id"], group_name))
        else:
            rounds = tournament["league_rounds"] if tournament["format"] == FORMATS[2] else 1
            for home_index in range(len(teams)):
                for away_index in range(home_index + 1, len(teams)):
                    matches.append((teams[home_index]["id"], teams[away_index]["id"], "League"))
                    if rounds == 2:
                        matches.append((teams[away_index]["id"], teams[home_index]["id"], "League"))
        with self.connection:
            for number, (home_id, away_id, round_name) in enumerate(matches, start=1):
                self.connection.execute(
                    """INSERT INTO matches (tournament_id, number, home_team_id, away_team_id, match_date, round_name)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (tournament_id, number, home_id, away_id, date.today().isoformat(), round_name),
                )
            self.connection.execute(
                "UPDATE tournaments SET status='In progress' WHERE id=? AND status='Draft'",
                (tournament_id,),
            )
        return len(matches)

    def standings(self, tournament_id):
        teams = self.teams(tournament_id)
        stats = {
            team["id"]: dict(team=team["name"], group=team["group_name"], mp=0, w=0, d=0, l=0, gf=0, ga=0, pts=0)
            for team in teams
        }
        for match in self.matches(tournament_id):
            if match["status"] != "Completed" or match["home_team_id"] not in stats or match["away_team_id"] not in stats:
                continue
            home = stats[match["home_team_id"]]
            away = stats[match["away_team_id"]]
            hs, aws = match["home_score"], match["away_score"]
            home["mp"] += 1
            away["mp"] += 1
            home["gf"] += hs
            home["ga"] += aws
            away["gf"] += aws
            away["ga"] += hs
            if hs > aws:
                home["w"] += 1
                home["pts"] += 3
                away["l"] += 1
            elif hs < aws:
                away["w"] += 1
                away["pts"] += 3
                home["l"] += 1
            else:
                home["d"] += 1
                away["d"] += 1
                home["pts"] += 1
                away["pts"] += 1
        for row in stats.values():
            row["gd"] = row["gf"] - row["ga"]
        return sorted(stats.values(), key=lambda row: (-row["pts"], -row["gd"], -row["gf"], row["team"].casefold()))

