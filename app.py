import json
import os
import streamlit as st

st.set_page_config(page_title="Grade 11 Life Sciences Quiz", page_icon="🧬")

st.title("🧬 Grade 11 Life Sciences Quiz")

# Initialize Session State Variables
if "current_index" not in st.session_state:
    st.session_state.current_index = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "answered" not in st.session_state:
    st.session_state.answered = False

# Load Questions
topic_file = "topics/gaseous_exchange_grade11.json"

if os.path.exists(topic_file):
    with open(topic_file, "r") as f:
        questions = json.load(f)

    total_questions = len(questions)

    # Sidebar Scoreboard
    st.sidebar.header("📊 Scoreboard")
    st.sidebar.write(f"**Score:** {st.session_state.score} / {total_questions}")
    st.sidebar.write(
        f"**Progress:** Question {st.session_state.current_index + 1} of {total_questions}"
    )

    if st.session_state.current_index < total_questions:
        q = questions[st.session_state.current_index]

        st.subheader(
            f"Question {st.session_state.current_index + 1} of {total_questions}"
        )
        st.write(q["question"])

        user_choice = st.radio(
            "Select your answer:", q["options"], key=st.session_state.current_index
        )

        if not st.session_state.answered:
            if st.button("Submit Answer"):
                st.session_state.answered = True
                if user_choice == q["answer"]:
                    st.session_state.score += 1
                    st.success("✅ Correct!")
                else:
                    st.error(f"❌ Incorrect. Correct answer: **{q['answer']}**")

                st.info(f"**Explanation:** {q['explanation']}")
                st.rerun()
        else:
            if user_choice == q["answer"]:
                st.success("✅ Correct!")
            else:
                st.error(f"❌ Incorrect. Correct answer: **{q['answer']}**")

            st.info(f"**Explanation:** {q['explanation']}")

            if st.button("Next Question ➔"):
                st.session_state.current_index += 1
                st.session_state.answered = False
                st.rerun()
    else:
        # Quiz Completion Screen
        st.balloons()
        st.title("🎉 Quiz Completed!")
        final_score = st.session_state.score
        percentage = round((final_score / total_questions) * 100, 1)

        st.metric(
            label="Final Score",
            value=f"{final_score} / {total_questions}",
            delta=f"{percentage}%",
        )

        if percentage >= 75:
            st.success("Outstanding performance! Outstanding grasp of the subject.")
        elif percentage >= 50:
            st.warning("Good job! Keep reviewing to push for a top mark.")
        else:
            st.error("Keep practicing! Go back over your notes and try again.")

        if st.button("Restart Quiz"):
            st.session_state.current_index = 0
            st.session_state.score = 0
            st.session_state.answered = False
            st.rerun()
else:
    st.error("Question dataset not found. Check repository folder structure.")
