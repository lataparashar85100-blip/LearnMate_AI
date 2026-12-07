from pdf_report import create_quiz_report
from progress_tracker import save_progress, get_progress
from ai_chatbot import ask_ai
from ai_generator import generate_questions
from ml_model import predict_level
import streamlit as st
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from questions import questions

st.set_page_config(
    page_title="LearnMate AI",
    page_icon="🎓",
    layout="wide"
)

# -------------------------------
# AI QUESTION MATCHING
# -------------------------------

def find_questions(topic):

    documents = [
        q["topic"] + " " + q["question"]
        for q in questions
    ]

    vectorizer = TfidfVectorizer()

    matrix = vectorizer.fit_transform(
        documents + [topic]
    )

    similarity = cosine_similarity(
        matrix[-1],
        matrix[:-1]
    )[0]

    ranked = sorted(
        enumerate(similarity),
        key=lambda x: x[1],
        reverse=True
    )

    matched = [
        questions[i]
        for i, score in ranked
        if score > 0
    ]

    return matched[:5]

# -------------------------------
# APPLICATION INTERFACE
# -------------------------------

st.title("🎓 LearnMate AI")
st.subheader("Your Personal Smart Learning Assistant")

st.write(
    "Learn smarter with Artificial Intelligence "
    "and personalised practice."
)

st.divider()

if "history" not in st.session_state:
    st.session_state.history = []

name = st.text_input("Enter Student Name")

topic = st.text_input(
    "Enter a topic to practise",
    placeholder="Example: Python, NLP, Computer Vision"
)

if st.button("Find My Questions"):

    if not name or not topic:
        st.warning("Please enter your name and topic.")

    else:
        st.session_state.student = name

        try:
            with st.spinner("Gemini AI is generating your quiz..."):

                matched = generate_questions(
                    "Computer Science",
                    topic,
                    "Intermediate",
                    10
                )

            st.session_state.quiz = matched
            st.session_state.show_quiz = True
            st.session_state.pop("result", None)

            st.success(
                f"{len(matched)} fresh AI questions generated!"
            )

        except Exception as e:
            st.error(f"Question generation failed: {e}")


# -------------------------------
# QUIZ MODULE
# -------------------------------

if st.session_state.get("show_quiz", False):

    quiz = st.session_state.quiz

    st.divider()
    st.header("📝 Your Practice Quiz")

    with st.form("quiz_form"):

        responses = []

        for i, q in enumerate(quiz):

            st.write(f"**Q{i+1}. {q['question']}**")

            answer = st.radio(
                "Select your answer:",
                q["options"],
                index=None,
                key=f"answer_{i}"
            )

            responses.append(answer)

        submitted = st.form_submit_button(
            "Submit Quiz"
        )

    if submitted:

        score = 0
        feedback = []

        for i, q in enumerate(quiz):

            selected = responses[i]
            correct = selected == q["answer"]

            if correct:
                score += 1

            feedback.append({
                "Question": q["question"],
                "Your Answer": selected or "Not attempted",
                "Correct Answer": q["answer"],
                "Result": "Correct" if correct else "Incorrect",
                "Explanation": q["explanation"]
            })

        percentage = round(
            (score / len(quiz)) * 100, 2
        )

        st.session_state.result = {
            "name": st.session_state.student,
            "topic": topic,
            "score": score,
            "total": len(quiz),
            "percentage": percentage,
            "feedback": feedback
        }

        st.session_state.history.append({
            "Student": st.session_state.student,
            "Topic": topic,
            "Score": score,
            "Total": len(quiz),
            "Percentage": percentage
        })

        save_progress(
            st.session_state.student,
            topic,
            score,
            len(quiz),
            percentage
        )
        


# -------------------------------
# RESULTS AND RECOMMENDATIONS
# -------------------------------

