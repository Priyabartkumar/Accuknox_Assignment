"""
Fetch student scores from a REST API, calculate the average, and plot a bar chart.

Assumption about the API response:
Either:
  [{"name": "Asha", "score": 82}, ...]
or:
  {"students": [{"name": "Asha", "score": 82}, ...]}

Set STUDENT_API_URL to the actual endpoint supplied by the evaluator.
"""

import os
import requests
import matplotlib.pyplot as plt
from statistics import mean
from typing import Any


API_URL = os.getenv("STUDENT_API_URL", "").strip()


def extract_students(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict):
        payload = payload.get("students")

    if not isinstance(payload, list):
        raise ValueError("Expected a list of students or an object with a 'students' list.")

    students = []
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise ValueError(f"Student record at position {index} is not an object.")

        name = item.get("name") or item.get("student") or f"Student {index + 1}"
        score = item.get("score")

        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError(f"Invalid or missing numeric score for {name}.")

        students.append({"name": str(name), "score": float(score)})

    if not students:
        raise ValueError("The API returned no student records.")

    return students


def fetch_scores(url: str) -> list[dict[str, Any]]:
    if not url:
        raise ValueError(
            "STUDENT_API_URL is not set. Set it to the student scores API endpoint."
        )

    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return extract_students(response.json())


def main() -> None:
    try:
        students = fetch_scores(API_URL)
        average_score = mean(student["score"] for student in students)

        print(f"Number of students: {len(students)}")
        print(f"Average score: {average_score:.2f}")

        names = [student["name"] for student in students]
        scores = [student["score"] for student in students]

        plt.figure(figsize=(10, 5))
        plt.bar(names, scores)
        plt.title("Student Test Scores")
        plt.xlabel("Student")
        plt.ylabel("Score")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig("student_scores.png", dpi=150)
        print("Chart saved as student_scores.png")
        plt.show()

    except requests.RequestException as exc:
        print(f"Could not fetch student data: {exc}")
    except (ValueError, TypeError) as exc:
        print(f"Data validation error: {exc}")


if __name__ == "__main__":
    main()
