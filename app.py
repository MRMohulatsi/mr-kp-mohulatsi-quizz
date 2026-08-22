import csv
import json
import os
from datetime import datetime
import streamlit as st

# Custom Page Configuration
st.set_page_config(
    page_title="MR KP Mohulatsi Quizz", page_icon="🧬", layout="centered"
)

TOPICS_DIR = "topics"
SCORES_FILE = "scores.csv"


def init_scores_file():
    if not os.path.exists(SCORES_FILE):
        with open(SCORES_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "User", "Topic", "Score", "Total"])


def get_available_topics():
    if not os.path.exists(TOPICS_DIR):
        os.makedirs(TOPICS_DIR)
        return {}
    files = [f for f in os.listdir(TOPICS_DIR) if f.endswith(".json")]
    return {
        f.replace(".json", "").replace("_", " ").title(): os.path.join(
            TOPICS_DIR, f
        )
        for f in files
    }


def save_score(user_name, topic, score, total):
    init_scores_file()
    with open(SCORES_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                user_name,
                topic,
                score,
                total,
            ]
        )


topics = get_available_topics()

# Custom Header
st.title("🧬 MR KP Mohulatsi Quizz")

# Sidebar
st.sidebar.title("🎮 Quiz Options")
user_name = st.sidebar.text_input("Enter Student Name:", value="Student")

if topics:
    selected_topic_name = st.sidebar.selectbox(
        "Choose Topic:", list(topics.keys())
    )
    topic_path = topics[selected_topic_name]
else:
    st.error(
        "No question files found! Please add a .json file into the 'topics' folder."
    )
    st.stop()

# Track active topic state
if (
    "active_topic" not in st.session_state
    or st.session_state.active_topic != selected_topic_name
):
    st.session_state.active_topic = selected_topic_name
    st.session_state.current_index = 0
    st.session_state.score = 0
    st.session_state.quiz_over = False
    st.session_state.answered = False
    st.session_state.selected_option = None

# Load question data
with open(topic_path, "r") as f:
    questions = json.load(f)

st.subheader(f"Topic: {selected_topic_name}")

if not st.session_state.quiz_over:
    current_q = questions[st.session_state.current_index]

    st.progress(st.session_state.current_index / len(questions))
    st.write(f"**Question {st.session_state.current_index + 1} of {len(questions)}**")
    st.markdown(f"### {current_q['question']}")

    with st.form(key=f"q_form_{st.session_state.current_index}"):
        user_choice = st.radio(
            "Select your answer:",
            current_q["options"],
            index=None,
            disabled=st.session_state.answered,
        )
        submit = st.form_submit_button(
            "Submit Answer", disabled=st.session_state.answered
        )

    if submit and user_choice:
        st.session_state.answered = True
        st.session_state.selected_option = user_choice
        if user_choice == current_q["answer"]:
            st.session_state.score += 1

    if st.session_state.answered:
        if st.session_state.selected_option == current_q["answer"]:
            st.success("✨ Correct!")
        else:
            st.error(
                f"❌ Incorrect. Correct answer: **{current_q['answer']}**"
            )
        st.info(f"**Explanation:** {current_q['explanation']}")

        if st.button("Next Question ➡️"):
            st.session_state.answered = False
            st.session_state.selected_option = None
            if st.session_state.current_index + 1 < len(questions):
                st.session_state.current_index += 1
            else:
                st.session_state.quiz_over = True
                save_score(
                    user_name,
                    selected_topic_name,
                    st.session_state.score,
                    len(questions),
                )
            st.rerun()

else:
    st.balloons()
    st.success("🎉 Quiz Completed!")
    st.metric(
        "Final Score", f"{st.session_state.score} / {len(questions)}"
    )

    if st.button("Restart Quiz 🔄"):
        st.session_state.current_index = 0
        st.session_state.score = 0
        st.session_state.quiz_over = False
        st.session_state.answered = False
        st.session_state.selected_option = None
        st.rerun()

# Scoreboard Section
st.markdown("---")
st.header("📊 Student Score History")
if os.path.exists(SCORES_FILE):
    import pandas as pd

    df = pd.read_csv(SCORES_FILE)
    if not df.empty:
        st.dataframe(df.sort_values(by="Date", ascending=False), use_container_width=True)
    else:
        st.write("No scores recorded yet.")
else:
    st.write("No scores recorded yet.")