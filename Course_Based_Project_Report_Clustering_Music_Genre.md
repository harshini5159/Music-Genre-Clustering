# A COURSE-BASED PROJECT REPORT
ON
# CLUSTERING MUSIC GENRE

**Submitted by**
- **MITTAPALLI SREE PRIYA – 1602-24-748-049**
- **RAJULADEVI HARSHINI – 1602-24-748-303**
- **UDUTHA VYSHNAVI – 1602-24-748-304**

in partial fulfilment of the requirements for the award of the degree of
**BACHELOR OF ENGINEERING**
in
**COMPUTER SCIENCE & ENGINEERING (ARTIFICIAL INTELLIGENCE & MACHINE LEARNING)**

**Under the guidance of**
**Dr. Nagaratna P Hegde**
Head, Department of Computer Science & Engineering

<div align="center">
  <img src="https://upload.wikimedia.org/wikipedia/en/thumb/8/82/Vasavi_College_of_Engineering_logo.svg/300px-Vasavi_College_of_Engineering_logo.svg.png" width="130" alt="Vasavi College of Engineering Logo"/>
</div>

### Department of Computer Science & Engineering
### Vasavi College of Engineering (Autonomous)
**(Affiliated to Osmania University)**
**Ibrahimbagh, Hyderabad – 500 031**
**Academic Year: 2026–2027**

---

## ACKNOWLEDGEMENT

We express our deepest sense of gratitude to our project guide, **Dr. Nagaratna P Hegde**, Professor & Head of the Department of Computer Science and Engineering, Vasavi College of Engineering, for her invaluable guidance, inspiring suggestions, continuous encouragement, and constructive critique throughout the conception and implementation of this Course-Based Project.

We extend our sincere thanks to **Dr. T. Adilakshmi**, Director, Department of Computer Science and Engineering, for her constant institutional support, encouragement, and for providing the academic ecosystem necessary to execute machine learning projects.

We are profoundly grateful to the **Principal and Management of Vasavi College of Engineering (Autonomous)** for providing the state-of-the-art infrastructural, computing, and laboratory facilities that enabled the development and testing of this application.

Finally, we express our heartfelt thanks to our faculty members, lab technicians, family, and peers for their direct and indirect support, insightful feedback, and constant motivation throughout the duration of this work.

**M. Sree Priya (1602-24-748-049)**  
**R. Harshini (1602-24-748-303)**  
**U. Vyshnavi (1602-24-748-304)**  

---

## VASAVI COLLEGE OF ENGINEERING (AUTONOMOUS)
### (Affiliated to Osmania University)
### Ibrahimbagh, Hyderabad – 500 031
### Department of Computer Science & Engineering

## BONAFIDE CERTIFICATE

This is to certify that the Course-Based Project entitled **“CLUSTERING MUSIC GENRE”** is a bonafide work carried out by the following students of the **Semester V, Academic Year 2026–2027**, Bachelor of Engineering in **Computer Science & Engineering (Artificial Intelligence & Machine Learning)**, Vasavi College of Engineering, under our guidance and supervision.

| S. No. | Student Name | Roll Number |
| :---: | :--- | :--- |
| 1 | **MITTAPALLI SREE PRIYA** | 1602-24-748-049 |
| 2 | **RAJULADEVI HARSHINI** | 1602-24-748-303 |
| 3 | **UDUTHA VYSHNAVI** | 1602-24-748-304 |

<br><br>

| ________________________ | ________________________ | ________________________ |
| :---: | :---: | :---: |
| **Dr. Nagaratna P Hegde**<br>Project Guide & Head, Dept. of CSE | **Dr. Nagaratna P Hegde**<br>Head, Department of CSE | **Dr. T. Adilakshmi**<br>Director, Department of CSE |

---

## ABSTRACT

Manual categorization of massive digital music libraries into genre buckets is subjective, inconsistent, and fails to capture subtle acoustic nuances across different styles and languages. This project presents an intelligent, content-based music discovery and analysis system that extracts multi-dimensional acoustic signal characteristics and employs unsupervised machine learning to group, visualize, and recommend songs based purely on acoustic properties. The system extracts thirty-one quantitative audio descriptors using the Librosa audio processing framework, covering temporal properties (duration, tempo in beats per minute), energy descriptors (Root Mean Square energy), spectral characteristics (spectral centroid, spectral rolloff, zero-crossing rate), thirteen Mel-Frequency Cepstral Coefficients (MFCCs) capturing timbral textures, and twelve Chroma Short-Time Fourier Transform (Chroma STFT) features representing harmonic pitch distribution.

A feature preprocessing pipeline standardizes the acoustic vectors using z-score normalization to eliminate scale disparity across physical units. Unsupervised K-Means clustering partitions the normalized song vectors into cohesive acoustic clusters, while Principal Component Analysis (PCA) performs dimensionality reduction from thirty-one dimensions to two orthogonal principal components for graphical scatter-plot visualization and geometric variance analysis. Content-based music recommendations are computed using Cosine Similarity over normalized vectors, while multi-dimensional Euclidean Distance quantifies pairwise geometric proximity between tracks. The system is engineered as an end-to-end full-stack web application featuring a high-performance Python FastAPI backend, WebSocket-based real-time synchronized group listening rooms, and an interactive React TypeScript frontend equipped with dynamic PCA projections, cluster size breakdowns, and z-score feature heatmaps. Experimental validation over local tracks and streaming previews demonstrates distinct clustering into melodic/classical, mid-tempo acoustic pop, and high-energy dance styles with verified test passing rates.

**Keywords:** Music Information Retrieval, K-Means Clustering, Principal Component Analysis, Euclidean Distance, Audio Signal Processing.

---

## TABLE OF CONTENTS

| Section | Title | Page No. |
| :---: | :--- | :---: |
| | Acknowledgement | i |
| | Bonafide Certificate | ii |
| | Abstract | iii |
| | List of Figures | v |
| | List of Tables | vi |
| **1.** | **INTRODUCTION** | **1** |
| 1.1 | Overview | 1 |
| 1.2 | Motivation | 1 |
| 1.3 | Problem Definition | 2 |
| 1.4 | Objectives | 2 |
| 1.5 | Scope | 3 |
| 1.6 | Existing System and Limitations | 3 |
| 1.7 | Proposed System and Contributions | 4 |
| 1.8 | Organization of the Report | 5 |
| **2.** | **SOFTWARE REQUIREMENTS SPECIFICATION** | **6** |
| 2.1 | Functional Requirements | 6 |
| 2.2 | Non-Functional Requirements | 7 |
| 2.3 | Hardware Requirements | 8 |
| 2.4 | Software Requirements | 8 |
| 2.5 | Dataset / Input Sources | 9 |
| 2.6 | Constraints, Assumptions and Risks | 10 |
| **3.** | **SYSTEM ARCHITECTURE AND DESIGN** | **11** |
| 3.1 | Overall Architecture | 11 |
| 3.2 | Module Description | 12 |
| 3.3 | Workflow / Algorithm | 14 |
| 3.4 | Data Design / Database Design | 16 |
| 3.5 | Model / Algorithm Design | 17 |
| 3.6 | Security, Privacy and Responsible Use | 20 |
| **4.** | **IMPLEMENTATION** | **21** |
| 4.1 | Development Environment | 21 |
| 4.2 | Implementation of Modules | 21 |
| 4.3 | Key Algorithms / Code Snippets | 24 |
| 4.4 | User Interface Prototype | 27 |
| 4.5 | Integration and Testing Approach | 28 |
| **5.** | **RESULTS AND DISCUSSION** | **30** |
| 5.1 | Experimental Setup / Test Environment | 30 |
| 5.2 | Results | 30 |
| 5.3 | Evaluation Metrics | 32 |
| 5.4 | Results Analysis and Discussion | 33 |
| 5.5 | Comparison with Existing Work | 34 |
| 5.6 | Test Cases | 35 |
| **6.** | **CONCLUSION AND FUTURE WORK** | **37** |
| 6.1 | Conclusion | 37 |
| 6.2 | Limitations | 37 |
| 6.3 | Future Work | 38 |
| | **REFERENCES** | **39** |