if st.session_state.get("result"):

    result = st.session_state.result

    st.divider()
    st.header("📊 Your Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric("Score", f"{result['score']}/{result['total']}")
    col2.metric("Percentage", f"{result['percentage']}%")

    if result["percentage"] >= 80:
        recommendation = "Excellent! Try advanced questions."
    elif result["percentage"] >= 50:
        recommendation = "Good effort! Revise the incorrect answers."
    else:
        recommendation = "Revise the topic and practise again."

    col3.metric(
        "Learning Level",
        "Strong" if result["percentage"] >= 80
        else "Developing" if result["percentage"] >= 50
        else "Needs Practice"
    )

    st.info("💡 " + recommendation)

    st.subheader("Answer Analysis")

    df = pd.DataFrame(result["feedback"])

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

# -------------------------------
# PERFORMANCE DASHBOARD
# -------------------------------

st.divider()
st.header("📈 Learning Dashboard")

if st.session_state.history:

    history_df = pd.DataFrame(
        st.session_state.history
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    st.bar_chart(
        history_df.set_index("Topic")["Percentage"]
    )

else:
    st.write(
        "Your performance data will appear here "
        "after completing a quiz."
    )

st.divider()

st.caption(
    "LearnMate AI | A Python and Machine Learning Project"
)
# -------------------------------
# MACHINE LEARNING PREDICTION
# -------------------------------

st.divider()

st.header("🧠 AI Learning Level Predictor")

st.write(
    "Enter student practice details to predict "
    "their learning category using Machine Learning."
)

col1, col2, col3 = st.columns(3)

with col1:
    attempts = st.number_input(
        "Number of Attempts",
        min_value=1,
        max_value=20,
        value=5
    )

with col2:
    score = st.slider(
        "Average Quiz Score",
        min_value=0,
        max_value=100,
        value=85
    )

with col3:
    hours = st.number_input(
        "Practice Hours",
        min_value=0,
        max_value=20,
        value=7
    )

if st.button("Predict Learning Level"):

    result = predict_level(
        attempts,
        score,
        hours
    )

    st.success(
        f"Predicted Learning Level: {result}"
    )

    if result == "Advanced":
        st.info("Try challenging application-based questions.")

    elif result == "Intermediate":
        st.info("Practise more conceptual and competency-based questions.")

    else:
        st.info("Start with fundamental concepts and guided practice.")
# -------------------------------
# AI QUESTION GENERATOR
# -------------------------------

st.divider()

st.header("✨ AI Question Generator")

st.write(
    "Generate personalised practice questions "
    "based on your subject and topic."
)

subject = st.selectbox(
    "Select Subject",
    [
        "Python",
        "Artificial Intelligence",
        "Computer Science"
    ]
)

topic_input = st.text_input(
    "Enter Topic",
    placeholder="Example: Loops, NLP, Machine Learning"
)

difficulty = st.selectbox(
    "Select Difficulty",
    ["Beginner", "Intermediate", "Advanced"]
)

num_questions = st.selectbox(
    "Number of Questions",
    [5, 10, 15, 20]
)

if st.button("Generate Questions"):

    if topic_input.strip():

        try:
            with st.spinner("Gemini AI is preparing your question bank..."):

                generated = generate_questions(
                    subject,
                    topic_input,
                    difficulty,
                    num_questions
                )

            st.session_state.generated_questions = generated

            st.success(
                f"{len(generated)} questions generated successfully!"
            )

        except Exception as e:
            st.error(str(e))

    else:
        st.warning("Please enter a topic.")


if st.session_state.get("generated_questions"):

    st.subheader("Your AI-Generated Question Bank")

    for i, q in enumerate(
        st.session_state.generated_questions, 1
    ):

        st.write(f"**Q{i}. {q['question']}**")

        for option in q["options"]:
            st.write(f"- {option}")

        with st.expander("View Answer and Explanation"):
            st.success(f"Correct Answer: {q['answer']}")
            st.write(q["explanation"])

        st.divider()

    if st.button("Start AI-Generated Quiz"):

        st.session_state.ai_quiz = (
            st.session_state.generated_questions
        )

        st.session_state.ai_quiz_started = True
        st.session_state.pop("ai_quiz_result", None)


if st.session_state.get("ai_quiz_started", False):

    st.divider()
    st.header("📝 Attempt Your AI-Generated Quiz")

    ai_quiz = st.session_state.ai_quiz

    with st.form("ai_quiz_form"):

        ai_responses = []

        for i, q in enumerate(ai_quiz):

            st.write(f"**Q{i+1}. {q['question']}**")

            answer = st.radio(
                "Select your answer:",
                q["options"],
                index=None,
                key=f"ai_answer_{i}"
            )

            ai_responses.append(answer)

        ai_submitted = st.form_submit_button(
            "Submit AI Quiz"
        )

    if ai_submitted:

        score = 0
        feedback = []

        for i, q in enumerate(ai_quiz):

            selected = ai_responses[i]
            correct = selected == q["answer"]

            if correct:
                score += 1

            feedback.append({
                "Question": q["question"],
                "Your Answer": selected or "Not attempted",
                "Correct Answer": q["answer"],
                "Result": "Correct" if correct else "Incorrect",
                "Explanation": q["explanation"]
            })

        percentage = round(
            (score / len(ai_quiz)) * 100, 2
        )

        st.session_state.ai_quiz_result = {
            "score": score,
            "total": len(ai_quiz),
            "percentage": percentage,
            "feedback": feedback
        }

        save_progress(
            st.session_state.student,
            topic_input,
            score,
            len(ai_quiz),
            percentage
        )


if st.session_state.get("ai_quiz_result"):

    result = st.session_state.ai_quiz_result

    st.divider()
    st.header("📊 AI Quiz Results")

    col1, col2 = st.columns(2)

    col1.metric(
        "Score",
        f"{result['score']}/{result['total']}"
    )

    col2.metric(
        "Percentage",
        f"{result['percentage']}%"
    )

    st.subheader("Answer Analysis")

    st.dataframe(
        pd.DataFrame(result["feedback"]),
        use_container_width=True,
        hide_index=True
    )
    st.divider()
    st.subheader("Download Performance Report")

    pdf_file = create_quiz_report(
        st.session_state.student,
        topic_input,
        result["score"],
        result["total"],
        result["percentage"],
        result["feedback"]
    )

    with open(pdf_file, "rb") as file:
        st.download_button(
            label="Download Quiz Report (PDF)",
            data=file,
            file_name="LearnMate_Quiz_Report.pdf",
            mime="application/pdf"
        )

# -------------------------------
# GEMINI AI STUDY ASSISTANT
# -------------------------------

st.divider()

st.header("🤖 LearnMate AI Study Assistant")

st.write(
    "Ask any Computer Science or Artificial Intelligence question."
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_question = st.chat_input(
    "Ask me something about Python, AI, NLP..."
)

if user_question:

    with st.spinner("AI is thinking..."):
        answer = ask_ai(user_question)

    st.session_state.chat_history.append({
        "question": user_question,
        "answer": answer
    })

for chat in st.session_state.chat_history:

    with st.chat_message("user"):
        st.write(chat["question"])

    with st.chat_message("assistant"):
        st.write(chat["answer"])
# -------------------------------
# STUDENT PROGRESS TRACKER
# -------------------------------

st.divider()

st.header("📚 Student Progress Tracker")

progress_df = get_progress()

if not progress_df.empty:

    st.subheader("All Student Records")

    st.dataframe(
        progress_df,
        use_container_width=True,
        hide_index=True
    )

    student_name = st.selectbox(
        "Select Student",
        progress_df["Student"].unique()
    )

    student_data = progress_df[
        progress_df["Student"] == student_name
    ]

    st.subheader(f"Progress Report: {student_name}")

    st.metric(
        "Average Performance",
        f"{student_data['Percentage'].mean():.2f}%"
    )

    st.line_chart(
        student_data.reset_index(drop=True)["Percentage"]
    )

else:
    st.info("No student records available yet. Complete a quiz first.")