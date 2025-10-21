# Hate Speech Detector - Full-Stack AI Application

A high-performance, full-stack application designed to detect and analyze hate speech in real-time. This project features a modern **React** frontend (built with Vite), a scalable **FastAPI** backend, and a powerful multi-model API leveraging **Transformers (Hugging Face)**, **scikit-learn**, and **Google's Gemini** for state-of-the-art text classification.

This application also includes a secure **MongoDB** database for user management and **JWT (JSON Web Token)** authentication.

![Project Screenshot](httpsor://via.placeholder.com/800x400.png?text=Add+a+GIF+or+Screenshot+of+your+app+here)

## Features

* **Real-time Hate Speech Classification**: Instant analysis of text inputs.
* **Multi-Model API**: Leverages several ML models (including Transformers and Google Gemini) for robust and accurate predictions.
* **Secure User Authentication**: Full auth system with user registration, login, and protected routes using JWT.
* **Persistent Storage**: User data and other application data are stored in a MongoDB database.
* **Decoupled Full-Stack Architecture**: A fast, modern, and scalable stack.
    * **Frontend**: React + Vite
    * **Backend**: FastAPI (Python)
* **Clean, Responsive UI**: A simple and effective user interface built with React.

## Tech Stack

This project is built with a powerful and modern technology stack.

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | [**React**](https://reactjs.org/) (v19) | A JavaScript library for building user interfaces. |
| **Frontend Build**| [**Vite**](https://vitejs.dev/) | A blazing-fast frontend build tool. |
| **Routing** | [**React Router**](https://reactrouter.com/) | Client-side routing for the React application. |
| **Backend** | [**FastAPI**](https://fastapi.tiangolo.com/) | A high-performance Python web framework for building APIs. |
| **Server** | [**Uvicorn**](https://www.uvicorn.org/) | An ASGI server for running FastAPI. |
| **ML: Transformers** | [**Hugging Face**](https://huggingface.co/transformers) / [**PyTorch**](https://pytorch.org/) | For state-of-the-art Transformer-based models (e.g., BERT). |
| **ML: LLM** | [**Google Gemini**](https://ai.google.dev/) | Utilizes the Google Generative AI API for advanced classification. |
| **ML: Classical** | [**Scikit-learn**](https://scikit-learn.org/) | For traditional machine learning models and pipelines. |
| **Database** | [**MongoDB**](https://www.mongodb.com/) | A NoSQL database for storing user and application data. |
| **Authentication**| [**JWT**](https://jwt.io/) + **Passlib** | For creating and verifying secure user authentication tokens. |

## Local Development & Setup

To run this project, you must run the `frontend` and `backend` services separately in two different terminal windows.

---

### 1. Backend Setup (FastAPI)

The backend provides the API and serves the machine learning models.

1.  **Navigate to the backend directory:**
    ```bash
    cd backend
    ```

2.  **Create and activate a Python virtual environment:**
    ```bash
    # Create the environment
    python -m venv venv
    
    # Activate on Windows (PowerShell)
    .\venv\Scripts\Activate.ps1
    
    # Activate on macOS/Linux
    source venv/bin/activate
    ```

3.  **Install all required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Create your environment file:**
    Create a file named `.env` in the `backend` directory. You will need to add your MongoDB connection string and a JWT secret key.
    ```env
    # backend/.env
    MONGO_DB_URL="your_mongodb_connection_string"
    SECRET_KEY="your_super_strong_secret_key"
    ALGORITHM="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    GOOGLE_API_KEY="your_google_gemini_api_key"
    ```

5.  **Run the FastAPI server:**
    *(Note: Replace `main` with the name of your main Python file if it's different, e.g., `app.py` -> `app:app`)*
    ```bash
    uvicorn main:app --reload
    ```
    The API will now be running on `http://127.0.0.1:8000` and will auto-reload on changes. You can access the API docs at `http://127.0.0.1:8000/docs`.

---

### 2. Frontend Setup (React)

The frontend provides the user interface.

1.  **Navigate to the frontend directory (in a new terminal):**
    ```bash
    cd frontend
    ```

2.  **Install all node modules:**
    ```bash
    npm install
    ```

3.  **Start the Vite development server:**
    ```bash
    npm run dev
    ```
    The application will now be running on `http://localhost:5173` (or the port specified in your terminal) and will connect to your backend API.

## Machine Learning Models

This project uses a multi-pronged approach to machine learning for robust classification:

1.  **Transformer Models**: Utilizes pre-trained models from the Hugging Face hub (via `transformers` and `torch`) for high-accuracy deep learning classification.
2.  **Google Gemini**: Connects to the `google-generativeai` API to leverage a powerful large language model (LLM) for classification.
3.  **Classical ML**: Implements `scikit-learn` pipelines for baseline models (e.g., Logistic Regression, SVM) which are often fast and effective.

The logic for switching between or combining these models is handled within the FastAPI backend.
