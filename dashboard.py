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
kpi_data = pandas.read_sql_query(
    """
    SELECT
    COUNT(*) as total_leads,
    SUM(CASE WHEN lead_status = 'Qualified' THEN 1 ELSE 0 END) as qualified_leads,
    SUM(CASE WHEN lead_status = 'Disqualified' THEN 1 ELSE 0 END) as disqualified_leads,
    SUM(CASE WHEN lead_status IN ('New', 'In Progress') THEN 1 ELSE 0 END) AS active_leads
    FROM lead_summary
    """, connection)
total_leads = int(kpi_data.loc[0, "total_leads"])
qualified_leads = int(kpi_data.loc[0, "qualified_leads"])
disqualified_leads = int(kpi_data.loc[0, "disqualified_leads"])
active_leads = int(kpi_data.loc[0, "active_leads"])
qualification_rate = (
    (qualified_leads / total_leads) * 100
    if total_leads > 0 else 0)
average_leads_data = pandas.read_sql_query(
    """
    SELECT
        COUNT(*) * 1.0 /
        (
            (
                CAST(substr(MAX(date_value), 7, 4) AS INTEGER)
                - CAST(substr(MIN(date_value), 7, 4) AS INTEGER)
            ) * 12
            +
            CAST(substr(MAX(date_value), 1,
                instr(MAX(date_value), '/') - 1) AS INTEGER)
            -
            CAST(substr(MIN(date_value), 1,
                instr(MIN(date_value), '/') - 1) AS INTEGER)
            + 1
        ) AS average_leads_per_month
    FROM (
        SELECT
            acquisition_date AS date_value
        FROM lead_summary
        WHERE acquisition_date IS NOT NULL
    );
    """, connection)
average_leads_per_month = float(
    average_leads_data.loc[0, "average_leads_per_month"]
)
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
streamlit.subheader("Lead Peformance Overview")
kpi_columns = streamlit.columns(3)
kpi_columns[0].metric("Total leads", total_leads)
kpi_columns[1].metric("Qualified Leads", qualified_leads)
kpi_columns[2].metric("Disqualified Leads", disqualified_leads)
kpi_columns = streamlit.columns(3)
kpi_columns[0].metric("Qualification Rate", f"{qualification_rate:.1f}%")
kpi_columns[1].metric("Active Leads", active_leads)
kpi_columns[2].metric("Average Leads per Month", f"{average_leads_per_month:.1f}")
streamlit.plotly_chart(
    plotly.express.pie(
        leads_and_years_data,
        names="acquisition_year",
        values="total_leads",
        title="Leads Acquired by Year"))
