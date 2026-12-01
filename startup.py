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
    # Generally invests in ...
    top_sectors = inv_df["vertical"].value_counts().head(3).index.tolist()
    top_stages = inv_df["round"].value_counts().head(3).index.tolist()
    st.subheader("Generally Invests In")
    g_col1, g_col2 = st.columns(2)
    with g_col1:
        st.write("**Top Sectors:** " + ", ".join(top_sectors))
    with g_col2:
        st.write("**Top Stages:** " + ", ".join(top_stages))

    ## Stage & City pie charts
    scol1, scol2 = st.columns(2)
    with scol1:
        stage_series = inv_df.groupby("round")["amount"].sum()
        stage_series = stage_series[stage_series > 0]
        st.subheader("Stages Invested in")
        if stage_series.empty:
            st.info("Undisclosed")
        else:
            fig_stage, ax_stage = plt.subplots(figsize=(4, 4))
            ax_stage.pie(stage_series, labels=stage_series.index, autopct="%0.01f%%")
            st.pyplot(fig_stage, use_container_width=False)

    with scol2:
        city_series = inv_df.groupby("city")["amount"].sum()
        city_series = city_series[city_series > 0]
        st.subheader("Cities to get invesment")
        if city_series.empty:
            st.info("Undisclosed")
        else:
            fig2, ax2 = plt.subplots(figsize=(4, 4))
            ax2.pie(city_series,labels=city_series.index,autopct="%0.01f%%")
            st.pyplot(fig2, use_container_width=False)

    #YOY
    year_series = inv_df.groupby("Year")["Amount in INR (Cr)"].sum()
    st.subheader("YoY Invesments")
    fig3, ax3 = plt.subplots()
    ax3.plot(year_series.index, year_series.values, marker="o")
    ax3.set_xlabel("Year")
    ax3.set_ylabel("Amount in INR (Cr)")
    st.pyplot(fig3)

    # Similar Investors
    st.subheader("Similar Investors")
    inv_sectors = inv_df["vertical"].unique()
    similar_inv = (
        df[
            df["vertical"].isin(inv_sectors)
            & (df["investors"] != investor)
            & (df["investors"] != "Undisclosed Investors")
        ]
        .groupby("investors")["startup"]
        .count()
        .sort_values(ascending=False)
        .head(5)
        .reset_index(name="Shared Sector Deals")
    )
    if similar_inv.empty:
        st.info("No similar investors found.")
    else:
        st.dataframe(similar_inv, hide_index=True)