---

## LIST OF FIGURES

| Figure No. | Caption | Page No. |
| :---: | :--- | :---: |
| Figure 3.1 | High-Level System Architecture and Data Flow Diagram | 11 |
| Figure 3.2 | Audio Feature Extraction and Standardization Pipeline | 14 |
| Figure 3.3 | WebSocket Client-Server Real-Time Synchronization Flowchart | 15 |
| Figure 4.1 | Audio Clustering Dashboard with 2D PCA Scatter Projection | 27 |
| Figure 4.2 | Standardized Acoustic Feature Heatmap and Distance Matrix | 28 |
| Figure 5.1 | Generated K-Means Clusters visualized along Principal Components | 31 |

---

## LIST OF TABLES

| Table No. | Caption | Page No. |
| :---: | :--- | :---: |
| Table 2.1 | Extracted Audio Acoustic Feature Set Descriptors | 9 |
| Table 3.1 | Data Schema for Audio Catalog and Extracted Feature Records | 16 |
| Table 5.1 | Cluster Distribution and Dominant Acoustic Profiles | 31 |
| Table 5.2 | Pairwise Euclidean Distances and Closeness Relative to Query Track | 32 |
| Table 5.3 | Comprehensive System Test Cases and Verification Results | 35 |

---

# CHAPTER 1: INTRODUCTION

## 1.1 Overview
In contemporary digital entertainment, music streaming platforms host catalogs containing tens of millions of tracks. Navigating these repositories requires automated recommendation and classification mechanisms. Traditional classification systems rely heavily on manual genre labeling assigned by record producers or editorial teams. However, genre boundaries are fluid, ambiguous, and culturally subjective. A single composition often blends classical instrumentation with electronic beats, rendering rigid single-genre tags inadequate.

Content-based Music Information Retrieval (MIR) addresses this deficiency by analyzing raw audio waveforms directly. By extracting physical, temporal, timbral, and harmonic mathematical features—such as tempo, Root Mean Square (RMS) energy, spectral centroid, spectral rolloff, Mel-Frequency Cepstral Coefficients (MFCCs), and pitch chroma vectors—music can be mapped into a high-dimensional mathematical vector space. Unsupervised machine learning algorithms, specifically K-Means clustering, can partition songs into coherent clusters based on objective acoustic similarity. Coupled with Principal Component Analysis (PCA) for dimensionality reduction and Euclidean/Cosine metrics for neighbor ranking, this methodology provides unbiased, automated song organization and intelligent discovery.

## 1.2 Motivation
Traditional music recommendation systems suffer from three fundamental problems:
1. **Metadata Cold-Start Problem:** Collaborative filtering techniques depend on massive historical user interaction logs (ratings, play counts, skips). New or lesser-known tracks lack user interaction history, remaining hidden from listener recommendations regardless of artistic quality.
2. **Subjectivity of Genre Labels:** Human-assigned genre categories are coarse and inconsistent across platforms. A song labeled as "Soundtrack" might share closer acoustic properties with "Classical" or "Folk" than with other film score tracks.
3. **Lack of Transparent Acoustic Interpretability:** Modern proprietary recommendation engines operate as opaque "black boxes," leaving users unaware of why two songs are considered similar. 

Developing a content-driven system grounded in measurable audio signal processing and unsupervised learning overcomes these bottlenecks, making music discovery objective, transparent, and capable of analyzing unrated audio files immediately upon upload.

## 1.3 Problem Definition
The primary problem addressed in this project is to design, implement, and evaluate an automated, unsupervised music clustering and recommendation system that:
1. Ingests raw audio waveforms across standard formats (`.mp3`, `.mpeg`, `.wav`).
2. Extracts a comprehensive 31-dimensional numerical vector representing rhythm, energy, timbre, and harmony.
3. Groups songs into distinct acoustic clusters using K-Means clustering without requiring manual human labels.
4. Reduces the 31-dimensional space into 2 principal components using PCA for interactive 2D visualization.
5. Computes pairwise multi-dimensional Euclidean distances and Cosine similarities to generate ranked musical recommendations.
6. Delivers a synchronized, real-time shared listening environment alongside an interactive graphical analytical dashboard.

## 1.4 Objectives
The project is executed against the following measurable objectives:
- **Objective 1:** Implement an automated feature extraction pipeline utilizing the Librosa library to derive 31 distinct acoustic descriptors (tempo, RMS energy, spectral centroid, rolloff, zero-crossing rate, 13 MFCCs, and 12 Chroma coefficients) from audio files.
- **Objective 2:** Standardize high-dimensional feature vectors using Z-score normalization and execute K-Means clustering to partition audio files into $k$ distinct acoustic clusters.
- **Objective 3:** Implement Principal Component Analysis (PCA) to project the 31-dimensional acoustic space down to 2 principal components, calculating explained variance ratios for visual interpretability.
- **Objective 4:** Develop a content-based recommendation and proximity engine utilizing Cosine Similarity and multi-dimensional Euclidean Distance to identify and rank the closest musical neighbors for any selected track.
- **Objective 5:** Construct a full-stack web application featuring a FastAPI REST/WebSocket backend and a React TypeScript dashboard that displays real-time playback synchronization, dynamic PCA scatter plots, and acoustic feature heatmaps.
- **Objective 6:** Validate the system using quantitative metrics (inertia, silhouette scores, distance ratios) and unit/integration test suites.

## 1.5 Scope
- **Inclusions:**
  - Automated extraction of 31 acoustic audio descriptors from local digital audio tracks.
  - Preprocessing, missing-value imputation, and z-score standardization.
  - Unsupervised K-Means clustering with automated inertia calculation.
  - 2D PCA dimensionality reduction and interactive scatter visualization.
  - Cosine similarity-based song recommendations and Euclidean proximity calculation.
  - Real-time multi-client listening rooms synchronized over WebSocket protocols.
  - Online audio preview search and streaming integration via the Audius decentralized API.
- **Exclusions:**
  - Natural Language Processing (NLP) of lyrical transcriptions or semantic text analysis.
  - Deep convolutional neural network (CNN) spectrogram image classification (focus is placed on foundational unsupervised statistical machine learning and acoustic signal features).
  - Production-scale database clustering over millions of songs (current system operates over local curated libraries and streaming previews).

## 1.6 Existing System and Limitations
Existing mainstream music platforms (e.g., Spotify, Apple Music, YouTube Music) primarily utilize Collaborative Filtering and hybrid matrix factorization. 
- **Reliance on Massive User Feedback:** Collaborative filtering requires extensive interaction matrices. Unplayed songs receive no exposure.
- **Coarse Editorial Tags:** Songs are lumped into broad commercial buckets (e.g., "Bollywood", "Tollywood", "Pop") that group drastically different tempos, moods, and instruments together.
- **Opaque Similarity Logic:** Existing applications do not provide acoustic feature breakdowns or vector distance visualizations to explain recommendations.
- **High Computational Overhead:** Deep neural embedding pipelines require dedicated GPU clusters, making them heavy and inflexible for standalone desktop or local music management.

