import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './TeacherLogin.module.css';

const TeacherLogin = () => {
  const [credentials, setCredentials] = useState({ username: '', password: '' });
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async () => {
    // Check if both fields are filled
    if (!credentials.username.trim() || !credentials.password.trim()) {
      alert('Please enter both username and password');
      return;
    }

    setIsLoading(true);

    // Simple validation - you can change these credentials or add more
    const validCredentials = [
      { username: 'teacher', password: 'password' },
      { username: 'admin', password: 'admin123' },
      { username: 'sarah.wilson', password: 'teacher2025' },
      { username: 'demo', password: 'demo' }
    ];

    // Check if credentials match any valid combination
    const isValidLogin = validCredentials.some(
      valid => valid.username.toLowerCase() === credentials.username.toLowerCase() && 
               valid.password === credentials.password
    );

    // Simulate a brief loading delay (like a real API call)
    setTimeout(() => {
      setIsLoading(false);
      
      if (isValidLogin) {
        console.log('Login successful!');
        // Store login state if needed (optional)
        localStorage.setItem('teacherLoggedIn', 'true');
        localStorage.setItem('teacherName', 'Dr. Sarah Wilson');
        
        // Navigate to teacher menu
        navigate('/teacher-menu');
      } else {
        alert('Invalid username or password. Try:\nusername: teacher, password: password\nOR\nusername: demo, password: demo');
      }
    }, 500);
  };

  const handleBack = () => {
    console.log('Navigating back to Student Dashboard');
    navigate('/dashboard'); // or wherever your student dashboard is
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSubmit();
    }
  };

  return (
    <div className={styles.loginContainer}>
      <div className={styles.loginBox}>
        <h1 className={styles.loginTitle}>Teacher Login</h1>
        <div className={styles.loginForm}>
          <div className={styles.formGroup}>
            <div className={styles.formLabel}>Username</div>
            <input
              type="text"
              className={styles.formInput}
              value={credentials.username}
              onChange={(e) => setCredentials({...credentials, username: e.target.value})}
              onKeyPress={handleKeyPress}
              placeholder="Enter your username"
              disabled={isLoading}
            />
          </div>
          <div className={styles.formGroup}>
            <div className={styles.formLabel}>Password</div>
            <input
              type="password"
              className={styles.formInput}
              value={credentials.password}
              onChange={(e) => setCredentials({...credentials, password: e.target.value})}
              onKeyPress={handleKeyPress}
              placeholder="Enter your password"
              disabled={isLoading}
            />
          </div>
          <button 
            onClick={handleSubmit} 
            className={styles.loginButton}
            disabled={isLoading}
          >
            {isLoading ? 'Logging in...' : 'Login'}
          </button>
          <button 
            onClick={handleBack} 
            className={styles.backButton}
            disabled={isLoading}
          >
            Back to Student Dashboard
          </button>
        </div>
        
        {/* Demo credentials helper */}
        <div className={styles.demoCredentials}>
          <p><strong>Demo Credentials:</strong></p>
          <p>Username: <code>teacher</code> | Password: <code>password</code></p>
          <p>Username: <code>demo</code> | Password: <code>demo</code></p>
        </div>
      </div>
    </div>
  );
};

export default TeacherLogin;