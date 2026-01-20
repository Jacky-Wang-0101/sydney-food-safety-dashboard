import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------
st.set_page_config(page_title="Sydney Food Safety Dashboard", page_icon="🍔", layout="wide")

st.title("🍔 Sydney Food Safety Risk Dashboard")
st.markdown("""
This dashboard analyzes **NSW Food Authority penalty notices**. 
As a **Food Safety Specialist**, I want to understand:
- 📅 **When** do violations happen most often? (Seasonality)
- 🍣 **Who** are the high-risk categories? (Cuisine Type)
""")

# ---------------------------------------------------------
# 2. Load & Clean Data
# ---------------------------------------------------------
df = pd.read_csv('nsw_food_data.csv')

# Convert date column (ensure column name matches your CSV)
# Based on your previous screenshot, the column name is 'DateSort ascending'
df['DateSort ascending'] = pd.to_datetime(df['DateSort ascending'], format='%d-%b-%y')

# Rename column for easier coding
df = df.rename(columns={'DateSort ascending': 'Date', 'Trade name': 'TradeName'})

# Extract "Month" for seasonality analysis
df['Month'] = df['Date'].dt.month_name()

# ---------------------------------------------------------
# 3. Feature Engineering (The "Secret Sauce")
# ---------------------------------------------------------
# Function to guess cuisine based on restaurant name
def classify_cuisine(name):
    name = str(name).lower()
    
    # 1. Vietnamese 
    if 'vietnamese' in name or 'pho' in name or 'pork roll' in name or 'bahn mi' in name: 
        return 'Vietnamese'
    
    # 2. Japanese 
    if 'japanese' in name or 'sushi' in name or 'ramen' in name or 'tonkotsu' in name or 'sake' in name: 
        return 'Japanese'
    
    # 3. Retail/Grocery 
    if 'iga' in name or 'supermarket' in name or 'grocer' in name or 'mart' in name or 'fruit' in name: 
        return 'Retail'
    
    # Other already categorized cuisines
    if 'thai' in name: return 'Thai'
    if 'korean' in name or 'bbq' in name or 'chicken' in name: return 'Korean' # 假設 O Chicken 是韓式
    if 'chinese' in name or 'noodle' in name or 'dumpling' in name or 'yum cha' in name or 'hot pot' in name or 'shaxian' in name: 
        return 'Chinese'
    if 'indian' in name or 'curry' in name or 'mahal' in name or 'dhaba' in name: 
        return 'Indian'
    
    if 'burger' in name or 'mcdonald' in name or 'kfc' in name or 'hungry jack' in name: return 'Fast Food'
    if 'pizza' in name or 'pasta' in name or 'italian' in name: return 'Italian'
    if 'cafe' in name or 'coffee' in name or 'espresso' in name: return 'Cafe'
    if 'bakery' in name or 'bread' in name or 'cake' in name or 'donut' in name: return 'Bakery'
    
    return 'Other'

# Apply the function to create a new column
df['CuisineType'] = df['TradeName'].apply(classify_cuisine)

# ---------------------------------------------------------
# 4. Visualization Layout
# ---------------------------------------------------------

# Row 1: Key Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Penalties", len(df))
col1.metric("Most Fined Suburb", df['Suburb'].mode()[0])
col1.metric("Top Violation Type", df['CuisineType'].mode()[0])

# Row 2: Seasonality & Location
c1, c2 = st.columns(2)

with c1:
    st.subheader("📅 Penalties by Month")
    # Sort by month order
    month_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                   'July', 'August', 'September', 'October', 'November', 'December']
    monthly_counts = df['Month'].value_counts().reindex(month_order)
    st.bar_chart(monthly_counts)

with c2:
    st.subheader("📍 Top 10 Suburbs")
    st.bar_chart(df['Suburb'].value_counts().head(10))

# Row 3: Cuisine Analysis
st.subheader("🍜 Which Cuisine gets fined the most?")
st.bar_chart(df['CuisineType'].value_counts())

# Show Raw Data at the bottom
if st.checkbox('Show Raw Data'):
    st.dataframe(df)

# ---------------------------------------------------------
# 5. Risk Calculator (Interaction)
# ---------------------------------------------------------
st.markdown("---") # Horizontal line
st.subheader("🤖 AI Risk Calculator")
st.write("Select a location and cuisine type to see historical penalty data.")

# Create selection boxes
# 1. Let user select Suburb
top_suburbs = df['Suburb'].value_counts().head(20).index.tolist()
selected_suburb = st.selectbox("Select Suburb:", top_suburbs)

# 2. Let user select Cuisine Type
cuisine_types = df['CuisineType'].unique().tolist()
selected_cuisine = st.selectbox("Select Cuisine Type:", cuisine_types)

# 3. Search database (The Logic)
# We use pandas to do "filtering"
match_df = df[(df['Suburb'] == selected_suburb) & (df['CuisineType'] == selected_cuisine)]

# 4. Show results
if st.button("Calculate Risk"):
    count = len(match_df)

    if count > 0:
        st.error(f"⚠️ High Risk! Found {count} penalties for {selected_cuisine} in {selected_suburb}.")
        # Show names of fined businesses
        st.write("History of offenders:")
        st.dataframe(match_df[['TradeName', 'Date', 'Council']])
    else:
        st.success(f"✅ Low Risk. No historical penalties found for {selected_cuisine} in {selected_suburb} (in this dataset).")