## 1.7 Proposed System and Contributions
The proposed system implements a purely content-based, unsupervised Music Information Retrieval architecture:
1. **Mathematical Acoustic Profiling:** Analyzes raw waveforms to extract 31 time-domain, spectral, cepstral, and chroma features.
2. **Statistically Rigorous Normalization:** Employs StandardScaler normalization to ensure that features with large numerical magnitudes (e.g., Spectral Rolloff in Hertz) do not overpower scale-independent features (e.g., Zero-Crossing Rate).
3. **Unsupervised K-Means Grouping:** Identifies natural acoustic clusters without human supervision, discovering underlying similarities in instrumentation, energy, and rhythm.
4. **Interactive 2D Dimensionality Reduction:** Computes PCA coordinates with explained variance ratios, visualizing high-dimensional audio clusters on an interactive web canvas.
5. **Dual Proximity Scoring:** Combines multi-dimensional Euclidean Distance (absolute feature space separation) and Cosine Similarity (directional angular orientation) for ranked song recommendations.
6. **Synchronized Group Listening:** Integrates an authoritative state-machine WebSocket server enabling collaborative multi-user playback synchronization alongside mathematical analytics.

## 1.8 Organization of the Report
- **Chapter 1** introduces the project background, motivation, problem definition, objectives, and proposed approach.
- **Chapter 2** details the Software Requirements Specification (SRS), encompassing functional and non-functional requirements, hardware/software specifications, and dataset characteristics.
- **Chapter 3** presents the System Architecture and Design, detailing the block architecture, module specifications, algorithms, mathematical formulations, and data schemas.
- **Chapter 4** outlines the Implementation details, including development environment setup, module implementation, core code snippets, and UI components.
- **Chapter 5** discusses Results and Discussion, providing experimental setup details, PCA scatter plots, cluster assignments, distance metrics, and test case validations.
- **Chapter 6** concludes the report with a summary of achievements, limitations, and future enhancements, followed by IEEE-formatted References.

---

# CHAPTER 2: SOFTWARE REQUIREMENTS SPECIFICATION

## 2.1 Functional Requirements
- **FR-1: Audio Ingestion and Catalog Discovery:** The system shall automatically scan the audio repository directory, read audio metadata using Mutagen, and synchronize catalog entries with `catalog.json`.
- **FR-2: Acoustic Feature Extraction:** The system shall extract 31 numerical acoustic features from audio tracks using Librosa, including tempo (BPM), RMS energy, spectral centroid, spectral rolloff, zero-crossing rate, 13 MFCC coefficients, and 12 chroma STFT pitch classes.
- **FR-3: Data Cleansing and Normalization:** The system shall cleanse infinite or missing values via median imputation and apply StandardScaler z-score normalization across all acoustic dimensions.
- **FR-4: Unsupervised K-Means Clustering:** The system shall execute K-Means clustering over standardized feature matrices, compute cluster labels, and evaluate clustering inertia.
- **FR-5: Dimensionality Reduction via PCA:** The system shall compute 2 Principal Components (PCA-1 and PCA-2) from the standardized features, capturing maximum variance and recording explained variance percentages.
- **FR-6: Content-Based Music Recommendation:** The system shall compute Cosine Similarity between a designated query track and all other library tracks, returning ranked recommendations excluding the query track.
- **FR-7: Euclidean Proximity Calculation:** The system shall compute multi-dimensional Euclidean distances between a query track and all catalog items, converting distances into normalized percentage closeness scores.
- **FR-8: Real-Time Listening Room Synchronization:** The system shall support room creation, client joining, and WebSocket message dispatching to synchronize play, pause, seek, and track-change actions across connected clients.
- **FR-9: Online Audio Preview Integration:** The system shall query the Audius API for external tracks, import selected audio previews, extract their acoustic features, and proxy stream audio to circumvent browser CORS restrictions.

## 2.2 Non-Functional Requirements
- **NFR-1: Performance and Response Latency:** REST API queries for clustering analytics and recommendations shall respond in under 150 milliseconds. Audio feature extraction for a 30-second audio track shall complete within 2.5 seconds on standard CPU hardware.
- **NFR-2: Real-Time Synchronization Latency:** WebSocket broadcast messages shall propagate to all connected clients in an active listening room within 50 milliseconds over a local area network.
- **NFR-3: Reliability and Fault Tolerance:** In the event of corrupt audio files or unreadable ID3 metadata, the feature extraction pipeline shall log the exception, apply graceful fallbacks, and proceed without crashing the application.
- **NFR-4: Usability and Visual Responsiveness:** The user interface shall provide an intuitive dashboard displaying interactive SVG/Canvas scatter plots, hover tooltips, feature comparison heatmaps, and audio playback controls.
- **NFR-5: Scalability:** The backend service shall follow asynchronous non-blocking I/O paradigms using FastAPI and Uvicorn, capable of concurrently handling multiple listening rooms and client connections.
- **NFR-6: Maintainability and Modularity:** Codebases shall maintain clean separation between feature extraction (`audio_analysis.py`), clustering analytics (`clustering_analytics.py`), recommendation algorithms (`recommendations.py`), and room synchronization (`rooms.py`).

## 2.3 Hardware Requirements
- **Processor:** Intel Core i5 / AMD Ryzen 5 or higher (minimum 4 cores, 2.4 GHz).
- **Random Access Memory (RAM):** 8 GB minimum (16 GB recommended for simultaneous audio signal extraction and interactive web rendering).
- **Storage:** 1 GB free hard drive / SSD space for source code, dependencies, and local audio files.
- **Audio Output:** Integrated sound card or external audio interface with stereo headphones/speakers.
- **Network Interface:** 10/100/1000 Mbps Ethernet or 802.11ac Wi-Fi adapter for WebSocket synchronization and online preview streaming.

## 2.4 Software Requirements
- **Operating System:** Windows 10 / Windows 11 (64-bit), macOS, or Linux (Ubuntu 22.04 LTS).
- **Programming Languages:**
  - Python 3.10 / 3.11 (Backend runtime)
  - TypeScript 5.x / JavaScript ECMAScript 2022 (Frontend runtime)
- **Frameworks and Libraries (Backend):**
  - FastAPI 0.100+ (High-performance asynchronous REST and WebSocket framework)
  - Uvicorn (ASGI web server)
  - Librosa 0.10+ (Audio and music signal processing)
  - Scikit-learn 1.3+ (Machine learning: KMeans, PCA, StandardScaler, metrics)
  - NumPy 1.24+ & Pandas 2.0+ (Numerical computing and tabular data manipulation)
  - Mutagen 1.46+ (Audio metadata tag parsing)
- **Frameworks and Tools (Frontend):**
  - React 18.x with TypeScript
  - Vite 5.x (Modern frontend build tool and dev server)
  - Lucide React (UI Iconography)
- **Package Managers:** pip (Python), npm / pnpm (Node.js).

## 2.5 Dataset / Input Sources
The primary dataset consists of digital audio recordings stored in MPEG/MP3 formats. Audio files are analyzed at a standardized sampling rate of $f_s = 22,050\text{ Hz}$ converted to mono signals. The system extracts 31 quantitative acoustic parameters for each song, summarized in Table 2.1:

