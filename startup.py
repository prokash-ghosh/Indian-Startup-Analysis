import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("startup_funding_cleaned.csv", index_col="Sr No", parse_dates=["Date"])
df["Date"] = df["Date"].dt.date

st.set_page_config(layout="wide",page_title="Startup Analysis")

def load_investor_details(investor):
    st.title(investor)


    #load recent 5 invesments
    last5_df = df[df["investors"].str.contains(investor)].head(5)[["Date","startup","vertical","city","round","Amount in INR (Cr)"]]
    st.subheader("Most Recent Invesments")
    st.dataframe(last5_df)


    col1,col2 = st.columns(2)
    with col1:
        #biggest invesments
        biggest_inv_series = last5_df = df[df["investors"].str.contains(investor)].groupby("startup")["Amount in INR (Cr)"].sum().sort_values(ascending = False).head(5)
        st.subheader("Biggest Invesments")
        st.dataframe(biggest_inv_series)

        fig, ax = plt.subplots()
        ax.bar(biggest_inv_series.index,biggest_inv_series.values)
        st.pyplot(fig)
    with col2:

        sector_series = df[df["investors"].str.contains(investor)].groupby("vertical")["amount"].sum()
        st.subheader("Sectors Invested in")
        fig1, ax1 = plt.subplots()
        ax.pie(sector_series,labels=sector_series.index,autopct="%0.01f%%")
        st.pyplot(fig1)

st.sidebar.title("Startup Funding Analysis")
option = st.sidebar.selectbox("Select One",["Overall Analysis","StartUp","Investors"])
if option == "Overall Analysis":
    st.title("Overall Analysis")
    st.dataframe(df)
elif option == "StartUp":
    startup = st.sidebar.selectbox("Select StartUp",sorted(df["startup"].unique().tolist()))
    bttn1 = st.sidebar.button("Find StartUp Details")
    st.title("StartUp Analysis")
else:
    investor = st.sidebar.selectbox("Select Investor",sorted(df["investors"].unique().tolist()))
    bttn2 = st.sidebar.button("Find Investor Details")
    if bttn2:
        load_investor_details(investor)
        
    #st.title("Investor Analysis")