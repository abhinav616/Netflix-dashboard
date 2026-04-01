import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dataread import (load_and_clean, summary, type_split, top_genres,
                      top_countries, yearly_additions, rating_counts,
                      movie_durations, release_trend, top_directors, country_type_split)

st.set_page_config(page_title="Netflix Dashboard", layout="wide")

@st.cache_data
def load():
    return load_and_clean("netflix_titles_500_rows.csv")

df = load()

with st.sidebar:
    st.header("Filters")
    types = st.multiselect("Type", ["Movie","TV Show"], default=["Movie","TV Show"])
    yr = st.slider("Release Year", 1990, int(df["release_year"].max()), (2000, int(df["release_year"].max())))
    ratings = st.multiselect("Rating", sorted(df["rating"].unique()), default=list(df["rating"].unique()))
    ng = st.slider("Top N Genres", 5, 20, 12)
    nc = st.slider("Top N Countries", 5, 20, 12)

dff = df[df["type"].isin(types) & df["release_year"].between(yr[0],yr[1]) & df["rating"].isin(ratings)]

st.title("Netflix Content Dashboard")
s = summary(dff)
for col, label, val in zip(st.columns(5),
    ["Total","Movies","TV Shows","Countries","Avg Runtime (min)"],
    [s["total"],s["movies"],s["tv_shows"],s["countries"],s["avg_runtime"]]):
    col.metric(label, val)

st.divider()

def chart(fig, h=280):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", height=h, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns([1,2])
with col1:
    chart(px.pie(type_split(dff), names="type", values="count", hole=0.5,
          title="Movies vs TV Shows", color_discrete_sequence=["#E50914","#F5C518"]))
with col2:
    gd = top_genres(dff, ng)
    chart(px.bar(gd, x="count", y="genre", orientation="h", title=f"Top {ng} Genres",
          color="count", color_continuous_scale="Reds").update_layout(yaxis_autorange="reversed"))

col3, col4 = st.columns([2,1])
with col3:
    chart(px.bar(yearly_additions(dff), x="year_added", y="count", color="type", barmode="group",
          title="Added by Year", color_discrete_map={"Movie":"#E50914","TV Show":"#F5C518"}))
with col4:
    chart(px.bar(rating_counts(dff), x="rating", y="count", title="Ratings",
          color="count", color_continuous_scale="Purples"))

col5, col6 = st.columns([2,1])
with col5:
    chart(px.bar(top_countries(dff, nc), x="country", y="count", title=f"Top {nc} Countries",
          color="count", color_continuous_scale="Blues"))
with col6:
    fig = go.Figure(go.Histogram(x=movie_durations(dff), nbinsx=20, marker_color="#21D4FD"))
    fig.update_layout(title="Movie Runtime (min)")
    chart(fig)

col7, col8 = st.columns([2,1])
with col7:
    chart(px.area(release_trend(dff), x="release_year", y="count", color="type",
          title="Release Year Trend", color_discrete_map={"Movie":"#E50914","TV Show":"#F5C518"}))
with col8:
    chart(px.bar(top_directors(dff), x="count", y="director", orientation="h",
          title="Top Directors", color_discrete_sequence=["#F5C518"]
          ).update_layout(yaxis_autorange="reversed"))

chart(px.bar(country_type_split(dff), x="primary_country", y="count", color="type",
      barmode="stack", title="Country × Content Type",
      color_discrete_map={"Movie":"#E50914","TV Show":"#F5C518"}))

with st.expander("Browse Data"):
    q = st.text_input("Search title / director")
    view = dff[["title","type","director","release_year","rating","duration","listed_in"]]
    if q:
        view = view[view["title"].fillna("").str.contains(q,case=False) |
                    view["director"].fillna("").str.contains(q,case=False)]
    st.dataframe(view.reset_index(drop=True), use_container_width=True)