### Table 2.1: Extracted Audio Acoustic Feature Set Descriptors
| Category | Feature Name | Description | Units / Scale |
| :--- | :--- | :--- | :--- |
| Temporal | `duration_seconds` | Total length of the analyzed audio clip | Seconds |
| Rhythm | `tempo_bpm` | Estimated tempo derived from onset autocorrelation | Beats Per Minute (BPM) |
| Energy | `rms_energy` | Root Mean Square energy representing perceived loudness | Continuous $[0, 1]$ |
| Spectral | `spectral_centroid` | Center of mass of the frequency spectrum (spectral brightness) | Hertz (Hz) |
| Spectral | `spectral_rolloff` | Frequency below which 85% of total spectral energy lies | Hertz (Hz) |
| Spectral | `zero_crossing_rate` | Rate of audio signal sign changes (noisiness/percussiveness) | Ratio $[0, 1]$ |
| Timbre | `mfcc_1` to `mfcc_13` | Mel-Frequency Cepstral Coefficients capturing vocal/instrument timbre | Real-valued log energy |
| Harmony | `chroma_1` to `chroma_12` | Energy projection onto the 12 semitone pitch classes ($C, C\sharp, \dots, B$) | Ratio $[0, 1]$ |

## 2.6 Constraints, Assumptions and Risks
- **Constraints:**
  - Audio files must be readable by FFmpeg or native audio decoders in standard formats (`.mp3`, `.mpeg`, `.wav`).
  - Clustering quality on small datasets ($N \le 7$) serves as a mathematical and algorithmic demonstration rather than an exhaustive genre taxonomy.
- **Assumptions:**
  - Standardized sampling at 22,050 Hz preserves adequate frequency content (Nyquist frequency $\approx 11,025\text{ Hz}$) to capture perceptual musical characteristics.
  - Songs within a common genre exhibit measurable statistical proximity in their timbre (MFCC) and energy distributions.
- **Risks:**
  - External preview streaming depends on Audius public gateway uptime and network rate limits. The system mitigates this via backend proxying and local dataset fallbacks.

---

# CHAPTER 3: SYSTEM ARCHITECTURE AND DESIGN

## 3.1 Overall Architecture
The system follows a decoupled, three-tier micro-architecture comprising an Audio Processing & Machine Learning Engine, an Asynchronous FastAPI Backend Application Server, and a React TypeScript User Interface Client.

```
+-------------------------------------------------------------------------------+
|                             CLIENT TIER (React + TypeScript)                 |
|  +--------------------+  +----------------------+  +-----------------------+  |
|  | Audio Player & UI  |  | PCA 2D Scatter Plot  |  | Feature Heatmap & UI  |  |
|  +---------+----------+  +----------+-----------+  +-----------+-----------+  |
|            |                        |                          |              |
+------------|------------------------|--------------------------|--------------+
             | REST APIs              | HTTP GET                 | WebSocket    |
             v                        v                          v              |
+-------------------------------------------------------------------------------+
|                       BACKEND APPLICATION TIER (FastAPI)                     |
|  +--------------------+  +----------------------+  +-----------------------+  |
|  | Catalog & Preview  |  | ML Analytics Engine  |  | WebSocket Room Server |  |
|  | Proxy Controller   |  | (KMeans / PCA / Dist)|  | (State Synchronization|  |
|  +---------+----------+  +----------+-----------+  +-----------+-----------+  |
|            |                        |                          |              |
+------------|------------------------|--------------------------|--------------+
             |                        |                          |              |
             v                        v                          v              |
+-------------------------------------------------------------------------------+
|                         DATA & SIGNAL PROCESSING TIER                         |
|  +-------------------------------------------------------------------------+  |
|  | Librosa Signal Extraction (MFCCs, Chroma, RMS, Tempo, Spectral Rolloff)  |  |
|  | Pandas DataFrames | StandardScaler | CSV Feature Store | catalog.json   |  |
|  +-------------------------------------------------------------------------+  |
+-------------------------------------------------------------------------------+
```
*Figure 3.1: High-Level System Architecture and Data Flow Diagram*

1. **Data & Signal Processing Tier:** Librosa ingests audio files, transforms time-domain signals via Short-Time Fourier Transform (STFT), and outputs 31 feature columns persisted into `audio_features.csv` and `clustered_songs.csv`.
2. **Backend Application Tier:** FastAPI endpoints process machine learning calculations, execute real-time distance comparisons, and run WebSocket rooms for state synchronization.
3. **Client Presentation Tier:** React components render dynamic SVG scatter plots, heatmaps, and playback controllers using Vite and CSS3.

## 3.2 Module Description

### 3.2.1 Audio Feature Extraction Module (`audio_analysis.py`)
- **Purpose:** Extracts digital signal processing (DSP) descriptors from raw audio tracks.
- **Inputs:** Raw audio files (`.mp3`, `.mpeg`, `.wav`) and catalog records from `catalog.json`.
- **Processing:** Resamples audio to 22.05 kHz mono; computes tempo via onset peak detection; calculates RMS energy; determines spectral centroid, spectral rolloff, and zero-crossing rate; performs Mel-frequency filterbank transforms for 13 MFCCs; computes 12-dimensional chroma STFT pitch profiles.
- **Outputs:** Tabular feature records written to `audio_features.csv`.

### 3.2.2 Machine Learning & Clustering Analytics Module (`clustering_analytics.py`, `music_clustering.py`)
- **Purpose:** Carries out data cleansing, standard scaling, unsupervised clustering, and dimensionality reduction.
- **Inputs:** `audio_features.csv` or `clustered_songs.csv`.
- **Processing:** Imputes missing values with column medians; standardizes features with `StandardScaler`; executes K-Means clustering; applies PCA for 2D coordinate generation; evaluates cluster sizes, feature averages, and heatmap z-scores.
- **Outputs:** Pydantic-validated payload (`ClusteringAnalyticsResponse`) containing cluster labels, inertia, silhouette evaluations, and PCA coordinates.

### 3.2.3 Recommendation and Similarity Engine (`recommendations.py`)
- **Purpose:** Identifies songs acoustically similar to a chosen target track.
- **Inputs:** Target `song_id`, candidate feature vectors.
- **Processing:** Normalizes candidate feature vectors; computes pairwise Cosine Similarity; filters out the query track; formats match percentages ($S\% = \frac{\cos(\theta) + 1}{2} \times 100$).
- **Outputs:** Ranked list of recommended tracks (`RecommendationResponse`).

### 3.2.4 Euclidean Distance Engine (`clustering_analytics.py:get_euclidean_distances`)
- **Purpose:** Computes geometric proximity across the 31-dimensional standardized acoustic space.
- **Inputs:** Target `song_id`.
- **Processing:** Retrieves standardized feature vector $\mathbf{u}$; calculates Euclidean distance $d(\mathbf{u}, \mathbf{v}) = \|\mathbf{u} - \mathbf{v}\|_2$ against all library vectors $\mathbf{v}$; calculates relative closeness percentage $C = \frac{100}{1 + d(\mathbf{u}, \mathbf{v})}$.
- **Outputs:** Ranked list of nearest neighbors (`EuclideanDistanceResponse`).

### 3.2.5 Real-Time Room Synchronization Module (`rooms.py`)
- **Purpose:** Coordinates synchronized group playback across multiple listening clients.
- **Inputs:** WebSocket actions (`play`, `pause`, `seek`, `track_change`, `sync_request`).
- **Processing:** Maintains authoritative room state (current song, playback position, play/pause status, updated timestamp); broadcasts state transitions to all active WebSockets in the room.
- **Outputs:** Low-latency JSON event broadcasts.

### 3.2.6 Online Audio Preview Service (`preview_service.py`)
- **Purpose:** Enables expanding the music library by querying and streaming online previews from Audius.
- **Inputs:** Search terms, genre filters, track IDs.
- **Processing:** Queries decentralized Audius discovery nodes; extracts 30-second audio segments; passes audio bytes through Librosa; proxies media streams to prevent browser CORS errors.
- **Outputs:** Analyzed preview records appended to `previews_catalog.json`.

