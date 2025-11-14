import math
import random
import sqlite3
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE = "cookout.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database with teams and members"""
    conn = get_db()
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            score REAL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            team_id INTEGER,
            FOREIGN KEY (team_id) REFERENCES teams(id)
        )
    """)

    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM teams")
    if cursor.fetchone()[0] == 0:
        # Insert initial data
        teams_data = [
            ("Chatsight", 11.5),
            ("AI Tutor", 12.6),
            ("Coursegraph", 15.1),
        ]

        cursor.executemany(
            "INSERT INTO teams (name, score) VALUES (?, ?)", teams_data
        )

        members_data = [
            # Chatsight team (id=1)
            ("Minchan", 1),
            ("Michelle", 1),
            ("Lauren", 1),
            ("Achintya", 1),
            # AI Tutor team (id=2)
            ("Sathvika", 2),
            ("Preethi", 2),
            ("Ayush", 2),
            ("Ella", 2),
            # Coursegraph team (id=3)
            ("Andrew", 3),
            ("Thaarak", 3),
            ("Susana", 3),
            ("Steven", 3),
        ]

        cursor.executemany(
            "INSERT INTO members (name, team_id) VALUES (?, ?)", members_data
        )

    conn.commit()
    conn.close()


# Pydantic models
class Member(BaseModel):
    id: int
    name: str
    team_id: int


class Team(BaseModel):
    id: int
    name: str
    score: float
    members: List[Member]


class AddPointsRequest(BaseModel):
    member_id: int
    points: float


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/api/teams", response_model=List[Team])
async def get_teams():
    """Get all teams with their members"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, score FROM teams ORDER BY id")
    teams = cursor.fetchall()

    result = []
    for team in teams:
        cursor.execute(
            "SELECT id, name, team_id FROM members WHERE team_id = ?",
            (team["id"],),
        )
        members = cursor.fetchall()

        result.append(
            {
                "id": team["id"],
                "name": team["name"],
                "score": team["score"],
                "members": [dict(m) for m in members],
            }
        )

    conn.close()
    return result


@app.post("/api/add-points")
async def add_points(request: AddPointsRequest):
    """Add points to a team based on member selection"""
    conn = get_db()
    cursor = conn.cursor()

    # Get the team_id for the member
    cursor.execute(
        "SELECT team_id FROM members WHERE id = ?", (request.member_id,)
    )
    result = cursor.fetchone()

    if not result:
        conn.close()
        raise HTTPException(status_code=404, detail="Member not found")

    team_id = result["team_id"]

    # Update the team's score
    cursor.execute(
        "UPDATE teams SET score = score + ? WHERE id = ?",
        (request.points, team_id),
    )
    conn.commit()

    # Get updated score
    cursor.execute("SELECT score FROM teams WHERE id = ?", (team_id,))
    new_score = cursor.fetchone()["score"]

    conn.close()
    return {"success": True, "new_score": new_score}


@app.post("/api/reset-scores")
async def reset_scores():
    """Reset all team scores to initial values"""
    conn = get_db()
    cursor = conn.cursor()

    initial_scores = [(11.5, 1), (12.6, 2), (15.1, 3)]

    for score, team_id in initial_scores:
        cursor.execute(
            "UPDATE teams SET score = ? WHERE id = ?", (score, team_id)
        )

    conn.commit()
    conn.close()
    return {"success": True}


@app.get("/api/random-member")
async def get_random_member():
    """Get a random member with their team information using weighted selection"""
    conn = get_db()
    cursor = conn.cursor()

    # Get all teams with their scores
    cursor.execute("SELECT id, name, score FROM teams")
    teams = cursor.fetchall()

    if not teams:
        conn.close()
        raise HTTPException(status_code=404, detail="No teams found")

    # Calculate inverse probabilities (teams with fewer points have higher probability)
    # Using exponential decay: exp(-k * score) where k controls steepness
    team_ids = [team["id"] for team in teams]
    team_names = [team["name"] for team in teams]
    scores = [team["score"] for team in teams]

    # Calculate weights using exponential decay
    # k=0.2 provides strong weighting; increase k for more aggressive weighting
    k = 0.2
    weights = [math.exp(-k * score) for score in scores]

    # Select a team based on weighted probabilities
    selected_team_id = random.choices(team_ids, weights=weights, k=1)[0]
    selected_team_name = team_names[team_ids.index(selected_team_id)]

    # Get all members from the selected team
    cursor.execute(
        "SELECT id, name, team_id FROM members WHERE team_id = ?",
        (selected_team_id,),
    )
    members = cursor.fetchall()

    conn.close()

    if not members:
        raise HTTPException(
            status_code=404, detail="No members found in selected team"
        )

    # Uniformly select a random member from the team
    selected_member = random.choice(members)

    return {
        "id": selected_member["id"],
        "name": selected_member["name"],
        "team_id": selected_member["team_id"],
        "team_name": selected_team_name,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
