# -*- coding: utf-8 -*-
"""
Created on Thu Dec 31 15:09:50 2026

@author: lomel
"""

import sqlite3
import pandas
import streamlit
import plotly.express
streamlit.set_page_config(
    page_title="Business Lead Performance Dashboard",
    layout="wide")
streamlit.title("Business Lead Peformance Dashboard")
connection = sqlite3.connect("business_data.db")
leads_and_years_data = pandas.read_sql_query(
    """
    SELECT
    substr(acquisition_date, -4) as acquisition_year,
    COUNT(*) as total_leads
    FROM lead_summary
    WHERE acquisition_date IS NOT NULL
    GROUP BY acquisition_year
    ORDER BY acquisition_year ASC;
    """, connection)
connection.commit()
connection.close()
streamlit.subheader("Leads Acquired by Year")
streamlit.plotly_chart(
    plotly.express.pie(
        leads_and_years_data,
        names="acquisition_year",
        values="total_leads",
        title="Leads Acquired by Year"))