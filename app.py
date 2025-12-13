import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------------------------------------
# Page config
# -------------------------------------------------------------
st.set_page_config(page_title="Zomato Bangalore Dashboard", layout="wide")

# -------------------------------------------------------------
# Load the dataset from the project folder
# -------------------------------------------------------------
file_path = "zomato_restaurants_final.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(file_path)

    df['rate_clean'] = df['rate'].str.extract(r'(\d+\.\d+)')
    df['rate_clean'] = df['rate_clean'].astype(float)

    return df

df = load_data()

# Sidebar filters
st.sidebar.title("Filters")

cities = df['listed_in(city)'].dropna().unique()
selected_cities = st.sidebar.multiselect("Select Cities", cities, default=cities[:10])

df_filtered = df[df['listed_in(city)'].isin(selected_cities)]

# -------------------------------------------------------------
# Main Title
# -------------------------------------------------------------
st.title("Zomato Bangalore Restaurant Dashboard")

# -------------------------------------------------------------
# Top Outlets
# -------------------------------------------------------------
st.subheader("Top 20 Outlets")
outlet_counts = df_filtered['name'].value_counts()[:20].reset_index()
outlet_counts.columns = ['Outlet Name', 'Restaurant Count']
fig_outlet = px.bar(outlet_counts, x='Outlet Name', y='Restaurant Count', color='Restaurant Count', height=400)
st.plotly_chart(fig_outlet, use_container_width=True)

# -------------------------------------------------------------
# Top Cities
# -------------------------------------------------------------
st.subheader("Top Cities by Number of Restaurants")
city_count = df_filtered['listed_in(city)'].value_counts()[:20].reset_index()
city_count.columns = ['City Name', 'Restaurant Count']
fig_city = px.bar(city_count, x='City Name', y='Restaurant Count', color='City Name', height=400)
st.plotly_chart(fig_city, use_container_width=True)

# -------------------------------------------------------------
# Average Ratings
# -------------------------------------------------------------
st.subheader("Average Restaurant Rating per City (Top 15)")
city_rating = df_filtered.groupby('listed_in(city)')['rate_clean'].mean().reset_index()
city_rating = city_rating.sort_values(by='rate_clean', ascending=False).head(15)
fig_rating = px.line(city_rating, x='listed_in(city)', y='rate_clean', markers=True, height=400)
st.plotly_chart(fig_rating, use_container_width=True)

# -------------------------------------------------------------
# Online Order Distribution
# -------------------------------------------------------------
st.subheader("Restaurants Accepting Online Orders")
online_order = df_filtered['online_order'].value_counts()
fig_online = px.pie(values=online_order.values, names=online_order.index, height=400)
st.plotly_chart(fig_online, use_container_width=True)

# -------------------------------------------------------------
# Table Booking Distribution
# -------------------------------------------------------------
st.subheader("Restaurants Accepting Table Booking")
book_table = df_filtered['book_table'].value_counts()
fig_table = px.pie(values=book_table.values, names=book_table.index, height=400)
st.plotly_chart(fig_table, use_container_width=True)

# -------------------------------------------------------------
# Top Cuisines
# -------------------------------------------------------------
st.subheader("Top 20 Cuisines")
cuisines = df_filtered['cuisines'].value_counts()[:20].reset_index()
cuisines.columns = ['Cuisine Name', 'Count']
fig_cuisine = px.bar(cuisines, x='Cuisine Name', y='Count', color='Count', height=400)
st.plotly_chart(fig_cuisine, use_container_width=True)

# -------------------------------------------------------------
# ADVANCED GRAPHS
# -------------------------------------------------------------

# Heatmap
st.subheader("Heatmap: Rating vs Approx Cost")
heatmap_df = df_filtered[['rate_clean', 'approx_cost(for two people)']].dropna()
fig_heat = px.density_heatmap(
    heatmap_df,
    x="approx_cost(for two people)",
    y="rate_clean",
    nbinsx=20,
    nbinsy=20,
    height=450
)
st.plotly_chart(fig_heat, use_container_width=True)

# Boxplot
st.subheader("Cost Distribution Across Cities")
fig_box = px.box(
    df_filtered,
    x="listed_in(city)",
    y="approx_cost(for two people)",
    color="listed_in(city)",
    height=450
)
st.plotly_chart(fig_box, use_container_width=True)

# Violin Plot
st.subheader("Rating Distribution by City (Violin Plot)")
fig_violin = px.violin(
    df_filtered,
    x="listed_in(city)",
    y="rate_clean",
    box=True,
    points='all',
    height=450
)
st.plotly_chart(fig_violin, use_container_width=True)

# Scatter Plot
st.subheader("Scatter Plot: Votes vs Rating")
fig_scatter = px.scatter(
    df_filtered,
    x="votes",
    y="rate_clean",
    color="listed_in(city)",
    size="votes",
    hover_data=['name', 'cuisines'],
    height=450
)
st.plotly_chart(fig_scatter, use_container_width=True)

# Treemap
st.subheader("Treemap: Cuisine Popularity by City")
df_tree = df_filtered.groupby(['listed_in(city)', 'cuisines']).size().reset_index(name='count')
fig_tree = px.treemap(
    df_tree,
    path=['listed_in(city)', 'cuisines'],
    values='count',
    height=500
)
st.plotly_chart(fig_tree, use_container_width=True)

# Sunburst Chart
st.subheader("Sunburst Chart: City → Cuisine → Restaurants")
df_sun = df_filtered.groupby(['listed_in(city)', 'cuisines']).size().reset_index(name='count')
fig_sun = px.sunburst(
    df_sun,
    path=['listed_in(city)', 'cuisines'],
    values='count',
    height=500
)
st.plotly_chart(fig_sun, use_container_width=True)

st.write("""
### Key Insights from EDA

1. Most restaurants are located in Koramangala, BTM, Indiranagar.  
2. North Indian and Chinese are the most popular cuisines.  
3. Weak relationship between cost and rating.  
4. Higher votes usually mean better ratings.  
5. Majority of restaurants accept online orders.
""")