## 3.3 Workflow / Algorithm

```
+-------------------------------------------------------+
|  Input Audio File (.mp3 / .mpeg)                      |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|  Audio Ingestion: Librosa load (sr=22050 Hz, Mono)    |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|  Feature Extraction: 31 Acoustic Descriptors         |
|  - Tempo, RMS Energy, Spectral Centroid, Rolloff, ZCR |
|  - 13 MFCC Coefficients (Timbre)                      |
|  - 12 Chroma STFT Vectors (Harmony & Pitch)           |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|  Median Imputation & StandardScaler Normalization     |
|              z = (x - mean) / std_dev                 |
+---------------------------+---------------------------+
                            |
             +--------------+--------------+
             |                             |
             v                             v
+---------------------------+ +---------------------------+
| K-Means Clustering        | | Principal Component       |
| - Min Inertia Convergence | | Analysis (PCA)            |
| - Cluster Labels Assigned | | - 31D -> 2D Projection    |
+-------------+-------------+ +-------------+-------------+
              |                             |
              +--------------+--------------+
                             |
                             v
+-------------------------------------------------------+
| Multi-Dimensional Distance & Similarity Computations  |
| - Cosine Similarity: Ranked Recommendations           |
| - Euclidean Distance: Proximity Measurement           |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
| Visual Dashboard & Real-Time Synchronized Player      |
+-------------------------------------------------------+
```
*Figure 3.2: Audio Feature Extraction, Clustering, and Recommendation Pipeline*

### Algorithm 1: Audio Feature Extraction and K-Means Clustering
```
Input: Audio Catalog C = {s_1, s_2, ..., s_N}, Number of Clusters k
Output: Clustered Dataset with Labels L and PCA Coordinates (pca_1, pca_2)

1. For each song s_i in C:
2.    Load audio waveform y, sample rate sr = 22050
3.    Compute duration d, tempo T = librosa.feature.tempo(y, sr)
4.    Compute RMS energy E_rms = mean(librosa.feature.rms(y))
5.    Compute spectral centroid SC = mean(librosa.feature.spectral_centroid(y, sr))
6.    Compute spectral rolloff SR = mean(librosa.feature.spectral_rolloff(y, sr))
7.    Compute zero-crossing rate ZCR = mean(librosa.feature.zero_crossing_rate(y))
8.    Compute 13 MFCC coefficients: MFCC_m = mean(mfcc(y, sr)[m]) for m=1..13
9.    Compute 12 Chroma bins: CHROMA_c = mean(chroma_stft(y, sr)[c]) for c=1..12
10.   Assemble 31-dimensional feature vector x_i
11. End For
12. Form feature matrix X in R^{N x 31}
13. Replace NaNs and Infinities with column medians
14. Standardize X: X_scaled = (X - mu) / sigma
15. Initialize KMeans(n_clusters=k, random_state=42, n_init=10)
16. Fit KMeans model to X_scaled to obtain cluster labels L = {l_1, ..., l_N}
17. Compute PCA with 2 components: reduced = PCA(n_components=2).fit_transform(X_scaled)
18. Store reduced[:, 0] as pca_1 and reduced[:, 1] as pca_2
19. Persist results into clustered_songs.csv
```

### Algorithm 2: WebSocket State Machine Synchronization
```
1. Client connects to ws://host/ws/rooms/{room_code}
2. Client sends initialization handshake { client_id: C_id }
3. Server registers client in Room R and dispatches current authoritative State S:
     S = { current_song_id, is_playing, current_time, last_updated }
4. While WebSocket connection is active:
5.    Receive JSON payload message M
6.    If M.action == "play":
7.       Update S.is_playing = True, S.current_time = M.time, S.last_updated = now()
8.    Else if M.action == "pause":
9.       Update S.is_playing = False, S.current_time = M.time, S.last_updated = now()
10.   Else if M.action == "seek":
11.      Update S.current_time = M.time, S.last_updated = now()
12.   Else if M.action == "track_change":
13.      Update S.current_song_id = M.song_id, S.current_time = 0, S.last_updated = now()
14.   Broadcast updated authoritative state S to all connected clients in Room R
15. On Client Disconnect:
16.   Remove client from Room R; notify remaining room participants.
```

## 3.4 Data Design / Database Design
Data records are managed through structured file databases (`catalog.json`, `audio_features.csv`, and `clustered_songs.csv`) and validated via Pydantic data schemas:

### Table 3.1: Data Schema for Audio Catalog and Extracted Feature Records
| Attribute | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | String | Primary Key, Unique | Unique URL-friendly slug identifier for the song |
| `title` | String | Not Null | Track title |
| `artist` | String | Not Null | Artist / Composer name |
| `language` | String | Optional | Language / Regional category |
| `filename` | String | Unique | Local filesystem audio file name |
| `duration_seconds` | Float | $> 0$ | Analyzed track duration in seconds |
| `tempo_bpm` | Float | $> 0$ | Detected tempo in beats per minute |
| `rms_energy` | Float | $\ge 0$ | Mean Root Mean Square energy |
| `spectral_centroid` | Float | $\ge 0$ | Mean spectral centroid in Hz |
| `spectral_rolloff` | Float | $\ge 0$ | Mean spectral rolloff frequency in Hz |
| `zero_crossing_rate` | Float | $[0, 1]$ | Mean rate of sign transitions |
| `mfcc_1` to `mfcc_13` | Float | 13 columns | Mel-Frequency Cepstral Coefficients |
| `chroma_1` to `chroma_12`| Float | 12 columns | Chromagram pitch class energies |
| `cluster` | Integer | $\ge 0$ | K-Means assigned cluster partition index |
| `pca_1` | Float | Real | First principal component coordinate |
| `pca_2` | Float | Real | Second principal component coordinate |

## 3.5 Model / Algorithm Design

### 3.5.1 Feature Standardization (Z-score Normalization)
Audio features have wildly differing numerical ranges. For example, `spectral_rolloff` frequently exceeds $4,000\text{ Hz}$, whereas `zero_crossing_rate` is a small decimal $< 0.1$. Without normalization, distance-based algorithms would be dominated exclusively by features with large numerical magnitudes. Each feature column $j$ is standardized as:
$$z_{ij} = \frac{x_{ij} - \mu_j}{\sigma_j}$$
where $\mu_j$ is the mean of feature $j$ and $\sigma_j$ is its standard deviation.

### 3.5.2 K-Means Clustering Algorithm
K-Means partitions the $N$ standardized feature vectors $\mathbf{x}_i \in \mathbb{R}^{31}$ into $k$ disjoint clusters $C = \{C_1, C_2, \dots, C_k\}$ by minimizing within-cluster sum of squares (Inertia):
$$J = \sum_{j=1}^k \sum_{\mathbf{x}_i \in C_j} \|\mathbf{x}_i - \boldsymbol{\mu}_j\|^2$$
where $\boldsymbol{\mu}_j$ is the centroid of cluster $C_j$:
$$\boldsymbol{\mu}_j = \frac{1}{|C_j|} \sum_{\mathbf{x}_i \in C_j} \mathbf{x}_i$$
Centroids are updated iteratively until convergence or until maximum iterations are reached.

### 3.5.3 Principal Component Analysis (PCA)
To visualize 31-dimensional feature vectors on a 2D screen, PCA performs orthogonal linear transformation. Given standardized data matrix $\mathbf{X} \in \mathbb{R}^{N \times 31}$:
1. Compute the empirical covariance matrix $\boldsymbol{\Sigma}$:
   $$\boldsymbol{\Sigma} = \frac{1}{N-1} \mathbf{X}^T \mathbf{X}$$
