import React, { useState, useEffect } from 'react';

const NotFoundPage = () => {
    const [countdown, setCountdown] = useState(10);
    const [autoRedirectEnabled, setAutoRedirectEnabled] = useState(true);

    useEffect(() => {
        let countdownInterval;
        
        if (autoRedirectEnabled) {
            countdownInterval = setInterval(() => {
                setCountdown(prev => {
                    if (prev <= 1) {
                        clearInterval(countdownInterval);
                        // In your project, use: navigate('/');
                        console.log('Redirecting to home page');
                        return 0;
                    }
                    return prev - 1;
                });
            }, 1000);
        }

        return () => clearInterval(countdownInterval);
    }, [autoRedirectEnabled]);

    const cancelAutoRedirect = () => {
        setAutoRedirectEnabled(false);
    };

    const handleGoHome = () => {
        // In your project, use: navigate('/');
        console.log('Navigate to home page');
    };

    const handleGoBack = () => {
        // In your project, use: navigate(-1) or navigate('/');
        console.log('Go back in history');
    };

    const handleNavigateTo = (path) => {
        // In your project, use: navigate(path);
        console.log(`Navigate to: ${path}`);
    };

    return (
        <div className="notFoundPageContainer">
            <div className="notFoundBox">
                <div className="iconContainer">
                    <div className="errorIcon">404</div>
                </div>
                
                <h1 className="title">Page Not Found</h1>
                
                <p className="subtitle">
                    The page <code className="pathCode">/some-missing-page</code> doesn't exist.
                </p>

                <p className="description">
                    You might have mistyped the URL or the page may have been moved or deleted.
                </p>

                {/* Auto-redirect notification */}
                {autoRedirectEnabled && (
                    <div className="autoRedirectBox">
                        <p className="autoRedirectText">
                            Redirecting to home page in <span className="countdown">{countdown}</span> seconds
                        </p>
                        <button className="cancelButton" onClick={cancelAutoRedirect}>
                            Cancel Auto-redirect
                        </button>
                    </div>
                )}

                {/* Action buttons */}
                <div className="buttonContainer">
                    <button 
                        className="primaryButton animatedButton"
                        onClick={handleGoHome}
                    >
                        Go to Home Page
                    </button>
                    
                    <button 
                        className="secondaryButton" 
                        onClick={handleGoBack}
                    >
                        Go Back
                    </button>
                </div>

                {/* Suggested navigation */}
                <div className="suggestionsContainer">
                    <h3 className="suggestionsTitle">Or try these pages:</h3>
                    <div className="suggestionsList">
                        <button 
                            className="suggestionButton" 
                            onClick={() => handleNavigateTo('/')}
                        >
                            Home / Login
                        </button>
                        <button 
                            className="suggestionButton" 
                            onClick={() => handleNavigateTo('/dashboard')}
                        >
                            Student Dashboard
                        </button>
                        <button 
                            className="suggestionButton" 
                            onClick={() => handleNavigateTo('/hate-speech-identifier')}
                        >
                            Hate Speech Identifier
                        </button>
                    </div>
                </div>

                {/* Additional help text */}
                <div className="helpText">
                    <p>If you believe this is an error, please contact the Speech Engine support team.</p>
                </div>
            </div>

            <style jsx>{`
                /* CSS Variables based on your theme */
                :root {
                    --page-bg: #E8E8E8;
                    --page-text: #030303;
                    --box-bg: #030303;
                    --box-text: #E8E8E8;
                    --accent-orange: #FC8337;
                    --accent-cyan: #1FBFCF;
                    --accent-lime: #c2e812;
                    --shadow-color: rgba(0, 0, 0, 0.4);
                    --border-subtle: rgba(232, 232, 232, 0.2);
                }

                .notFoundPageContainer {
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

                .notFoundBox {
                    background-color: var(--box-bg);
                    color: var(--box-text);
                    padding: 40px 30px;
                    border-radius: 12px;
                    box-shadow: 0 10px 30px var(--shadow-color);
                    text-align: center;
                    max-width: 600px;
                    width: 100%;
                    border: 1px solid var(--border-subtle);
                    box-sizing: border-box;
                    animation: fadeInUp 0.6s ease-out;
                }

                @keyframes fadeInUp {
                    from {
                        opacity: 0;
                        transform: translateY(30px);
                    }
                    to {
                        opacity: 1;
                        transform: translateY(0);
                    }
                }

                .iconContainer {
                    margin-bottom: 20px;
                }

                .errorIcon {
                    font-size: 4em;
                    color: var(--accent-orange);
                    font-weight: 900;
                    font-family: "Audiowide", sans-serif;
                    text-shadow: 0 0 20px rgba(252, 131, 55, 0.3);
                    animation: pulse 2s infinite;
                }

                @keyframes pulse {
                    0%, 100% {
                        transform: scale(1);
                    }
                    50% {
                        transform: scale(1.05);
                    }
                }

                .title {
                    font-size: 2.5em;
                    color: var(--accent-orange);
                    margin-bottom: 15px;
                    font-weight: 700;
                    letter-spacing: -0.03em;
                    font-family: "Audiowide", sans-serif;
                }

                .subtitle {
                    font-size: 1.1em;
                    color: var(--box-text);
                    margin-bottom: 10px;
                    font-family: "Tilt Neon", sans-serif;
                }

                .pathCode {
                    background-color: rgba(252, 131, 55, 0.1);
                    color: var(--accent-orange);
                    padding: 2px 8px;
                    border-radius: 4px;
                    font-family: 'Courier New', monospace;
                    font-size: 0.9em;
                    border: 1px solid rgba(252, 131, 55, 0.2);
                }

                .description {
                    font-size: 1em;
                    color: rgba(232, 232, 232, 0.8);
                    margin-bottom: 25px;
                    line-height: 1.5;
                }

                .autoRedirectBox {
                    background-color: rgba(31, 191, 207, 0.1);
                    border: 1px solid rgba(31, 191, 207, 0.3);
                    border-radius: 8px;
                    padding: 15px;
                    margin-bottom: 25px;
                    animation: slideIn 0.5s ease-out;
                }

                @keyframes slideIn {
                    from {
                        opacity: 0;
                        transform: translateX(-20px);
                    }
                    to {
                        opacity: 1;
                        transform: translateX(0);
                    }
                }

                .autoRedirectText {
                    margin: 0 0 10px 0;
                    color: var(--accent-cyan);
                    font-size: 0.95em;
                }

                .countdown {
                    font-weight: bold;
                    color: var(--accent-orange);
                    font-size: 1.1em;
                }

                .cancelButton {
                    background: none;
                    border: 1px solid var(--accent-cyan);
                    color: var(--accent-cyan);
                    padding: 8px 16px;
                    border-radius: 4px;
                    cursor: pointer;
                    font-size: 0.9em;
                    transition: all 0.3s ease;
                    font-family: "Tilt Neon", sans-serif;
                }

                .cancelButton:hover {
                    background-color: var(--accent-cyan);
                    color: var(--box-bg);
                }

                .buttonContainer {
                    display: flex;
                    gap: 15px;
                    justify-content: center;
                    flex-wrap: wrap;
                    margin-bottom: 30px;
                }

                .primaryButton {
                    padding: 15px 30px;
                    font-size: 1.1em;
                    background: linear-gradient(135deg, var(--accent-orange), #FF6B35);
                    color: var(--box-bg);
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-weight: 600;
                    font-family: "Tilt Neon", sans-serif;
                    transition: all 0.3s ease;
                    min-width: 160px;
                }

                .primaryButton:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(252, 131, 55, 0.4);
                }

                .secondaryButton {
                    padding: 15px 30px;
                    font-size: 1.1em;
                    background: transparent;
                    color: var(--box-text);
                    border: 2px solid var(--border-subtle);
                    border-radius: 8px;
                    cursor: pointer;
                    font-weight: 600;
                    font-family: "Tilt Neon", sans-serif;
                    transition: all 0.3s ease;
                    min-width: 160px;
                }

                .secondaryButton:hover {
                    border-color: var(--accent-cyan);
                    color: var(--accent-cyan);
                    transform: translateY(-2px);
                }

                .suggestionsContainer {
                    margin-bottom: 25px;
                }

                .suggestionsTitle {
                    font-size: 1.1em;
                    color: var(--box-text);
                    margin-bottom: 15px;
                    font-family: "Tilt Neon", sans-serif;
                }

                .suggestionsList {
                    display: flex;
                    flex-direction: column;
                    gap: 10px;
                    align-items: center;
                }

                .suggestionButton {
                    background: rgba(232, 232, 232, 0.05);
                    border: 1px solid var(--border-subtle);
                    color: var(--box-text);
                    padding: 12px 20px;
                    border-radius: 6px;
                    cursor: pointer;
                    font-size: 0.95em;
                    font-family: "Tilt Neon", sans-serif;
                    transition: all 0.3s ease;
                    min-width: 200px;
                }

                .suggestionButton:hover {
                    background-color: rgba(31, 191, 207, 0.1);
                    border-color: var(--accent-cyan);
                    color: var(--accent-cyan);
                }

                .helpText {
                    margin-top: 20px;
                    padding-top: 20px;
                    border-top: 1px solid var(--border-subtle);
                }

                .helpText p {
                    font-size: 0.9em;
                    color: rgba(232, 232, 232, 0.6);
                    margin: 0;
                    font-style: italic;
                }

                .animatedButton {
                    background: linear-gradient(135deg, var(--accent-orange), #FF6B35);
                    color: var(--box-bg);
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-weight: 600;
                    font-family: "Tilt Neon", sans-serif;
                    transition: all 0.3s ease;
                    position: relative;
                    overflow: hidden;
                }

                .animatedButton::before {
                    content: '';
                    position: absolute;
                    top: 0;
                    left: -100%;
                    width: 100%;
                    height: 100%;
                    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
                    transition: left 0.6s ease;
                }

                .animatedButton:hover::before {
                    left: 100%;
                }

                .animatedButton:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(252, 131, 55, 0.4);
                }

                .animatedButton:active {
                    transform: translateY(0);
                }

                @media (max-width: 768px) {
                    .notFoundBox {
                        padding: 30px 20px;
                        margin: 10px;
                    }

                    .title {
                        font-size: 2em;
                    }

                    .errorIcon {
                        font-size: 3em;
                    }

                    .buttonContainer {
                        flex-direction: column;
                        align-items: center;
                    }

                    .primaryButton,
                    .secondaryButton {
                        width: 100%;
                        max-width: 280px;
                    }

                    .suggestionButton {
                        width: 100%;
                        max-width: 280px;
                    }
                }

                @media (max-width: 480px) {
                    .notFoundPageContainer {
                        padding: 10px;
                    }

                    .notFoundBox {
                        padding: 25px 15px;
                    }

                    .title {
                        font-size: 1.8em;
                    }

                    .errorIcon {
                        font-size: 2.5em;
                    }

                    .pathCode {
                        display: block;
                        margin: 5px 0;
                        word-break: break-all;
                    }
                }
            `}</style>
        </div>
    );
};

export default NotFoundPage;