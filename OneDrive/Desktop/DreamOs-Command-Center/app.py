from flask import Flask, render_template, request, redirect
import requests
import pandas as pd
import os
import matplotlib.pyplot as plt
from datetime import date

app = Flask(__name__)

TASKS_FILE = "data/tasks.csv"
JOURNAL_FILE = "data/journal.csv"
STREAM_FILE = "data/stream.csv"

os.makedirs("static/charts", exist_ok=True)

def create_task_chart(tasks):
    completed = len(tasks[tasks["status"] == "complete"])
    incomplete = len(tasks[tasks["status"] == "incomplete"])

    labels = ["Complete", "Incomplete"]
    values = [completed, incomplete]

    plt.figure(figsize=(5, 4))
    plt.bar(labels, values)
    plt.title("Task Status")
    plt.ylabel("Number of Tasks")

    plt.savefig("static/charts/task_chart.png")
    plt.close()

def create_stream_chart(stream):
    if len(stream) == 0:
        return

    stream["date"] = pd.to_datetime(stream["date"])

    plt.figure(figsize=(6, 4))
    plt.plot(stream["date"], stream["followers_gained"], marker="o")
    plt.title("Followers Gained Over Time")
    plt.xlabel("Date")
    plt.ylabel("Followers Gained")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig("static/charts/stream_chart.png")
    plt.close()

def create_viewers_chart(stream):
    if len(stream) == 0:
        return

    stream["date"] = pd.to_datetime(stream["date"])

    plt.figure(figsize=(6, 4))
    plt.plot(stream["date"], stream["average_viewers"], marker="o")
    plt.title("Average Viewers Over Time")
    plt.xlabel("Date")
    plt.ylabel("Average Viewers")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig("static/charts/viewers_chart.png")
    plt.close()

def create_productivity_chart(tasks):
    if len(tasks) == 0:
        return

    completed_tasks = tasks[tasks["status"] == "complete"]

    if len(completed_tasks) == 0:
        return

    completed_tasks["date"] = pd.to_datetime(completed_tasks["date"])

    tasks_by_day = completed_tasks.groupby("date").size()

    plt.figure(figsize=(6, 4))
    plt.plot(tasks_by_day.index, tasks_by_day.values, marker="o")
    plt.title("Tasks Completed Over Time")
    plt.xlabel("Date")
    plt.ylabel("Completed Tasks")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig("static/charts/productivity_chart.png")
    plt.close()

def load_tasks():
    if os.path.exists(TASKS_FILE):
        return pd.read_csv(TASKS_FILE)
    return pd.DataFrame(columns=["id", "task", "status"])


def save_tasks(df):
    df.to_csv(TASKS_FILE, index=False)

def load_journal():
    if os.path.exists(JOURNAL_FILE):
        return pd.read_csv(JOURNAL_FILE)
    return pd.DataFrame(columns=["id", "date", "entry", "mood"])


def save_journal(df):
    df.to_csv(JOURNAL_FILE, index=False)

def load_stream():
    if os.path.exists(STREAM_FILE):
        return pd.read_csv(STREAM_FILE)
    return pd.DataFrame(columns=["id", "date", "hours", "followers_gained", "average_viewers"])


def save_stream(df):
    df.to_csv(STREAM_FILE, index=False)

@app.route("/")
def home():
    tasks = load_tasks()
    journal = load_journal()
    stream = load_stream()

    create_task_chart(tasks)
    create_stream_chart(stream)
    create_viewers_chart(stream)
    create_productivity_chart(tasks)

    total_tasks = len(tasks)
    completed_tasks = len(tasks[tasks["status"] == "complete"])
    incomplete_tasks = len(tasks[tasks["status"] == "incomplete"])
    total_journal_entries = len(journal)

    if total_tasks > 0:
        completion_percentage = round((completed_tasks / total_tasks) * 100)
    else:
        completion_percentage = 0

    if total_journal_entries > 0:
        most_common_mood = journal["mood"].mode()[0]
    else:
        most_common_mood = "No mood data yet"

    productivity_score = (completed_tasks * 10) + (total_journal_entries * 5)

    total_streams = len(stream)
    total_hours = stream["hours"].sum() if total_streams > 0 else 0
    total_followers_gained = stream["followers_gained"].sum() if total_streams > 0 else 0
    average_viewers = round(stream["average_viewers"].mean(), 1) if total_streams > 0 else 0

    stats = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "incomplete_tasks": incomplete_tasks,
        "total_journal_entries": total_journal_entries,
        "completion_percentage": completion_percentage,
        "most_common_mood": most_common_mood,
        "productivity_score": productivity_score,
        "total_streams": total_streams,
        "total_hours": total_hours,
        "total_followers_gained": total_followers_gained,
        "average_viewers": average_viewers
    }

    return render_template(
        "index.html",
        tasks=tasks.to_dict("records"),
        journal=journal.to_dict("records"),
        stream=stream.to_dict("records"),
        stats=stats
    )

