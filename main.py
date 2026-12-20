
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="Muscle Cafe | Fitness Studio",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #090D12;
    color: #F5F7FA;
}

[data-testid="stSidebar"] {
    display: none;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding: 1.5rem 5% 4rem 5%;
    max-width: 1500px;
}

#MainMenu, footer {
    visibility: hidden;
}

.brand {
    font-size: 30px;
    font-weight: 900;
    letter-spacing: -1.5px;
    color: #B5F23D;
}

.brand span {
    color: white;
}

.tagline {
    color: #89939F;
    font-size: 12px;
    letter-spacing: 3px;
}

.hero {
    background: linear-gradient(120deg, #18251A, #10202A, #10151E);
    border: 1px solid #344536;
    border-radius: 25px;
    padding: 38px;
    margin: 25px 0;
    position: relative;
}

.hero h1 {
    font-size: clamp(30px, 5vw, 48px);
    font-weight: 900;
    margin-bottom: 8px;
    color: white;
}

.hero h1 span {
    color: #B5F23D;
}

.hero p {
    color: #A9B4BE;
    font-size: 15px;
}

.section-title {
    font-size: 24px;
    font-weight: 800;
    color: white;
    margin: 30px 0 15px;
}

.metric-card {
    background: linear-gradient(145deg, #19232D, #111820);
    border: 1px solid #2B3743;
    padding: 23px;
    border-radius: 19px;
    min-height: 140px;
    transition: all .3s ease;
}

.metric-card:hover {
    transform: translateY(-5px);
    border-color: #B5F23D;
    box-shadow: 0 10px 35px #B5F23112;
}

.metric-label {
    color: #98A5B2;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    font-size: 32px;
    font-weight: 900;
    margin-top: 12px;
    color: #B5F23D;
}

.metric-sub {
    font-size: 12px;
    color: #89939F;
    margin-top: 5px;
}

.panel {
    background: #141D26;
    border: 1px solid #293744;
    padding: 23px;
    border-radius: 20px;
    margin-bottom: 18px;
}

.stButton > button {
    background: #B5F23D;
    color: #10150C;
    border: none;
    border-radius: 12px;
    font-weight: 800;
    padding: 12px 20px;
    transition: .25s ease;
}

.stButton > button:hover {
    background: #D0FF70;
    color: #10150C;
    transform: translateY(-2px);
}

.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background: #19232D !important;
    color: white !important;
    border-radius: 10px !important;
    border-color: #344454 !important;
}

div[data-testid="stMetric"] {
    background: #19232D;
    border: 1px solid #344454;
    padding: 15px;
    border-radius: 14px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background: #141D26;
    padding: 10px;
    border-radius: 15px;
}

.stTabs [data-baseweb="tab"] {
    color: #B8C2CD;
    border-radius: 10px;
}

.stTabs [aria-selected="true"] {
    background: #B5F23D !important;
    color: #10150C !important;
}

hr {
    border-color: #293744;
}

div[data-testid="stProgressBar"] > div > div {
    background-color: #B5F23D;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "workouts" not in st.session_state:
    st.session_state.workouts = []

if "meals" not in st.session_state:
    st.session_state.meals = []

if "weight" not in st.session_state:
    st.session_state.weight = 70.0

if "goal" not in st.session_state:
    st.session_state.goal = 65.0


# ---------------- HEADER ----------------

header1, header2 = st.columns([3, 2])

with header1:
    st.markdown("""
    <div class="brand">MUSCLE<span> CAFE.</span></div>
    <div class="tagline">TRAIN HARD. LIVE STRONG.</div>
    """, unsafe_allow_html=True)

with header2:
    st.markdown(
        f"<div style='text-align:right;color:#B5F23D;padding-top:15px;'>"
        f"● YOUR FITNESS JOURNEY &nbsp; | &nbsp; {date.today().strftime('%d %b %Y')}</div>",
        unsafe_allow_html=True
    )

st.markdown("---")


# ---------------- TOP NAVIGATION ----------------

pages = [
    "🏠 Home",
    "👤 Profile",
    "🏋️ Workouts",
    "📅 Weekly Plan",
    "🥗 Nutrition",
    "📊 Progress"
]

if "page" not in st.session_state:
    st.session_state.page = "🏠 Home"

selected = st.radio(
    "Navigation",
    pages,
    horizontal=True,
    key="navigation",
    label_visibility="collapsed"
)

st.session_state.page = selected


# ---------------- HELPER ----------------

def metric_card(label, value, subtitle):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def title(text):
    st.markdown(
        f'<div class="section-title">{text}</div>',
        unsafe_allow_html=True
    )


# ---------------- HOME ----------------

if selected == "🏠 Home":

    st.markdown("""
    <div class="hero">
        <div style="color:#B5F23D;font-weight:800;letter-spacing:3px;">
            YOUR PERSONAL FITNESS SPACE
        </div>
        <h1>BUILD YOUR <span>STRONGER</span><br>SELF.</h1>
        <p>Every rep counts. Every meal matters. Every day is a new opportunity.</p>
    </div>
    """, unsafe_allow_html=True)

    title("YOUR DAILY OVERVIEW")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("CURRENT WEIGHT", f"{st.session_state.weight} kg", "Your latest entry")

    with c2:
        metric_card("WORKOUTS", str(len(st.session_state.workouts)), "Sessions logged")

    with c3:
        metric_card("MEALS TRACKED", str(len(st.session_state.meals)), "Meals recorded")

    with c4:
        metric_card("FITNESS GOAL", f"{st.session_state.goal} kg", "Target weight")

    title("YOUR FITNESS PROGRESS")

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Weekly Activity")

        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

        activity = [2, 3, 1, 4, 2, 5, 3]

        fig = px.bar(
            x=days,
            y=activity,
            labels={"x": "Day", "y": "Workout intensity"},
        )

        fig.update_traces(marker_color="#B5F23D", marker_line_width=0)
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#141D26",
            plot_bgcolor="#141D26",
            height=280,
            margin=dict(l=10, r=10, t=20, b=10),
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Fitness Goal Completion")

        progress = min(
            len(st.session_state.workouts) / 5,
            1.0
        )

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=progress * 100,
            number={"suffix": "%"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#B5F23D"},
                "bgcolor": "#263442",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 50], "color": "#263442"},
                    {"range": [50, 100], "color": "#344536"}
                ]
            }
        ))

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#141D26",
            height=280,
            margin=dict(l=25, r=25, t=30, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    title("QUICK ACTIONS")

    a, b, c = st.columns(3)

    with a:
        if st.button("＋ Log Workout", use_container_width=True):
            st.session_state.page = "🏋️ Workouts"
            st.rerun()

    with b:
        if st.button("＋ Add Meal", use_container_width=True):
            st.session_state.page = "🥗 Nutrition"
            st.rerun()

    with c:
        if st.button("＋ Update Progress", use_container_width=True):
            st.session_state.page = "📊 Progress"
            st.rerun()


# ---------------- PROFILE ----------------

elif selected == "👤 Profile":

    title("YOUR PERSONAL PROFILE")

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    name = st.text_input("Full Name")
    age = st.number_input("Age", 15, 100, 22)
    height = st.number_input("Height (cm)", 100, 230, 170)
    weight = st.number_input(
        "Current Weight (kg)",
        30.0,
        250.0,
        float(st.session_state.weight)
    )

    goal = st.selectbox(
        "Fitness Goal",
        ["Weight Loss", "Muscle Gain", "Maintain Fitness", "Strength"]
    )

    if st.button("SAVE PROFILE"):
        st.session_state.weight = weight
        st.success("Profile updated successfully!")

    st.markdown('</div>', unsafe_allow_html=True)

    if height > 0:
        bmi = weight / ((height / 100) ** 2)
        st.metric("Your BMI", f"{bmi:.1f}")


# ---------------- WORKOUTS ----------------

elif selected == "🏋️ Workouts":

    title("WORKOUT STUDIO")

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    exercise = st.selectbox(
        "Choose Exercise",
        [
            "Bench Press",
            "Squats",
            "Deadlift",
            "Shoulder Press",
            "Pull Ups",
            "Push Ups",
            "Bicep Curls",
            "Running",
            "Cycling",
            "Plank"
        ]
    )

    sets = st.number_input("Number of Sets", 1, 20, 3)
    reps = st.number_input("Repetitions", 1, 100, 12)
    duration = st.number_input("Duration (minutes)", 1, 300, 30)

    if st.button("SAVE WORKOUT"):
        st.session_state.workouts.append({
            "exercise": exercise,
            "sets": sets,
            "reps": reps,
            "duration": duration,
            "date": str(date.today())
        })

        st.success("Workout successfully recorded!")

    st.markdown('</div>', unsafe_allow_html=True)

    title("WORKOUT HISTORY")

    if st.session_state.workouts:
        st.dataframe(
            pd.DataFrame(st.session_state.workouts),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No workouts recorded yet. Start your first session!")


# ---------------- WEEKLY PLAN ----------------

elif selected == "📅 Weekly Plan":

    title("YOUR WEEKLY TRAINING PLAN")

    schedule = {
        "Monday": "Chest + Triceps",
        "Tuesday": "Back + Biceps",
        "Wednesday": "Leg Day",
        "Thursday": "Shoulders + Abs",
        "Friday": "Full Body",
        "Saturday": "Cardio",
        "Sunday": "Rest & Recovery"
    }

    for day, workout in schedule.items():
        st.markdown(f"""
        <div class="metric-card" style="margin-bottom:12px;min-height:75px;">
            <div style="display:flex;justify-content:space-between;gap:10px;">
                <b>{day}</b>
                <span style="color:#B5F23D;">{workout}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ---------------- NUTRITION ----------------

elif selected == "🥗 Nutrition":

    title("NUTRITION STUDIO")

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    food = st.text_input("Food / Meal Name")
    calories = st.number_input("Calories (kcal)", 0, 5000, 300)
    protein = st.number_input("Protein (g)", 0, 300, 25)
    carbs = st.number_input("Carbohydrates (g)", 0, 500, 30)
    fats = st.number_input("Fats (g)", 0, 200, 10)

    if st.button("ADD MEAL"):
        st.session_state.meals.append({
            "food": food,
            "calories": calories,
            "protein": protein,
            "carbs": carbs,
            "fats": fats,
            "date": str(date.today())
        })

        st.success("Meal added successfully!")

    st.markdown('</div>', unsafe_allow_html=True)

    title("DAILY NUTRITION SUMMARY")

    total_calories = sum(m["calories"] for m in st.session_state.meals)
    total_protein = sum(m["protein"] for m in st.session_state.meals)
    total_carbs = sum(m["carbs"] for m in st.session_state.meals)
    total_fats = sum(m["fats"] for m in st.session_state.meals)

    x1, x2, x3, x4 = st.columns(4)

    with x1:
        metric_card("CALORIES", total_calories, "kcal")
    with x2:
        metric_card("PROTEIN", f"{total_protein}g", "Daily total")
    with x3:
        metric_card("CARBS", f"{total_carbs}g", "Daily total")
    with x4:
        metric_card("FATS", f"{total_fats}g", "Daily total")

    if st.session_state.meals:
        st.dataframe(
            pd.DataFrame(st.session_state.meals),
            use_container_width=True,
            hide_index=True
        )


# ---------------- PROGRESS ----------------

elif selected == "📊 Progress":

    title("YOUR FITNESS JOURNEY")

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    new_weight = st.number_input(
        "Enter Current Weight (kg)",
        min_value=30.0,
        max_value=250.0,
        value=float(st.session_state.weight)
    )

    target = st.number_input(
        "Target Weight (kg)",
        min_value=30.0,
        max_value=250.0,
        value=float(st.session_state.goal)
    )

    if st.button("UPDATE PROGRESS"):
        st.session_state.weight = new_weight
        st.session_state.goal = target
        st.success("Progress updated!")

    st.markdown('</div>', unsafe_allow_html=True)

    st.metric("Current Weight", f"{st.session_state.weight} kg")
    st.metric("Target Weight", f"{st.session_state.goal} kg")

    difference = abs(
        st.session_state.weight - st.session_state.goal
    )

    st.info(f"Difference between current and target weight: {difference:.1f} kg")

    st.progress(
        min(
            1.0,
            max(
                0.0,
                1 - difference / max(st.session_state.weight, 1)
            )
        )
    )

    st.caption("Progress indicator is based on distance from your target, not a medical assessment.")


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:25px;color:#788693;">
    <div style="font-size:22px;font-weight:900;color:#B5F23D;">
        MUSCLE CAFE.
    </div>
    TRAIN HARD. LIVE STRONG.<br><br>
    © 2026 Muscle Cafe | Your Fitness Journey Starts Here.
</div>
""", unsafe_allow_html=True)
