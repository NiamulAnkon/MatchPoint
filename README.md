# MATCHPOINT ⚽

### Football Tournament Management, Simplified.

MATCHPOINT is a desktop-based football tournament management application built to make organizing and managing football competitions easier, more structured, and more accessible.

From creating tournaments and managing teams to generating fixtures, recording match results, calculating standings, and managing knockout brackets, MATCHPOINT brings essential tournament management tools together in one application.

**Free to use. Open source. Built for tournament organizers.**

<p align="center">
  <a href="https://github.com/NiamulAnkon/MatchPoint/releases/tag/software">Download for Windows</a> ·
  <a href="https://github.com/NiamulAnkon/MatchPoint">Source Code</a> ·
  <a href="https://github.com/NiamulAnkon/MatchPoint/issues/1">Report an Issue</a>
</p>

---

## Overview

Organizing a football tournament often involves juggling spreadsheets, manually calculating standings, tracking fixtures, and keeping results organized.

MATCHPOINT aims to simplify that process through a dedicated desktop application.

Whether you're organizing a small local competition, a community tournament, or a larger football event, MATCHPOINT provides a centralized place to manage the competition.

## Features

- **Tournament Management:** Create, edit, and manage multiple tournaments independently.
- **Multiple Tournament Formats:** Support for Knockout, Group Stage + Knockout, and League + Knockout formats.
- **Team Management:** Register, edit, and manage participating teams.
- **Fixture Management:** Generate fixtures automatically or create and manage matches manually.
- **Match Results:** Record match scores and finalize results.
- **Automatic Standings:** Calculate league tables using match results.
- **Knockout Brackets:** Track knockout rounds and tournament progression.
- **Tournament Exports:** Export tournament information and results for external use.
- **Local Data Storage:** Keep tournament data stored locally on your computer.

## Tournament Formats

MATCHPOINT is designed around three core tournament formats:

| Format | Description |
|---|---|
| Knockout | Single-elimination competition where teams progress through rounds. |
| Group Stage + Knockout | Teams compete in groups before qualifying teams advance to the knockout stage. |
| League + Knockout | Teams compete in a league format, with qualifying teams advancing to the playoffs. |

## Standings System

MATCHPOINT calculates standings automatically from finalized match results.

| Statistic | Meaning |
|---|---|
| POS | Position |
| TEAM | Team name |
| MP | Matches Played |
| W | Wins |
| D | Draws |
| L | Losses |
| GF | Goals For |
| GA | Goals Against |
| GD | Goal Difference |
| PTS | Points |

**Default points system:**
- Win: 3 points
- Draw: 1 point
- Loss: 0 points

**Default tie-breakers:**
1. Points
2. Goal Difference
3. Goals Scored

## Download and Installation

MATCHPOINT is available as a Windows executable, so you don't need to install Python or configure a development environment to use the application.

### Windows

1. Visit the [MATCHPOINT Releases]( [GITHUB RELEASES LINK] ).
2. Open the latest release.
3. Download the provided `.exe` file.
4. Run the application.

That's it!

> **Note:** Windows may display a security warning for an application that hasn't established a reputation or code-signing history yet. Only download MATCHPOINT from the official repository and review any security warnings before running it.

## Running from Source

If you want to explore the source code or run MATCHPOINT directly through Python:

### Requirements

- Windows 10 or Windows 11
- Python 3
- pip

### Setup

**1. Clone the repository**

```bash
git clone [GITHUB REPOSITORY URL]
```

**2. Navigate to the project directory**

```bash
cd MATCHPOINT
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the application**

```bash
python main.py
```

## Technology Stack

MATCHPOINT is built using:

- **Python:** Core application logic.
- **PyQt5