import pandas as pd
from collections import Counter

def load_and_clean(filepath="netflix_titles_500_rows.csv"):
    df = pd.read_csv(filepath)
    df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), errors="coerce")
    df["year_added"] = df["date_added"].dt.year
    df["duration_num"] = df["duration"].str.extract(r"(\d+)").astype(float)
    df["genres_list"] = df["listed_in"].fillna("").str.split(", ")
    df["countries_list"] = df["country"].fillna("Unknown").str.split(", ")
    df["primary_country"] = df["countries_list"].apply(lambda x: x[0])
    df["rating"] = df["rating"].fillna("NR")
    return df

def summary(df):
    movies = df[df["type"] == "Movie"]
    return {
        "total": len(df),
        "movies": len(movies),
        "tv_shows": len(df[df["type"] == "TV Show"]),
        "countries": df["primary_country"].nunique(),
        "avg_runtime": round(movies["duration_num"].mean(), 1),
    }

def type_split(df):
    return df["type"].value_counts().reset_index(name="count")

def top_genres(df, n=12):
    genres = [g for row in df["genres_list"] for g in row if g]
    return pd.DataFrame(Counter(genres).most_common(n), columns=["genre", "count"])

def top_countries(df, n=12):
    countries = [c for row in df["countries_list"] for c in row if c and c != "Unknown"]
    return pd.DataFrame(Counter(countries).most_common(n), columns=["country", "count"])

def yearly_additions(df):
    out = df.groupby(["year_added", "type"]).size().reset_index(name="count")
    out = out.dropna(subset=["year_added"])
    out["year_added"] = out["year_added"].astype(int)
    return out

def rating_counts(df):
    order = ["TV-Y","TV-Y7","TV-G","G","TV-PG","PG","PG-13","TV-14","TV-MA","R","NR","UR"]
    rc = df["rating"].value_counts().reset_index()
    rc.columns = ["rating", "count"]
    rc["ord"] = rc["rating"].apply(lambda x: order.index(x) if x in order else 99)
    return rc.sort_values("ord").drop("ord", axis=1)

def movie_durations(df):
    return df[(df["type"] == "Movie") & df["duration_num"].notna()]["duration_num"]

def release_trend(df):
    return df[df["release_year"] >= 1990].groupby(["release_year","type"]).size().reset_index(name="count")

def top_directors(df, n=10):
    dirs = Counter(df["director"].dropna())
    return pd.DataFrame(dirs.most_common(n), columns=["director", "count"])

def country_type_split(df, n=10):
    top = df["primary_country"].value_counts().head(n).index
    return df[df["primary_country"].isin(top)].groupby(["primary_country","type"]).size().reset_index(name="count")