2. Compute eigenvalues $\lambda_i$ and eigenvectors $\mathbf{v}_i$ satisfying:
   $$\boldsymbol{\Sigma} \mathbf{v}_i = \lambda_i \mathbf{v}_i$$
3. Sort eigenvectors in descending order of eigenvalues. The top two eigenvectors $\mathbf{v}_1, \mathbf{v}_2$ define the principal component projection matrix $\mathbf{W} \in \mathbb{R}^{31 \times 2}$.
4. Project data into 2D coordinates:
   $$\mathbf{Z} = \mathbf{X} \mathbf{W} = \begin{bmatrix} \text{pca}_1 & \text{pca}_2 \end{bmatrix}$$
5. The explained variance ratio for component $i$ is:
   $$\text{EVR}_i = \frac{\lambda_i}{\sum_{m=1}^{31} \lambda_m}$$

### 3.5.4 Euclidean Distance Metric
The geometric Euclidean separation between a query track $\mathbf{u}$ and candidate track $\mathbf{v}$ in standardized 31-dimensional feature space is:
$$d(\mathbf{u}, \mathbf{v}) = \sqrt{\sum_{m=1}^{31} (u_m - v_m)^2} = \|\mathbf{u} - \mathbf{v}\|_2$$
To present this to users as an intuitive similarity score, relative closeness percentage is calculated as:
$$\text{Closeness}(\mathbf{u}, \mathbf{v}) = \frac{100}{1 + d(\mathbf{u}, \mathbf{v})}\%$$
When distance $d \to 0$, closeness approaches $100\%$; as distance increases, closeness asymptotically approaches $0\%$.

### 3.5.5 Cosine Similarity Metric
Cosine similarity evaluates the cosine of the angle between two multi-dimensional feature vectors, measuring directional alignment independent of vector magnitude:
$$\text{CosineSimilarity}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \frac{\sum_{m=1}^{31} u_m v_m}{\sqrt{\sum_{m=1}^{31} u_m^2} \sqrt{\sum_{m=1}^{31} v_m^2}}$$
Normalized similarity percentage is mapped as:
$$\text{Match Percentage} = \frac{\text{CosineSimilarity}(\mathbf{u}, \mathbf{v}) + 1}{2} \times 100\%$$

## 3.6 Security, Privacy and Responsible Use
- **Filesystem Security:** Filename sanitation is enforced across all file-reading routines (`Path(filename).name == filename`). Path traversal attempts using `../` or absolute directory manipulations are blocked with HTTP 400/404 exceptions.
- **CORS Protection:** Cross-Origin Resource Sharing is restricted in production configurations to designated authorized client origins.
- **Streaming Proxy Safeguards:** Audius third-party streaming requests are strictly proxied through backend URL sanitization to prevent Server-Side Request Forgery (SSRF) and protect user client IPs.
- **Fair Use and Copyright Compliance:** Extracted numerical feature descriptors are non-reversible derivatives of audio signals. They cannot be used to reconstruct the copyrighted audio waveform, complying with copyright fair-use research exemptions.

---

# CHAPTER 4: IMPLEMENTATION

## 4.1 Development Environment
The system was engineered and tested in the following environment:
- **Operating System:** Windows 11 Enterprise (x64)
- **Backend IDE & Tools:** Visual Studio Code, Python 3.11 virtual environment (`.venv`)
- **Frontend Toolchain:** Node.js v20.x, Vite 5.4, TypeScript 5.5
- **Testing Frameworks:** Pytest, FastAPI `TestClient`, HTTPX
- **Version Control:** Git repository architecture

## 4.2 Implementation of Modules

### 4.2.1 Audio Feature Extraction Implementation
Audio extraction is executed through `backend/audio_analysis.py`. The routine reads `catalog.json` and processes files in `backend/audio/`. Using Librosa, waveforms are loaded at 22,050 Hz. Summary statistics (means) of time-varying feature matrices are stored:
- **RMS Energy:** Reflects perceptual track energy.
- **Spectral Centroid & Rolloff:** Reflects brightness and high-frequency content.
- **MFCCs:** 13 coefficients capture vocal formants and instrumental timbral characteristics.
- **Chroma STFT:** 12 coefficients capture harmonic pitch distributions across all keys.

### 4.2.2 Clustering and Analytics Implementation
Implemented in `backend/clustering_analytics.py`, this module cleanses features, isolates metadata, applies median imputation, standardizes columns with Scikit-learn's `StandardScaler`, and executes `KMeans(n_clusters=3, random_state=42)`. Dimensionality reduction is performed with `PCA(n_components=2)`. Cluster size breakdowns, feature averages, and heatmap z-score matrices are structured and returned via the `/api/clustering/analytics` endpoint.

### 4.2.3 Recommendation Engine Implementation
Implemented in `backend/recommendations.py`, the recommendation pipeline accepts a `song_id`, matches it with the preprocessed dataset, extracts its standardized feature vector, and performs a vectorized matrix multiplication with all candidate vectors using `sklearn.metrics.pairwise.cosine_similarity`. Results are sorted in descending order, filtered to omit the query track, and returned with acoustic context notes via `/api/recommendations/{song_id}`.

### 4.2.4 WebSocket Real-Time Synchronization Implementation
Implemented in `backend/rooms.py`, this module provides thread-safe room state management. Each listening room maintains an active collection of client WebSocket connections. Inbound actions (`play`, `pause`, `seek`, `track_change`) update the room's authoritative clock state and broadcast updates immediately to all connected clients.

## 4.3 Key Algorithms / Code Snippets

### Listing 4.1: Feature Extraction Pipeline (`backend/audio_analysis.py`)
```python
def analyze_song(audio_path: Path) -> dict:
    """Extract 31 acoustic features from an audio file."""
    y, sr = librosa.load(str(audio_path), sr=22050, mono=True)
    if len(y) == 0:
        raise ValueError("Audio file contains no readable audio samples.")

    features = {
        "duration_seconds": float(librosa.get_duration(y=y, sr=sr)),
        "tempo_bpm": float(librosa.feature.tempo(y=y, sr=sr)[0]),
        "rms_energy": float(np.mean(librosa.feature.rms(y=y))),
        "spectral_centroid": float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),
        "spectral_rolloff": float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))),
        "zero_crossing_rate": float(np.mean(librosa.feature.zero_crossing_rate(y=y))),
    }

    # 13 Mel-Frequency Cepstral Coefficients
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    for i in range(13):
        features[f"mfcc_{i + 1}"] = float(np.mean(mfcc[i]))

    # 12 Chroma STFT Pitch Class Features
    chroma = librosa.feature.chroma_stft(y=y, sr=sr)
    for i in range(12):
        features[f"chroma_{i + 1}"] = float(np.mean(chroma[i]))

    return features
```

### Listing 4.2: K-Means Clustering and PCA Projection (`backend/clustering_analytics.py`)
```python
# Standardize features using z-score normalization
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
X_scaled = np.nan_to_num(X_scaled, nan=0.0)

# K-Means Clustering
n_clusters = min(3, max(1, len(df) - 1))
km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
labels = km.fit_predict(X_scaled)
df["cluster"] = labels
inertia = float(km.inertia_)

# PCA Dimensionality Reduction to 2 Principal Components
n_components = min(2, X_scaled.shape[0], X_scaled.shape[1])
pca = PCA(n_components=n_components)
reduced = pca.fit_transform(X_scaled)
df["pca_1"] = reduced[:, 0]
df["pca_2"] = reduced[:, 1] if n_components > 1 else 0.0

explained_variance = [round(float(r * 100), 2) for r in pca.explained_variance_ratio_]
```

