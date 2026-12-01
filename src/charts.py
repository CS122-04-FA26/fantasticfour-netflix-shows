"""Charts for the terminal program. The plot functions return a matplotlib figure."""

import matplotlib.pyplot as plt

MOVIE_COLOR = "#2a78d6"   # blue
TV_COLOR = "#eb6834"      # orange


def pair_label(pair):
    """Turn ('Comedy', 'Drama') into 'Comedy + Drama'."""
    return " + ".join(pair)


def _style(ax, title, xlabel):
    """Apply the shared chart style."""
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.invert_yaxis()


def plot_top_counts(labels, counts, title, xlabel):
    """Horizontal bar chart of counts, with the first label on top."""
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(labels, counts, color=MOVIE_COLOR, height=0.65)
    ax.bar_label(bars, labels=[f"{count:,}" for count in counts], padding=4)
    ax.margins(x=0.1)
    _style(ax, title, xlabel)
    fig.tight_layout()
    return fig


def plot_comparison(comparison):
    """Grouped bar chart of the table made by compare_genre_pairs()."""
    labels = [pair_label(pair) for pair in comparison["pair"]]
    height = 0.38
    movie_y = [i - height / 2 for i in range(len(labels))]
    show_y = [i + height / 2 for i in range(len(labels))]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(movie_y, comparison["movie_percent"], height, color=MOVIE_COLOR, label="Movies")
    ax.barh(show_y, comparison["show_percent"], height, color=TV_COLOR, label="TV shows")
    ax.set_yticks(range(len(labels)), labels)
    ax.legend(frameon=False, loc="lower right")
    _style(ax, "Top genre pairs: movies vs. TV shows", "Percent of titles of that type")
    fig.tight_layout()
    return fig


def show_chart(fig):
    """Open the chart in a window and wait until the user closes it."""
    plt.show()
    plt.close(fig)
