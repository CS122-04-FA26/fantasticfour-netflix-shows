"""Netflix Genre Analyzer: the terminal program. Run: python src/main.py"""

import sys

from charts import pair_label, plot_comparison, plot_top_counts, show_chart
from genre_utils import (
    clean_netflix_data,
    compare_genre_pairs,
    count_genre_pairs,
    count_genres,
    load_netflix_data,
    partner_genres,
    recommend_titles,
    single_type_genres,
)

TOP_N = 10
BROAD_GENRE = "International"
CONTENT_TYPES = {"1": "Movie", "2": "TV Show", "3": None}


def ask_yes_no(question):
    """Ask until the user answers yes or no. Returns True or False."""
    while True:
        answer = input(f"{question} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type y or n.")


def ask_excluded_genres():
    """Ask whether to count the very broad "International" tag."""
    if ask_yes_no(f'Include the broad "{BROAD_GENRE}" tag?'):
        return set()
    return {BROAD_GENRE}


def ask_content_type():
    """Ask for movies, TV shows or both. Returns None for both."""
    print("\n1. Movies\n2. TV shows\n3. Both")
    while True:
        choice = input("Enter your choice (1-3): ").strip()
        if choice in CONTENT_TYPES:
            return CONTENT_TYPES[choice]
        print("Please type 1, 2 or 3.")


def ask_year(question):
    """Ask for a year. Returns None if the user presses Enter to skip."""
    while True:
        answer = input(f"{question} (Enter to skip): ").strip()
        if not answer:
            return None
        if answer.isdecimal() and len(answer) == 4:
            return int(answer)
        print("Please type a 4-digit year, such as 2018.")


def ask_year_range():
    """Ask for the earliest and latest release year."""
    while True:
        min_year = ask_year("Earliest release year")
        max_year = ask_year("Latest release year")
        if min_year is None or max_year is None or min_year <= max_year:
            return min_year, max_year
        print("The earliest year can't be after the latest year.")


def parse_selection(text, options):
    """Turn '1, comedy' into a list of options, by number or by name.

    Returns (selected, invalid), where invalid holds entries that didn't match.
    """
    by_name = {option.lower(): option for option in options}
    selected, invalid = [], []
    for entry in (part.strip() for part in text.split(",")):
        if not entry:
            continue
        if entry.isdecimal() and 1 <= int(entry) <= len(options):
            match = options[int(entry) - 1]
        else:
            match = by_name.get(entry.lower())
        if match is None:
            invalid.append(entry)
        elif match not in selected:
            selected.append(match)
    return selected, invalid


def ask_from_list(question, options, required=True):
    """Show a numbered list and let the user pick one or more options."""
    print()
    for number, option in enumerate(options, start=1):
        print(f"{number:>3}. {option}")
    hint = "numbers or names, separated by commas"
    if not required:
        hint += "; Enter to skip"
    while True:
        selected, invalid = parse_selection(input(f"{question} ({hint}): "), options)
        if invalid:
            print(f"Not in the list: {', '.join(invalid)}")
        elif selected or not required:
            return selected
        else:
            print("Please choose at least one.")


def ask_one_from_list(question, options):
    """Show a numbered list and let the user pick exactly one option."""
    print()
    for number, option in enumerate(options, start=1):
        print(f"{number:>3}. {option}")
    while True:
        selected, invalid = parse_selection(input(f"{question} (number or name): "), options)
        if len(selected) == 1 and not invalid:
            return selected[0]
        print("Please choose one option from the list.")


def offer_chart(make_chart):
    """Ask whether to see a chart, and draw it only if the answer is yes."""
    if ask_yes_no("\nShow a chart?"):
        print("Close the chart window to return to the menu.")
        show_chart(make_chart())


def show_top_pairs(df):
    """Option 1: the most common genre pairs."""
    pairs = count_genre_pairs(df["genres"], ask_excluded_genres()).most_common(TOP_N)
    print(f"\nTop {TOP_N} Genre Combinations:")
    for rank, (pair, count) in enumerate(pairs, start=1):
        print(f"{rank:>2}. {pair_label(pair)}: {count:,} titles")
    offer_chart(lambda: plot_top_counts(
        [pair_label(pair) for pair, _ in pairs],
        [count for _, count in pairs],
        f"Top {TOP_N} genre combinations",
        "Titles with both genres",
    ))