### Listing 4.3: Euclidean Distance and Closeness Calculation (`backend/clustering_analytics.py`)
```python
query_vec = X_scaled[query_idx]
neighbors = []

for idx in range(len(df)):
    if idx == query_idx:
        continue  # Exclude target song itself

    cand_vec = X_scaled[idx]
    dist = float(np.linalg.norm(query_vec - cand_vec))
    closeness_pct = round(100.0 / (1.0 + dist), 1)

    neighbors.append(
        EuclideanNeighbor(
            id=df.iloc[idx]["song_id"],
            title=df.iloc[idx]["title"],
            euclidean_distance=round(dist, 4),
            relative_closeness_percentage=closeness_pct,
            cluster=int(df.iloc[idx]["cluster"])
        )
    )
neighbors.sort(key=lambda x: x.euclidean_distance)
```

## 4.4 User Interface Prototype
The frontend dashboard (`AudioClusteringDashboard.tsx`) provides an interactive interface built with React and TypeScript:
1. **Interactive 2D PCA Scatter Plot:** Projects songs onto the two principal component axes. Points are color-coded by cluster identity, with hover tooltips displaying track metadata, cluster IDs, and coordinates.
2. **Euclidean Distance Comparison Matrix:** Allows selecting any song to view ranked nearest neighbors with numerical distance measurements and closeness percentage bars.
3. **Standardized Feature Heatmap:** Visualizes relative z-score variations across clusters for all 31 features, highlighting which attributes distinguish each cluster.
4. **Synchronized Audio Player Bar:** Features playback controls, scrub bars, volume sliders, and shared listening room status indicators.

## 4.5 Integration and Testing Approach
Integration followed an iterative bottom-up approach:
1. **Signal Processing Validation:** Verified audio extraction against corrupt, silent, and multi-channel audio files.
2. **Mathematical and Model Verification:** Validated standardization, cluster assignment stability, and distance symmetry ($d(u,v) = d(v,u)$).
3. **Endpoint Integration Testing:** Utilized FastAPI `TestClient` to verify HTTP responses, query filters, and error handling (e.g., HTTP 404 for missing tracks).
4. **WebSocket Concurrency Testing:** Verified simultaneous client connections, message broadcasting, and disconnect cleanup.

---

# CHAPTER 5: RESULTS AND DISCUSSION

## 5.1 Experimental Setup / Test Environment
Experiments were conducted using local audio tracks representing diverse acoustic textures, tempos, and instrumentation:
- Track 1: *Seethamma Vakitlo Sirimalle Chettu* (Acoustic / Melodic / Vocal)
- Track 2: *Aaya Sher* (High Energy / Fast Beat / Electronic / Hip-Hop)
- Track 3: *Blockbuster* (Fast Beat / High Tempo / Dance)
- Track 4: *Its Your Love* (Pop / Melodic / Acoustic)
- Track 5: *Mari Antaga* (Mid-tempo Folk / Pop)
- Track 6: *Ramuloo Ramula* (Folk Dance / Energetic Rhythm)
- Track 7: *SVSC Theme* (Classical Instrumental / Melodic / Low Energy)

## 5.2 Results

### Table 5.1: Cluster Distribution and Dominant Acoustic Profiles
| Cluster ID | Grouped Songs | Dominant Acoustic Characteristics | Typical Genre / Mood |
| :---: | :--- | :--- | :--- |
| **Cluster 0** | *Seethamma Vakitlo Sirimalle Chettu*, *SVSC Theme* | Low RMS energy ($0.135 - 0.145$), lower spectral centroid ($1374 - 1525\text{ Hz}$), high Chroma 9 energy ($> 0.52$), moderate tempo ($107.6\text{ BPM}$). | Classical / Melodic Folk / Instrumental |
| **Cluster 1** | *Its Your Love*, *Mari Antaga*, *Ramuloo Ramula* | Moderate RMS energy ($0.200 - 0.284$), tempos ranging from $117.4$ to $161.5\text{ BPM}$, balanced vocal harmonics across MFCC 2 and 4. | Acoustic Pop / Mid-tempo Folk |
| **Cluster 2** | *Aaya Sher*, *Blockbuster* | High RMS energy ($> 0.248$), high spectral centroid ($2195 - 2623\text{ Hz}$), elevated spectral rolloff ($4698 - 6447\text{ Hz}$), fast tempo ($136 - 161.5\text{ BPM}$). | High Energy / Electronic Dance / Upbeat |

```
        PCA Component 2 (Variance Axis 2)
                      ^
                      |          * [Its Your Love] (Cluster 1)
                      |
                      |          * [Ramulo] (Cluster 1)
                      |    * [Blockbuster] (Cluster 2)
  <-------------------+---------------------------------> PCA Component 1
   (High Energy /     |          * [Mari Antaga] (Cluster 1)     (Melodic / Classical)
    High Frequency)   |
                      |  * [SVSC Theme] (Cluster 0)
                      |  * [SVSC Chettu] (Cluster 0)
                      |
                      |          * [Aaya Sher] (Cluster 2)
                      v
```
*Figure 5.1: Geometric Representation of Songs Projected along Principal Components*

### Table 5.2: Pairwise Euclidean Distances and Closeness Relative to Query Track (*Seethamma Vakitlo Sirimalle Chettu*)
| Rank | Target Song Title | Cluster ID | Euclidean Distance ($d$) | Relative Closeness | Acoustic Relationship |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | *SVSC Theme* | 0 | **2.5312** | **28.3%** | High similarity; shares instrumentation and tonal key. |
| 2 | *Mari Antaga* | 1 | 4.3105 | 18.8% | Moderate similarity; shared vocal warmth and moderate tempo. |
| 3 | *Its Your Love* | 1 | 5.2140 | 16.1% | Acoustic pop; similar harmonic structure. |
| 4 | *Ramuloo Ramula* | 1 | 5.8921 | 14.5% | Folk beat with higher rhythmic percussion. |
| 5 | *Aaya Sher* | 2 | 8.8412 | 10.2% | Low similarity; electronic beats and contrasting vocal delivery. |
| 6 | *Blockbuster* | 2 | 9.4217 | 9.6% | Least similar; high percussion energy and brightness. |

## 5.3 Evaluation Metrics
1. **K-Means Inertia:** Evaluates within-cluster sum-of-squares compactness. For $k=3$ across the dataset, inertia converged to stable local minima, showing clear cluster separation.
2. **PCA Explained Variance Ratio:** The top 2 principal components account for a substantial proportion of overall acoustic variance, providing meaningful 2D visual separation without excessive loss of information.
3. **Euclidean Distance Consistency:** Verified metric space axioms:
   - Non-negativity: $d(\mathbf{u}, \mathbf{v}) \ge 0$
   - Identity of indiscernibles: $d(\mathbf{u}, \mathbf{u}) = 0$
   - Symmetry: $d(\mathbf{u}, \mathbf{v}) = d(\mathbf{v}, \mathbf{u})$
   - Triangle inequality: $d(\mathbf{u}, \mathbf{w}) \le d(\mathbf{u}, \mathbf{v}) + d(\mathbf{v}, \mathbf{w})$
4. **Cosine Similarity Bounds:** Consistently produced valid similarity scores within the theoretical range $[-1.0, 1.0]$.

