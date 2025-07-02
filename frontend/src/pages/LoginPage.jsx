import React, { useState } from 'react'; // Import useState
import { useNavigate } from 'react-router-dom';
import styles from './LoginPage.module.css';
import animatedButtonStyles from '../styles/AnimatedButton.module.css';

const LoginPage = () => {
    const navigate = useNavigate();
    // Re-introduce states for login form
    const [loginMode, setLoginMode] = useState('initial'); // 'initial', 'student', 'teacher'
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [errorMessage, setErrorMessage] = useState('');
    const [isLoading, setIsLoading] = useState(false); // For loading state during login

    const handleLoginSubmit = async (e) => {
        e.preventDefault(); // Prevent default form submission
        setErrorMessage(''); // Clear previous errors
        setIsLoading(true); // Start loading

        // Prepare data as x-www-form-urlencoded, as FastAPI's OAuth2PasswordRequestForm expects this
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        try {
            const response = await fetch('http://localhost:8000/token', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded', // Important for OAuth2PasswordRequestForm
                },
                body: formData.toString(),
            });

            setIsLoading(false); // End loading

            if (response.ok) {
                const data = await response.json();
                console.log('Login successful:', data);
                // Store access token (e.g., in localStorage)
                localStorage.setItem('access_token', data.access_token);
                localStorage.setItem('token_type', data.token_type);

                alert('Login Successful! Navigating to dashboard.');
                navigate('/dashboard'); // Navigate on successful login
            } else {
                const errorData = await response.json();
                console.error('Login failed:', errorData);
                setErrorMessage(errorData.detail || 'Login failed. Please check your credentials.');
            }
        } catch (error) {
            setIsLoading(false); // End loading
            console.error('Network error during login:', error);
            setErrorMessage('Network error. Could not connect to the server.');
        }
    };

    // Update role button click handlers
    const handleStudentLoginClick = () => {
        setLoginMode('student');
        setUsername(''); // Clear fields when switching mode
        setPassword('');
        setErrorMessage('');
    };

    const handleTeacherLoginClick = () => {
        // For PoC, teacher login still just alerts.
        // In a full app, this would show the teacher login form or go to a different flow.
        alert("Teacher login is out of scope for the current Proof of Concept.");
        // If you want it to show the form for teachers too, you'd do:
        // setLoginMode('teacher'); setUsername(''); setPassword(''); setErrorMessage('');
    };

    return (
        <div className={styles.loginPageContainer}>
            <div className={styles.loginBox}>
                <h1 className={styles.title}>Welcome to Speech Engine</h1>
                <p className={styles.subtitle}>Choose your login type:</p>

                {/* Conditional rendering based on loginMode state */}
                {loginMode === 'initial' ? (
                    // --- Initial View: Role Selection Buttons ---
                    <div className={styles.roleSelection}>
                        <button 
                            className={`${styles.roleButton} ${animatedButtonStyles.animatedButton}`} 
                            onClick={handleStudentLoginClick} // Now shows form
                        >
                            Student Login
                        </button>
                        <button 
                            className={`${styles.roleButton} ${animatedButtonStyles.animatedButton}`} 
                            onClick={handleTeacherLoginClick} // Still alerts for PoC
                        >
                            Teacher Login
                        </button>
                    </div>
                ) : (
                    // --- Username/Password Form View (shown after role selection) ---
                    <form onSubmit={handleLoginSubmit} className={styles.loginForm}>
                        <p className={styles.formInstruction}>
                            Please enter your credentials as a {loginMode}:
                        </p>
                        
                        {errorMessage && <p className={styles.errorMessage}>{errorMessage}</p>}
                        
                        <div className={styles.inputGroup}>
                            <label htmlFor="username">Username:</label>
                            <input
                                type="text"
                                id="username"
                                className={styles.inputField}
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                required
                                disabled={isLoading}
                            />
                        </div>
                        <div className={styles.inputGroup}>
                            <label htmlFor="password">Password:</label>
                            <input
                                type="password"
                                id="password"
                                className={styles.inputField}
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                                disabled={isLoading}
                            />
                        </div>
                        <button 
                            type="submit" 
                            className={`${styles.submitButton} ${animatedButtonStyles.animatedButton}`}
                            disabled={isLoading}
                        >
                            {isLoading ? 'Logging In...' : 'Login'}
                        </button>
                        <button 
                            type="button" 
                            className={styles.backButton} 
                            onClick={() => { 
                                setLoginMode('initial'); 
                                setUsername(''); 
                                setPassword(''); 
                                setErrorMessage('');
                            }}
                            disabled={isLoading}
                        >
                            ← Back to Role Selection
                        </button>
                    </form>
                )}
            </div>
        </div>
    );
};

export default LoginPage;