def show_genre_partners(df, genres):
    """Option 2: which genres are paired most with one chosen genre."""
    genre = ask_one_from_list("Choose a genre", genres)
    exclude = set() if genre == BROAD_GENRE else ask_excluded_genres()
    partners = partner_genres(df["genres"], genre, exclude).most_common(TOP_N)
    total = count_genres(df["genres"])[genre]

    print(f"\nGenres most often paired with {genre} ({total:,} titles):")
    for rank, (partner, count) in enumerate(partners, start=1):
        print(f"{rank:>2}. {partner}: {count:,} titles ({count / total:.0%})")
    offer_chart(lambda: plot_top_counts(
        [partner for partner, _ in partners],
        [count for _, count in partners],
        f"Genres most often paired with {genre}",
        f"{genre} titles that also have this genre",
    ))


def show_comparison(df):
    """Option 3: compare genre pairs between movies and TV shows."""
    comparison = compare_genre_pairs(df, exclude=ask_excluded_genres())
    print("\nTop genre pairs, as a percent of all movies or all TV shows:")
    print(f"{'Genre pair':<36}{'Movies':>9}{'TV shows':>11}")
    for row in comparison.itertuples():
        print(f"{pair_label(row.pair):<36}{row.movie_percent:>8.1f}%{row.show_percent:>10.1f}%")

    shown = {genre for pair in comparison["pair"] for genre in pair}
    limited = {g: t for g, t in single_type_genres(df).items() if g in shown}
    if limited:
        print("\nNote: Netflix uses these genre labels for only one content type, so a")
        print("0.0% may come from the labels rather than a lack of such titles:")
        for genre, content_type in sorted(limited.items()):
            print(f"  - {genre}: {content_type}s only")
    offer_chart(lambda: plot_comparison(comparison))


def show_recommendations(df, genres):
    """Option 4: recommend titles for the user's genres and filters."""
    preferred = ask_from_list("Genres you like", genres)
    content_type = ask_content_type()
    available = df if content_type is None else df[df["type"] == content_type]
    ratings = ask_from_list("Ratings", sorted(available["rating"].unique()), required=False)
    min_year, max_year = ask_year_range()

    results = recommend_titles(
        df, preferred, content_type, TOP_N,
        ratings=ratings, min_year=min_year, max_year=max_year,
    )
    if results.empty:
        print("\nNo titles match those choices. Try fewer filters.")
        return
    print(f"\nRecommended for you ({', '.join(preferred)}):")
    for rank, row in enumerate(results.itertuples(), start=1):
        print(f"{rank:>2}. {row.title} ({row.release_year}, {row.type}, {row.rating})")
        print(f"    Matches {row.match_score} of {len(preferred)}: {row.listed_in}")


def run_menu(df):
    """Show the menu until the user exits."""
    genres = sorted(count_genres(df["genres"]))
    while True:
        print("\n===== NETFLIX GENRE ANALYZER =====")
        print("1. View top genre combinations")
        print("2. Explore one genre's pairings")
        print("3. Compare movies and TV shows")
        print("4. Get recommendations")
        print("5. Exit")
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            show_top_pairs(df)
        elif choice == "2":
            show_genre_partners(df, genres)
        elif choice == "3":
            show_comparison(df)
        elif choice == "4":
            show_recommendations(df, genres)
        elif choice == "5":
            print("Goodbye!")
            return
        else:
            print("Invalid choice. Please try again.")


def main():
    # Avoid a crash if the terminal can't display a character in a title.
    sys.stdout.reconfigure(errors="replace")
    try:
        df = clean_netflix_data(load_netflix_data())
    except FileNotFoundError as error:
        print(error)
        return 1
    try:
        run_menu(df)
    except (KeyboardInterrupt, EOFError):  # Ctrl+C or Ctrl+Z
        print("\nGoodbye!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
