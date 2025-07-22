import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './MultiModelPrediction.module.css';

const MultiModelPrediction = () => {
    const navigate = useNavigate();
    const [inputText, setInputText] = useState(
        "Some people are just naturally inferior due to their background."
    );
    const [userClassification, setUserClassification] = useState(null);
    const [userReasoning, setUserReasoning] = useState('');
    const [selectedAIModel, setSelectedAIModel] = useState('all'); // New state for AI model selection
    const [isLoading, setIsLoading] = useState(false);
    const [showResults, setShowResults] = useState(false);
    const [modelPredictions, setModelPredictions] = useState([]);
    const [selectedModel, setSelectedModel] = useState(null);
    const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);

    const aiModels = [
        {
            id: 'hate-speech-detector',
            name: 'Hate Speech Detector',
            description: 'Original hate speech classification model',
            color: '#FF6B6B',
            icon: '🎯'
        },
        {
            id: 'bert-base',
            name: 'BERT Base',
            description: 'General purpose transformer model',
            color: '#4ECDC4',
            icon: '🤖'
        },
        {
            id: 'roberta-hate',
            name: 'RoBERTa Hate Detection',
            description: 'Specialized hate speech detection model',
            color: '#45B7D1',
            icon: '🔍'
        },
        {
            id: 'xlnet-social',
            name: 'XLNet Social',
            description: 'Social media content analysis model',
            color: '#96CEB4',
            icon: '📱'
        },
        {
            id: 'distilbert-fast',
            name: 'DistilBERT Fast',
            description: 'Lightweight and fast classification model',
            color: '#FFB347',
            icon: '⚡'
        }
    ];

    const handleSubmit = async () => {
        if (userClassification === null) {
            alert("Please select whether you think the text is hate speech or not.");
            return;
        }
        if (!userReasoning.trim()) {
            alert("Please provide your reasoning.");
            return;
        }

        setIsLoading(true);
        setShowResults(false);

        // Simulate API call delay
        await new Promise(resolve => setTimeout(resolve, 3000));

        let modelsToAnalyze = [];
        
        if (selectedAIModel === 'all') {
            modelsToAnalyze = aiModels;
        } else {
            modelsToAnalyze = aiModels.filter(model => model.id === selectedAIModel);
        }

        const predictions = modelsToAnalyze.map(model => {
            let isHateSpeech, confidence, explanation;
            
            // Special logic for the original hate speech detector to maintain consistency
            if (model.id === 'hate-speech-detector') {
                isHateSpeech = Math.random() > 0.5; // Random AI response like in original
                confidence = Math.random() * 0.3 + 0.7; // 70-100% confidence
                
                if (isHateSpeech) {
                    explanation = "The AI model identified phrases implying inherent negativity and discrimination based on group affiliation.";
                } else {
                    explanation = "The AI model did not flag this text as hate speech. While it contains negative language, it lacks direct incitement to violence or specific targeting of a protected group in a demeaning manner, based on its current training.";
                }
            } else {
                // Enhanced logic for other models
                isHateSpeech = Math.random() > 0.4; // 60% chance of hate speech
                confidence = Math.random() * 0.3 + 0.7; // 70-100% confidence
                
                if (isHateSpeech) {
                    const explanations = [
                        "This text contains language that suggests inherent inferiority based on background, which constitutes discriminatory speech.",
                        "The phrase implies systematic devaluation of individuals based on their origins, indicating hate speech patterns.",
                        "Language suggesting 'natural inferiority' based on background characteristics aligns with hate speech indicators.",
                        "The text demonstrates bias against groups based on background, meeting criteria for hate speech classification."
                    ];
                    explanation = explanations[Math.floor(Math.random() * explanations.length)];
                } else {
                    const explanations = [
                        "While negative, the text lacks explicit targeting of protected groups or incitement to violence.",
                        "The language is problematic but doesn't meet the threshold for hate speech under current definitions.",
                        "This appears to be an opinion rather than targeted hate speech, despite its negative nature.",
                        "The text shows bias but lacks the specific targeting required for hate speech classification."
                    ];
                    explanation = explanations[Math.floor(Math.random() * explanations.length)];
                }
            }

            return {
                modelId: model.id,
                isHateSpeech,
                confidence: Math.round(confidence * 100),
                explanation,
                processingTime: Math.random() * 200 + 100 // 100-300ms
            };
        });

        setModelPredictions(predictions);
        setIsLoading(false);
        setShowResults(true);
    };

    const handleModelSelection = (modelId) => {
        setSelectedModel(modelId);
        setFeedbackSubmitted(false);
    };

    const handleSubmitFeedback = async () => {
        if (!selectedModel) {
            alert("Please select your preferred model prediction first.");
            return;
        }

        // Simulate feedback submission
        setIsLoading(true);
        await new Promise(resolve => setTimeout(resolve, 1000));

        // In real app, this would send to backend:
        // await fetch('/api/feedback', {
        //     method: 'POST',
        //     body: JSON.stringify({
        //         text: inputText,
        //         userClassification,
        //         userReasoning,
        //         selectedModel,
        //         selectedAIModel,
        //         timestamp: new Date().toISOString()
        //     })
        // });

        setFeedbackSubmitted(true);
        setIsLoading(false);
    };

    const handleAnalyzeAnother = () => {
        setInputText("Some people are just naturally inferior due to their background.");
        setUserClassification(null);
        setUserReasoning('');
        setSelectedAIModel('all');
        setShowResults(false);
        setModelPredictions([]);
        setSelectedModel(null);
        setFeedbackSubmitted(false);
    };

    const handleGoBack = () => {
        navigate('/dashboard');
    };

    const getModelById = (id) => aiModels.find(m => m.id === id);

    // Function to determine if we should show single model results (original hate speech detector style)
    const shouldShowSingleModelResults = () => {
        return selectedAIModel === 'hate-speech-detector' && modelPredictions.length === 1;
    };

    // Generate feedback message for single model results
    const generateFeedbackMessage = () => {
        if (modelPredictions.length === 0) return '';
        
        const aiPrediction = modelPredictions[0];
        const userPredictionBool = userClassification === 'yes';
        
        if (userPredictionBool === aiPrediction.isHateSpeech) {
            let message = "Excellent! Your understanding aligns with the AI's analysis.";
            if (aiPrediction.isHateSpeech) {
                message += " This phrase often targets individuals based on their origins.";
            } else {
                message += " You correctly identified that this isn't hate speech as per current classification standards.";
            }
            return message;
        } else {
            return "Interesting! Your classification differs from the AI's. Let's look closer.";
        }
    };

    return (
        <div className={styles.predictionPageContainer}>
            <div className={styles.predictionBox}>
                <h1 className={styles.headerTitle}>Multi-Model Hate Speech Analysis</h1>
                <p className={styles.pageSubtitle}>
                    Compare predictions from multiple AI models and choose the most accurate result.
                </p>

                {isLoading ? (
                    <div className={styles.loadingState}>
                        <div className={styles.spinner}></div>
                        <p>{showResults ? 'Submitting your feedback...' : 'Analyzing text with selected AI models...'}</p>
                    </div>
                ) : showResults ? (
                    <div className={styles.resultsSection}>
                        <div className={styles.resultGroup}>
                            <h3 className={styles.resultTitle}>Text Analyzed:</h3>
                            <p className={styles.resultTextAnalyzed}>{inputText}</p>
                        </div>

                        <div className={styles.userAnalysisSection}>
                            <h3 className={styles.resultTitle}>Your Analysis:</h3>
                            <div className={styles.userAnalysisContent}>
                                <p><strong>Classification:</strong> 
                                    <span className={userClassification === 'yes' ? styles.hateSpeechClass : styles.notHateSpeechClass}>
                                        {userClassification === 'yes' ? 'Yes, it is hate speech' : 'No, it is not hate speech'}
                                    </span>
                                </p>
                                <p><strong>Your Reasoning:</strong></p>
                                <p className={styles.reasoningText}>{userReasoning}</p>
                            </div>
                        </div>

                        {shouldShowSingleModelResults() ? (
                            // Single model results (original hate speech detector style)
                            <div className={styles.singleModelResults}>
                                <div className={styles.comparisonGrid}>
                                    <div className={styles.studentColumn}>
                                        <h3>Your Analysis:</h3>
                                        <p><strong>Classification:</strong> 
                                            <span className={userClassification === 'yes' ? styles.hateSpeechClass : styles.notHateSpeechClass}>
                                                {userClassification === 'yes' ? 'Yes, it is hate speech' : 'No, it is not hate speech'}
                                            </span>
                                        </p>
                                        <p><strong>Your Reasoning:</strong></p>
                                        <p className={styles.reasoningText}>{userReasoning}</p>
                                    </div>

                                    <div className={styles.aiColumn}>
                                        <h3>AI's Analysis:</h3>
                                        <p><strong>Classification:</strong> 
                                            <span className={modelPredictions[0].isHateSpeech ? styles.hateSpeechClass : styles.notHateSpeechClass}>
                                                {modelPredictions[0].isHateSpeech ? 'Yes, it is hate speech' : 'No, it is not hate speech'}
                                            </span>
                                        </p>
                                        <p><strong>AI's Explanation:</strong></p>
                                        <p className={styles.reasoningText}>{modelPredictions[0].explanation}</p>
                                    </div>
                                </div>
                                
                                <div className={styles.feedbackSection}>
                                    <h3 className={styles.resultTitle}>Feedback:</h3>
                                    <p className={styles.feedbackMessage}>{generateFeedbackMessage()}</p>
                                </div>
                            </div>
                        ) : (
                            // Multiple models results
                            <div className={styles.modelsSection}>
                                <h3 className={styles.resultTitle}>AI Model Predictions:</h3>
                                <div className={styles.modelsGrid}>
                                    {modelPredictions.map(prediction => {
                                        const model = getModelById(prediction.modelId);
                                        const isSelected = selectedModel === prediction.modelId;
                                        
                                        return (
                                            <div 
                                                key={prediction.modelId}
                                                className={`${styles.modelCard} ${isSelected ? styles.selected : ''}`}
                                                onClick={() => handleModelSelection(prediction.modelId)}
                                            >
                                                <div className={styles.modelHeader} style={{ borderColor: model.color }}>
                                                    <span className={styles.modelIcon}>{model.icon}</span>
                                                    <div className={styles.modelInfo}>
                                                        <h4 className={styles.modelName}>{model.name}</h4>
                                                        <p className={styles.modelDescription}>{model.description}</p>
                                                    </div>
                                                    <div className={styles.confidenceScore} style={{ color: model.color }}>
                                                        {prediction.confidence}%
                                                    </div>
                                                </div>
                                                
                                                <div className={styles.modelPrediction}>
                                                    <p className={styles.predictionResult}>
                                                        <strong>Classification:</strong>
                                                        <span className={prediction.isHateSpeech ? styles.hateSpeechClass : styles.notHateSpeechClass}>
                                                            {prediction.isHateSpeech ? 'Hate Speech' : 'Not Hate Speech'}
                                                        </span>
                                                    </p>
                                                    <p className={styles.predictionExplanation}>
                                                        <strong>Explanation:</strong> {prediction.explanation}
                                                    </p>
                                                    <p className={styles.processingTime}>
                                                        Processing time: {Math.round(prediction.processingTime)}ms
                                                    </p>
                                                </div>
                                                
                                                {isSelected && (
                                                    <div className={styles.selectionIndicator}>
                                                        <span>✓ Selected as preferred prediction</span>
                                                    </div>
                                                )}
                                            </div>
                                        );
                                    })}
                                </div>

                                {selectedModel && !feedbackSubmitted && (
                                    <div className={styles.feedbackSection}>
                                        <h3 className={styles.resultTitle}>Submit Your Preference:</h3>
                                        <p className={styles.feedbackMessage}>
                                            You've selected <strong>{getModelById(selectedModel).name}</strong> as the most accurate prediction.
                                        </p>
                                        <button 
                                            className={styles.submitFeedbackButton}
                                            onClick={handleSubmitFeedback}
                                            disabled={isLoading}
                                        >
                                            Submit Feedback
                                        </button>
                                    </div>
                                )}

                                {feedbackSubmitted && (
                                    <div className={styles.successMessage}>
                                        <h3 className={styles.resultTitle}>Thank You!</h3>
                                        <p>Your feedback has been recorded. This helps improve our AI models' accuracy.</p>
                                    </div>
                                )}
                            </div>
                        )}

                        <div className={styles.actionButtons}>
                            <button 
                                className={styles.analyzeAnotherButton}
                                onClick={handleAnalyzeAnother}
                            >
                                Analyze Another Text
                            </button>
                            <button 
                                className={styles.backButton} 
                                onClick={handleGoBack}
                            >
                                ← Back to Dashboard
                            </button>
                        </div>
                    </div>
                ) : (
                    <div className={styles.analysisForm}>
                        <div className={styles.inputGroup}>
                            <label htmlFor="inputText" className={styles.label}>Text to Analyze:</label>
                            <textarea
                                id="inputText"
                                className={styles.textAreaInput}
                                value={inputText}
                                onChange={(e) => setInputText(e.target.value)}
                                rows="8"
                                required
                            />
                        </div>

                        <div className={styles.inputGroup}>
                            <label className={styles.label}>Do you think this is Hate Speech?</label>
                            <div className={styles.radioGroup}>
                                <label className={styles.radioLabel}>
                                    <input
                                        type="radio"
                                        name="isHateSpeech"
                                        value="yes"
                                        checked={userClassification === 'yes'}
                                        onChange={(e) => setUserClassification(e.target.value)}
                                        className={styles.radioInput}
                                    />
                                    Yes, it is hate speech
                                </label>
                                <label className={styles.radioLabel}>
                                    <input
                                        type="radio"
                                        name="isHateSpeech"
                                        value="no"
                                        checked={userClassification === 'no'}
                                        onChange={(e) => setUserClassification(e.target.value)}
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
                                value={userReasoning}
                                onChange={(e) => setUserReasoning(e.target.value)}
                                rows="5"
                                placeholder="Explain why you think it is or isn't hate speech..."
                                required
                            />
                        </div>

                        <div className={styles.inputGroup}>
                            <div className={styles.aiModelSelect}>
                                <label htmlFor="aiModelSelect" className={styles.label}>Choose AI Model(s) for Analysis:</label>
                                <select
                                    id="aiModelSelect"
                                    className={styles.aiModelDropdown}
                                    value={selectedAIModel}
                                    onChange={(e) => setSelectedAIModel(e.target.value)}
                                >
                                    <option value="all">All Models (Compare Multiple)</option>
                                    {aiModels.map(model => (
                                        <option key={model.id} value={model.id}>
                                            {model.name} - {model.description}
                                        </option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        <button 
                            className={styles.submitButton}
                            onClick={handleSubmit}
                        >
                            {selectedAIModel === 'all' ? 'Analyze with Multiple Models' : 'Analyze with Selected Model'}
                        </button>
                        <button 
                            className={styles.backButton} 
                            onClick={handleGoBack}
                        >
                            ← Back to Dashboard
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
};

export default MultiModelPrediction;