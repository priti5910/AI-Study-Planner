import mysql.connector
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="AI Study Planner", page_icon="📚")
st.title("📚 AI Study Planner")

# Ask for the password in the sidebar (it is never saved in the file)
password = st.sidebar.text_input("MySQL password", type="password")
if not password:
    st.info("Enter your MySQL password in the sidebar to begin.")
    st.stop()


def load_data():
    con = mysql.connector.connect(
        host="localhost", user="root", password=password,
        database="study_planner", use_pure=True,
    )
    df = pd.read_sql("SELECT * FROM study_records", con)
    con.close()
    return df


try:
    df = load_data()
except mysql.connector.Error as error:
    st.error(f"Could not connect: {error}")
    st.stop()

df["percent"] = (df["score"] * 100 / df["max_marks"]).round(1)

# Summary numbers
by_subject = (
    df.groupby("subject")
    .agg(score=("score", "sum"), max_marks=("max_marks", "sum"), hours=("study_hours", "sum"))
    .reset_index()
)
by_subject["avg_percent"] = (by_subject.score * 100 / by_subject.max_marks).round(1)
by_subject = by_subject.sort_values("avg_percent")

col1, col2, col3 = st.columns(3)
col1.metric("Tests taken", len(df))
col2.metric("Overall average", f"{df.score.sum() * 100 / df.max_marks.sum():.1f}%")
col3.metric("Weakest subject", by_subject.iloc[0]["subject"])

# Chart: average by subject
st.subheader("Average marks by subject")
fig = px.bar(by_subject, x="subject", y="avg_percent", text="avg_percent",
             labels={"avg_percent": "Average %", "subject": "Subject"})
st.plotly_chart(fig)

# Topics that need revision
st.subheader("Topics to revise (below 60%)")
weak = df[df.percent < 60].sort_values("percent")[["subject", "topic", "percent", "study_hours"]]
st.dataframe(weak, hide_index=True)

# Filter by subject
st.subheader("Look at one subject")
choice = st.selectbox("Choose a subject", sorted(df.subject.unique()))
st.dataframe(df[df.subject == choice][["test_date", "topic", "score", "max_marks", "percent"]],
             hide_index=True)


# ---------- Step 4: AI study plan ----------
st.header("🤖 Make my weekly plan")
hours = st.slider("Study hours available this week", 5, 40, 15)
api_key = st.sidebar.text_input("Gemini API key", type="password")

# Use only the latest test of each topic
latest = df.sort_values("test_date").groupby(["subject", "topic"]).tail(1)
needs = latest[latest.percent < 60].copy()

if needs.empty:
    st.success("All topics are above 60%. Great work!")
else:
    # Python decides the hours: a bigger gap from 100% gets more time
    gap = 100 - needs.percent
    needs["plan_hours"] = (gap / gap.sum() * hours).round(1)
    table = needs.sort_values("plan_hours", ascending=False)[
        ["subject", "topic", "percent", "plan_hours"]
    ]

    if st.button("Make my plan"):
        st.subheader("Hours per topic (calculated by Python)")
        st.dataframe(table, hide_index=True)

        if not api_key:
            st.info("Add your Gemini API key in the sidebar to get the written plan.")
        else:
            prompt = (
                f"I am a fresher preparing for data analyst interviews. I have {hours} "
                "study hours this week. Here are my weak topics, with my latest score "
                "and the hours I should give each:\n"
                f"{table.to_string(index=False)}\n\n"
                "Write a simple 7-day study plan using exactly these hours. "
                "Give one short practice task for each topic. Do not change the numbers."
            )
            try:
                from google import genai

                client = genai.Client(api_key=api_key)
                reply = client.models.generate_content(
                    model="gemini-3.5-flash-lite", contents=prompt
                )
                st.subheader("Your weekly plan")
                st.markdown(reply.text)
            except Exception as error:
                st.error(f"The AI call failed: {error}")

# ---------- Add a new test score ----------
def add_record(test_date, subject, topic, score, max_marks, study_hours):
    con = mysql.connector.connect(
        host="localhost", user="root", password=password,
        database="study_planner", use_pure=True,
    )
    cursor = con.cursor()
    cursor.execute(
        "INSERT INTO study_records "
        "(test_date, subject, topic, score, max_marks, study_hours) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (test_date, subject, topic, score, max_marks, study_hours),
    )
    con.commit()  # saves the new row
    cursor.close()
    con.close()


st.header("➕ Add a new test score")
if st.session_state.pop("saved", False):
    st.success("Saved! The charts and plan above now include your new score.")

with st.form("add_score", clear_on_submit=True):
    c1, c2 = st.columns(2)
    test_date = c1.date_input("Test date")
    subject = c2.selectbox("Subject", sorted(df.subject.unique()))
    topic = c1.text_input("Topic (use the same spelling as before for a retest)")
    study_hours = c2.number_input("Study hours on this topic", min_value=0.0, max_value=50.0, step=0.5)
    max_marks = c1.number_input("Maximum marks", min_value=1, value=50)
    score = c2.number_input("Your score", min_value=0, value=0)
    submitted = st.form_submit_button("Save score")

if submitted:
    if not topic.strip():
        st.warning("Please enter a topic.")
    elif score > max_marks:
        st.error("Score cannot be more than the maximum marks.")
    else:
        try:
            add_record(test_date, subject, topic.strip(), int(score), int(max_marks), float(study_hours))
            st.session_state["saved"] = True
            st.rerun()
        except mysql.connector.Error as error:
            st.error(f"Could not save: {error}")