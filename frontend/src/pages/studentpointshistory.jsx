import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './studentpointshistory.module.css';

const StudentPointsHistory = () => {
    const navigate = useNavigate();

    // Initialize historyData as an empty array, it will be populated in useEffect
    const [historyData, setHistoryData] = useState([]);
    const [isLoading, setIsLoading] = useState(true); // Keep loading state
    const [errorMessage, setErrorMessage] = useState(''); // Keep error message state

    // API_BASE_URL and username are kept for when fetch is re-enabled
    const API_BASE_URL = 'http://localhost:8000'; 
    const username = localStorage.getItem('access_token'); 

    useEffect(() => {
        const fetchHistory = async () => {
            setIsLoading(true); // Start loading
            setErrorMessage(''); // Clear any previous error messages

            // --- Option 1: Live Data Fetch (Currently Commented Out) ---
            /*
            if (!username) {
                setErrorMessage('You must be logged in to view history.');
                setIsLoading(false);
                return;
            }

            try {
                let accessToken = localStorage.getItem('access_token');
                if (!accessToken) {
                    setErrorMessage('Not authenticated. Please log in again.');
                    setIsLoading(false);
                    return;
                }

                const response = await fetch(`${API_BASE_URL}/history`, {
                    method: 'GET',
                    headers: {
                        'Accept': 'application/json',
                        'Authorization': `Bearer ${accessToken}`,
                    },
                });

                if (response.ok) {
                    const data = await response.json();
                    const formattedLiveHistory = data.map(item => ({
                        activity: `Text Analysis: "${item.text.substring(0, Math.min(item.text.length, 30))}..." (${item.ai_prediction ? 'AI: HS' : 'AI: Not HS'})`,
                        pointsEarned: item.points_awarded || 0,
                        date: new Date(item.timestamp).toLocaleDateString()
                    }));
                    setHistoryData(formattedLiveHistory);
                } else {
                    const errorData = await response.json();
                    setErrorMessage(errorData.detail || 'Failed to fetch history.');
                    console.error('Failed to fetch history:', errorData);
                    setHistoryData([]); // Clear data on error
                }
            } catch (error) {
                setErrorMessage(`Network error: ${error.message}.`);
                console.error('Network error fetching history:', error);
                setHistoryData([]); // Clear data on error
            } finally {
                setIsLoading(false); // End loading regardless of success/fail
            }
            */
            // --- End Live Data Fetch ---


            // --- Option 2: Dummy Data for Development (Currently Active) ---
            // Simulate a slight delay for dummy data loading, similar to a real API call
            await new Promise(resolve => setTimeout(resolve, 500)); 

            const dummyData = [
                { activity: 'Text Analysis: "Subtle discrimination..." (AI: HS)', pointsEarned: 150, date: '2025-07-21' },
                { activity: 'Text Analysis: "Neutral comment example..." (AI: Not HS)', pointsEarned: 50, date: '2025-07-20' },
                { activity: 'Text Analysis: "Offensive remark..." (AI: HS)', pointsEarned: 120, date: '2025-07-19' },
                { activity: 'Quiz Attempt: Easy', pointsEarned: 300, date: '2025-07-18' },
                { activity: 'Text Analysis: "Inclusive language..." (AI: Not HS)', pointsEarned: 70, date: '2025-07-17' },
                { activity: 'Quiz Attempt: Medium', pointsEarned: 450, date: '2025-07-16' },
                { activity: 'Text Analysis: "Ambiguous post..." (AI: HS)', pointsEarned: 0, date: '2025-07-15' }, // Example of 0 points
            ];
            
            // Append the dummy data to historyData (or replace, depending on exact intent)
            // If you want to replace any existing state with dummy data:
            setHistoryData(dummyData);
            // If you wanted to literally append to what might have been there:
            // setHistoryData(prevData => [...prevData, ...dummyData]);

            setIsLoading(false); // Done loading dummy data
            // --- End Dummy Data ---

        };

        fetchHistory();
    }, []); // Empty dependency array means this effect runs once on mount

    const handleGoBack = () => {
        navigate('/dashboard');
    };

    return (
        <div className={styles.historyPageContainer}>
            <div className={styles.historyBox}>
                <h1 className={styles.headerTitle}>Your Full Activity History</h1>
                <p className={styles.pageSubtitle}>Review your past analyses and earned points.</p>

                {errorMessage && <p className={styles.errorMessage}>{errorMessage}</p>}

                {isLoading ? (
                    <div className={styles.loadingState}>
                        <div className={styles.spinner}></div>
                        <p>Loading history...</p>
                    </div>
                ) : (
                    <div className={styles.historyContent}>
                        {historyData.length === 0 ? (
                            <div className={styles.noActivity}>
                                <p className={styles.noActivityIcon}>📭</p>
                                <p className={styles.noActivityMessage}>No activity recorded yet.</p>
                            </div>
                        ) : (
                            <div className={styles.historyTableContainer}>
                                <table className={styles.historyTable}>
                                    <thead>
                                        <tr>
                                            <th>Activity</th>
                                            <th>Points Earned</th>
                                            <th>Date</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {historyData.map((item, index) => (
                                            <tr key={index}>
                                                <td>{item.activity}</td>
                                                <td>{item.pointsEarned}</td>
                                                <td>{item.date}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </div>
                )}

                <button type="button" className={styles.backButton} onClick={handleGoBack}>
                    ← Back to Dashboard
                </button>
            </div>
        </div>
    );
};

export default StudentPointsHistory;