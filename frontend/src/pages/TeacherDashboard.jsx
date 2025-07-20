import React from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './TeacherDashboard.module.css'; // CSS module for this page
import UserRegistrationForm from '../components/UserRegistrationForm'; // Import the registration form component

const TeacherDashboard = () => {
    const navigate = useNavigate();

    const handleGoBack = () => {
        navigate('/'); // Go back to login page
    };

    return (
        <div className={styles.teacherDashboardPageContainer}>
            <div className={styles.teacherDashboardBox}>
                <h1 className={styles.headerTitle}>Teacher Dashboard</h1>
                <p className={styles.pageSubtitle}>Manage users and educational content.</p>

                {/* User Registration Form Section */}
                <div className={styles.registrationSection}>
                    <UserRegistrationForm />
                </div>

                {/* Placeholder for other teacher features */}
                <div className={styles.teacherFeatures}>
                    {/* Add other teacher-specific tools or links here in the future */}
                    <p>More teacher features coming soon...</p>
                </div>

                <button type="button" className={styles.backButton} onClick={handleGoBack}>
                    ← Back to Login
                </button>
            </div>
        </div>
    );
};

export default TeacherDashboard;