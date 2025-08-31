import streamlit as st
import pandas as pd
import pymysql
import plotly.express as px

# ---------------- Database Connection ----------------
def create_connection():
    try:
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="Papa@1712",
            database="securecheck",
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        st.error(f"Database Connection Error: {e}")
        return None

# ---------------- Fetch Data ----------------
def fetch_data(query):
    connection = create_connection()
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchall()
                df = pd.DataFrame(result)
                return df
        finally:
            connection.close()
    return pd.DataFrame()
# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="SecureCheck Police Dashboard", layout="wide")
st.title("🚔 SecureCheck: Police Check Post Digital Ledger")
st.markdown("Real-time monitoring and insights for law enforcement ⚖️")

# ---------------- Show All Logs ----------------
st.header("📑 Police Logs Overview")
query = "SELECT * FROM police_logs"
data = fetch_data(query)
st.dataframe(data, use_container_width=True)

# ---------------- Metrics ----------------
st.header("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_stops = data.shape[0]
    st.metric("Total Police Stops", total_stops)

with col2:
    arrests = data[data['stop_outcome'].str.contains("arrest", case=False, na=False)].shape[0]
    st.metric("Total Arrests", arrests)

with col3:
    warnings = data[data['stop_outcome'].str.contains("warning", case=False, na=False)].shape[0]
    st.metric("Total Warnings", warnings)

with col4:
    drug_related = data[data['drugs_related_stop'] == 1].shape[0]
    st.metric("Drug Related Stops", drug_related)

# ---------------- Charts ----------------
st.header("📈 Visual look")

tab1, tab2 = st.tabs(["Stops by Violation", "Driver Gender Distribution"])

with tab1:
    if not data.empty and 'violation' in data.columns:
        violation_data = data['violation'].value_counts().reset_index()
        violation_data.columns = ['Violation', 'Count']
        fig = px.bar(violation_data, x='Violation', y='Count', title="Stops by Violation Type", color='Violation')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No data available for Violation chart.")

with tab2:
    if not data.empty and 'driver_gender' in data.columns:
        gender_data = data['driver_gender'].value_counts().reset_index()
        gender_data.columns = ['Gender', 'Count']
        fig = px.pie(gender_data, names='Gender', values='Count', title="Driver Gender Distribution")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No data available for Driver Gender chart.")

        # ---------------- QUERIES ----------------


st.header("🧠 QUERIES")

selected_query = st.selectbox("Select a Query to Run", [
    "1. Total Number of Police Stops",
    "2. Count of Stops by Violation Type",
    "3. Number of Arrests vs. Warnings",
    "4. Average Age of Drivers Stopped",
    "5. Top 5 Most Frequent Search Types",
    "6. Count of Stops by Gender",
    "7. Most Common Violation for Arrests",
    "8. Arrests by Gender",
    "9. Drug Related Stops by Gender",
    "10. Most Frequent Stop Duration",
    "11. Average Driver Age by Violation",
    "12. Arrest Rate by Violation",
    "13. Count of Stops by County",
    "14. Most Frequent Stop Time",
    "15. Stops by Race",
    "16. Arrest Rate by Race",
    "17. Warnings vs Arrests by Gender",
    "18. Average Age of Arrested Drivers",
    "19. Most Common Search Type for Arrests",
    "20. Stops by Year",
    "21. Stops Involving Vehicle Search"
])

query_map = {
    "1. Total Number of Police Stops": "SELECT COUNT(*) AS total_stops FROM police_logs",
    "2. Count of Stops by Violation Type": "SELECT violation, COUNT(*) AS count FROM police_logs GROUP BY violation ORDER BY count DESC",
    "3. Number of Arrests vs. Warnings": "SELECT stop_outcome, COUNT(*) AS count FROM police_logs GROUP BY stop_outcome",
    "4. Average Age of Drivers Stopped": "SELECT AVG(driver_age) AS average_age FROM police_logs",
    "5. Top 5 Most Frequent Search Types": "SELECT search_type, COUNT(*) AS count FROM police_logs GROUP BY search_type ORDER BY count DESC LIMIT 5",
    "6. Count of Stops by Gender": "SELECT driver_gender, COUNT(*) AS count FROM police_logs GROUP BY driver_gender",
    "7. Most Common Violation for Arrests": "SELECT violation, COUNT(*) AS count FROM police_logs WHERE stop_outcome LIKE '%arrest%' GROUP BY violation ORDER BY count DESC LIMIT 1",
    "8. Arrests by Gender": "SELECT driver_gender, COUNT(*) AS count FROM police_logs WHERE stop_outcome LIKE '%arrest%' GROUP BY driver_gender",
    "9. Drug Related Stops by Gender": "SELECT driver_gender, COUNT(*) AS count FROM police_logs WHERE drugs_related_stop=1 GROUP BY driver_gender",
    "10. Most Frequent Stop Duration": "SELECT stop_duration, COUNT(*) AS count FROM police_logs GROUP BY stop_duration ORDER BY count DESC LIMIT 1",
    "11. Average Driver Age by Violation": "SELECT violation, AVG(driver_age) AS avg_age FROM police_logs GROUP BY violation",
    "12. Arrest Rate by Violation": "SELECT violation, SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END)/COUNT(*)*100 AS arrest_rate FROM police_logs GROUP BY violation",
    "13. Count of Stops by County": "SELECT county_name, COUNT(*) AS count FROM police_logs GROUP BY county_name",
    "14. Most Frequent Stop Time": "SELECT HOUR(stop_time) AS hour, COUNT(*) AS count FROM police_logs GROUP BY hour ORDER BY count DESC LIMIT 1",
    "15. Stops by Race": "SELECT driver_race, COUNT(*) AS count FROM police_logs GROUP BY driver_race",
    "16. Arrest Rate by Race": "SELECT driver_race, SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END)/COUNT(*)*100 AS arrest_rate FROM police_logs GROUP BY driver_race",
    "17. Warnings vs Arrests by Gender": "SELECT driver_gender, stop_outcome, COUNT(*) AS count FROM police_logs WHERE stop_outcome IN ('Warning', 'Arrest') GROUP BY driver_gender, stop_outcome",
    "18. Average Age of Arrested Drivers": "SELECT AVG(driver_age) AS avg_age FROM police_logs WHERE stop_outcome LIKE '%arrest%'",
    "19. Most Common Search Type for Arrests": "SELECT search_type, COUNT(*) AS count FROM police_logs WHERE stop_outcome LIKE '%arrest%' GROUP BY search_type ORDER BY count DESC LIMIT 1",
    "20. Stops by Year": "SELECT YEAR(stop_date) AS year, COUNT(*) AS count FROM police_logs GROUP BY year",
    "21. Stops Involving Vehicle Search": "SELECT COUNT(*) AS count FROM police_logs WHERE search_conducted=1"
}

if st.button("Run Query"):
    result = fetch_data(query_map[selected_query])
    if not result.empty:
        st.write(result)
    else:
        st.warning("No results found for the selected query.")

# ------------------------------
# UI Texts
# ------------------------------
st.markdown("---")
st.markdown("Built with ❤️ for Law Enforcement by SecureTech")
st.header("🚓 Custom Police Log & Prediction Form")

st.markdown("Fill in the details below to log a police stop and get a predicted outcome & violation.")

# ------------------------------
#  New Police Log Form
# ------------------------------
st.header("📋 New Police Log & Predict (Outcome and Violation)")

with st.form("new_log_form"):
    stop_date = st.date_input("Stop Date")
    stop_time = st.time_input("Stop Time")
    county_name = st.text_input("County Name")
    driver_gender = st.selectbox("Driver Gender", ["male", "female"])
    driver_age = st.number_input("Driver Age", min_value=16, max_value=100, value=27)
    driver_race = st.selectbox("Driver Race", ["White", "Black", "Asian", "Hispanic", "Other"])
    search_conducted = st.selectbox("Was a Search Conducted?", ["0", "1"])
    search_type = st.text_input("Search Type")
    drugs_related_stop = st.selectbox("Was it Drug Related?", ["0", "1"])
    stop_duration = st.selectbox("Stop Duration", ["0-15 min", "16-30 min", "30+ min"])
    vehicle_number = st.text_input("Vehicle Number")
    
    submitted = st.form_submit_button("Predict Stop Outcome & Violation")

# ------------------------------
# Prediction Logic (Rule-Based)
# ------------------------------
if submitted:
    if int(drugs_related_stop) == 1:
        predicted_violation = "Drug Possession"
        predicted_outcome = "Arrest"
    elif int(search_conducted) == 1:
        predicted_violation = "Suspicious Activity"
        predicted_outcome = "Citation"
    else:
        predicted_violation = "Speeding"
        predicted_outcome = "Warning"

    # ------------------------------
    # Natural Language Summary
    # ------------------------------
    search_text = "A search was conducted" if int(search_conducted) else "No search was conducted"
    drug_text = "was drug-related" if int(drugs_related_stop) else "was not drug-related"

    st.markdown(f"""
    ### 📝 Prediction Summary

    - **Predicted Violation:** {predicted_violation}  
    - **Predicted Stop Outcome:** {predicted_outcome}  

    🚓 A **{driver_age}-year-old {driver_gender} driver** in **{county_name}** was stopped at **{stop_time.strftime("%I:%M %p")}**  
    on **{stop_date}**. {search_text} and the stop {drug_text}.  

    - **Stop Duration:** {stop_duration}  
    - **Vehicle Number:** {vehicle_number}  
    """)

