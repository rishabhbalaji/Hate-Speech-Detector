import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './GamifiedQuiz.module.css'; // CSS module for this page
import animatedButtonStyles from '../styles/AnimatedButton.module.css'; // Shared button styles

const GamifiedQuiz = () => {
    const navigate = useNavigate();

    // Game state
    const [quizStarted, setQuizStarted] = useState(false);
    const [currentQuestion, setCurrentQuestion] = useState(null);
    const [selectedAnswerIndex, setSelectedAnswerIndex] = useState(null);
    const [feedbackMessage, setFeedbackMessage] = useState('');
    const [showFeedback, setShowFeedback] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [quizEnded, setQuizEnded] = useState(false);
    const [finalScore, setFinalScore] = useState(0);
    const [correctAnswerIndex, setCorrectAnswerIndex] = useState(null); // To highlight correct answer

    // Configuration (for PoC, hardcoded values for simplicity)
    const username = localStorage.getItem('access_token') || 'test_student'; // Use logged-in user or default
    const hardness = 0; // 0: Easy, 1: Medium, 2: Hard
    const numQuestions = 10; // Number of questions in the quiz

    const QUIZ_API_BASE_URL = 'http://localhost:8000/quiz'; // Your backend quiz API base URL

    // --- API Calls ---

    const fetchQuestion = async () => {
        setIsLoading(true);
        setFeedbackMessage('');
        setShowFeedback(false);
        setSelectedAnswerIndex(null);
        setCorrectAnswerIndex(null); // Reset highlight

        try {
            const response = await fetch(`${QUIZ_API_BASE_URL}/next_question`, {
                method: 'GET',
                headers: {
                    'Accept': 'application/json',
                    // 'Authorization': `Bearer ${localStorage.getItem('access_token')}` // If quiz endpoints are protected
                },
            });

            setIsLoading(false);

            if (response.ok) {
                if (response.status === 204) { // No more questions
                    setQuizEnded(true);
                    return null;
                }
                const data = await response.json();
                setCurrentQuestion(data);
                return data;
            } else {
                const errorData = await response.json();
                console.error('Failed to fetch question:', errorData);
                alert(`Error fetching question: ${errorData.detail || 'Unknown error'}`);
                return null;
            }
        } catch (error) {
            setIsLoading(false);
            console.error('Network error fetching question:', error);
            alert('Network error. Could not connect to quiz server.');
            return null;
        }
    };

    const submitAnswer = async () => {
        if (selectedAnswerIndex === null) {
            alert('Please select an answer!');
            return;
        }
        setIsLoading(true);
        setFeedbackMessage('');

        try {
            const response = await fetch(`${QUIZ_API_BASE_URL}/submit_answer`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    // 'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                },
                body: JSON.stringify({ selected_answer_index: selectedAnswerIndex }),
            });

            setIsLoading(false);

            if (response.ok) {
                const data = await response.json();
                setFeedbackMessage(data.is_correct ? 'Correct!' : 'Incorrect!');
                setCorrectAnswerIndex(data.correct_answer_index); // Assuming backend returns correct_answer_index
                setShowFeedback(true);
                return data.is_correct;
            } else {
                const errorData = await response.json();
                console.error('Failed to submit answer:', errorData);
                alert(`Error submitting answer: ${errorData.detail || 'Unknown error'}`);
                return false;
            }
        } catch (error) {
            setIsLoading(false);
            console.error('Network error submitting answer:', error);
            alert('Network error. Could not connect to quiz server.');
            return false;
        }
    };

    const fetchScore = async () => {
        setIsLoading(true);
        try {
            const response = await fetch(`${QUIZ_API_BASE_URL}/score`, {
                method: 'GET',
                headers: {
                    'Accept': 'application/json',
                    // 'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                },
            });

            setIsLoading(false);

            if (response.ok) {
                const data = await response.json();
                setFinalScore(data.score);
                console.log('Final Score:', data);
                setQuizEnded(true); // Ensure quiz is marked as ended
            } else {
                const errorData = await response.json();
                console.error('Failed to fetch score:', errorData);
                alert(`Error fetching score: ${errorData.detail || 'Unknown error'}`);
            }
        } catch (error) {
            setIsLoading(false);
            console.error('Network error fetching score:', error);
            alert('Network error. Could not connect to quiz server.');
        }
    };

    const checkHasQuestion = async () => {
        try {
            const response = await fetch(`${QUIZ_API_BASE_URL}/has_question`, {
                method: 'GET',
                headers: { 'Accept': 'application/json' },
            });
            if (response.ok) {
                const data = await response.json();
                return data.has_more_questions;
            }
            return false;
        } catch (error) {
            console.error("Error checking has_question:", error);
            return false;
        }
    };

    // --- Game Flow Logic ---

    const handleStartQuiz = async () => {
        setIsLoading(true);
        try {
            const response = await fetch(`${QUIZ_API_BASE_URL}/start`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    // 'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                },
                body: JSON.stringify({
                    username: username,
                    hardness: hardness,
                    num_questions: numQuestions
                }),
            });

            setIsLoading(false);

            if (response.ok) {
                const data = await response.json();
                setCurrentQuestion(data);
                setQuizStarted(true);
                setQuizEnded(false);
                setFinalScore(0); // Reset score
                setFeedbackMessage('');
                setShowFeedback(false);
                setSelectedAnswerIndex(null);
                setCorrectAnswerIndex(null);
                console.log("Quiz started successfully:", data);
            } else {
                const errorData = await response.json();
                console.error('Failed to start quiz:', errorData);
                alert(`Error starting quiz: ${errorData.detail || 'Unknown error'}`);
            }
        } catch (error) {
            setIsLoading(false);
            console.error('Network error starting quiz:', error);
            alert('Network error. Could not connect to quiz server.');
        }
    };

    const handleNextQuestion = async () => {
        const hasMore = await checkHasQuestion();
        if (hasMore) {
            fetchQuestion();
        } else {
            fetchScore(); // Quiz ended, fetch final score
        }
    };

    const handleAnswerAndAdvance = async () => {
        await submitAnswer(); // Submit the answer first
        // Give a brief moment for feedback to show before moving
        setTimeout(async () => {
            const hasMore = await checkHasQuestion();
            if (hasMore) {
                fetchQuestion(); // Fetch next question
            } else {
                fetchScore(); // Quiz ended, fetch final score
            }
        }, 1000); // Show feedback for 1 second
    };

    const handlePlayAgain = () => {
        setQuizStarted(false);
        setQuizEnded(false);
        setCurrentQuestion(null);
        setSelectedAnswerIndex(null);
        setFeedbackMessage('');
        setShowFeedback(false);
        setFinalScore(0);
        setCorrectAnswerIndex(null);
    };

    const handleGoToDashboard = () => {
        navigate('/dashboard');
    };

    return (
        <div className={styles.quizPageContainer}>
            <div className={styles.quizBox}>
                <h1 className={styles.headerTitle}>Gamified Quiz</h1>
                <p className={styles.pageSubtitle}>Test your knowledge on hate speech.</p>

                {isLoading ? (
                    <div className={styles.loadingState}>
                        <div className={styles.spinner}></div>
                        <p>Loading question...</p>
                    </div>
                ) : quizEnded ? (
                    // Quiz End Screen
                    <div className={styles.quizEndScreen}>
                        <h2 className={styles.resultTitle}>Quiz Completed!</h2>
                        <p className={styles.finalScore}>Your Score: <span className={styles.pointsValue}>{finalScore}</span> points</p>
                        <p className={styles.endMessage}>Well done!</p>
                        <button 
                            className={`${styles.submitButton} ${animatedButtonStyles.animatedButton}`} 
                            onClick={handlePlayAgain}
                        >
                            Play Again
                        </button>
                        <button type="button" className={styles.backButton} onClick={handleGoToDashboard}>
                            ← Back to Dashboard
                        </button>
                    </div>
                ) : quizStarted && currentQuestion ? (
                    // Quiz Active Screen
                    <div className={styles.quizActiveScreen}>
                        <div className={styles.questionDisplay}>
                            <p className={styles.questionText}>{currentQuestion.question_text}</p>
                            <div className={styles.optionsGroup}>
                                {currentQuestion.options.map((option, index) => (
                                    <button
                                        key={index}
                                        className={`${styles.optionButton} ${selectedAnswerIndex === index ? styles.selected : ''} ${showFeedback && index === correctAnswerIndex ? styles.correct : ''} ${showFeedback && selectedAnswerIndex === index && selectedAnswerIndex !== correctAnswerIndex ? styles.incorrect : ''}`}
                                        onClick={() => setSelectedAnswerIndex(index)}
                                        disabled={showFeedback} // Disable options after submission
                                    >
                                        {`${String.fromCharCode(65 + index)}. ${option}`}
                                    </button>
                                ))}
                            </div>
                        </div>
                        {showFeedback && (
                            <p className={
                                feedbackMessage === 'Correct!' ? styles.correctFeedback : styles.incorrectFeedback
                            }>
                                {feedbackMessage}
                            </p>
                        )}
                        <button 
                            className={`${styles.submitButton} ${animatedButtonStyles.animatedButton}`} 
                            onClick={handleAnswerAndAdvance}
                            disabled={isLoading || selectedAnswerIndex === null}
                        >
                            {showFeedback ? 'Next Question' : 'Submit Answer'}
                        </button>
                        <button type="button" className={styles.backButton} onClick={handleGoToDashboard}>
                            ← Back to Dashboard
                        </button>
                    </div>
                ) : (
                    // Start Quiz Screen
                    <div className={styles.quizStartScreen}>
                        <p className={styles.startInstruction}>Ready to test your knowledge?</p>
                        <button 
                            className={`${styles.submitButton} ${animatedButtonStyles.animatedButton}`} 
                            onClick={handleStartQuiz}
                        >
                            Start Quiz
                        </button>
                        <button type="button" className={styles.backButton} onClick={handleGoToDashboard}>
                            ← Back to Dashboard
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
};

export default GamifiedQuiz;