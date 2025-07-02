import React from 'react'; // No need for useEffect or useRef anymore
import { useNavigate } from 'react-router-dom';
import styles from './LoginPage.module.css';
import animatedButtonStyles from '../styles/AnimatedButton.module.css';

const LoginPage = () => {
    const navigate = useNavigate();

    const handleStudentLogin = () => {
        navigate('/dashboard'); 
    };

    const handleTeacherLogin = () => {
        alert("Teacher login is out of scope for the current Proof of Concept.");
    };

    // All canvas useEffect logic and canvasRef are removed from here
    // as the canvas is now handled globally in App.jsx

    return (
        <div className={styles.loginPageContainer}>
            {/* The canvas element is removed from here as it's now global in App.jsx */}

            <div className={styles.loginBox}>
                <h1 className={styles.title}>Welcome to Speech Engine</h1>
                <p className={styles.subtitle}>Choose your login type:</p>

                <div className={styles.roleSelection}>
                    <button 
                        className={`${styles.roleButton} ${animatedButtonStyles.animatedButton}`} 
                        onClick={handleStudentLogin}
                    >
                        Student Login
                    </button>
                    <button 
                        className={`${styles.roleButton} ${animatedButtonStyles.animatedButton}`} 
                        onClick={handleTeacherLogin}
                    >
                        Teacher Login
                    </button>
                </div>
            </div>
        </div>
    );
};

export default LoginPage;