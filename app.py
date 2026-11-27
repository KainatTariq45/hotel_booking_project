import pandas as pd 
import plotly.express as px
import streamlit as st
import seaborn as sns
import matplotlib.pyplot as plt
import base64

st.set_page_config(page_title = "Hotel Booking  Dashboard", layout= "wide")
# --- Background Image Function ---
def get_base64(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

img = get_base64("bg.avif")
st.markdown(
    f"""
    <style>
    .stApp {{
        background-image: url("data:image/avif;base64,{img}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    </style>
    """,
    unsafe_allow_html=True
)
color1 = "#a78bfa"

#captian colors 
st.markdown(
    """
    <style>
    [data-testid="stCaptionContainer"] {
        color:  #FFFFFF !important;
        font-size: 16px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)
#title
st.title("Hotel Booking Analysis Dashboard, 2015–2017")
st.write("This dashboard analyzes the first 3,000 hotel booking records. It provides insights into booking dates, customer details, meal preferences, lead time, and average daily room rates (ADR). It helps understand customer behaviour and booking patterns.")

Meal_Type = ["BB","HB","FB","SC"]
#----------------------------------------
#Load the data - sirf pehle 3000 rows aur sirf 8 columns
# Sidebar me file upload
uploaded_file = st.sidebar.file_uploader("Upload hotel_bookings.csv", type="csv")

# Load the data - sirf pehle 3000 rows aur sirf 8 columns
@st.cache_data
def load_data(file):
    if file is not None:
        df = pd.read_csv(file)
    else:
        df = pd.read_csv("hotel_bookings.csv")

    cols = ['reservation_status_date', 'hotel', 'meal', 'country', 'lead_time', 'adults', 'children', 'adr']
    df = df[cols]
    df = df.head(3000)
    # FIX: Missing country ko Unknown bana do, taake wo filter se bahar na ho
    df['country'] = df['country'].fillna('Unknown')
    df['meal'] = df['meal'].fillna('Unknown')
    return df

data = load_data(uploaded_file)#----------------------------------------------------
#apply filters
# 1. meal column
st.sidebar.header("Filters")

meal_filter = st.sidebar.multiselect(
    "Select Meal Type",
    options=data['meal'].unique(),
    default=list(data['meal'].unique())
)
# 2. country filter
country_filter = st.sidebar.multiselect(
    "Select Country",
    options=sorted(data['country'].dropna().unique()),
    default=sorted(data['country'].dropna().unique())  # <-- sab countries
)


filtered_data = data[(data['meal'].isin(meal_filter)) & (data['country'].isin(country_filter))].reset_index(drop=True)
# 4. Page layout: Two tabs, 4 KEY NUMBERS AT THE TOP
# ---------------------------------------------------------------

tab_dashboard, tab_cleaning = st.tabs(["Dashboard", "Data Cleaning"])

with tab_dashboard:

    # 4 KEY NUMBERS AT THE TOP
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Bookings",
        format(len(filtered_data), ",")
    )

    c2.metric(
        "Average ADR",
        round(filtered_data['adr'].mean(), 2)
    )

    c3.metric(
        "Average Lead Time",
        round(filtered_data['lead_time'].mean(), 1)
    )

    c4.metric(
        "Average Guests",
        round(
            (
                filtered_data['adults'].fillna(0) +
                filtered_data['children'].fillna(0)
            ).mean(), 1
        )
    )

    st.divider()

    # TWO COLUMN LAYOUT
    left, right = st.columns(2)

    with left:
    # graph 1:  Q2. Distribution of ADR
            st.subheader("1. Distribution of ADR (Univariate)")
            fig2, ax2 = plt.subplots()
            sns.histplot(filtered_data['adr'], bins=30, kde=True, ax=ax2)
            ax2.set_xlabel("ADR - Average Daily Rate")
            st.pyplot(fig2)
            st.write("The distribution is right-skewed, meaning fewer bookings have higher room rates, with some values extending up to around 300.")



    with right:
    # Graph 2: Popular Meal Plans
            st.subheader("2. Popular Meal Plans (Univariate)")
            meal_count = filtered_data['meal'].value_counts().reset_index()
            meal_count.columns = ['meal', 'count']
            fig_meal = px.bar(meal_count, x='meal', y='count')
            st.plotly_chart(fig_meal, use_container_width=True)
            st.write("The bar chart shows BB (Bed & Breakfast) is the most popular meal plan among Resort Hotel guests, with over 2,000 bookings.HB (Half Board) is the second choice with around 500 bookings, while FB and SC are rarely chosen.")

    with left:
    # Graph 3: Q6. Do guests from different countries have different booking lead times?
        st.subheader("3. Average Lead Time by Country")

        lead_country = filtered_data.groupby('country')['lead_time'].mean().sort_values(ascending=False).head(10).reset_index()

        fig6 = px.bar(
        lead_country,
        x='country',
        y='lead_time',
        color_discrete_sequence=["#a78bfa"],  # sab bars ek hi purple color
        labels={'country': 'Country', 'lead_time': 'Average Lead Time (Days)'},
        title="Top 10 Countries by Average Lead Time"
    )
        st.plotly_chart(fig6, use_container_width=True)
        st.write("Yes, guests from different countries book differently. Some countries book very early, while others book close to arrival.")
        #with right:
            #Graph 4: Q7. How does ADR vary across different reservation status dates?
        st.subheader("4. Average ADR Over Time")

    # Date ko proper date banao
        filtered_data['reservation_status_date'] = pd.to_datetime(filtered_data['reservation_status_date'])

    # Month-wise average ADR
        adr_time = filtered_data.groupby(filtered_data['reservation_status_date'].dt.to_period('M').dt.to_timestamp())['adr'].mean().reset_index()
        adr_time.columns = ['date', 'avg_adr']
        adr_time = adr_time.sort_values('date')

        fig7 = px.line(
        adr_time,
        x='date',
        y='avg_adr',
        markers=True,
        color_discrete_sequence=["#a78bfa"],
        labels={'date': 'Reservation Status Date', 'avg_adr': 'Average ADR'},
        title="Average ADR Over Time (2015 - 2017)"
    )
    fig7.update_traces(line=dict(width=3))
    st.plotly_chart(fig7, use_container_width=True)
    st.write("Yes, ADR changes with time. Prices are highest in the summer months (June to August) and become low in the winter / end months.")
        
    # with left:
    #Graph 5: Q8. Does average ADR differ between bookings with and without children?
    st.subheader("5. ADR With vs Without Children(Comparison)")

    # Naya column banao
    filtered_data['has_children'] = filtered_data['children'].apply(
        lambda x: 'With Children' if x > 0 else 'Without Children'
    )

    adr_child = filtered_data.groupby('has_children')['adr'].mean().reset_index()
    # Order fix karo taake With pehle aaye
    adr_child['has_children'] = pd.Categorical(
        adr_child['has_children'], 
        categories=['With Children', 'Without Children'], 
        ordered=True
    )
    adr_child = adr_child.sort_values('has_children')

    fig8 = px.bar(
        adr_child,
        x='has_children',
        y='adr',
        color='has_children',
        color_discrete_sequence=["#a78bfa", "#c4b5fd"],  # 2 purple shades, scale nahi aayega
        labels={'has_children': '', 'adr': 'Average ADR'},
        title="Average ADR: With vs Without Children"
    )
    fig8.update_layout(showlegend=False)  # legend bhi hata diya
    st.plotly_chart(fig8, use_container_width=True)
    st.write("It means families with children pay about 50 more per day on average, possibly because they book bigger rooms, more nights, or need extra services.")

#-----------------------------------------------------------------
#tab cleaning
with tab_cleaning:
    st.subheader("What we did to the data")
    
    steps = pd.DataFrame({
        "Step": ["Rows in file", "Columns in file", "Missing Values in which columns", "Rows used in dashboard", "Columns used in dashboard", "Missing value in country column"],
        "Value": [119390, 32, "Country, agent, company", 3000, 8, 1]
    })
    st.table(steps.set_index("Step"))




    #-----------
    st.subheader("Data Cleaning & Raw Data")
    
    if st.checkbox("Show Raw Data"):
        st.dataframe(data)  # yahan original 3000 wala data aayega

    







