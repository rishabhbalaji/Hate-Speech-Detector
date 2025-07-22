import React from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './StudentDashboard.module.css';
import animatedButtonStyles from '../styles/AnimatedButton.module.css';

const StudentDashboard = () => {
    const navigate = useNavigate();

    const handleHateSpeechIdentifierClick = () => {
        navigate('/multi-model-prediction'); // Updated to redirect to multi-model prediction
    };

    const handleMultiModelAnalysisClick = () => {
        navigate('/multi-model-prediction');
    };

    const handleGamifiedQuizClick = () => {
        alert("Navigate to Gamified Quiz Page");
        // navigate('/gamified-quiz'); // Future navigation
    };

    const handleViewFullHistory = () => {
        alert("Navigating to full history page (future feature!).");
        // navigate('/full-history'); // Future navigation
    };

    const handleLogout = () => {
        alert("Logging out!");
        navigate('/'); // Redirect to the login page
    };

    return (
        <div className={styles.dashboardPageContainer}>
            <div className={styles.dashboardBox}>
                {/* Top Bar for Student Info and Total Points */}
                <div className={styles.dashboardTopBar}>
                    <div className={styles.studentInfo} onClick={handleLogout}>
                        <span className={`material-icons ${styles.identityIcon}`}>account_circle</span>
                        <div className={styles.studentText}>
                            <span className={styles.studentName}>John Doe</span>
                            <span className={styles.studentNumber}>C25018409</span>
                        </div>
                    </div>
                    <div className={styles.totalPoints}>
                        Total Points: <span className={styles.pointsValue}>1250</span>
                    </div>
                </div>

                <h1 className={styles.dashboardTitle}>Student Dashboard</h1>
                <p className={styles.dashboardSubtitle}>Your hub for learning and identifying hate speech.</p>

                <div className={styles.dashboardActions}>
                    <button 
                        className={`${styles.actionButton} ${animatedButtonStyles.animatedButton}`} 
                        onClick={handleHateSpeechIdentifierClick}
                    >
                        Hate Speech Identifier
                        <span>Upload texts to analyze with multiple AI models</span>
                    </button>
                    <button 
                        className={`${styles.actionButton} ${animatedButtonStyles.animatedButton}`} 
                        onClick={handleGamifiedQuizClick}
                    >
                        Gamified Quiz
                        <span>Test your knowledge with real scenarios</span>
                    </button>
                </div>

                <div className={styles.historySection}>
                    <div className={styles.historyHeader}> 
                        <h2 className={styles.historyTitle}>Your Activity History</h2>
                        <button 
                            className={styles.viewFullHistoryButton} 
                            onClick={handleViewFullHistory}
                        >
                            View Full History
                        </button>
                    </div>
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
                                <tr><td>Text Analysis: "Positive"</td><td>+100</td><td>2025-06-28</td></tr>
                                <tr><td>Text Analysis: "Needs Review"</td><td>+50</td><td>2025-06-27</td></tr>
                                <tr><td>Text Analysis: "Hate Speech"</td><td>+150</td><td>2025-06-26</td></tr>
                            </tbody>
                        </table>
                        <p className={styles.historyNote}>
                            *Points are awarded for correctly identifying hate speech.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default StudentDashboard;