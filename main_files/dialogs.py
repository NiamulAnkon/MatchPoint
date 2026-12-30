from PyQt5.QtCore import QDate, QSize, Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from .database import FORMATS
from .icons import app_icon


class TournamentDialog(QDialog):
    def __init__(self, parent=None, tournament=None):
        super().__init__(parent)
        self.tournament = tournament or {}
        self.selected_format = self.tournament.get("format", FORMATS[1])
        self.setWindowTitle("Edit tournament" if tournament else "Create tournament")
        self.setMinimumWidth(680)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 22)
        layout.setSpacing(16)

        title = QLabel("Tournament details")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Set up the essentials now. You can adjust teams and fixtures later.")
        subtitle.setObjectName("muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        basic_title = QLabel("BASIC INFORMATION")
        basic_title.setObjectName("eyebrow")
        layout.addWidget(basic_title)
        form = QFormLayout()
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(10)
        self.organization = QLineEdit(self.tournament.get("organization", ""))
        self.organization.setPlaceholderText("e.g. Metro Sports Club")
        self.name = QLineEdit(self.tournament.get("name", ""))
        self.name.setPlaceholderText("e.g. City Champions Cup")
        form.addRow("Organization name", self.organization)
        form.addRow("Tournament name", self.name)
        self.status = QComboBox()
        self.status.addItems(["Draft", "In progress", "Completed"])
        self.status.setCurrentText(self.tournament.get("status", "Draft"))
        if tournament:
            form.addRow("Status", self.status)
        layout.addLayout(form)

        format_title = QLabel("COMPETITION FORMAT")
        format_title.setObjectName("eyebrow")
        layout.addWidget(format_title)
        format_row = QHBoxLayout()
        format_row.setSpacing(10)
        self.format_buttons = {}
        descriptions = {
            FORMATS[0]: ("trophy.png", "Single elimination. Lose once and you are out."),
            FORMATS[1]: ("network.png", "Groups play first; top teams advance to playoffs."),
            FORMATS[2]: ("list-ordered.png", "A league table followed by knockout playoffs."),
        }
        for label, (icon_name, explanation) in descriptions.items():
            button = QPushButton(label + "\n" + explanation)
            button.setIcon(app_icon(icon_name))
            button.setIconSize(QSize(24, 24))
            button.setMinimumHeight(92)
            button.setCheckable(True)
            button.setStyleSheet("QPushButton { text-align: left; padding: 11px; white-space: normal; }")
            button.clicked.connect(lambda checked=False, value=label: self._select_format(value))
            self.format_buttons[label] = button
            format_row.addWidget(button)
        layout.addLayout(format_row)

        self.config_frame = QFrame()
        self.config_frame.setObjectName("subcard")
        self.config_layout = QFormLayout(self.config_frame)
        self.config_layout.setContentsMargins(15, 12, 15, 14)
        self.config_layout.setHorizontalSpacing(16)
        self.config_layout.setVerticalSpacing(9)
        self.groups = QSpinBox()
        self.groups.setRange(2, 16)
        self.groups.setValue(self.tournament.get("groups_count", 2))
        self.assignment = QComboBox()
        self.assignment.addItems(["Random draw", "Manual"])
        self.assignment.setCurrentText(self.tournament.get("assignment", "Random draw"))
        self.qualifiers = QSpinBox()
        self.qualifiers.setRange(1, 16)
        self.qualifiers.setValue(self.tournament.get("qualifiers", 2))
        self.league_rounds = QComboBox()
        self.league_rounds.addItems(["Single round-robin", "Home and away"])
        self.league_rounds.setCurrentIndex(1 if self.tournament.get("league_rounds", 1) == 2 else 0)
        self.knockout_start = QComboBox()
        self.knockout_start.addItems(["Final", "Semi-finals", "Quarter-finals", "Round of 16"])
        self.knockout_start.setCurrentText(self.tournament.get("knockout_start", "Semi-finals"))
        self.config_layout.addRow("Number of groups", self.groups)
        self.config_layout.addRow("Group assignment", self.assignment)
        self.config_layout.addRow("Qualifying teams per group", self.qualifiers)
        self.config_layout.addRow("League fixtures", self.league_rounds)
        self.config_layout.addRow("Knockout starts at", self.knockout_start)
        layout.addWidget(self.config_frame)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        create = QPushButton("Save changes" if tournament else "Create tournament")
        create.setProperty("variant", "primary")
        create.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(create)
        layout.addLayout(buttons)
        self._select_format(self.selected_format)

    def _select_format(self, value):
        self.selected_format = value
        for name, button in self.format_buttons.items():
            selected = name == value
            button.setChecked(selected)
            button.setStyleSheet(
                "QPushButton { text-align: left; padding: 11px; white-space: normal; "
                + ("background: #17354B; border: 1px solid #36C5F0; color: #F1F5F9;" if selected else "")
                + "}"
            )
        is_groups = value == FORMATS[1]
        is_league = value == FORMATS[2]
        for index in range(self.config_layout.rowCount()):
            label = self.config_layout.itemAt(index, QFormLayout.LabelRole).widget()
            field = self.config_layout.itemAt(index, QFormLayout.FieldRole).widget()
            visible = (
                (index < 2 and is_groups)
                or (index == 2 and (is_groups or is_league))
                or (index == 3 and is_league)
                or (index == 4 and (is_groups or is_league))
            )
            label.setVisible(visible)
            field.setVisible(visible)
        self.config_frame.setVisible(is_groups or is_league)

    def _accept_if_valid(self):
        if not self.organization.text().strip() or not self.name.text().strip():
            QMessageBox.warning(self, "Missing information", "Enter both an organization and a tournament name.")
            return
        self.accept()

    def values(self):
        return {
            "organization": self.organization.text().strip(),
            "name": self.name.text().strip(),
            "format": self.selected_format,
            "status": self.status.currentText(),
            "groups_count": self.groups.value(),
            "qualifiers": self.qualifiers.value(),
            "assignment": self.assignment.currentText(),
            "league_rounds": self.league_rounds.currentIndex() + 1,
            "knockout_start": self.knockout_start.currentText(),
        }


class TeamDialog(QDialog):
    def __init__(self, parent, tournament, team=None):
        super().__init__(parent)
        self.setWindowTitle("Edit team" if team else "Add team")
        self.setMinimumWidth(420)
        self.team = team or {}
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(14)
        title = QLabel("Team details")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        form = QFormLayout()
        self.name = QLineEdit(self.team.get("name", ""))
        self.name.setPlaceholderText("Team name")
        self.abbreviation = QLineEdit(self.team.get("abbreviation", ""))
        self.abbreviation.setMaxLength(5)
        self.abbreviation.setPlaceholderText("Optional")
        form.addRow("Team name", self.name)
        form.addRow("Abbreviation", self.abbreviation)
        self.group = QComboBox()
        self.group.addItem("No group", "")
        if tournament["format"] == FORMATS[1]:
            for index in range(tournament["groups_count"]):
                group = "Group " + chr(65 + index)
                self.group.addItem(group, group)
        self.group.setCurrentText(self.team.get("group_name", "") or "No group")
        if tournament["format"] == FORMATS[1]:
            if tournament["assignment"] == "Manual":
                form.addRow("Group", self.group)
            else:
                assigned = QLabel(self.team.get("group_name", "") or "Assigned during random draw")
                assigned.setObjectName("muted")
                form.addRow("Group assignment", assigned)
        layout.addLayout(form)
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save team")
        save.setProperty("variant", "primary")
        save.clicked.connect(self._accept_if_valid)
        actions.addWidget(cancel)
        actions.addWidget(save)
        layout.addLayout(actions)

    def _accept_if_valid(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Missing team name", "Enter a team name to continue.")
            return
        self.accept()

    def values(self):
        return {
            "name": self.name.text().strip(),
            "abbreviation": self.abbreviation.text().strip().upper(),
            "group_name": self.group.currentData() or self.team.get("group_name", ""),
        }


class MatchDialog(QDialog):
    def __init__(self, parent, tournament_id, teams, match=None):
        super().__init__(parent)
        self.setWindowTitle("Edit fixture" if match else "Add fixture")
        self.setMinimumWidth(470)
        self.match = match or {}
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(14)
        title = QLabel("Fixture details")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        form = QFormLayout()
        self.home = QComboBox()
        self.away = QComboBox()
        for team in teams:
            self.home.addItem(team["name"], team["id"])
            self.away.addItem(team["name"], team["id"])
        self._set_team(self.home, self.match.get("home_team_id"))
        self._set_team(self.away, self.match.get("away_team_id"))
        self.number = QSpinBox()
        self.number.setRange(1, 9999)
        self.number.setValue(self.match.get("number", 1))
        self.round_name = QLineEdit(self.match.get("round_name", "Group stage"))
        self.date = QDateEdit()
        self.date.setCalendarPopup(True)
        self.date.setDisplayFormat("dd MMM yyyy")
        parsed = QDate.fromString(self.match.get("match_date", ""), "yyyy-MM-dd")
        self.date.setDate(parsed if parsed.isValid() else QDate.currentDate())
        form.addRow("Home team", self.home)
        form.addRow("Away team", self.away)
        form.addRow("Match number", self.number)
        form.addRow("Round / group", self.round_name)
        form.addRow("Match date", self.date)
        layout.addLayout(form)
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save fixture")
        save.setProperty("variant", "primary")
        save.clicked.connect(self._accept_if_valid)
        actions.addWidget(cancel)
        actions.addWidget(save)
        layout.addLayout(actions)

    @staticmethod
    def _set_team(combo, team_id):
        if team_id is None:
            return
        index = combo.findData(team_id)
        if index >= 0:
            combo.setCurrentIndex(index)

    def _accept_if_valid(self):
        if self.home.currentData() == self.away.currentData():
            QMessageBox.warning(self, "Invalid fixture", "Choose two different teams for this match.")
            return
        self.accept()

    def values(self):
        return (
            self.number.value(),
            self.home.currentData(),
            self.away.currentData(),
            self.date.date().toString("yyyy-MM-dd"),
            self.round_name.text().strip() or "Group stage",
        )


class ResultDialog(QDialog):
    def __init__(self, parent, match):
        super().__init__(parent)
        self.setWindowTitle("Enter match result")
        self.setMinimumWidth(440)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(18)
        title = QLabel("Match result")
        title.setObjectName("pageTitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        teams = QHBoxLayout()
        self.home_score = QSpinBox()
        self.away_score = QSpinBox()
        for score in (self.home_score, self.away_score):
            score.setRange(0, 99)
            score.setMinimumHeight(56)
            score.setStyleSheet("QSpinBox { font-size: 25px; font-weight: 700; }")
        if match.get("home_score") is not None:
            self.home_score.setValue(match["home_score"])
            self.away_score.setValue(match["away_score"])
        home_name = QLabel(match.get("home_name") or "Home team")
        away_name = QLabel(match.get("away_name") or "Away team")
        home_name.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        away_name.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        teams.addWidget(home_name, 1)
        teams.addWidget(self.home_score)
        versus = QLabel("—")
        versus.setObjectName("muted")
        teams.addWidget(versus)
        teams.addWidget(self.away_score)
        teams.addWidget(away_name, 1)
        layout.addLayout(teams)
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save result")
        save.setProperty("variant", "primary")
        save.clicked.connect(self.accept)
        actions.addWidget(cancel)
        actions.addWidget(save)
        layout.addLayout(actions)

    def values(self):
        return self.home_score.value(), self.away_score.value()
