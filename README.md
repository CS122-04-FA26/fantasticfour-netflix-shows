# Netflix Genre Analyzer
 
**Team Fantastic Four** · CS 122, Fall 2026
 
A Python program that explores how genres relate to each other in Netflix's catalog
and recommends titles based on a user's genre preferences.
 
## Team Members
 
- Isaac Lin
- Zhanxiang He
- Justin Tan
- Ryan Cartwright
## Project Overview
 
Most Netflix titles are tagged with several genres at once, but it's hard to see how
those genres relate to each other. Our project answers two questions:
 
1. Which genre combinations appear together most often on Netflix
   (for example, dramas + romance vs. comedies + romance)?
2. How can those relationships help a viewer find something to watch?
### Features
 
- **Genre combination analysis:** find the most common genre pairings in the catalog,
  or the genres most often paired with one you choose
- **Movies vs. TV shows:** compare genre patterns between the two content types
- **Visualizations:** charts of the genre combinations and comparisons
- **Recommendations:** suggest titles that match the genres a user selects, with optional
  filters for content type, rating, and release year
## Dataset
 
This project uses the **Netflix Movies and TV Shows** dataset from Kaggle.
 
- **Link:** https://www.kaggle.com/datasets/shivamb/netflix-shows
- **License:** CC0: Public Domain
- **Size:** 8,807 rows, 12 columns, ~3.4 MB
Each row is one movie or TV show available on Netflix as of 2021, with its type, title,
director, cast, country, date added, release year, rating, duration, genres
(`listed_in`), and a short description. The `listed_in` column is the core of this
project, since most titles list more than one genre.
 
The data file is **not** stored in this repository. See
[`data/README.md`](data/README.md) for download instructions.
 
## Setup
 
### 1. Clone the repository
 
```bash
git clone https://github.com/CS122-04-FA26/fantasticfour-netflix-shows.git
cd fantasticfour-netflix-shows
```
 
### 2. Install dependencies
 
**Option A: using [uv](https://docs.astral.sh/uv/)** (recommended)
 
```bash
uv sync
```
 
**Option B: using pip**
 
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
 
### 3. Download the dataset
 
Follow the steps in [`data/README.md`](data/README.md) and place the file at
`data/netflix_titles.csv`.
 
### 4. Check that the data loads
 
```bash
uv run python src/load_data.py
# or, with pip: python src/load_data.py
```
 
You should see `(8807, 12)` followed by the first few rows of the dataset.

## Usage

Start the program from the project folder:

```bash
uv run python src/main.py
# or, with pip: python src/main.py
```

Type a number to choose a menu option:

1. View top genre combinations
2. Explore one genre's pairings
3. Compare movies and TV shows
4. Get recommendations
5. Exit

Options 1-3 can also show a chart. Close the chart window to return to the menu.

## Tests

The tests use small made-up data, so they don't need the dataset:

```bash
uv run python -m unittest discover tests
# or, with pip: python -m unittest discover tests
```
 
## Project Structure
 
```
fantasticfour-netflix-shows/
├── data/                         # dataset download instructions (data file not committed)
│   └── README.md
├── docs/
│   └── Netflix Genre Analyzer Progress.pdf   # progress presentation
├── notebooks/
│   └── Project_Assignment_02.ipynb  # data exploration and genre analysis
├── src/                          # Python source code
│   ├── main.py                   # terminal program (start here)
│   ├── genre_utils.py            # cleaning, genre analysis, and recommendations
│   ├── charts.py                 # charts shown by the program
│   └── load_data.py              # quick check that the dataset loads
├── tests/                        # unit tests (no dataset needed)
│   ├── test_genre_utils.py
│   └── test_main.py
├── .gitignore
├── pyproject.toml                # project dependencies (uv)
├── uv.lock
├── requirements.txt              # project dependencies (pip)
└── README.md
```