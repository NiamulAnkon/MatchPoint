# MATCHPOINT

MATCHPOINT is a native Python/PyQt5 desktop application for organizing football tournaments, teams, fixtures, match results, league standings, and CSV exports.

## Run

Python 3.10 or newer and PyQt5 are required. Install PyQt5 into your existing Python installation (no virtual environment is required):

```powershell
python -m pip install -r requirements.txt
python main.py
```

The first launch creates an empty `matchpoint.db` in the operating system's application-data directory. The exact file path is shown under **Settings → Database & backup**. Changes are stored locally and persist between launches. Use **Settings → Back up database** to create a separate backup.

## Included workflows

- Create, edit, search, filter, open, and delete independent tournaments.
- Register teams to a tournament and maintain abbreviations and group assignments.
- Generate round-robin/group fixtures or add fixtures manually.
- Record match scores and calculate league standings from completed results.
- Review knockout fixtures in a bracket view and export tournament data to CSV.
- Switch between dark and light themes.

Run the focused database checks with:

```powershell
python -m unittest discover -s tests
```
