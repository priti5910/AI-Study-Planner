from getpass import getpass

import mysql.connector
import pandas as pd

# 1. Connect to the database
con = mysql.connector.connect(
    host="localhost",
    user="root",                          # change if your username is different
    password=input("Enter MySQL password: "),
    use_pure=True,
    database="study_planner",
)

# 2. Run a query
cursor = con.cursor(dictionary=True)
cursor.execute("""
    SELECT subject,
           ROUND(SUM(score) * 100 / SUM(max_marks), 1) AS avg_percent,
           SUM(study_hours) AS total_hours
    FROM study_records
    GROUP BY subject
    ORDER BY avg_percent
""")

# 3. Put the result into a pandas table
df = pd.DataFrame(cursor.fetchall())
print(df)
print("\nWeakest subject:", df.iloc[0]["subject"])

cursor.close()
con.close()