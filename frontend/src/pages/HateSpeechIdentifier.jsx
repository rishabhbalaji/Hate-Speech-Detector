import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './HateSpeechIdentifier.module.css';
import animatedButtonStyles from '../styles/AnimatedButton.module.css';

const HateSpeechIdentifier = () => {
    const navigate = useNavigate();
    const [inputText, setInputText] = useState(
        "Some people are just naturally inferior due to their background." // Pre-populated text
    );
    const [isHateSpeech, setIsHateSpeech] = useState(null); // null, 'yes', or 'no'
    const [reasoning, setReasoning] = useState('');
    
    // State for managing results display
    const [showResults, setShowResults] = useState(false);
    const [aiClassification, setAiClassification] = useState(null);
    const [aiExplanation, setAiExplanation] = useState('');
    const [feedbackMessage, setFeedbackMessage] = useState('');
    const [isLoading, setIsLoading] = useState(false); // For loading state

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (isHateSpeech === null) {
            alert("Please select whether you think the text is hate speech or not.");
            return;
        }
        if (!reasoning.trim()) {
            alert("Please provide your reasoning.");
            return;
        }

        setIsLoading(true); // Start loading

        // Simulate API call to backend (replace with actual fetch later)
        await new Promise(resolve => setTimeout(resolve, 5000)); // Simulate network delay

        // --- SIMULATED AI RESPONSE LOGIC ---
        // For demonstration, let's make the AI sometimes agree, sometimes disagree
        const aiResponseIsHateSpeech = Math.random() > 0.5 ? 'yes' : 'no'; // Random AI response
        let aiExp = "";
        let feedback = "";

        if (aiResponseIsHateSpeech === 'yes') {
            aiExp = "The AI model identified phrases implying inherent negativity and discrimination based on group affiliation.";
        } else {
            aiExp = "The AI model did not flag this text as hate speech. While it contains negative language, it lacks direct incitement to violence or specific targeting of a protected group in a demeaning manner, based on its current training.";
        }

        if (isHateSpeech === aiResponseIsHateSpeech) {
            feedback = "Excellent! Your understanding aligns with the AI's analysis.";
            if (isHateSpeech === 'yes') feedback += " This phrase often targets individuals based on their origins.";
            else feedback += " You correctly identified that this isn't hate speech as per current classification standards.";
        } else {
            feedback = "Interesting! Your classification differs from the AI's. Let's look closer.";
        }
        // --- END SIMULATED AI RESPONSE LOGIC ---

        setAiClassification(aiResponseIsHateSpeech);
        setAiExplanation(aiExp);
        setFeedbackMessage(feedback);
        setIsLoading(false); // End loading
        setShowResults(true); // Show results section
    };

    const handleGoBack = () => {
        navigate('/dashboard'); // Navigate back to the Student Dashboard
    };

    const handleAnalyzeAnother = () => {
        // Reset form for new analysis
        setInputText("Some people are just naturally inferior due to their background.");
        setIsHateSpeech(null);
        setReasoning('');
        setShowResults(false);
        setAiClassification(null);
        setAiExplanation('');
        setFeedbackMessage('');
    };

    return (
        <div className={styles.identifierPageContainer}>
            <div className={styles.identifierBox}>
                <h1 className={styles.headerTitle}>Analyze Your Hate Speech</h1>
                <p className={styles.pageSubtitle}>
                    Evaluate the provided text and explain your reasoning.
                </p>

                {isLoading ? (
                    <div className={styles.loadingState}>
                        <div className={styles.spinner}></div>
                        <p>Analyzing your text...</p>
                    </div>
                ) : showResults ? (
                    // --- RESULTS DISPLAY ---
                    <div className={styles.resultsSection}>
                        <div className={styles.resultGroup}>
                            <h3 className={styles.resultTitle}>Text Analyzed:</h3>
                            <p className={styles.resultTextAnalyzed}>{inputText}</p>
                        </div>

                        <div className={styles.comparisonGrid}>
                            <div className={styles.studentColumn}>
                                <h3 className={styles.resultTitle}>Your Analysis:</h3>
                                <p><strong>Classification:</strong> <span className={isHateSpeech === 'yes' ? styles.hateSpeechClass : styles.notHateSpeechClass}>
                                    {isHateSpeech === 'yes' ? 'Yes, it is hate speech' : 'No, it is not hate speech'}
                                </span></p>
                                <p><strong>Your Reasoning:</strong></p>
                                <p className={styles.reasoningText}>{reasoning}</p>
                            </div>

                            <div className={styles.aiColumn}>
                                <h3 className={styles.resultTitle}>AI's Analysis:</h3>
                                <p><strong>Classification:</strong> <span className={aiClassification === 'yes' ? styles.hateSpeechClass : styles.notHateSpeechClass}>
                                    {aiClassification === 'yes' ? 'Yes, it is hate speech' : 'No, it is not hate speech'}
                                </span></p>
                                <p><strong>AI's Explanation:</strong></p>
                                <p className={styles.reasoningText}>{aiExplanation}</p>
                            </div>
                        </div>
                        
                        <div className={styles.feedbackSection}>
                            <h3 className={styles.resultTitle}>Feedback:</h3>
                            <p className={styles.feedbackMessage}>{feedbackMessage}</p>
                        </div>

                        <button 
                            className={`${styles.submitButton} ${animatedButtonStyles.animatedButton}`} 
                            onClick={handleAnalyzeAnother}
                        >
                            Analyze Another Text
                        </button>
                        <button type="button" className={styles.backButton} onClick={handleGoBack}>
                            ← Back to Dashboard
                        </button>
                    </div>
                ) : (
                    // --- INPUT FORM ---
                    <form onSubmit={handleSubmit} className={styles.analysisForm}>
                        <div className={styles.inputGroup}>
                            <label htmlFor="inputText" className={styles.label}>Text to Analyze:</label>
                            <textarea
                                id="inputText"
                                className={styles.textAreaInput}
                                value={inputText}
                                onChange={(e) => setInputText(e.target.value)}
                                rows="8"
                                required
                            ></textarea>
                        </div>

                        <div className={styles.inputGroup}>
                            <label className={styles.label}>Do you think this is Hate Speech?</label>
                            <div className={styles.radioGroup}>
                                <label className={styles.radioLabel}>
                                    <input
                                        type="radio"
                                        name="isHateSpeech"
                                        value="yes"
                                        checked={isHateSpeech === 'yes'}
                                        onChange={(e) => setIsHateSpeech(e.target.value)}
                                        className={styles.radioInput}
                                    />
                                    Yes, it is hate speech
                                </label>
                                <label className={styles.radioLabel}>
                                    <input
                                        type="radio"
                                        name="isHateSpeech"
                                        value="no"
                                        checked={isHateSpeech === 'no'}
                                        onChange={(e) => setIsHateSpeech(e.target.value)}
                                        className={styles.radioInput}
                                    />
                                    No, it is not hate speech
                                </label>
                            </div>
                        </div>

                        <div className={styles.inputGroup}>
                            <label htmlFor="reasoning" className={styles.label}>Your Reasoning:</label>
                            <textarea
                                id="reasoning"
                                className={styles.textAreaInput}
                                value={reasoning}
                                onChange={(e) => setReasoning(e.target.value)}
                                rows="5"
                                placeholder="Explain why you think it is or isn't hate speech..."
                                required
                            ></textarea>
                        </div>

                        <button type="submit" className={`${styles.submitButton} ${animatedButtonStyles.animatedButton}`}>
                            Submit Analysis
                        </button>
                        <button type="button" className={styles.backButton} onClick={handleGoBack}>
                            ← Back to Dashboard
                        </button>
                    </form>
                )}
            </div>
        </div>
    );
};

export default HateSpeechIdentifier;