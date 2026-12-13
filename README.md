# 🎵 Telugu Music Genre Clustering and Collaborative Listening System

An intelligent music discovery platform that groups Telugu songs based on their audio characteristics using Machine Learning and enables users to explore similar songs and listen together in real time.

## 📌 Project Overview

The **Telugu Music Genre Clustering and Collaborative Listening System** is a web-based application developed using Python, Machine Learning, React, and FastAPI.

The system analyzes audio features extracted from Telugu songs and applies the K-Means clustering algorithm to group songs with similar characteristics. It uses Principal Component Analysis (PCA) to visualize song clusters and Euclidean Distance to identify similar songs and generate recommendations.

The application also supports collaborative listening, allowing multiple users to listen together through WebSocket communication.

## ✨ Key Features

- **Music Clustering:** Groups Telugu songs using the K-Means clustering algorithm.
- **Audio Feature Extraction:** Extracts meaningful audio characteristics using Python and Librosa.
- **PCA Visualization:** Represents music clusters in a two-dimensional visualization.
- **Song Recommendations:** Recommends similar songs using Euclidean Distance.
- **Collaborative Listening:** Enables synchronized listening experiences using WebSockets.
- **Interactive Dashboard:** Provides a user-friendly interface built with React and TypeScript.
- **Music Library:** Organizes and manages the available song collection.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, CSS |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn, K-Means Clustering |
| Audio Processing | Librosa, NumPy, Pandas |
| Dimensionality Reduction | PCA |
| Similarity Measurement | Euclidean Distance |
| Real-Time Communication | WebSockets |
| Development Tools | VS Code / Antigravity, Git, GitHub |

## 🧠 Machine Learning Workflow

1. **Audio Input:** Collect Telugu songs for analysis.
2. **Feature Extraction:** Extract audio features using Librosa.
3. **Data Processing:** Prepare and organize extracted features.
4. **Clustering:** Apply the K-Means algorithm to group similar songs.
5. **Dimensionality Reduction:** Apply PCA to reduce feature dimensions for visualization.
6. **Similarity Calculation:** Calculate Euclidean distances to identify similar songs.
7. **Recommendation:** Suggest songs based on audio-feature similarity.

## 📂 Project Structure

```text
Music-Genre-Clustering/
│
├── backend/
│   ├── audio_analysis.py
│   ├── clustering_analytics.py
│   ├── library.py
│   ├── main.py
│   ├── music_clustering.py
│   ├── preview_service.py
│   ├── recommendations.py
│   ├── rooms.py
│   ├── schemas.py
│   ├── requirements.txt
│   └── audio/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── App.tsx
│   │   ├── api.ts
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── scratch/
├── Course_Based_Project_Report_Clustering_Music_Genre.pdf
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/harshini5159/Music-Genre-Clustering.git
```

Navigate to the project directory:

```bash
cd Music-Genre-Clustering
```

### 2. Backend Setup

Open a terminal and navigate to the backend:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI backend:

```bash
python -m uvicorn main:app --reload --port 8000
```

Backend API:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open a second terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the React development server:

```bash
npm run dev
```

Open the application in your browser:

http://localhost:5173

## 🖥️ Application Access

| Component | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |

## 📊 Expected Outcome

The application provides:

- Organized Telugu music clusters.
- Visual representation of music similarities.
- Recommendations based on audio characteristics.
- An interactive music discovery dashboard.
- Collaborative listening functionality.

## 🚀 Future Enhancements

- Automatic detection and indexing of newly added songs.
- Improved music recommendation techniques.
- More advanced audio feature analysis.
- User authentication and personalized playlists.
- Enhanced collaborative listening features.
- Support for additional Indian regional languages.

## 👩‍💻 Project Information

**Project Title:** Telugu Music Genre Clustering and Collaborative Listening System

**Domain:** Machine Learning, Music Information Retrieval, Web Development

**GitHub Repository:**  
https://github.com/harshini5159/Music-Genre-Clustering

---

⭐ If you find this project interesting, consider starring the repository!
