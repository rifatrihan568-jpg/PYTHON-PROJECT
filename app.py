
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Online Shopping Analytics",
    page_icon="🛒",
    layout="wide"
)

# -------------------------------
# TITLE
# -------------------------------

st.title("🛒 Online Shopping Trends Analytics")
st.markdown(
    "Interactive Business Intelligence Dashboard "
    "for Customer Behavior and Shopping Trends"
)

st.sidebar.title("Dashboard Controls")

# -------------------------------
# DATA UPLOAD
# -------------------------------

# uploaded_file = st.sidebar.file_uploader(
#     "Upload Shopping Trends CSV",
#     type=['csv']
# )

# if uploaded_file is None:
#     st.info("Please upload your shopping_trends.csv file.")
#     st.stop()

@st.cache_data
def load_data():
    df = pd.read_csv("data/shopping_trends.csv")

    df.columns = df.columns.str.strip()

    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].str.strip()

    df = df.drop_duplicates()

    df['Age'] = pd.to_numeric(df['Age'], errors='coerce')
    df['Purchase Amount (USD)'] = pd.to_numeric(
        df['Purchase Amount (USD)'], errors='coerce'
    )
    df['Review Rating'] = pd.to_numeric(
        df['Review Rating'], errors='coerce'
    )

    df = df.dropna(
        subset=['Age', 'Purchase Amount (USD)', 'Review Rating']
    )

    return df

data = load_data()

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------

st.sidebar.header("Filter Data")

gender = st.sidebar.multiselect(
    "Gender",
    data['Gender'].dropna().unique(),
    default=list(data['Gender'].dropna().unique())
)

category = st.sidebar.multiselect(
    "Category",
    data['Category'].dropna().unique(),
    default=list(data['Category'].dropna().unique())
)

season = st.sidebar.multiselect(
    "Season",
    data['Season'].dropna().unique(),
    default=list(data['Season'].dropna().unique())
)

location = st.sidebar.multiselect(
    "Location",
    sorted(data['Location'].dropna().unique()),
    default=list(data['Location'].dropna().unique())
)

# -------------------------------
# FILTERED DATA
# -------------------------------

filtered_data = data[
    (data['Gender'].isin(gender)) &
    (data['Category'].isin(category)) &
    (data['Season'].isin(season)) &
    (data['Location'].isin(location))
]

if filtered_data.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# -------------------------------
# KPI METRICS
# -------------------------------

st.header("📊 Business Overview")

col1, col2, col3, col4 = st.columns(4)

total_revenue = filtered_data['Purchase Amount (USD)'].sum()

total_customers = filtered_data['Customer ID'].nunique()

avg_purchase = filtered_data['Purchase Amount (USD)'].mean()

avg_rating = filtered_data['Review Rating'].mean()

col1.metric("Total Revenue", f"${total_revenue:,.2f}")

col2.metric("Total Customers", f"{total_customers:,}")

col3.metric("Average Purchase", f"${avg_purchase:,.2f}")

col4.metric("Average Rating", f"{avg_rating:.2f}/5")

st.divider()

# -------------------------------
# REVENUE ANALYSIS
# -------------------------------

st.header("💰 Revenue Analysis")

col1, col2 = st.columns(2)

with col1:

    revenue_category = filtered_data.groupby(
        'Category', as_index=False
    )['Purchase Amount (USD)'].sum()

    fig = px.bar(
        revenue_category,
        x='Category',
        y='Purchase Amount (USD)',
        color='Category',
        title='Revenue by Product Category'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    revenue_season = filtered_data.groupby(
        'Season', as_index=False
    )['Purchase Amount (USD)'].sum()

    fig = px.pie(
        revenue_season,
        names='Season',
        values='Purchase Amount (USD)',
        title='Revenue Distribution by Season'
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# CUSTOMER DEMOGRAPHICS
# -------------------------------

st.header("👥 Customer Demographics")

col1, col2 = st.columns(2)

with col1:

    fig = px.histogram(
        filtered_data,
        x='Age',
        color='Gender',
        title='Customer Age Distribution',
        nbins=20
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    gender_count = filtered_data['Gender'].value_counts().reset_index()

    gender_count.columns = ['Gender', 'Customers']

    fig = px.pie(
        gender_count,
        names='Gender',
        values='Customers',
        title='Gender Distribution',
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# PRODUCT ANALYSIS
# -------------------------------

st.header("🛍️ Product Analysis")

col1, col2 = st.columns(2)

with col1:

    product_count = filtered_data['Item Purchased'].value_counts().head(10).reset_index()

    product_count.columns = ['Product', 'Purchases']

    fig = px.bar(
        product_count,
        x='Purchases',
        y='Product',
        orientation='h',
        title='Top 10 Most Purchased Products'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.box(
        filtered_data,
        x='Category',
        y='Purchase Amount (USD)',
        color='Category',
        title='Purchase Amount by Category'
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# PAYMENT ANALYSIS
# -------------------------------

st.header("💳 Payment Analysis")

payment_count = filtered_data['Payment Method'].value_counts().reset_index()

payment_count.columns = ['Payment Method', 'Transactions']

fig = px.pie(
    payment_count,
    names='Payment Method',
    values='Transactions',
    title='Payment Method Distribution',
    hole=0.4
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# SUBSCRIPTION ANALYSIS
# -------------------------------

st.header("⭐ Subscription Analysis")

subscription = filtered_data.groupby(
    'Subscription Status', as_index=False
).agg(
    Customers=('Customer ID', 'nunique'),
    Revenue=('Purchase Amount (USD)', 'sum'),
    Average_Purchase=('Purchase Amount (USD)', 'mean')
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        subscription,
        x='Subscription Status',
        y='Revenue',
        color='Subscription Status',
        title='Revenue by Subscription Status'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        subscription,
        x='Subscription Status',
        y='Average_Purchase',
        color='Subscription Status',
        title='Average Purchase by Subscription Status'
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# CUSTOMER BEHAVIOR
# -------------------------------

st.header("📈 Customer Shopping Behavior")

col1, col2 = st.columns(2)

with col1:

    fig = px.scatter(
        filtered_data,
        x='Previous Purchases',
        y='Purchase Amount (USD)',
        color='Gender',
        hover_data=['Customer ID'],
        title='Previous Purchases vs Purchase Amount'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.histogram(
        filtered_data,
        x='Frequency of Purchases',
        color='Gender',
        title='Shopping Frequency Analysis'
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# CUSTOMER REVIEWS
# -------------------------------

st.header("⭐ Customer Review Analysis")

fig = px.histogram(
    filtered_data,
    x='Review Rating',
    color='Category',
    title='Customer Review Ratings'
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# DATA TABLE
# -------------------------------

st.header("📋 Filtered Dataset")

st.dataframe(
    filtered_data,
    use_container_width=True
)

# -------------------------------
# DOWNLOAD DATA
# -------------------------------

csv = filtered_data.to_csv(index=False).encode('utf-8')

st.download_button(
    label="Download Filtered Dataset",
    data=csv,
    file_name="filtered_shopping_data.csv",
    mime="text/csv"
)

st.success("Dashboard Loaded Successfully!")