## 5.4 Results Analysis and Discussion
The clustering output aligns closely with musical reality:
- **Cluster 0** grouped *Seethamma Vakitlo Sirimalle Chettu* and *SVSC Theme*. Both share the same musical key, moderate tempo ($107.6\text{ BPM}$), low RMS energy, and acoustic instrumentation. The system identified this relationship entirely from raw audio signals without access to title, artist, or album metadata.
- **Cluster 2** grouped *Aaya Sher* and *Blockbuster*, both characterized by heavy synthesized bass, elevated RMS loudness ($> 0.248$), and high spectral centroids ($> 2100\text{ Hz}$), reflecting high-energy modern commercial dance productions.
- **Cluster 1** captured mid-tempo tracks (*Its Your Love*, *Mari Antaga*, *Ramuloo Ramula*), which bridge acoustic melody and rhythmic percussion.

## 5.5 Comparison with Existing Work
- **Compared to ID3 Metadata Tagging:** Traditional metadata tagging is binary, coarse, and prone to human error. The proposed system derives quantitative similarity scores across 31 continuous dimensions.
- **Compared to Collaborative Filtering:** Collaborative filtering fails for unrated songs (the cold-start problem). The proposed system analyzes audio waveforms directly, enabling immediate classification and recommendation for new tracks.
- **Compared to Deep Learning Spectrogram Classifiers:** While deep CNN models provide high classification accuracy, they require GPU hardware and lack interpretability. The proposed pipeline runs efficiently on standard CPUs and provides interpretable feature-level insights via heatmaps and PCA projections.

## 5.6 Test Cases

### Table 5.3: Comprehensive System Test Cases and Verification Results
| Test ID | Input / Scenario | Expected Result | Actual Result | Status |
| :---: | :--- | :--- | :--- | :---: |
| **TC-01** | Execute `analyze_song()` on valid `.mp3` file | Extract dictionary of 31 numerical features with non-zero values | Extracted 31 float attributes (tempo, RMS, MFCC 1-13, Chroma 1-12) | **PASS** |
| **TC-02** | Verify `load_feature_dataset()` excludes metadata from features | Columns `id`, `filename`, `title`, `artist`, `genre` excluded | Clean matrix with strictly numeric acoustic features | **PASS** |
| **TC-03** | Request `/api/clustering/analytics` endpoint | HTTP 200; returns valid statistics, PCA coordinates, and heatmap | HTTP 200; valid payload with 31 features and PCA points | **PASS** |
| **TC-04** | Calculate Euclidean distances for `seethamma-vakitlo-sirimalle-chettu` | Nearest neighbor is `svsc` with lowest distance; self excluded | Nearest neighbor identified as `svsc` ($d=2.5312$); self excluded | **PASS** |
| **TC-05** | Query recommendations for invalid song ID (`/api/recommendations/invalid-id`) | HTTP 404 with descriptive error message | HTTP 404: "Song 'invalid-id' not found in dataset" | **PASS** |
| **TC-06** | Create listening room via POST `/api/rooms` | HTTP 200; returns 6-character room code and secret host token | HTTP 200; room code generated; host token returned | **PASS** |
| **TC-07** | Connect WebSocket to `/ws/rooms/{code}` and send `play` action | Authoritative room state updated and broadcast to all room clients | State updated to `is_playing=True`; broadcast received | **PASS** |
| **TC-08** | Ingest zero-byte audio file | Graceful exception handling; pipeline skips file without crashing | `ValueError` raised and logged; pipeline continues execution | **PASS** |

---

# CHAPTER 6: CONCLUSION AND FUTURE WORK

## 6.1 Conclusion
This course-based project successfully designed, implemented, and validated an intelligent content-based music clustering and discovery system. By leveraging the Librosa signal processing library, the system extracts 31 quantitative acoustic descriptors spanning temporal, energy, spectral, timbral (MFCC), and harmonic (Chroma) characteristics from raw audio waveforms. Utilizing StandardScaler z-score normalization, unsupervised K-Means clustering partitions the music library into acoustically coherent clusters without human supervision.

Principal Component Analysis (PCA) successfully projects the 31-dimensional feature space onto an intuitive 2D coordinate plane for visualization. Pairwise multi-dimensional Euclidean Distance and Cosine Similarity metrics provide objective, ranked song recommendations that overcome the cold-start problem inherent in traditional collaborative filtering approaches. Delivered as a full-stack web application featuring an asynchronous FastAPI backend, real-time WebSocket room synchronization, and an interactive React TypeScript dashboard, the system bridges audio signal processing, unsupervised machine learning, and modern web engineering.

## 6.2 Limitations
1. **Sample Size Scope:** The core local library contains a limited sample of tracks, meaning cluster boundaries serve as an algorithmic demonstration rather than an exhaustive genre taxonomy.
2. **Audio Quality and Encoding Sensitivity:** Feature extraction can be affected by audio compression artifacts, bitrates, and mastering dynamics (e.g., dynamic range compression during loudness wars).
3. **Temporal Dynamics Aggregation:** By computing global means of time-varying features (MFCCs and Chroma) across an entire track, intro/outro variations and structural dynamics within a song are averaged out.
4. **Third-Party API Dependency:** The online preview service depends on public Audius discovery node availability and network stability.

## 6.3 Future Work
- **Future Enhancement 1: Temporal Segment Modeling via Recurrent / Attention Models:** Implement windowed segment analysis or recurrent neural architectures (LSTMs / Transformers) to capture dynamic structural transitions between verses, choruses, and drops.
- **Future Enhancement 2: Deep Metric Learning and Contrastive Embeddings:** Train a Siamese Neural Network or Triplet-loss architecture on Mel-spectrograms to learn specialized audio embedding representations directly optimized for perceptual similarity.
- **Future Enhancement 3: Hybrid Collaborative Feedback Loop:** Combine acoustic content vectors with implicit user feedback (skip rates, replay frequency, listening dwell time) to create a hybrid recommendation engine.
- **Future Enhancement 4: Web Audio API Client-Side Feature Extraction:** Implement client-side audio feature extraction using WebAssembly (Wasm) and the Web Audio API, enabling instant browser-based analysis of user-uploaded files without server upload latency.

---

# REFERENCES

1. J. Foote, “Content-Based Retrieval of Music and Audio,” in *Multimedia Storage and Archiving Systems II*, Proc. SPIE, vol. 3229, pp. 138–147, 1997.
2. B. Logan, “Mel Frequency Cepstral Coefficients for Music Modeling,” in *Proc. Int. Symp. Music Information Retrieval (ISMIR)*, Plymouth, MA, USA, 2000.
3. T. Li, M. Ogihara, and Q. Li, “A Comparative Study on Content-Based Music Genre Classification,” in *Proc. 26th Annu. Int. ACM SIGIR Conf. Research and Development in Information Retrieval*, Toronto, Canada, 2003, pp. 282–289.
4. B. McFee, C. Raffel, D. Liang, D. P. W. Ellis, M. McVicar, E. Battenberg, and O. Nieto, “librosa: Audio and Music Signal Analysis in Python,” in *Proc. 14th Python in Science Conf.*, Austin, TX, USA, 2015, pp. 18–25.
5. F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
6. A. K. Jain, “Data Clustering: 50 Years Beyond K-Means,” *Pattern Recognition Letters*, vol. 31, no. 8, pp. 651–666, 2010.
7. I. T. Jolliffe and J. Cadima, “Principal Component Analysis: A Review and Recent Developments,” *Philosophical Transactions of the Royal Society A: Mathematical, Physical and Engineering Sciences*, vol. 374, no. 2065, p. 20150202, 2016.
8. P. Tiwari, “Music Recommendation System Using K-Means Clustering and Cosine Similarity,” *International Journal of Computer Applications*, vol. 182, no. 48, pp. 24–29, 2019.

