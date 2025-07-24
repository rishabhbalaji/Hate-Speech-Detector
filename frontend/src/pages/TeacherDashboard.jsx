import React from 'react';
import styles from './TeacherDashboard.module.css';

const TeacherDashboard = ({ onBack }) => {
  return (
    <div className={styles.dashboardPageContainer}>
      <div className={styles.dashboardBox}>
        <div className={styles.dashboardTopBar}>
          <div className={styles.studentInfo}>
            <span className={`material-icons ${styles.identityIcon}`}>dashboard</span>
            <div className={styles.studentText}>
              <span className={styles.studentName}>Teacher Dashboard</span>
              <span className={styles.studentNumber}>Classroom Analytics</span>
            </div>
          </div>
          <button onClick={onBack} className={styles.backButton}>
            Back
          </button>
        </div>

        <h1 className={styles.dashboardTitle}>Teacher Dashboard</h1>
        <p className={styles.dashboardSubtitle}>Overview of your classroom performance and student engagement.</p>

        <div className={styles.statsGrid}>
          <div className={styles.statCard}>
            <h3 className={styles.statTitle}>Total Students</h3>
            <p className={styles.statValue}>24</p>
          </div>
          <div className={styles.statCardGreen}>
            <h3 className={styles.statTitleGreen}>Active This Week</h3>
            <p className={styles.statValueGreen}>18</p>
          </div>
          <div className={styles.statCardPurple}>
            <h3 className={styles.statTitlePurple}>Avg. Score</h3>
            <p className={styles.statValuePurple}>85%</p>
          </div>
        </div>

        <div className={styles.activitySection}>
          <h2 className={styles.activityTitle}>Recent Activity</h2>
          <div className={styles.activityList}>
            <div className={styles.activityItem}>
              <span className={styles.activityText}>John Doe completed Hate Speech Analysis</span>
              <span className={styles.activityTime}>2 hours ago</span>
            </div>
            <div className={styles.activityItem}>
              <span className={styles.activityText}>Jane Smith achieved high score in Quiz</span>
              <span className={styles.activityTime}>4 hours ago</span>
            </div>
            <div className={styles.activityItemLast}>
              <span className={styles.activityText}>Mike Johnson submitted text analysis</span>
              <span className={styles.activityTime}>6 hours ago</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TeacherDashboard;