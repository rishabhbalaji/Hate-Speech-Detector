import React from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './TeacherMenu.module.css';
import animatedButtonStyles from '../styles/AnimatedButton.module.css';

const TeacherMenu = () => {
    const navigate = useNavigate();

    // Navigation handlers
    const handleTeacherDashboard = () => {
        console.log("Navigating to Teacher Dashboard");
        navigate('/teacher-dashboard');
    };

    const handleStudentHistory = () => {
        console.log("Navigating to Student History");
        navigate('/student-history');
    };

    const handleLogout = () => {
        console.log("Logging out from Teacher Menu");
        // Add any logout logic here (clear tokens, etc.)
        navigate('/'); // Navigate back to main page or login page
    };

    return (
        <div className={styles.dashboardPageContainer}>
            <div className={styles.dashboardBox}>
                <div className={styles.dashboardTopBar}>
                    <div className={styles.studentInfo} onClick={handleLogout}>
                        <span className={`material-icons ${styles.identityIcon}`}>account_circle</span>
                        <div className={styles.studentText}>
                            <span className={styles.studentName}>Dr. Sarah Wilson</span>
                            <span className={styles.studentNumber}>Teacher ID: T2025001</span>
                        </div>
                    </div>
                    <div className={styles.totalPoints}>
                        Status: <span className={styles.pointsValue}>Active</span>
                    </div>
                </div>

                <h1 className={styles.dashboardTitle}>Teacher Portal</h1>
                <p className={styles.dashboardSubtitle}>Manage your classroom and monitor student progress.</p>

                <div className={styles.dashboardActions}>
                    <button 
                        className={`${styles.actionButton} ${animatedButtonStyles.animatedButton}`} 
                        onClick={handleTeacherDashboard}
                    >
                        <div className={styles.actionButtonTitle}>Teacher Dashboard</div>
                        <div className={styles.actionButtonDescription}>View analytics and manage classroom settings</div>
                    </button>
                    <button 
                        className={`${styles.actionButton} ${animatedButtonStyles.animatedButton}`} 
                        onClick={handleStudentHistory}
                    >
                        <div className={styles.actionButtonTitle}>Student History</div>
                        <div className={styles.actionButtonDescription}>Review all student activities and progress</div>
                    </button>
                </div>
            </div>
        </div>
    );
};

export default TeacherMenu;