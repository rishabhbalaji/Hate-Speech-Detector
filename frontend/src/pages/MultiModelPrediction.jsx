import React, { useState } from 'react';

const MultiModelPrediction = () => {
    const [inputText, setInputText] = useState(
        "Some people are just naturally inferior due to their background."
    );
    const [userClassification, setUserClassification] = useState(null);
    const [userReasoning, setUserReasoning] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [showResults, setShowResults] = useState(false);
    const [modelPredictions, setModelPredictions] = useState([]);
    const [selectedModel, setSelectedModel] = useState(null);
    const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);

    const aiModels = [
        {
            id: 'bert-base',
            name: 'BERT Base',
            description: 'General purpose transformer model',
            color: '#FF6B6B',
            icon: '🤖'
        },
        {
            id: 'roberta-hate',
            name: 'RoBERTa Hate Detection',
            description: 'Specialized hate speech detection model',
            color: '#4ECDC4',
            icon: '🔍'
        },
        {
            id: 'xlnet-social',
            name: 'XLNet Social',
            description: 'Social media content analysis model',
            color: '#45B7D1',
            icon: '📱'
        },
        {
            id: 'distilbert-fast',
            name: 'DistilBERT Fast',
            description: 'Lightweight and fast classification model',
            color: '#96CEB4',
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

        // Simulate API calls to multiple models
        await new Promise(resolve => setTimeout(resolve, 3000));

        // Generate varied predictions from different models
        const predictions = aiModels.map(model => {
            const isHateSpeech = Math.random() > 0.4; // 60% chance of hate speech
            const confidence = Math.random() * 0.3 + 0.7; // 70-100% confidence
            
            let explanation = '';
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

        // In app, this would send to backend:
        // await fetch('/api/feedback', {
        //     method: 'POST',
        //     body: JSON.stringify({
        //         text: inputText,
        //         userClassification,
        //         userReasoning,
        //         selectedModel,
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
        setShowResults(false);
        setModelPredictions([]);
        setSelectedModel(null);
        setFeedbackSubmitted(false);
    };

    const getModelById = (id) => aiModels.find(m => m.id === id);

    return (
        <div className="predictionPageContainer">
            <div className="predictionBox">
                <h1 className="headerTitle">Multi-Model Hate Speech Analysis</h1>
                <p className="pageSubtitle">
                    Compare predictions from multiple AI models and choose the most accurate result.
                </p>

                {isLoading ? (
                    <div className="loadingState">
                        <div className="spinner"></div>
                        <p>{showResults ? 'Submitting your feedback...' : 'Analyzing text with multiple AI models...'}</p>
                    </div>
                ) : showResults ? (
                    <div className="resultsSection">
                        <div className="resultGroup">
                            <h3 className="resultTitle">Text Analyzed:</h3>
                            <p className="resultTextAnalyzed">{inputText}</p>
                        </div>

                        <div className="userAnalysisSection">
                            <h3 className="resultTitle">Your Analysis:</h3>
                            <div className="userAnalysisContent">
                                <p><strong>Classification:</strong> 
                                    <span className={userClassification === 'yes' ? 'hateSpeechClass' : 'notHateSpeechClass'}>
                                        {userClassification === 'yes' ? 'Yes, it is hate speech' : 'No, it is not hate speech'}
                                    </span>
                                </p>
                                <p><strong>Your Reasoning:</strong></p>
                                <p className="reasoningText">{userReasoning}</p>
                            </div>
                        </div>

                        <div className="modelsSection">
                            <h3 className="resultTitle">AI Model Predictions:</h3>
                            <div className="modelsGrid">
                                {modelPredictions.map(prediction => {
                                    const model = getModelById(prediction.modelId);
                                    const isSelected = selectedModel === prediction.modelId;
                                    
                                    return (
                                        <div 
                                            key={prediction.modelId}
                                            className={`modelCard ${isSelected ? 'selected' : ''}`}
                                            onClick={() => handleModelSelection(prediction.modelId)}
                                        >
                                            <div className="modelHeader" style={{ borderColor: model.color }}>
                                                <span className="modelIcon">{model.icon}</span>
                                                <div className="modelInfo">
                                                    <h4 className="modelName">{model.name}</h4>
                                                    <p className="modelDescription">{model.description}</p>
                                                </div>
                                                <div className="confidenceScore" style={{ color: model.color }}>
                                                    {prediction.confidence}%
                                                </div>
                                            </div>
                                            
                                            <div className="modelPrediction">
                                                <p className="predictionResult">
                                                    <strong>Classification:</strong>
                                                    <span className={prediction.isHateSpeech ? 'hateSpeechClass' : 'notHateSpeechClass'}>
                                                        {prediction.isHateSpeech ? 'Hate Speech' : 'Not Hate Speech'}
                                                    </span>
                                                </p>
                                                <p className="predictionExplanation">
                                                    <strong>Explanation:</strong> {prediction.explanation}
                                                </p>
                                                <p className="processingTime">
                                                    Processing time: {Math.round(prediction.processingTime)}ms
                                                </p>
                                            </div>
                                            
                                            {isSelected && (
                                                <div className="selectionIndicator">
                                                    <span>✓ Selected as preferred prediction</span>
                                                </div>
                                            )}
                                        </div>
                                    );
                                })}
                            </div>
                        </div>

                        {selectedModel && !feedbackSubmitted && (
                            <div className="feedbackSection">
                                <h3 className="resultTitle">Submit Your Preference:</h3>
                                <p className="feedbackMessage">
                                    You've selected <strong>{getModelById(selectedModel).name}</strong> as the most accurate prediction.
                                </p>
                                <button 
                                    className="submitFeedbackButton"
                                    onClick={handleSubmitFeedback}
                                    disabled={isLoading}
                                >
                                    Submit Feedback
                                </button>
                            </div>
                        )}

                        {feedbackSubmitted && (
                            <div className="successMessage">
                                <h3 className="resultTitle">Thank You!</h3>
                                <p>Your feedback has been recorded. This helps improve our AI models' accuracy.</p>
                            </div>
                        )}

                        <div className="actionButtons">
                            <button 
                                className="analyzeAnotherButton"
                                onClick={handleAnalyzeAnother}
                            >
                                Analyze Another Text
                            </button>
                            <button 
                                className="backButton" 
                                onClick={() => console.log('Navigate back to dashboard')}
                            >
                                ← Back to Dashboard
                            </button>
                        </div>
                    </div>
                ) : (
                    <div className="analysisForm">
                        <div className="inputGroup">
                            <label htmlFor="inputText" className="label">Text to Analyze:</label>
                            <textarea
                                id="inputText"
                                className="textAreaInput"
                                value={inputText}
                                onChange={(e) => setInputText(e.target.value)}
                                rows="8"
                                required
                            />
                        </div>

                        <div className="inputGroup">
                            <label className="label">Do you think this is Hate Speech?</label>
                            <div className="radioGroup">
                                <label className="radioLabel">
                                    <input
                                        type="radio"
                                        name="isHateSpeech"
                                        value="yes"
                                        checked={userClassification === 'yes'}
                                        onChange={(e) => setUserClassification(e.target.value)}
                                        className="radioInput"
                                    />
                                    Yes, it is hate speech
                                </label>
                                <label className="radioLabel">
                                    <input
                                        type="radio"
                                        name="isHateSpeech"
                                        value="no"
                                        checked={userClassification === 'no'}
                                        onChange={(e) => setUserClassification(e.target.value)}
                                        className="radioInput"
                                    />
                                    No, it is not hate speech
                                </label>
                            </div>
                        </div>

                        <div className="inputGroup">
                            <label htmlFor="reasoning" className="label">Your Reasoning:</label>
                            <textarea
                                id="reasoning"
                                className="textAreaInput"
                                value={userReasoning}
                                onChange={(e) => setUserReasoning(e.target.value)}
                                rows="5"
                                placeholder="Explain why you think it is or isn't hate speech..."
                                required
                            />
                        </div>

                        <button 
                            className="submitButton"
                            onClick={handleSubmit}
                        >
                            Analyze with Multiple Models
                        </button>
                        <button 
                            className="backButton" 
                            onClick={() => console.log('Navigate back to dashboard')}
                        >
                            ← Back to Dashboard
                        </button>
                    </div>
                )}
            </div>

            <style jsx>{`
                :root {
                    --page-bg: #E8E8E8;
                    --page-text: #030303;
                    --box-bg: #030303;
                    --box-text: #E8E8E8;
                    --accent-orange: #FC8337;
                    --accent-cyan: #1FBFCF;
                    --accent-lime: #c2e812;
                    --border-subtle: rgba(232, 232, 232, 0.2);
                    --shadow-color: rgba(0, 0, 0, 0.4);
                    --positive-color: var(--accent-lime);
                    --negative-color: var(--accent-orange);
                }

                .predictionPageContainer {
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    min-height: 100dvh;
                    color: var(--page-text);
                    font-family: "Tilt Neon", sans-serif;
                    background-color: var(--page-bg);
                    padding: 20px;
                    box-sizing: border-box;
                }

                .predictionBox {
                    background-color: var(--box-bg);
                    color: var(--box-text);
                    padding: 40px;
                    border-radius: 12px;
                    box-shadow: 0 10px 30px var(--shadow-color);
                    text-align: center;
                    max-width: 1200px;
                    width: 100%;
                    border: 1px solid var(--border-subtle);
                    box-sizing: border-box;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                }

                .headerTitle {
                    font-size: 2.8em;
                    color: var(--accent-orange);
                    margin-bottom: 10px;
                    font-weight: 700;
                    letter-spacing: -0.03em;
                    font-family: "Audiowide", sans-serif;
                }

                .pageSubtitle {
                    font-size: 1.1em;
                    color: var(--box-text);
                    margin-bottom: 40px;
                }

                .analysisForm {
                    display: flex;
                    flex-direction: column;
                    gap: 25px;
                    text-align: left;
                    width: 100%;
                    max-width: 600px;
                }

                .inputGroup {
                    display: flex;
                    flex-direction: column;
                }

                .label {
                    font-size: 1.05em;
                    color: var(--box-text);
                    margin-bottom: 10px;
                    font-weight: 600;
                }

                .textAreaInput {
                    width: 100%;
                    padding: 15px;
                    border: 1px solid var(--border-subtle);
                    border-radius: 8px;
                    background-color: rgba(232, 232, 232, 0.05);
                    color: var(--box-text);
                    font-size: 1em;
                    font-family: "Tilt Neon", sans-serif;
                    resize: vertical;
                    outline: none;
                    box-sizing: border-box;
                    transition: border-color 0.2s ease, box-shadow 0.2s ease;
                }

                .textAreaInput:focus {
                    border-color: var(--accent-cyan);
                    box-shadow: 0 0 0 3px rgba(31, 191, 207, 0.2);
                }

                .radioGroup {
                    display: flex;
                    gap: 20px;
                    flex-wrap: wrap;
                    margin-top: 5px;
                }

                .radioLabel {
                    display: flex;
                    align-items: center;
                    cursor: pointer;
                    font-size: 1em;
                    color: var(--box-text);
                    padding: 8px 0;
                }

                .radioInput {
                    margin-right: 10px;
                    appearance: none;
                    width: 18px;
                    height: 18px;
                    border: 2px solid var(--accent-cyan);
                    border-radius: 50%;
                    display: grid;
                    place-content: center;
                    transition: border-color 0.2s ease, background-color 0.2s ease;
                }

                .radioInput::before {
                    content: '';
                    width: 10px;
                    height: 10px;
                    border-radius: 50%;
                    background-color: var(--accent-cyan);
                    transform: scale(0);
                    transition: transform 0.2s ease;
                }

                .radioInput:checked::before {
                    transform: scale(1);
                }

                .radioInput:checked {
                    background-color: var(--accent-cyan);
                    border-color: var(--accent-cyan);
                }

                .submitButton {
                    padding: 15px 30px;
                    font-size: 1.2em;
                    background: linear-gradient(135deg, var(--accent-orange), #FF6B35);
                    color: var(--box-bg);
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-weight: 600;
                    font-family: "Tilt Neon", sans-serif;
                    transition: all 0.3s ease;
                    align-self: center;
                    margin-top: 15px;
                }

                .submitButton:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(252, 131, 55, 0.4);
                }

                .backButton {
                    background: none;
                    border: none;
                    color: var(--accent-cyan);
                    font-size: 0.9em;
                    margin-top: 15px;
                    cursor: pointer;
                    text-decoration: underline;
                    transition: color 0.2s ease;
                    align-self: center;
                }

                .backButton:hover {
                    color: var(--accent-orange);
                }

                .loadingState {
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    min-height: 200px;
                    color: var(--box-text);
                    font-size: 1.2em;
                    gap: 15px;
                }

                .spinner {
                    border: 4px solid rgba(232, 232, 232, 0.3);
                    border-top-color: transparent;
                    border-radius: 50%;
                    width: 40px;
                    height: 40px;
                    animation: spin 0.5s linear infinite;
                }

                @keyframes spin {
                    0% { transform: rotate(0deg); border-top-color: var(--accent-orange); }
                    25% { border-top-color: var(--accent-cyan); }
                    50% { border-top-color: var(--accent-lime); }
                    75% { border-top-color: var(--box-text); }
                    100% { transform: rotate(360deg); border-top-color: var(--accent-orange); }
                }

                .resultsSection {
                    display: flex;
                    flex-direction: column;
                    gap: 25px;
                    text-align: left;
                    width: 100%;
                }

                .resultGroup {
                    background-color: rgba(232, 232, 232, 0.05);
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid var(--border-subtle);
                }

                .resultTitle {
                    font-size: 1.5em;
                    color: var(--accent-orange);
                    margin-bottom: 15px;
                    font-weight: 600;
                    font-family: "Audiowide", sans-serif;
                }

                .resultTextAnalyzed {
                    background-color: rgba(31, 191, 207, 0.1);
                    padding: 15px;
                    border-radius: 8px;
                    font-size: 1.1em;
                    font-style: italic;
                    white-space: pre-wrap;
                    word-break: break-word;
                    color: var(--box-text);
                    border: 1px dashed var(--accent-cyan);
                }

                .userAnalysisSection {
                    background-color: rgba(232, 232, 232, 0.05);
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid var(--border-subtle);
                }

                .userAnalysisContent p {
                    margin-bottom: 10px;
                    font-size: 1em;
                    line-height: 1.5;
                }

                .userAnalysisContent p strong {
                    color: var(--accent-lime);
                }

                .reasoningText {
                    white-space: pre-wrap;
                    word-break: break-word;
                    font-size: 0.95em;
                    color: rgba(232, 232, 232, 0.8);
                    line-height: 1.4;
                }

                .hateSpeechClass {
                    color: var(--negative-color);
                    font-weight: 700;
                }

                .notHateSpeechClass {
                    color: var(--positive-color);
                    font-weight: 700;
                }

                .modelsSection {
                    margin-top: 20px;
                }

                .modelsGrid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                    gap: 20px;
                    margin-top: 20px;
                }

                .modelCard {
                    background-color: rgba(232, 232, 232, 0.03);
                    border: 2px solid var(--border-subtle);
                    border-radius: 12px;
                    padding: 20px;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    position: relative;
                }

                .modelCard:hover {
                    border-color: var(--accent-cyan);
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
                }

                .modelCard.selected {
                    border-color: var(--accent-lime);
                    background-color: rgba(194, 232, 18, 0.1);
                }

                .modelHeader {
                    display: flex;
                    align-items: center;
                    margin-bottom: 15px;
                    padding-bottom: 10px;
                    border-bottom: 1px solid var(--border-subtle);
                }

                .modelIcon {
                    font-size: 2em;
                    margin-right: 15px;
                }

                .modelInfo {
                    flex: 1;
                }

                .modelName {
                    font-size: 1.2em;
                    font-weight: 600;
                    color: var(--box-text);
                    margin: 0 0 5px 0;
                    font-family: "Audiowide", sans-serif;
                }

                .modelDescription {
                    font-size: 0.9em;
                    color: rgba(232, 232, 232, 0.7);
                    margin: 0;
                }

                .confidenceScore {
                    font-size: 1.3em;
                    font-weight: 700;
                    text-align: right;
                }

                .modelPrediction {
                    margin-bottom: 15px;
                }

                .predictionResult {
                    margin-bottom: 10px;
                    font-size: 1em;
                }

                .predictionResult strong {
                    color: var(--accent-cyan);
                }

                .predictionExplanation {
                    font-size: 0.95em;
                    line-height: 1.4;
                    color: rgba(232, 232, 232, 0.9);
                    margin-bottom: 10px;
                }

                .predictionExplanation strong {
                    color: var(--accent-cyan);
                }

                .processingTime {
                    font-size: 0.85em;
                    color: rgba(232, 232, 232, 0.6);
                    margin: 0;
                }

                .selectionIndicator {
                    background-color: var(--accent-lime);
                    color: var(--box-bg);
                    padding: 8px 12px;
                    border-radius: 6px;
                    font-size: 0.9em;
                    font-weight: 600;
                    text-align: center;
                }

                .feedbackSection {
                    background-color: rgba(194, 232, 18, 0.1);
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid var(--accent-lime);
                    margin-top: 20px;
                    text-align: center;
                }

                .feedbackMessage {
                    font-size: 1.1em;
                    color: var(--box-text);
                    margin-bottom: 15px;
                    line-height: 1.4;
                }

                .submitFeedbackButton {
                    background: var(--accent-lime);
                    color: var(--box-bg);
                    border: none;
                    padding: 12px 25px;
                    border-radius: 8px;
                    font-size: 1.1em;
                    font-weight: 600;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    font-family: "Tilt Neon", sans-serif;
                }

                .submitFeedbackButton:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(194, 232, 18, 0.4);
                }

                .successMessage {
                    background-color: rgba(194, 232, 18, 0.1);
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid var(--accent-lime);
                    margin-top: 20px;
                    text-align: center;
                }

                .successMessage p {
                    font-size: 1.1em;
                    color: var(--box-text);
                    margin: 0;
                }

                .actionButtons {
                    display: flex;
                    gap: 15px;
                    justify-content: center;
                    margin-top: 30px;
                    flex-wrap: wrap;
                }

                .analyzeAnotherButton {
                    background: linear-gradient(135deg, var(--accent-orange), #FF6B35);
                    color: var(--box-bg);
                    border: none;
                    padding: 15px 30px;
                    border-radius: 8px;
                    font-size: 1.1em;
                    font-weight: 600;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    font-family: "Tilt Neon", sans-serif;
                }

                .analyzeAnotherButton:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(252, 131, 55, 0.4);
                }

                @media (max-width: 768px) {
                    .predictionBox {
                        padding: 30px 20px;
                    }

                    .headerTitle {
                        font-size: 2.2em;
                    }

                    .modelsGrid {
                        grid-template-columns: 1fr;
                    }

                    .modelCard {
                        padding: 15px;
                    }

                    .actionButtons {
                        flex-direction: column;
                        align-items: center;
                    }

                    .analyzeAnotherButton {
                        width: 100%;
                        max-width: 300px;
                    }
                }

                @media (max-width: 480px) {
                    .headerTitle {
                        font-size: 1.8em;
                    }

                    .modelHeader {
                        flex-direction: column;
                        text-align: center;
                        gap: 10px;
                    }

                    .modelInfo {
                        text-align: center;
                    }

                    .confidenceScore {
                        text-align: center;
                    }
                }
            `}</style>
        </div>
    );
};

export default MultiModelPrediction;