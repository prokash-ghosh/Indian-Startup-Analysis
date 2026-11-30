import streamlit as st
import pandas as pd

df = pd.read_csv("startup_funding_cleaned.csv", index_col="Sr No", parse_dates=["Date"])

df["investors"] = df["investors"].fillna("Undisclosed Investors")
st.dataframe(
    df,
    column_config={
        "Date": st.column_config.DateColumn("Date", format="YYYY-MM-DD")
    },
)

st.sidebar.title("Startup Funding Analysis")
option = st.sidebar.selectbox("Select One",["Overall Analysis","StartUp","Investors"])
if option == "Overall Analysis":
    st.title("Overall Analysis")
elif option == "StartUp":
    startup = st.sidebar.selectbox("Select StartUp",sorted(df["startup"].unique().tolist()))
    bttn1 = st.sidebar.button("Find StartUp Details")
    st.title("StartUp Analysis")
else:
    investor = st.sidebar.selectbox("Select Investor",sorted(df["investors"].unique().tolist()))
    bttn2 = st.sidebar.button("Find Investor Details")
    st.title("Investor Analysis")