def load_startup_details(startup):
    st.title(startup)
    s_df = df[df["startup"] == startup]

    industry = s_df["vertical"].mode().iloc[0]
    subindustry = s_df["subvertical"].mode().iloc[0]
    location = s_df["city"].mode().iloc[0]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption("Industry")
        st.markdown(f"##### {industry}")
    with col2:
        st.caption("Subindustry")
        st.markdown(f"##### {subindustry}")
    with col3:
        st.caption("Location")
        st.markdown(f"##### {location}")

    st.subheader("Funding Rounds")
    rounds_df = s_df[["Date", "round", "investors", "Amount in INR (Cr)"]].sort_values(
        "Date", ascending=False
    )
    st.dataframe(rounds_df)

    st.subheader("Similar Companies")
    similar_df = (
        df[(df["vertical"] == industry) & (df["startup"] != startup)]
        .groupby("startup")["Amount in INR (Cr)"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
    )
    if similar_df.empty:
        st.info("No similar companies found.")
    else:
        st.dataframe(similar_df, hide_index=True)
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
    fig4, ax4 = plt.subplots(figsize=(10, 4))
    ax4.plot(temp_df["x_axis"],temp_df["amount"])
    ax4.tick_params(axis="x", rotation=90, labelsize=7)
    st.pyplot(fig4)

    # 1. Sector Analysis Pie -> top sectors (Count + Sum)
    st.header("Sector Analysis")
    sector_option = st.selectbox("Select Sector Metric", ["Total", "Count"])
    if sector_option == "Total":
        sector_df = df.groupby("vertical")["Amount in INR (Cr)"].sum().sort_values(ascending=False).head(10)
    else:
        sector_df = df.groupby("vertical")["startup"].count().sort_values(ascending=False).head(10)
    sector_df = sector_df[sector_df > 0]
    fig5, ax5 = plt.subplots(figsize=(6, 6))
    ax5.pie(sector_df, labels=sector_df.index, autopct="%0.1f%%")
    st.pyplot(fig5, use_container_width=False)

    # 2. Type of Funding & 3. City-wise Funding
    col_type, col_city = st.columns(2)
    with col_type:
        st.header("Type of Funding")
        round_series = df.groupby("round")["Amount in INR (Cr)"].sum().sort_values(ascending=False).head(10)
        fig6, ax6 = plt.subplots()
        ax6.barh(round_series.index[::-1], round_series.values[::-1])
        ax6.set_xlabel("Amount in INR (Cr)")
        st.pyplot(fig6)

    with col_city:
        st.header("City-wise Funding")
        city_funding = df.groupby("city")["Amount in INR (Cr)"].sum().sort_values(ascending=False).head(10)
        fig7, ax7 = plt.subplots()
        ax7.barh(city_funding.index[::-1], city_funding.values[::-1])
        ax7.set_xlabel("Amount in INR (Cr)")
        st.pyplot(fig7)

    # 4. Top Startups -> Overall & Year Wise
    st.header("Top Startups")
    startup_view = st.selectbox("Select View", ["Overall", "Year Wise"])
    if startup_view == "Overall":
        top_startups = df.groupby("startup")["Amount in INR (Cr)"].sum().sort_values(ascending=False).head(10)
        fig8, ax8 = plt.subplots(figsize=(8, 4))
        ax8.bar(top_startups.index, top_startups.values)
        ax8.tick_params(axis="x", rotation=45)
        ax8.set_ylabel("Amount in INR (Cr)")
        st.pyplot(fig8)
    else:
        year_startup = (
            df.groupby(["Year", "startup"])["Amount in INR (Cr)"]
            .sum()
            .reset_index()
            .sort_values(["Year", "Amount in INR (Cr)"], ascending=[True, False])
            .drop_duplicates("Year")
            .set_index("Year")
        )
        st.dataframe(year_startup)

    # 5. Top Investors
    st.header("Top Investors")
    top_investors = (
        df[df["investors"] != "Undisclosed Investors"]
        .groupby("investors")["Amount in INR (Cr)"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    fig9, ax9 = plt.subplots(figsize=(8, 4))
    ax9.barh(top_investors.index[::-1], top_investors.values[::-1])
    ax9.set_xlabel("Amount in INR (Cr)")
    st.pyplot(fig9)

    # 6. Funding Heatmap (Year vs Month)
    st.header("Funding Heatmap (Year vs Month)")
    heatmap_df = df.pivot_table(
        index="Year",
        columns="Month",
        values="Amount in INR (Cr)",
        aggfunc="sum",
        fill_value=0,
    )
    fig10, ax10 = plt.subplots(figsize=(10, 4))
    cax = ax10.imshow(heatmap_df.values, cmap="YlGnBu", aspect="auto")
    fig10.colorbar(cax, ax=ax10, label="Amount in INR (Cr)")
    ax10.set_xticks(range(len(heatmap_df.columns)))
    ax10.set_xticklabels(heatmap_df.columns)
    ax10.set_yticks(range(len(heatmap_df.index)))
    ax10.set_yticklabels(heatmap_df.index)
    ax10.set_xlabel("Month")
    ax10.set_ylabel("Year")
    st.pyplot(fig10)
    
      
option = st.sidebar.selectbox("Select One",["Overall Analysis","StartUp","Investors"])
if option == "Overall Analysis":
    st.title("Overall Analysis")
    
    load_overall_analysis()
elif option == "StartUp":
    startup = st.sidebar.selectbox("Select StartUp",sorted(df["startup"].unique().tolist()))
    bttn1 = st.sidebar.button("Find StartUp Details")
    if bttn1:
        load_startup_details(startup)
    else:
        st.title("StartUp Analysis")
else:
    investor = st.sidebar.selectbox("Select Investor",sorted(df["investors"].unique().tolist()))
    bttn2 = st.sidebar.button("Find Investor Details")
    if bttn2:
        load_investor_details(investor)

st.sidebar.markdown(
    """
    <div style="position: fixed; bottom: 16px; left: 16px; font-size: 14px; opacity: 0.7;">
        made by Prokash Ghosh
    </div>
    """,
    unsafe_allow_html=True,
)