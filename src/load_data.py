"""Quick check that the dataset is in place. Run: python src/load_data.py"""

from genre_utils import load_netflix_data

if __name__ == "__main__":
    df = load_netflix_data()
    print(df.shape)
    print(df.head())