@app.route("/add-task", methods=["POST"])
def add_task():
    task_text = request.form["task"]

    tasks = load_tasks()

    new_id = len(tasks) + 1

    new_task = pd.DataFrame([{
        "id": new_id,
        "task": task_text,
        "status": "incomplete",
        "date": date.today()
    }])

    tasks = pd.concat([tasks, new_task], ignore_index=True)
    save_tasks(tasks)

    return redirect("/")


@app.route("/complete-task/<int:task_id>")
def complete_task(task_id):
    tasks = load_tasks()

    tasks.loc[tasks["id"] == task_id, "status"] = "complete"

    save_tasks(tasks)

    return redirect("/")

@app.route("/add-journal", methods=["POST"])
def add_journal():
    date = request.form["date"]
    entry = request.form["entry"]
    mood = request.form["mood"]

    journal = load_journal()

    new_id = len(journal) + 1

    new_entry = pd.DataFrame([{
        "id": new_id,
        "date": date,
        "entry": entry,
        "mood": mood
    }])

    journal = pd.concat([journal, new_entry], ignore_index=True)
    save_journal(journal)

    return redirect("/")

@app.route("/add-stream", methods=["POST"])
def add_stream():
    date = request.form["date"]
    hours = float(request.form["hours"])
    followers_gained = int(request.form["followers_gained"])
    average_viewers = float(request.form["average_viewers"])

    stream = load_stream()

    new_id = len(stream) + 1

    new_stream = pd.DataFrame([{
        "id": new_id,
        "date": date,
        "hours": hours,
        "followers_gained": followers_gained,
        "average_viewers": average_viewers
    }])

    stream = pd.concat([stream, new_stream], ignore_index=True)
    save_stream(stream)

    return redirect("/") 

def get_weather_icon(code):
    if code == 0:
        return "☀️ Clear"
    elif code in [1, 2, 3]:
        return "⛅ Partly cloudy"
    elif code in [45, 48]:
        return "🌫️ Fog"
    elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        return "🌧️ Rain"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "❄️ Snow"
    elif code in [95, 96, 99]:
        return "⛈️ Thunderstorm"
    else:
        return "☁️ Unknown"
    
@app.route("/weather")
def weather():
    city = request.args.get("city")

    geo_url = (
        f"https://geocoding-api.open-meteo.com/v1/search?"
        f"name={city}&count=1&language=en&format=json"
    )

    geo_response = requests.get(geo_url)
    geo_data = geo_response.json()

    if "results" not in geo_data:
        return redirect("/")

    location = geo_data["results"][0]
    latitude = location["latitude"]
    longitude = location["longitude"]

    weather_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m,wind_speed_10m,weather_code"
        f"&temperature_unit=fahrenheit"
        f"&wind_speed_unit=mph"
    )

    weather_response = requests.get(weather_url)
    weather_data = weather_response.json()

    current = weather_data["current"]

    weather = {
        "city": location["name"],
        "country": location["country"],
        "temperature": current["temperature_2m"],
        "wind_speed": current["wind_speed_10m"],
        "weather_code": current["weather_code"],
        "condition": get_weather_icon(current["weather_code"])
    }

    tasks = load_tasks()
    journal = load_journal()
    stream = load_stream()

    return render_template(
        "index.html",
        tasks=tasks.to_dict("records"),
        journal=journal.to_dict("records"),
        stream=stream.to_dict("records"),
        stats={},
        weather=None
    )

if __name__ == "__main__":
    app.run(debug=True)