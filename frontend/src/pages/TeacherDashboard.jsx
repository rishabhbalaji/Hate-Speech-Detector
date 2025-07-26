import React from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './TeacherDashboard.module.css'; // CSS module for this page
import UserRegistrationForm from '../components/UserRegistrationForm'; // Import the registration form component

const TeacherDashboard = () => {
    const navigate = useNavigate();

    // The back button on this registration page should go back to the Teacher Menu
    const handleGoBack = () => {
        navigate('/teacher-menu'); 
    };

    return (
        <div className={styles.teacherDashboardPageContainer}>
            <div className={styles.teacherDashboardBox}>
                <h1 className={styles.headerTitle}>User Registration</h1> {/* Updated title */}
                <p className={styles.pageSubtitle}>Create new student or admin accounts.</p> {/* Updated subtitle */}

                {/* User Registration Form Section - This is the ONLY main content here */}
                <div className={styles.registrationSection}>
                    <UserRegistrationForm />
                </div>

                <button type="button" className={styles.backButton} onClick={handleGoBack}>
                    ← Back to Teacher Menu
                </button>
            </div>
        </div>
    );
};

export default TeacherDashboard;