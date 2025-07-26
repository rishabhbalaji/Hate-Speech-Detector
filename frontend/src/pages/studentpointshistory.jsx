import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './studentpointshistory.module.css';
import config from '../config';

const StudentPointsHistory = () => {
    const navigate = useNavigate();

    const [historyData, setHistoryData] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [errorMessage, setErrorMessage] = useState('');

    useEffect(() => {
        const fetchHistory = async () => {
            setIsLoading(true);
            setErrorMessage('');

            try {
                const accessToken = localStorage.getItem('access_token');
                if (!accessToken) {
                    setErrorMessage('Not authenticated. Please log in again.');
                    setIsLoading(false);
                    return;
                }

                // Correctly call the documented /history/ endpoint for the logged-in user
                const response = await fetch(`${config.API_BASE_URL}/history/`, {
                    method: 'GET',
                    headers: {
                        'Accept': 'application/json',
                        'Authorization': `Bearer ${accessToken}`,
                    },
                });

                if (response.ok) {
                    const data = await response.json();
                    
                    // Assuming the backend might add a 'type' field later
                    const formattedHistory = data.map(item => {
                        let activity = `Text Analysis: "${item.text.substring(0, 30)}..."`;
                        if (item.type === 'quiz') {
                             activity = `Quiz Completed`;
                        }
                        
                        return {
                            activity,
                            pointsEarned: item.points_awarded || 0,
                            date: new Date(item.timestamp).toLocaleDateString()
                        };
                    });
                    setHistoryData(formattedHistory.reverse()); // Show most recent first
                } else {
                    const errorData = await response.json();
                    setErrorMessage(errorData.detail || 'Failed to fetch history.');
                    setHistoryData([]);
                }
            } catch (error) {
                setErrorMessage(`Network error: ${error.message}.`);
                setHistoryData([]);
            } finally {
                setIsLoading(false);
            }
        };

        fetchHistory();
    }, []); // This effect runs once for the logged-in user

    const handleGoBack = () => {
        // This page is now only for the student's own view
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