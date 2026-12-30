import csv
import sqlite3

from PyQt5.QtCore import QSize, Qt, QSettings
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .database import FORMATS
from .dialogs import MatchDialog, ResultDialog, TeamDialog, TournamentDialog
from .icons import app_icon, load_icon
from .styles import DARK_STYLESHEET, LIGHT_STYLESHEET


NAV_ITEMS = (
    ("Dashboard", "layout-dashboard.png"),
    ("Tournaments", "tournament.ico"),
    ("Teams", "teams.ico"),
    ("Settings", "settings.png"),
)
WORKSPACE_TAB_ICONS = {
    "Teams": "users.png",
    "Fixtures": "list-ordered.png",
    "Standings": "list-ordered.png",
    "Knockout Bracket": "git-branch.png",
    "Export": "list-ordered.png",
}
STATUS_COLORS = {
    "In progress": ("#36C5F0", "#17354B"),
    "Completed": ("#22C55E", "#17372F"),
    "Scheduled": ("#F59E0B", "#3A3020"),
    "Draft": ("#94A3B8", "#263346"),
}


def make_button(text, callback=None, variant=None):
    button = QPushButton(text)
    if variant:
        button.setProperty("variant", variant)
    if callback:
        button.clicked.connect(callback)
    return button


def set_active(button, active):
    button.setProperty("active", "true" if active else "false")
    button.style().unpolish(button)
    button.style().polish(button)


def make_card(title=None, parent=None):
    card = QFrame(parent)
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(17, 15, 17, 15)
    layout.setSpacing(12)
    if title:
        label = QLabel(title)
        label.setObjectName("cardTitle")
        layout.addWidget(label)
    return card, layout


def make_table(headers, rows, widths=None):
    table = QTableWidget(len(rows), len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.SingleSelection)
    table.setAlternatingRowColors(True)
    table.verticalHeader().setVisible(False)
    table.horizontalHeader().setHighlightSections(False)
    table.horizontalHeader().setStretchLastSection(False)
    table.setShowGrid(False)
    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            item = QTableWidgetItem(str(value))
            if col_index > 0 and isinstance(value, int):
                item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            table.setItem(row_index, col_index, item)
    header = table.horizontalHeader()
    for index in range(len(headers)):
        if widths and index in widths:
            header.setSectionResizeMode(index, QHeaderView.Fixed)
            table.setColumnWidth(index, widths[index])
        elif index == 0:
            header.setSectionResizeMode(index, QHeaderView.ResizeToContents)
        else:
            header.setSectionResizeMode(index, QHeaderView.Stretch)
    table.verticalHeader().setDefaultSectionSize(42)
    table.setMinimumHeight(48 + max(1, len(rows)) * 42)
    table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
    return table


def status_badge(status):
    color, background = STATUS_COLORS.get(status, STATUS_COLORS["Draft"])
    badge = QLabel("●  " + status)
    badge.setStyleSheet(
        "QLabel { color: %s; background: %s; border-radius: 9px; padding: 4px 9px; font-size: 11px; font-weight: 600; }"
        % (color, background)
    )
    badge.setAlignment(Qt.AlignCenter)
    return badge


