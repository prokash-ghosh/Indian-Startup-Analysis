import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("startup_funding_cleaned.csv", index_col="Sr No", parse_dates=["Date"])
df["Date"] = df["Date"].dt.date

st.set_page_config(layout="wide",page_title="Startup Analysis")

def load_investor_details(investor):
    st.title(investor)
    inv_df = df[df["investors"].str.contains(investor, regex=False)]

    #load recent 5 invesments
    last5_df = inv_df.head(5)[["Date","startup","vertical","city","round","Amount in INR (Cr)"]]
    st.subheader("Most Recent Invesments")
    st.dataframe(last5_df)


    col1,col2 = st.columns(2)
    with col1:
        #biggest invesments
        biggest_inv_series = inv_df.groupby("startup")["Amount in INR (Cr)"].sum().sort_values(ascending = False).head(5)
        st.subheader("Biggest Invesments")
        st.dataframe(biggest_inv_series)

        fig, ax = plt.subplots()
        ax.bar(biggest_inv_series.index,biggest_inv_series.values)
        st.pyplot(fig)
    with col2:
        sector_series = inv_df.groupby("vertical")["amount"].sum()
        sector_series = sector_series[sector_series > 0]
        st.subheader("Sectors Invested in")
        if sector_series.empty:
            st.info("No disclosed investment amounts available for this investor.")
        else:
            fig1, ax1 = plt.subplots()
            ax1.pie(sector_series,labels=sector_series.index,autopct="%0.01f%%")
            st.pyplot(fig1)
    ## City pie chart
    city_series = inv_df.groupby("city")["amount"].sum()
    city_series = city_series[city_series > 0]
    st.subheader("Cities to get invesment")
    if city_series.empty:
        st.info("No disclosed investment amounts available for this investor.")
    else:
        fig2, ax2 = plt.subplots(figsize=(4, 4))
        ax2.pie(city_series,labels=city_series.index,autopct="%0.01f%%")
        st.pyplot(fig2, use_container_width=False)

    #YOY
    year_series= df[df["investors"].str.contains(investor)].groupby("Year")["amount"].sum()
    st.subheader("YoY Invesments")
    fig3, ax3 = plt.subplots()
    ax3.plot(year_series.index,year_series.values)
    st.pyplot(fig3)
def load_overall_analysis():
    ##total invested amount
    total = round(df["Amount in INR (Cr)"].sum())
     
    ##max amount infused in a startup
    max_funding = df.groupby("startup")["Amount in INR (Cr)"].max().sort_values(ascending=False).head(1).values[0]
    
    #average
    avg_funding = df.groupby("startup")["Amount in INR (Cr)"].sum().mean()

    #total funded startups
    num_startups = df["startup"].nunique()

    col1 ,  col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total",str(total)+" Cr")
    with col2:
        st.metric("Max",str(round(max_funding))+" Cr")
    with col3:
        st.metric("Average",str(round(avg_funding))+" Cr")
    with col4:
        st.metric("No Of Funded startups",num_startups)

    st.header("Month on Month Graph")
    selected_option = st.selectbox("select type",["Total","Count"])
    if selected_option == "Total":
        temp_df = df.groupby(["Year","Month"])["amount"].sum().reset_index()
    else:
        temp_df = df.groupby(["Year","Month"])["amount"].count().reset_index()    
    temp_df["x_axis"]= temp_df["Year"].astype(str) + "-"  + temp_df["Month"].astype(str)
    fig4, ax4 = plt.subplots()
    ax4.plot(temp_df["x_axis"],temp_df["amount"])
    st.pyplot(fig4)
    
      
option = st.sidebar.selectbox("Select One",["Overall Analysis","StartUp","Investors"])
if option == "Overall Analysis":
    st.title("Overall Analysis")
    
    load_overall_analysis()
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