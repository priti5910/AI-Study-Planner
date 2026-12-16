# AI Study Planner

A web app that tracks test scores, finds weak topics and creates a weekly
study plan. Built as a fresher data analytics project.

**Tools:** Python, MySQL, pandas, Plotly, Streamlit, Gemini API

## Screenshots

### Dashboard
![Dashboard](app%20screenshot1.png)

### Weak topics and subject filter
![Weak topics and subject filter](app%20screenshot%202.png)

### Weekly plan and new score form
![Weekly plan and new score form](app%20screenshot3.png)

## What it does
- Stores test scores in a **MySQL** database
- Shows a dashboard: tests taken, overall average, weakest subject and a chart of average marks by subject
- Lists topics scoring below 60% and lets you filter tests by subject
- Has a form to add new test scores, which are saved to MySQL
- Splits your weekly study hours between weak topics, giving more time to the biggest gaps
- Uses **AI (Gemini)** to turn those hours into a 7-day study plan

## How it works
1. `pandas` reads the `study_records` table from MySQL and calculates percentages and subject averages.
2. For each topic, only the **latest** test is used. Topics below 60% are marked as weak.
3. Python splits the available hours in proportion to each topic's gap from 100%.
4. Only these calculated results are sent to the AI, which writes the plan. The AI does not do any calculations, so it cannot change the numbers.

## Files
| File | Purpose |
|---|---|
| `study_records.sql` | Creates the database and table and adds sample data. Run once. |
| `test_connection.py` | Small script to check that Python can connect to MySQL |
| `app.py` | The Streamlit app |
| `requirements.txt` | Python libraries needed |

## How to run
1. Install **Python 3.10+**, **MySQL** and **MySQL Workbench**.
2. In MySQL Workbench, run `study_records.sql` **once**. It creates the `study_planner` database.
3. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
4. (Optional) Check the connection:
   ```
   python test_connection.py
   ```
5. Start the app:
   ```
   streamlit run app.py
   ```
6. In the sidebar, enter your **MySQL password** and your **Gemini API key**
   (free key from https://aistudio.google.com/apikey).

The app assumes MySQL runs on `localhost` with the user `root`. Change these in
`app.py` if yours are different.

## Database table
`study_records(id, test_date, subject, topic, score, max_marks, study_hours)`

## Notes
- The sample data is made up. Replace it with your own test scores.
- Passwords and the API key are typed in the app and are never saved in any file.
- Gemini model names change over time. If the AI call fails with a 404 error,
  update the model name in `app.py`.

## Future improvements
- Power BI dashboard connected to the same MySQL database
- Charts showing progress over time for each topic
- Login for more than one student