class MainWindow(QMainWindow):
    def __init__(self, database):
        super().__init__()
        self.database = database
        self.settings = QSettings("MATCHPOINT", "MATCHPOINT")
        self.current_section = "Dashboard"
        self.workspace_tournament_id = None
        self.workspace_tab = "Overview"
        self.nav_buttons = {}
        self._icon_color = "#36C5F0"
        self.setWindowTitle("MATCHPOINT — Tournament Management")
        self.setWindowIcon(load_icon("logo.ico"))
        self.setMinimumSize(1024, 680)
        self.resize(1360, 860)

        self._build_shell()
        self._apply_theme(self.settings.value("theme", "Dark"))
        self._render_screen()

    def _build_shell(self):
        central = QWidget()
        shell = QHBoxLayout(central)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(218)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 19, 12, 14)
        sidebar_layout.setSpacing(5)

        brand = QHBoxLayout()
        brand.setContentsMargins(8, 3, 4, 20)
        mark = QLabel()
        mark.setObjectName("brandLogo")
        mark.setPixmap(load_icon("logo.ico").pixmap(QSize(30, 30)))
        mark.setFixedSize(30, 30)
        name = QLabel("MATCHPOINT")
        name.setObjectName("brand")
        brand.addWidget(mark)
        brand.addWidget(name)
        brand.addStretch()
        sidebar_layout.addLayout(brand)

        for label, icon_name in NAV_ITEMS:
            button = make_button(label, lambda checked=False, item=label: self._navigate(item), "nav")
            button.setIcon(app_icon(icon_name, self._icon_color))
            button.setIconSize(QSize(18, 18))
            button.setCursor(Qt.PointingHandCursor)
            self.nav_buttons[label] = button
            sidebar_layout.addWidget(button)
        sidebar_layout.addStretch()
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: #28384C; border: none;")
        sidebar_layout.addWidget(divider)
        foot = QLabel("MatchPoint\nDesktop · V1.0")
        foot.setObjectName("muted")
        foot.setStyleSheet("font-size: 10px; line-height: 1.5; padding: 10px 8px 0;")
        sidebar_layout.addWidget(foot)
        shell.addWidget(sidebar)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        self.topbar = QFrame()
        self.topbar.setObjectName("topbar")
        self.topbar.setMinimumHeight(46)
        topbar_layout = QHBoxLayout(self.topbar)
        topbar_layout.setContentsMargins(26, 0, 28, 0)
        self.breadcrumb = QLabel("Dashboard")
        self.breadcrumb.setObjectName("muted")
        topbar_layout.addWidget(self.breadcrumb)
        topbar_layout.addStretch()
        topbar_layout.addWidget(QLabel("LOCAL WORKSPACE"))
        right_layout.addWidget(self.topbar)
        self.stack = QStackedWidget()
        right_layout.addWidget(self.stack, 1)
        shell.addWidget(right, 1)
        self.setCentralWidget(central)

    def _apply_theme(self, theme):
        is_dark = theme != "Light"
        QApplication.instance().setStyleSheet(DARK_STYLESHEET if is_dark else LIGHT_STYLESHEET)
        self.settings.setValue("theme", "Dark" if is_dark else "Light")
        self._icon_color = "#36C5F0" if is_dark else "#087EA4"
        for label, icon_name in NAV_ITEMS:
            self.nav_buttons[label].setIcon(app_icon(icon_name, self._icon_color))

    def _navigate(self, section):
        self.current_section = section
        self._render_screen()

    def _render_screen(self):
        for name, button in self.nav_buttons.items():
            set_active(button, name == ("Tournaments" if self.current_section == "workspace" else self.current_section))
        if self.current_section == "workspace":
            tournament = self.database.tournament(self.workspace_tournament_id)
            if tournament is None:
                self.current_section = "Tournaments"
                self._render_screen()
                return
            available_tabs = ["Overview", "Teams", "Fixtures"]
            if tournament["format"] != FORMATS[0]:
                available_tabs.append("Standings")
            available_tabs.extend(["Knockout Bracket", "Export"])
            if self.workspace_tab not in available_tabs:
                self.workspace_tab = "Overview"
            self.breadcrumb.setText("Tournaments   /   " + tournament["name"] + "   /   " + self.workspace_tab)
            widget = self._workspace_page(tournament)
        elif self.current_section == "Dashboard":
            self.breadcrumb.setText("Dashboard")
            widget = self._dashboard_page()
        elif self.current_section == "Tournaments":
            self.breadcrumb.setText("Tournaments")
            widget = self._tournaments_page()
        elif self.current_section == "Teams":
            self.breadcrumb.setText("Teams")
            widget = self._teams_page()
        else:
            self.breadcrumb.setText("Settings")
            widget = self._settings_page()

        while self.stack.count():
            old = self.stack.widget(0)
            self.stack.removeWidget(old)
            old.deleteLater()
        self.stack.addWidget(widget)

    def _page(self, title, subtitle, action_layout=None):
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 20, 28, 28)
        layout.setSpacing(17)
        heading = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(3)
        title_label = QLabel(title)
        title_label.setObjectName("pageTitle")
        description = QLabel(subtitle)
        description.setObjectName("muted")
        titles.addWidget(title_label)
        titles.addWidget(description)
        heading.addLayout(titles)
        heading.addStretch()
        if action_layout:
            heading.addLayout(action_layout)
        layout.addLayout(heading)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)
        return scroll, layout

    def _empty_state(self, title, detail, action_text=None, callback=None, icon_name="trophy.png"):
        card, layout = make_card()
        layout.setAlignment(Qt.AlignCenter)
        icon = QLabel()
        icon.setPixmap(app_icon(icon_name, self._icon_color).pixmap(QSize(36, 36)))
        icon.setAlignment(Qt.AlignCenter)
        heading = QLabel(title)
        heading.setObjectName("cardTitle")
        heading.setAlignment(Qt.AlignCenter)
        description = QLabel(detail)
        description.setObjectName("muted")
        description.setAlignment(Qt.AlignCenter)
        description.setWordWrap(True)
        layout.addWidget(icon)
        layout.addWidget(heading)
        layout.addWidget(description)
        if action_text and callback:
            action = make_button(action_text, callback, "primary")
            action.setMaximumWidth(210)
            layout.addWidget(action, 0, Qt.AlignCenter)
        card.setMinimumHeight(220)
        return card

    def _stat_card(self, title, value, footnote, accent="#36C5F0"):
        card, layout = make_card()
        label = QLabel(title)
        label.setObjectName("muted")
        value_label = QLabel(str(value))
        value_label.setObjectName("statValue")
        note = QLabel(footnote)
        note.setStyleSheet("color: %s; font-size: 11px;" % accent)
        layout.addWidget(label)
        layout.addWidget(value_label)
        layout.addWidget(note)
        return card

    def _dashboard_page(self):
        page, layout = self._page("Dashboard", "Your tournaments at a glance")
        tournaments = self.database.tournaments()
        teams = self.database.teams()
        matches = self.database.matches()
        completed = sum(1 for match in matches if match["status"] == "Completed")

        actions = QHBoxLayout()
        actions.setSpacing(8)
        actions.addWidget(make_button("View tournaments", lambda: self._navigate("Tournaments")))
        actions.addWidget(make_button("Add team", lambda: self._start_add_team()))
        actions.addWidget(make_button("＋  Create tournament", self._create_tournament, "primary"))
        layout.itemAt(0).layout().addLayout(actions)

        stats = QHBoxLayout()
        stats.setSpacing(12)
        stats.addWidget(self._stat_card("Total tournaments", len(tournaments), "Across all competitions"))
        stats.addWidget(self._stat_card("Total teams", len(teams), "Registered participants", "#7DD3FC"))
        stats.addWidget(self._stat_card("Total matches", len(matches), "Scheduled and played", "#A78BFA"))
        stats.addWidget(self._stat_card("Completed matches", completed, "%s scheduled" % (len(matches) - completed), "#22C55E"))
        layout.addLayout(stats)

        tournament_card, tournament_layout = make_card("Recent tournaments")
        if tournaments:
            rows = [
                (item["name"], item["organization"], item["format"], item["team_count"], item["status"])
                for item in tournaments[:5]
            ]
            table = make_table(["Tournament", "Organization", "Format", "Teams", "Status"], rows)
            for index, item in enumerate(tournaments[:5]):
                badge = status_badge(item["status"])
                table.setCellWidget(index, 4, badge)
                table.item(index, 0).setData(Qt.UserRole, item["id"])
            table.cellDoubleClicked.connect(lambda row, col: self._open_tournament_from_table(table, row))
            tournament_layout.addWidget(table)
            hint = QLabel("Double-click a tournament to open its workspace.")
            hint.setObjectName("muted")
            tournament_layout.addWidget(hint)
        else:
            tournament_layout.addWidget(self._empty_state("No tournaments yet", "Create your first tournament to start organizing teams and fixtures.", "Create tournament", self._create_tournament))
        layout.addWidget(tournament_card)

        recent_card, recent_layout = make_card("Recent matches")
        if matches:
            rows = []
            for match in matches[:5]:
                if match["status"] == "Completed":
                    score = "%s  –  %s" % (match["home_score"], match["away_score"])
                else:
                    score = "vs"
                rows.append(("%s  %s  %s" % (match["home_name"] or "TBD", score, match["away_name"] or "TBD"), match["tournament_name"], match["status"]))
            table = make_table(["Match", "Tournament", "Status"], rows)
            for index, match in enumerate(matches[:5]):
                table.setCellWidget(index, 2, status_badge(match["status"]))
                table.item(index, 0).setData(Qt.UserRole, match["tournament_id"])
            table.cellDoubleClicked.connect(lambda row, col: self._open_tournament_from_table(table, row))
            recent_layout.addWidget(table)
        else:
            recent_layout.addWidget(QLabel("Matches will appear here once fixtures are created."))
        layout.addWidget(recent_card)
        layout.addStretch()
        return page

    def _open_tournament_from_table(self, table, row):
        item = table.item(row, 0)
        if item and item.data(Qt.UserRole):
            self._open_tournament(item.data(Qt.UserRole))

    def _tournaments_page(self):
        action = QHBoxLayout()
        action.addWidget(make_button("＋  Create tournament", self._create_tournament, "primary"))
        page, layout = self._page(
            "Tournaments",
            "Each tournament keeps its own teams, fixtures and results",
            action,
        )
        card, card_layout = make_card()
        toolbar = QHBoxLayout()
        search = QLineEdit()
        search.setPlaceholderText("⌕  Search tournaments")
        search.setClearButtonEnabled(True)
        search.setMaximumWidth(310)
        status_filter = QComboBox()
        status_filter.addItems(["All statuses", "In progress", "Completed", "Draft"])
        status_filter.setMaximumWidth(180)
        toolbar.addWidget(search)
        toolbar.addWidget(status_filter)
        toolbar.addStretch()
        card_layout.addLayout(toolbar)
        self.tournament_table = QTableWidget()
        card_layout.addWidget(self.tournament_table)
        self.tournament_empty = QLabel()
        self.tournament_empty.setObjectName("muted")
        self.tournament_empty.setAlignment(Qt.AlignCenter)
        self.tournament_empty.setMinimumHeight(150)
        card_layout.addWidget(self.tournament_empty)
        search.textChanged.connect(lambda: self._populate_tournaments(search.text(), status_filter.currentText()))
        status_filter.currentTextChanged.connect(lambda: self._populate_tournaments(search.text(), status_filter.currentText()))
        self._populate_tournaments("", "All statuses")
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _populate_tournaments(self, search, status):
        filtered = [
            item for item in self.database.tournaments(search)
            if status == "All statuses" or item["status"] == status
        ]
        rows = [
            (item["name"], item["organization"], item["format"], str(item["team_count"]), item["status"], "")
            for item in filtered
        ]
        table = make_table(["Tournament", "Organization", "Format", "Teams", "Status", "Actions"], rows)
        table.setColumnWidth(0, 215)
        table.setColumnWidth(2, 190)
        table.setColumnWidth(3, 62)
        table.setColumnWidth(4, 130)
        table.setColumnWidth(5, 215)
        for row, item in enumerate(filtered):
            table.item(row, 0).setData(Qt.UserRole, item["id"])
            table.setCellWidget(row, 4, status_badge(item["status"]))
            actions = QWidget()
            action_layout = QHBoxLayout(actions)
            action_layout.setContentsMargins(4, 0, 4, 0)
            action_layout.setSpacing(2)
            action_layout.addWidget(make_button("Open", lambda checked=False, item_id=item["id"]: self._open_tournament(item_id), "link"))
            action_layout.addWidget(make_button("Edit", lambda checked=False, record=item: self._edit_tournament(record), "link"))
            action_layout.addWidget(make_button("Delete", lambda checked=False, item_id=item["id"]: self._delete_tournament(item_id), "danger"))
            table.setCellWidget(row, 5, actions)
        table.cellDoubleClicked.connect(lambda row, col: self._open_tournament_from_table(table, row))
        if not filtered:
            table.setRowCount(0)
        if hasattr(self, "tournament_empty"):
            self.tournament_empty.setText(
                "No tournaments yet. Create one to get started."
                if not self.database.tournaments()
                else "No tournaments match your search or status filter."
            )
            self.tournament_empty.setVisible(not filtered)
            table.setVisible(bool(filtered))
        if hasattr(self, "tournament_table") and self.tournament_table:
            parent_layout = self.tournament_table.parentWidget().layout()
            old_table = self.tournament_table
            index = parent_layout.indexOf(old_table)
            parent_layout.removeWidget(old_table)
            old_table.deleteLater()
            parent_layout.insertWidget(index, table)
        self.tournament_table = table

    def _create_tournament(self):
        dialog = TournamentDialog(self)
        if dialog.exec_() == dialog.Accepted:
            self.database.save_tournament(dialog.values())
            self._render_screen()

    def _edit_tournament(self, tournament):
        dialog = TournamentDialog(self, tournament)
        if dialog.exec_() == dialog.Accepted:
            self.database.save_tournament(dialog.values(), tournament["id"])
            self._render_screen()

    def _delete_tournament(self, tournament_id):
        tournament = self.database.tournament(tournament_id)
        if not tournament:
            return
        answer = QMessageBox.question(
            self, "Delete tournament",
            "Delete “%s” and all of its teams, fixtures and results? This cannot be undone." % tournament["name"],
            QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel,
        )
        if answer == QMessageBox.Yes:
            self.database.delete_tournament(tournament_id)
            self._render_screen()

    def _start_add_team(self):
        tournaments = self.database.tournaments()
        if not tournaments:
            QMessageBox.information(self, "Create a tournament first", "Teams must belong to a tournament. Create one before adding teams.")
            self._create_tournament()
            return
        self._choose_tournament_for_team(tournaments)

    def _teams_page(self):
        tournaments = self.database.tournaments()
        action = QHBoxLayout()
        add_button = make_button("＋  Add team", lambda: self._add_team_from_global(), "primary")
        action.addWidget(add_button)
        page, layout = self._page("Teams", "Teams are registered to a tournament", action)
        card, card_layout = make_card()
        if not tournaments:
            card_layout.addWidget(self._empty_state("No tournaments yet", "Create a tournament before registering teams.", "Create tournament", self._create_tournament))
            layout.addWidget(card)
            return page
        toolbar = QHBoxLayout()
        search = QLineEdit()
        search.setPlaceholderText("⌕  Search teams")
        search.setClearButtonEnabled(True)
        search.setMaximumWidth(310)
        selector = QComboBox()
        selector.addItem("All tournaments", None)
        for tournament in tournaments:
            selector.addItem(tournament["name"], tournament["id"])
        selector.setMaximumWidth(240)
        toolbar.addWidget(search)
        toolbar.addWidget(selector)
        toolbar.addStretch()
        card_layout.addLayout(toolbar)
        self.teams_table = QTableWidget()
        card_layout.addWidget(self.teams_table)
        self.teams_empty = QLabel("No teams match your search.")
        self.teams_empty.setObjectName("muted")
        self.teams_empty.setAlignment(Qt.AlignCenter)
        self.teams_empty.setMinimumHeight(110)
        card_layout.addWidget(self.teams_empty)
        def refresh(*_):
            self._populate_global_teams(search.text(), selector.currentData())
        search.textChanged.connect(refresh)
        selector.currentIndexChanged.connect(refresh)
        refresh()
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _populate_global_teams(self, search, tournament_id):
        teams = self.database.teams(tournament_id, search)
        rows = [
            (team["name"], team["abbreviation"] or "—", team["tournament_name"], team["group_name"] or "—", "")
            for team in teams
        ]
        table = make_table(["Team", "Abbreviation", "Tournament", "Group", "Actions"], rows)
        table.setColumnWidth(1, 115)
        table.setColumnWidth(3, 105)
        table.setColumnWidth(4, 160)
        for row, team in enumerate(teams):
            table.item(row, 0).setData(Qt.UserRole, team["id"])
            tournament = self.database.tournament(team["tournament_id"])
            actions = QWidget()
            row_actions = QHBoxLayout(actions)
            row_actions.setContentsMargins(3, 0, 3, 0)
            row_actions.setSpacing(0)
            row_actions.addWidget(make_button("Edit", lambda checked=False, record=team, tour=tournament: self._edit_team(tour, record), "link"))
            row_actions.addWidget(make_button("Remove", lambda checked=False, record=team: self._delete_team(record), "danger"))
            table.setCellWidget(row, 4, actions)
        self._replace_table(self.teams_table, table)
        self.teams_table = table
        if hasattr(self, "teams_empty"):
            self.teams_empty.setVisible(not teams)
            table.setVisible(bool(teams))

    @staticmethod
    def _replace_table(old_table, new_table):
        if old_table is None:
            return
        parent_layout = old_table.parentWidget().layout()
        index = parent_layout.indexOf(old_table)
        parent_layout.removeWidget(old_table)
        old_table.deleteLater()
        parent_layout.insertWidget(index, new_table)

    def _add_team_from_global(self):
        tournaments = self.database.tournaments()
        if not tournaments:
            QMessageBox.information(self, "Create a tournament first", "Teams must belong to a tournament. Create one before adding teams.")
            self._create_tournament()
            return
        self._choose_tournament_for_team(tournaments)

    def _choose_tournament_for_team(self, tournaments):
        from PyQt5.QtWidgets import QInputDialog
        labels = ["%s  ·  %s" % (item["name"], item["organization"]) for item in tournaments]
        label, accepted = QInputDialog.getItem(self, "Choose tournament", "Register this team in:", labels, 0, False)
        if accepted:
            tournament = tournaments[labels.index(label)]
            self._add_team_to_tournament(tournament)

    def _add_team_to_tournament(self, tournament, existing=None):
        dialog = TeamDialog(self, tournament, existing)
        if dialog.exec_() == dialog.Accepted:
            values = dialog.values()
            self.database.save_team(
                tournament["id"], values["name"], values["abbreviation"], values["group_name"],
                existing["id"] if existing else None,
            )
            self._render_screen()

    def _edit_team(self, tournament, team):
        self._add_team_to_tournament(tournament, team)

    def _delete_team(self, team):
        answer = QMessageBox.question(
            self, "Remove team",
            "Remove %s? Fixtures involving this team will keep their match record but lose this team reference." % team["name"],
            QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel,
        )
        if answer == QMessageBox.Yes:
            self.database.delete_team(team["id"])
            self._render_screen()

    def _open_tournament(self, tournament_id):
        self.workspace_tournament_id = tournament_id
        self.workspace_tab = "Overview"
        self.current_section = "workspace"
        self._render_screen()

    def _set_workspace_tab(self, tab):
        self.workspace_tab = tab
        self.current_section = "workspace"
        self._render_screen()

    def _workspace_page(self, tournament):
        title = tournament["name"]
        subtitle = "%s   ·   %s" % (tournament["organization"], tournament["format"])
        action = QHBoxLayout()
        action.addWidget(make_button("Edit tournament", lambda: self._edit_tournament(tournament)))
        page, layout = self._page(title, subtitle, action)

        tabs = QHBoxLayout()
        tabs.setSpacing(3)
        visible_tabs = ["Overview", "Teams", "Fixtures"]
        if tournament["format"] != FORMATS[0]:
            visible_tabs.append("Standings")
        visible_tabs.append("Knockout Bracket")
        visible_tabs.append("Export")
        for tab in visible_tabs:
            button = make_button(tab, lambda checked=False, name=tab: self._set_workspace_tab(name), "tab")
            icon_name = WORKSPACE_TAB_ICONS.get(tab)
            if icon_name:
                button.setIcon(app_icon(icon_name, self._icon_color))
                button.setIconSize(QSize(16, 16))
            set_active(button, tab == self.workspace_tab)
            tabs.addWidget(button)
        tabs.addStretch()
        layout.addLayout(tabs)
        if self.workspace_tab not in visible_tabs:
            self.workspace_tab = "Overview"
        builders = {
            "Overview": self._workspace_overview,
            "Teams": self._workspace_teams,
            "Fixtures": self._workspace_fixtures,
            "Standings": self._workspace_standings,
            "Knockout Bracket": self._workspace_bracket,
            "Export": self._workspace_export,
        }
        layout.addWidget(builders[self.workspace_tab](tournament))
        layout.addStretch()
        return page

    def _workspace_overview(self, tournament):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        matches = self.database.matches(tournament["id"])
        teams = self.database.teams(tournament["id"])
        stats = QHBoxLayout()
        stats.setSpacing(12)
        stats.addWidget(self._stat_card("Status", tournament["status"], "Competition state"))
        stats.addWidget(self._stat_card("Participating teams", len(teams), "Registered for this event"))
        stats.addWidget(self._stat_card("Total matches", len(matches), "In the fixture list"))
        completed = sum(1 for match in matches if match["status"] == "Completed")
        stats.addWidget(self._stat_card("Completed", completed, "of %s matches" % len(matches), "#22C55E"))
        layout.addLayout(stats)
        row = QHBoxLayout()
        next_card, next_layout = make_card("Next match")
        upcoming = [match for match in matches if match["status"] == "Scheduled"]
        if upcoming:
            match = upcoming[0]
            headline = QLabel("%s   vs   %s" % (match["home_name"] or "TBD", match["away_name"] or "TBD"))
            headline.setStyleSheet("font-size: 18px; font-weight: 650;")
            next_layout.addWidget(headline)
            date_label = QLabel("%s   ·   %s" % (match["round_name"], match["match_date"]))
            date_label.setObjectName("muted")
            next_layout.addWidget(date_label)
            next_layout.addWidget(make_button("Enter result", lambda: self._edit_result(match), "primary"))
        else:
            next_layout.addWidget(QLabel("No upcoming fixtures."))
        progress_card, progress_layout = make_card("Competition progress")
        progress_layout.addWidget(QLabel("%s of %s matches completed" % (completed, len(matches))))
        from PyQt5.QtWidgets import QProgressBar
        progress = QProgressBar()
        progress.setTextVisible(False)
        progress.setMaximum(100)
        progress.setValue(int(completed / len(matches) * 100) if matches else 0)
        progress.setFixedHeight(9)
        progress_layout.addWidget(progress)
        progress_layout.addWidget(QLabel("Format: %s" % tournament["format"]))
        row.addWidget(next_card, 1)
        row.addWidget(progress_card, 1)
        layout.addLayout(row)
        recent, recent_layout = make_card("Latest results")
        completed_matches = [match for match in matches if match["status"] == "Completed"][:4]
        if completed_matches:
            result_rows = [
                ("%s  %s – %s  %s" % (m["home_name"], m["home_score"], m["away_score"], m["away_name"]), m["round_name"], m["match_date"])
                for m in completed_matches
            ]
            recent_layout.addWidget(make_table(["Match", "Round", "Date"], result_rows))
        else:
            recent_layout.addWidget(QLabel("Completed results will appear here."))
        layout.addWidget(recent)
        return container

    def _workspace_teams(self, tournament):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        card, card_layout = make_card("Registered teams")
        toolbar = QHBoxLayout()
        subtitle = QLabel("%s teams in this tournament" % tournament["team_count"])
        subtitle.setObjectName("muted")
        toolbar.addWidget(subtitle)
        toolbar.addStretch()
        toolbar.addWidget(make_button("＋  Add team", lambda: self._add_team_to_tournament(tournament), "primary"))
        card_layout.addLayout(toolbar)
        teams = self.database.teams(tournament["id"])
        if teams:
            rows = [(team["name"], team["abbreviation"] or "—", team["group_name"] or "—", "") for team in teams]
            table = make_table(["Team", "Abbreviation", "Group", "Actions"], rows)
            table.setColumnWidth(1, 140)
            table.setColumnWidth(2, 130)
            table.setColumnWidth(3, 180)
            for row, team in enumerate(teams):
                team_record = dict(team)
                team_record["tournament_id"] = tournament["id"]
                table.setCellWidget(row, 3, self._team_actions(tournament, team_record))
            card_layout.addWidget(table)
        else:
            card_layout.addWidget(self._empty_state(
                "No teams registered",
                "Add the participating teams to start building this tournament.",
                "Add first team",
                lambda: self._add_team_to_tournament(tournament),
                "users.png",
            ))
        layout.addWidget(card)
        return container

    def _team_actions(self, tournament, team):
        actions = QWidget()
        row_actions = QHBoxLayout(actions)
        row_actions.setContentsMargins(3, 0, 3, 0)
        row_actions.addWidget(make_button("Edit", lambda checked=False, item=team: self._edit_team(tournament, item), "link"))
        row_actions.addWidget(make_button("Remove", lambda checked=False, item=team: self._delete_team(item), "danger"))
        return actions

    def _workspace_fixtures(self, tournament):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        card, card_layout = make_card("Match schedule")
        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("Fixtures and recorded results"))
        toolbar.addStretch()
        toolbar.addWidget(make_button("Add match manually", lambda: self._add_match(tournament), ""))
        toolbar.addWidget(make_button("Generate fixtures", lambda: self._generate_fixtures(tournament), "primary"))
        card_layout.addLayout(toolbar)
        matches = self.database.matches(tournament["id"])
        if matches:
            rows = []
            for match in matches:
                score = "%s – %s" % (match["home_score"], match["away_score"]) if match["status"] == "Completed" else "vs"
                rows.append((str(match["number"]), match["home_name"] or "TBD", score, match["away_name"] or "TBD", match["match_date"], match["status"], ""))
            table = make_table(["#", "Home", "Score", "Away", "Date", "Status", "Actions"], rows)
            table.setColumnWidth(0, 55)
            table.setColumnWidth(2, 95)
            table.setColumnWidth(4, 120)
            table.setColumnWidth(5, 125)
            table.setColumnWidth(6, 230)
            for row, match in enumerate(matches):
                table.setCellWidget(row, 5, status_badge(match["status"]))
                actions = QWidget()
                row_actions = QHBoxLayout(actions)
                row_actions.setContentsMargins(2, 0, 2, 0)
                row_actions.setSpacing(0)
                row_actions.addWidget(make_button("Result", lambda checked=False, item=match: self._edit_result(item), "link"))
                row_actions.addWidget(make_button("Edit", lambda checked=False, item=match: self._edit_match(tournament, item), "link"))
                row_actions.addWidget(make_button("Delete", lambda checked=False, item=match: self._delete_match(item), "danger"))
                table.setCellWidget(row, 6, actions)
            card_layout.addWidget(table)
        else:
            card_layout.addWidget(self._empty_state(
                "No fixtures yet",
                "Generate a schedule from registered teams or add an individual fixture.",
                "Generate fixtures",
                lambda: self._generate_fixtures(tournament),
                "list-ordered.png",
            ))
        layout.addWidget(card)
        return container

    def _workspace_standings(self, tournament):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        standings = self.database.standings(tournament["id"])
        if standings:
            sections = {}
            if tournament["format"] == FORMATS[1]:
                for item in standings:
                    sections.setdefault(item["group"] or "Unassigned", []).append(item)
            else:
                sections["League table"] = standings
            for group_name, group_teams in sections.items():
                card, card_layout = make_card(group_name if tournament["format"] == FORMATS[1] else "League table")
                rows = [
                    (str(index), item["team"], str(item["mp"]), str(item["w"]), str(item["d"]), str(item["l"]),
                     str(item["gf"]), str(item["ga"]), "%+d" % item["gd"], str(item["pts"]))
                    for index, item in enumerate(group_teams, start=1)
                ]
                table = make_table(["POS", "TEAM", "MP", "W", "D", "L", "GF", "GA", "GD", "PTS"], rows)
                table.setColumnWidth(0, 60)
                for column in range(2, 10):
                    table.setColumnWidth(column, 62)
                qualifiers = tournament.get("qualifiers", 2)
                for row in range(min(qualifiers, len(group_teams))):
                    for column in range(10):
                        table.item(row, column).setBackground(QColor("#19344A"))
                        table.item(row, column).setForeground(QColor("#F1F5F9"))
                    table.item(row, 0).setText("●  " + str(row + 1))
                    table.item(row, 0).setForeground(QColor("#36C5F0"))
                card_layout.addWidget(table)
                if tournament["format"] == FORMATS[1]:
                    legend = QLabel("●  Qualifying positions")
                    legend.setStyleSheet("color: #36C5F0; font-size: 11px;")
                    card_layout.addWidget(legend)
                layout.addWidget(card)
        else:
            card, card_layout = make_card("League table")
            card_layout.addWidget(self._empty_state(
                "No teams registered",
                "Register teams to build the league table.",
                icon_name="users.png",
            ))
            layout.addWidget(card)
        return container

    def _workspace_bracket(self, tournament):
        container = QWidget()
        outer = QVBoxLayout(container)
        outer.setContentsMargins(0, 0, 0, 0)
        matches = [
            match for match in self.database.matches(tournament["id"])
            if match["round_name"] != "League" and not match["round_name"].startswith("Group ")
        ]
        if not matches:
            outer.addWidget(self._empty_state(
                "Knockout phase not started",
                "Add or generate knockout fixtures to populate the bracket.",
                "Open fixtures",
                lambda: self._set_workspace_tab("Fixtures"),
                "git-branch.png",
            ))
            return container
        groups = {}
        for match in matches:
            round_name = match["round_name"] or "Knockout round"
            groups.setdefault(round_name, []).append(match)
        rounds_widget = QWidget()
        rounds = QHBoxLayout(rounds_widget)
        rounds.setContentsMargins(0, 0, 0, 0)
        rounds.setSpacing(14)
        rounds_widget.setMinimumWidth(max(620, len(groups) * 270))
        for round_name, round_matches in groups.items():
            column = QVBoxLayout()
            heading = QLabel(round_name.upper())
            heading.setObjectName("eyebrow")
            column.addWidget(heading)
            for match in round_matches:
                match_card, match_layout = make_card()
                match_layout.setSpacing(6)
                match_layout.addWidget(QLabel("MATCH %s" % match["number"]))
                for team_name, score in (
                    (match["home_name"] or "TBD", match["home_score"]),
                    (match["away_name"] or "TBD", match["away_score"]),
                ):
                    row = QHBoxLayout()
                    name = QLabel(team_name)
                    row.addWidget(name)
                    row.addStretch()
                    row.addWidget(QLabel(str(score) if score is not None else "—"))
                    match_layout.addLayout(row)
                if match["status"] == "Completed":
                    winner = match["home_name"] if match["home_score"] > match["away_score"] else match["away_name"] if match["away_score"] > match["home_score"] else None
                    prefix = "Champion · " if "final" in round_name.casefold() else "Winner · "
                    foot = QLabel((prefix + winner) if winner else "Match drawn")
                    foot.setStyleSheet("color: #22C55E; font-size: 11px;")
                    match_layout.addWidget(foot)
                else:
                    match_layout.addWidget(status_badge(match["status"]))
                column.addWidget(match_card)
            column.addStretch()
            rounds.addLayout(column, 1)
        rounds.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(False)
        scroll.setWidget(rounds_widget)
        scroll.setMinimumHeight(360)
        outer.addWidget(scroll)
        note = QLabel("Winners progress to the next round. Record a result from Fixtures to update the bracket.")
        note.setObjectName("muted")
        outer.addWidget(note)
        return container

    def _workspace_export(self, tournament):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        card, card_layout = make_card("Export tournament data")
        card_layout.addWidget(QLabel("Save this tournament’s teams, fixtures, scores and status as a CSV file."))
        card_layout.addWidget(QLabel("The exported file can be opened in spreadsheet software."))
        card_layout.addWidget(make_button("Export tournament CSV", lambda: self._export_tournament(tournament), "primary"))
        layout.addWidget(card)
        return container

    def _add_match(self, tournament, existing=None):
        teams = self.database.teams(tournament["id"])
        if len(teams) < 2:
            QMessageBox.information(self, "Add teams first", "At least two teams are needed to schedule a match.")
            self._set_workspace_tab("Teams")
            return
        dialog = MatchDialog(self, tournament["id"], teams, existing)
        if dialog.exec_() == dialog.Accepted:
            number, home, away, match_date, round_name = dialog.values()
            self.database.save_match(tournament["id"], number, home, away, match_date, round_name, existing["id"] if existing else None)
            self._render_screen()

    def _edit_match(self, tournament, match):
        self._add_match(tournament, match)

    def _edit_result(self, match):
        if not match["home_team_id"] or not match["away_team_id"]:
            QMessageBox.warning(self, "Fixture needs teams", "Edit this fixture and select both participating teams before entering a result.")
            return
        dialog = ResultDialog(self, match)
        if dialog.exec_() == dialog.Accepted:
            self.database.save_result(match["id"], *dialog.values())
            self._render_screen()

    def _delete_match(self, match):
        answer = QMessageBox.question(
            self, "Delete fixture",
            "Delete match %s and its recorded result?" % match["number"],
            QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel,
        )
        if answer == QMessageBox.Yes:
            self.database.delete_match(match["id"])
            self._render_screen()

    def _generate_fixtures(self, tournament):
        try:
            created = self.database.generate_fixtures(tournament["id"])
        except ValueError as error:
            QMessageBox.warning(self, "Could not generate fixtures", str(error))
            return
        QMessageBox.information(self, "Fixtures generated", "%s fixtures were added to the schedule." % created)
        self._render_screen()

    def _export_tournament(self, tournament):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export tournament", tournament["name"] + ".csv", "CSV files (*.csv)"
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as output:
                writer = csv.writer(output)
                writer.writerow(["Tournament", tournament["name"]])
                writer.writerow(["Organization", tournament["organization"]])
                writer.writerow(["Format", tournament["format"]])
                writer.writerow([])
                writer.writerow(["Match", "Round", "Date", "Home team", "Home score", "Away score", "Away team", "Status"])
                for match in self.database.matches(tournament["id"]):
                    writer.writerow([
                        match["number"], match["round_name"], match["match_date"], match["home_name"] or "",
                        "" if match["home_score"] is None else match["home_score"],
                        "" if match["away_score"] is None else match["away_score"],
                        match["away_name"] or "", match["status"],
                    ])
                writer.writerow([])
                writer.writerow(["Team", "Abbreviation", "Group"])
                for team in self.database.teams(tournament["id"]):
                    writer.writerow([team["name"], team["abbreviation"], team["group_name"]])
        except OSError as error:
            QMessageBox.critical(self, "Export failed", "Could not write the CSV file:\n%s" % error)
            return
        QMessageBox.information(self, "Export complete", "Tournament data was exported successfully.")

    def _settings_page(self):
        page, layout = self._page("Settings", "Application preferences and local data")
        appearance, appearance_layout = make_card("Appearance")
        row = QHBoxLayout()
        description = QVBoxLayout()
        label = QLabel("Color theme")
        label.setObjectName("cardTitle")
        detail = QLabel("Choose the interface theme for this desktop.")
        detail.setObjectName("muted")
        description.addWidget(label)
        description.addWidget(detail)
        row.addLayout(description)
        row.addStretch()
        theme = QComboBox()
        theme.addItems(["Dark", "Light"])
        theme.setCurrentText(self.settings.value("theme", "Dark"))
        theme.currentTextChanged.connect(self._apply_theme)
        theme.setMaximumWidth(180)
        row.addWidget(theme)
        appearance_layout.addLayout(row)
        layout.addWidget(appearance)

        data_card, data_layout = make_card("Database & backup")
        path_label = QLabel("Database location")
        path_label.setObjectName("eyebrow")
        database_path = QLabel(self.database.path)
        database_path.setTextInteractionFlags(Qt.TextSelectableByMouse)
        database_path.setWordWrap(True)
        database_path.setObjectName("muted")
        data_layout.addWidget(path_label)
        data_layout.addWidget(database_path)
        data_layout.addWidget(make_button("Back up database…", self._backup_database, "primary"))
        layout.addWidget(data_card)

        about, about_layout = make_card("About MATCHPOINT")
        about_layout.addWidget(QLabel("MATCHPOINT   ·   Version 1.0"))
        about_layout.addWidget(QLabel("A local-first football tournament management application."))
        about_layout.addWidget(QLabel("Manage tournaments, teams, fixtures, scores and standings from one workspace."))
        layout.addWidget(about)
        layout.addStretch()
        return page

    def _backup_database(self):
        path, _ = QFileDialog.getSaveFileName(self, "Back up database", "matchpoint-backup.db", "SQLite database (*.db)")
        if not path:
            return
        destination = None
        try:
            destination = sqlite3.connect(path)
            self.database.connection.backup(destination)
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Backup failed", "Could not create the database backup:\n%s" % error)
            return
        finally:
            if destination is not None:
                destination.close()
        QMessageBox.information(self, "Backup complete", "The database backup was saved.")