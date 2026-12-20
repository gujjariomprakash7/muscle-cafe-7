
import streamlit as st
import sqlite3
import hashlib
import secrets
import pandas as pd
import plotly.express as px
from datetime import date

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Muscle Cafe",
    page_icon="💪",
    layout="wide"
)

DB_NAME = "muscle_cafe.db"


# ---------------- DATABASE ----------------

def get_db():
    return sqlite3.connect(DB_NAME)


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                age INTEGER DEFAULT 18,
                height REAL DEFAULT 170,
                weight REAL DEFAULT 70,
                goal TEXT DEFAULT 'Build Muscle'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                workout_date TEXT,
                exercise TEXT,
                duration INTEGER,
                notes TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS meals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                meal_date TEXT,
                meal_name TEXT,
                calories INTEGER,
                protein REAL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS supplements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                supplement_name TEXT,
                notes TEXT,
                start_date TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS weight_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                record_date TEXT,
                weight REAL
            )
        """)


init_db()


# ---------------- PASSWORD HANDLING ----------------

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()


def register_user(name, email, password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        with get_db() as conn:
            conn.execute("""
                INSERT INTO users (name, email, password_hash, salt)
                VALUES (?, ?, ?, ?)
            """, (name, email.lower(), password_hash, salt))
        return True, "Account created successfully! Please log in."

    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."


def login_user(email, password):
    with get_db() as conn:
        user = conn.execute("""
            SELECT id, name, password_hash, salt
            FROM users
            WHERE email = ?
        """, (email.lower(),)).fetchone()

    if not user:
        return None

    user_id, name, saved_hash, salt = user
    entered_hash = hash_password(password, salt)

    if secrets.compare_digest(saved_hash, entered_hash):
        return {"id": user_id, "name": name}

    return None


# ---------------- DATABASE HELPERS ----------------

def get_user(user_id):
    with get_db() as conn:
        return conn.execute("""
            SELECT name, email, age, height, weight, goal
            FROM users WHERE id = ?
        """, (user_id,)).fetchone()


def get_records(query, user_id):
    with get_db() as conn:
        return pd.read_sql_query(query, conn, params=(user_id,))


# ---------------- SESSION ----------------

if "user" not in st.session_state:
    st.session_state.user = None


# ---------------- CUSTOM STYLE ----------------

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: #ffffff;
}
h1, h2, h3 {
    color: #b7f34a;
}
.stButton button {
    background-color: #b7f34a;
    color: #101827;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}
[data-testid="stMetric"] {
    background-color: #1c293a;
    padding: 18px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- LOGIN AND REGISTRATION ----------------

def authentication_page():
    st.title("💪 Muscle Cafe")
    st.subheader("Your personal fitness companion")
    st.write("Create an account or log in to manage your fitness journey.")

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        st.subheader("Welcome Back")

        with st.form("login_form"):
            email = st.text_input("Email address")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")

        if submitted:
            if not email or not password:
                st.error("Please enter your email and password.")
            else:
                user = login_user(email.strip(), password)

                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

    with register_tab:
        st.subheader("Create Your Account")

        with st.form("register_form"):
            name = st.text_input("Full name")
            email = st.text_input("Email address")
            password = st.text_input("Create password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create Account")

        if submitted:
            if not name.strip() or not email.strip() or not password:
                st.error("Please complete all fields.")
            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")
            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                success, message = register_user(
                    name.strip(), email.strip(), password
                )
                if success:
                    st.success(message)
                else:
                    st.error(message)


# ---------------- MAIN APPLICATION ----------------

def main_app():
    user_id = st.session_state.user["id"]
    profile = get_user(user_id)

    if not profile:
        st.error("Account not found. Please log in again.")
        st.session_state.user = None
        st.rerun()

    name, email, age, height, weight, goal = profile

    with st.sidebar:
        st.title("💪 Muscle Cafe")
        st.write(f"Welcome, **{name}**")

        page = st.radio(
            "Navigation",
            [
                "Home",
                "Profile",
                "Workouts",
                "Weekly Plan",
                "Nutrition",
                "Supplements",
                "Progress"
            ]
        )

        st.divider()
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.rerun()

    # ---------------- HOME ----------------

    if page == "Home":
        st.title(f"Welcome to Muscle Cafe, {name}!")
        st.write("Your personal fitness dashboard.")

        workout_count = get_records(
            "SELECT * FROM workouts WHERE user_id = ?", user_id
        )
        meal_count = get_records(
            "SELECT * FROM meals WHERE user_id = ?", user_id
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Current Weight", f"{weight} kg")
        col2.metric("Workouts Logged", len(workout_count))
        col3.metric("Meals Logged", len(meal_count))

        st.subheader("Your Fitness Goal")
        st.info(goal)

        if height and height > 0:
            bmi = weight / ((height / 100) ** 2)
            st.metric("BMI", f"{bmi:.1f}")

        st.subheader("Quick Guide")
        st.write("""
        - Record your workouts regularly.
        - Track meals and nutrition.
        - Update your weight to monitor progress.
        - Follow your weekly workout plan.
        """)

    # ---------------- PROFILE ----------------

    elif page == "Profile":
        st.title("👤 My Profile")
        st.write("Update your personal fitness information.")

        with st.form("profile_form"):
            new_name = st.text_input("Full name", value=name)
            new_age = st.number_input(
                "Age", min_value=13, max_value=100, value=int(age)
            )
            new_height = st.number_input(
                "Height (cm)", min_value=50.0, max_value=250.0,
                value=float(height)
            )
            new_weight = st.number_input(
                "Current weight (kg)", min_value=20.0, max_value=300.0,
                value=float(weight)
            )
            new_goal = st.selectbox(
                "Fitness goal",
                ["Build Muscle", "Lose Weight", "Stay Fit", "Improve Strength"],
                index=[
                    "Build Muscle", "Lose Weight", "Stay Fit",
                    "Improve Strength"
                ].index(goal) if goal in [
                    "Build Muscle", "Lose Weight", "Stay Fit",
                    "Improve Strength"
                ] else 0
            )

            save = st.form_submit_button("Save Profile")

        if save:
            with get_db() as conn:
                conn.execute("""
                    UPDATE users
                    SET name = ?, age = ?, height = ?, weight = ?, goal = ?
                    WHERE id = ?
                """, (
                    new_name, new_age, new_height, new_weight,
                    new_goal, user_id
                ))

            st.session_state.user["name"] = new_name
            st.success("Profile updated successfully!")
            st.rerun()

    # ---------------- WORKOUTS ----------------

    elif page == "Workouts":
        st.title("🏋️ Workout Tracker")

        with st.form("workout_form"):
            workout_date = st.date_input("Workout date", value=date.today())
            exercise = st.text_input("Exercise name")
            duration = st.number_input(
                "Duration (minutes)", min_value=1, max_value=600, value=30
            )
            notes = st.text_area("Notes")
            add_workout = st.form_submit_button("Add Workout")

        if add_workout:
            if not exercise.strip():
                st.error("Enter an exercise name.")
            else:
                with get_db() as conn:
                    conn.execute("""
                        INSERT INTO workouts
                        (user_id, workout_date, exercise, duration, notes)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        user_id, str(workout_date), exercise.strip(),
                        duration, notes
                    ))
                st.success("Workout added!")
                st.rerun()

        st.subheader("Workout History")
        workouts = get_records("""
            SELECT id, workout_date, exercise, duration, notes
            FROM workouts WHERE user_id = ?
            ORDER BY workout_date DESC
        """, user_id)

        if workouts.empty:
            st.info("No workouts recorded yet.")
        else:
            st.dataframe(workouts, use_container_width=True)

            workout_ids = workouts["id"].tolist()
            selected = st.selectbox("Select workout to delete", workout_ids)

            if st.button("Delete Selected Workout"):
                with get_db() as conn:
                    conn.execute("""
                        DELETE FROM workouts WHERE id = ? AND user_id = ?
                    """, (selected, user_id))
                st.success("Workout deleted.")
                st.rerun()

    # ---------------- WEEKLY PLAN ----------------

    elif page == "Weekly Plan":
        st.title("📅 Weekly Workout Plan")
        st.write("A sample weekly schedule. Adjust it to your own needs.")

        plan = {
            "Monday": "Chest and Triceps",
            "Tuesday": "Back and Biceps",
            "Wednesday": "Cardio and Core",
            "Thursday": "Shoulders",
            "Friday": "Legs",
            "Saturday": "Full Body / Light Cardio",
            "Sunday": "Rest and Recovery"
        }

        for day, activity in plan.items():
            st.markdown(f"**{day}** — {activity}")

    # ---------------- NUTRITION ----------------

    elif page == "Nutrition":
        st.title("🥗 Nutrition Tracker")

        with st.form("meal_form"):
            meal_date = st.date_input("Meal date", value=date.today())
            meal_name = st.text_input("Meal name")
            calories = st.number_input(
                "Calories (kcal)", min_value=0, max_value=10000, value=300
            )
            protein = st.number_input(
                "Protein (grams)", min_value=0.0, max_value=500.0, value=10.0
            )
            add_meal = st.form_submit_button("Add Meal")

        if add_meal:
            if not meal_name.strip():
                st.error("Enter a meal name.")
            else:
                with get_db() as conn:
                    conn.execute("""
                        INSERT INTO meals
                        (user_id, meal_date, meal_name, calories, protein)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        user_id, str(meal_date), meal_name.strip(),
                        calories, protein
                    ))
                st.success("Meal added!")
                st.rerun()

        meals = get_records("""
            SELECT id, meal_date, meal_name, calories, protein
            FROM meals WHERE user_id = ?
            ORDER BY meal_date DESC
        """, user_id)

        st.subheader("Meal History")

        if meals.empty:
            st.info("No meals recorded yet.")
        else:
            st.dataframe(meals, use_container_width=True)

            col1, col2 = st.columns(2)
            col1.metric("Total Calories", int(meals["calories"].sum()))
            col2.metric("Total Protein", f"{meals['protein'].sum():.1f} g")

            selected_meal = st.selectbox(
                "Select meal to delete", meals["id"].tolist()
            )

            if st.button("Delete Selected Meal"):
                with get_db() as conn:
                    conn.execute("""
                        DELETE FROM meals WHERE id = ? AND user_id = ?
                    """, (selected_meal, user_id))
                st.success("Meal deleted.")
                st.rerun()

    # ---------------- SUPPLEMENTS ----------------

    elif page == "Supplements":
        st.title("💊 Supplement Tracker")
        st.caption("Record supplements you use. This tracker does not provide medical advice.")

        with st.form("supplement_form"):
            supplement_name = st.text_input("Supplement name")
            start_date = st.date_input("Start date", value=date.today())
            supplement_notes = st.text_area("Notes")
            add_supplement = st.form_submit_button("Add Supplement")

        if add_supplement:
            if not supplement_name.strip():
                st.error("Enter a supplement name.")
            else:
                with get_db() as conn:
                    conn.execute("""
                        INSERT INTO supplements
                        (user_id, supplement_name, notes, start_date)
                        VALUES (?, ?, ?, ?)
                    """, (
                        user_id, supplement_name.strip(),
                        supplement_notes, str(start_date)
                    ))
                st.success("Supplement added!")
                st.rerun()

        supplements = get_records("""
            SELECT id, supplement_name, start_date, notes
            FROM supplements WHERE user_id = ?
            ORDER BY start_date DESC
        """, user_id)

        if supplements.empty:
            st.info("No supplements recorded yet.")
        else:
            st.dataframe(supplements, use_container_width=True)

            selected_supplement = st.selectbox(
                "Select supplement to delete",
                supplements["id"].tolist()
            )

            if st.button("Delete Selected Supplement"):
                with get_db() as conn:
                    conn.execute("""
                        DELETE FROM supplements
                        WHERE id = ? AND user_id = ?
                    """, (selected_supplement, user_id))
                st.success("Supplement deleted.")
                st.rerun()

    # ---------------- PROGRESS ----------------

    elif page == "Progress":
        st.title("📈 Fitness Progress")

        st.metric("Current Weight", f"{weight} kg")

        with st.form("weight_form"):
            record_date = st.date_input("Record date", value=date.today())
            recorded_weight = st.number_input(
                "Weight (kg)", min_value=20.0, max_value=300.0,
                value=float(weight)
            )
            save_weight = st.form_submit_button("Save Weight Record")

        if save_weight:
            with get_db() as conn:
                conn.execute("""
                    INSERT INTO weight_history (user_id, record_date, weight)
                    VALUES (?, ?, ?)
                """, (user_id, str(record_date), recorded_weight))

                conn.execute("""
                    UPDATE users SET weight = ? WHERE id = ?
                """, (recorded_weight, user_id))

            st.success("Weight record saved!")
            st.rerun()

        history = get_records("""
            SELECT record_date, weight
            FROM weight_history WHERE user_id = ?
            ORDER BY record_date
        """, user_id)

        if not history.empty:
            st.subheader("Weight History")
            fig = px.line(
                history,
                x="record_date",
                y="weight",
                markers=True,
                title="Your Weight Progress"
            )
            fig.update_layout(
                paper_bgcolor="#101827",
                plot_bgcolor="#101827",
                font_color="white"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add weight records to see your progress chart.")


# ---------------- APP ENTRY POINT ----------------

if st.session_state.user is None:
    authentication_page()
else:
    main_app()

st.markdown("---")
st.caption("Muscle Cafe | Your Fitness Journey Starts Here 💪")
