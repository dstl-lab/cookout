import { useState, useEffect } from 'react';
import './App.css';

interface Member {
  id: number;
  name: string;
  team_id: number;
}

interface Team {
  id: number;
  name: string;
  score: number;
  members: Member[];
}

interface PointsDialog {
  member: Member;
  teamName: string;
}

function App() {
  const [teams, setTeams] = useState<Team[]>([]);
  const [selectedDialog, setSelectedDialog] = useState<PointsDialog | null>(
    null,
  );
  const [points, setPoints] = useState<string>('1');
  const [isLoading, setIsLoading] = useState(false);

  const fetchTeams = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/teams');
      const data = await response.json();
      setTeams(data);
    } catch (error) {
      console.error('Error fetching teams:', error);
    }
  };

  useEffect(() => {
    fetchTeams();
  }, []);

  const handleMemberClick = (member: Member, teamName: string) => {
    setSelectedDialog({ member, teamName });
    setPoints('1');
  };

  const handleAddPoints = async () => {
    if (!selectedDialog) return;

    const pointsValue = parseFloat(points);
    if (isNaN(pointsValue)) {
      alert('Please enter a valid number');
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/add-points', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          member_id: selectedDialog.member.id,
          points: pointsValue,
        }),
      });

      if (response.ok) {
        await fetchTeams();
        setSelectedDialog(null);
      } else {
        alert('Error adding points');
      }
    } catch (error) {
      console.error('Error adding points:', error);
      alert('Error adding points');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancel = () => {
    setSelectedDialog(null);
  };

  const handleResetScores = async () => {
    if (
      !confirm('Are you sure you want to reset all scores to initial values?')
    ) {
      return;
    }

    try {
      const response = await fetch('http://localhost:8000/api/reset-scores', {
        method: 'POST',
      });

      if (response.ok) {
        await fetchTeams();
      } else {
        alert('Error resetting scores');
      }
    } catch (error) {
      console.error('Error resetting scores:', error);
      alert('Error resetting scores');
    }
  };

  const handleNextPerson = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/random-member');
      const data = await response.json();

      if (response.ok) {
        handleMemberClick(
          { id: data.id, name: data.name, team_id: data.team_id },
          data.team_name,
        );
      } else {
        alert('Error fetching random person');
      }
    } catch (error) {
      console.error('Error fetching random person:', error);
      alert('Error fetching random person');
    }
  };

  return (
    <div className='app'>
      <div className='header'>
        <div className='header-title'>
          <h1>COOKOUT</h1>
          <span className='header-emoji'>🍔</span>
        </div>
        <button className='next-person-button' onClick={handleNextPerson}>
          next person!
        </button>
        {/* <button className='reset-button' onClick={handleResetScores}>
          Reset Scores
        </button> */}
      </div>

      <div className='dialog'>
        <h3>Add Points</h3>
        {selectedDialog ? (
          <>
            <p className='dialog-member'>
              {selectedDialog.member.name} ({selectedDialog.teamName})
            </p>
            <div className='points-input-container'>
              <label htmlFor='points'>Points:</label>
              <input
                id='points'
                type='number'
                step='0.1'
                value={points}
                onChange={(e) => setPoints(e.target.value)}
                autoFocus
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    handleAddPoints();
                  } else if (e.key === 'Escape') {
                    handleCancel();
                  }
                }}
              />
            </div>
            <div className='dialog-buttons'>
              <button
                className='button-confirm'
                onClick={handleAddPoints}
                disabled={isLoading}
              >
                ✓
              </button>
              <button
                className='button-cancel'
                onClick={handleCancel}
                disabled={isLoading}
              >
                ✕
              </button>
            </div>
          </>
        ) : (
          <p className='dialog-placeholder'>Select a student</p>
        )}
      </div>

      <div className='teams-container'>
        {teams.map((team) => (
          <div key={team.id} className='team-card'>
            <div className='team-header'>
              <h2>{team.name}</h2>
              <div className='team-score'>{team.score.toFixed(1)}</div>
            </div>
            <div className='members-list'>
              {team.members.map((member) => (
                <button
                  key={member.id}
                  className='member-button'
                  onClick={() => handleMemberClick(member, team.name)}
                >
                  {member.name}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
