import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from pathlib import Path

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_table_borders(table, color="D3D3D3"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def create_report():
    doc = docx.Document()
    
    # Page setup: Standard margins (Left 1.25" for binding, Top/Right/Bottom 1.0")
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.0)
        section.header_distance = Inches(0.5)
        section.footer_distance = Inches(0.5)

    # Styles setup
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    style_normal.paragraph_format.line_spacing = 1.3
    style_normal.paragraph_format.space_after = Pt(6)

    def add_p(text="", align=WD_ALIGN_PARAGRAPH.LEFT, bold=False, italic=False, size=12, space_before=0, space_after=6, color=(0x22, 0x22, 0x22)):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.3
        if text:
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(size)
            run.bold = bold
            run.italic = italic
            run.font.color.rgb = RGBColor(*color)
        return p

    def add_heading_1(text):
        p = add_p(text.upper(), align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size=15, space_before=16, space_after=8, color=(0x00, 0x33, 0x66))
        return p

    def add_heading_2(text):
        p = add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size=13, space_before=12, space_after=6, color=(0x11, 0x44, 0x77))
        return p

    def add_heading_3(text):
        p = add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, italic=True, size=12, space_before=8, space_after=4, color=(0x22, 0x22, 0x22))
        return p

    # ==================== COVER / TITLE PAGE ====================
    add_p("A COURSE-BASED PROJECT REPORT", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, space_before=10, space_after=4)
    add_p("ON", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, space_before=0, space_after=10)
    add_p("CLUSTERING MUSIC GENRE", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=20, space_before=4, space_after=24, color=(0x00, 0x33, 0x66))
    
    add_p("Submitted by", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=12, space_before=6, space_after=8)
    add_p("MITTAPALLI SREE PRIYA  (1602-24-748-049)\nRAJULADEVI HARSHINI   (1602-24-748-303)\nUDUTHA VYSHNAVI        (1602-24-748-304)", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_before=0, space_after=18)
    
    add_p("in partial fulfilment of the requirements for the award of the degree of", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=11, space_before=4, space_after=4)
    add_p("BACHELOR OF ENGINEERING\nIN\nCOMPUTER SCIENCE & ENGINEERING (ARTIFICIAL INTELLIGENCE & MACHINE LEARNING)", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_before=0, space_after=16)
    
    add_p("Under the guidance of", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=11, space_before=4, space_after=4)
    add_p("Dr. Nagaratna P Hegde\nHead, Department of Computer Science & Engineering", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_before=0, space_after=26)
    
    add_p("Department of Computer Science & Engineering\nVasavi College of Engineering (Autonomous)\n(Affiliated to Osmania University)\nIbrahimbagh, Hyderabad – 500 031\nAcademic Year: 2026–2027", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_before=10, space_after=0)

    doc.add_page_break()

    # ==================== ACKNOWLEDGEMENT ====================
    add_p("ACKNOWLEDGEMENT", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, space_before=10, space_after=18, color=(0x00, 0x33, 0x66))
    
    add_p("We express our deepest sense of gratitude to our project guide, Dr. Nagaratna P Hegde, Professor & Head of the Department of Computer Science and Engineering, Vasavi College of Engineering, for her invaluable guidance, inspiring suggestions, continuous encouragement, and constructive critique throughout the conception and implementation of this Course-Based Project.", space_after=10)
    add_p("We extend our sincere thanks to Dr. T. Adilakshmi, Director, Department of Computer Science and Engineering, for her constant institutional support, encouragement, and for providing the academic ecosystem necessary to execute machine learning projects.", space_after=10)
    add_p("We are profoundly grateful to the Principal and Management of Vasavi College of Engineering (Autonomous) for providing state-of-the-art infrastructural, computing, and laboratory facilities that enabled the development and testing of this application.", space_after=10)
    add_p("Finally, we express our heartfelt thanks to our faculty members, lab technicians, family, and peers for their direct and indirect support, insightful feedback, and constant motivation throughout the duration of this work.", space_after=24)
    
    add_p("M. Sree Priya (1602-24-748-049)\nR. Harshini (1602-24-748-303)\nU. Vyshnavi (1602-24-748-304)", align=WD_ALIGN_PARAGRAPH.RIGHT, bold=True, size=11, space_after=0)

    doc.add_page_break()

    # ==================== BONAFIDE CERTIFICATE ====================
    add_p("VASAVI COLLEGE OF ENGINEERING (AUTONOMOUS)", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, space_before=0, space_after=2)
    add_p("(Affiliated to Osmania University)", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_before=0, space_after=2)
    add_p("Ibrahimbagh, Hyderabad – 500 031", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_before=0, space_after=2)
    add_p("Department of Computer Science & Engineering", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_before=0, space_after=16)

    add_p("BONAFIDE CERTIFICATE", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, space_before=8, space_after=16, color=(0x00, 0x33, 0x66))

    add_p("This is to certify that the Course-Based Project entitled “CLUSTERING MUSIC GENRE” is a bonafide work carried out by the following students of the Semester V, Academic Year 2026–2027, Bachelor of Engineering in Computer Science & Engineering (Artificial Intelligence & Machine Learning), Vasavi College of Engineering, under our guidance and supervision in partial fulfillment of the academic requirements.", space_after=16)

    # Student Table
    t_cert = doc.add_table(rows=4, cols=3)
    t_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_cert)
    headers = ["S. No.", "Student Name", "Roll Number"]
    for j, h in enumerate(headers):
        cell = t_cert.cell(0, j)
        set_cell_background(cell, "EAEAEA")
        set_cell_margins(cell, top=120, bottom=120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)

    students = [
        ("1", "MITTAPALLI SREE PRIYA", "1602-24-748-049"),
        ("2", "RAJULADEVI HARSHINI", "1602-24-748-303"),
        ("3", "UDUTHA VYSHNAVI", "1602-24-748-304")
    ]
    for i, row in enumerate(students):
        for j, val in enumerate(row):
            cell = t_cert.cell(i+1, j)
            set_cell_margins(cell, top=100, bottom=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j != 1 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)

    add_p("", space_before=40, space_after=0)

    # Signatures
    t_sig = doc.add_table(rows=1, cols=3)
    t_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_data = [
        ("Dr. Nagaratna P Hegde", "Project Guide\nHead, Dept. of CSE"),
        ("Dr. Nagaratna P Hegde", "Head of the Department\nDept. of CSE"),
        ("Dr. T. Adilakshmi", "Director\nDept. of CSE")
    ]
    for j, (name, role) in enumerate(sig_data):
        cell = t_sig.cell(0, j)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run1 = p.add_run("_____________________\n")
        run1.bold = True
        run2 = p.add_run(f"{name}\n")
        run2.bold = True
        run2.font.size = Pt(11)
        run3 = p.add_run(role)
        run3.font.size = Pt(10)

    doc.add_page_break()

    # ==================== ABSTRACT ====================
    add_p("ABSTRACT", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, space_before=10, space_after=16, color=(0x00, 0x33, 0x66))
    
    add_p("Manual categorization of massive digital music libraries into genre buckets is subjective, inconsistent, and fails to capture subtle acoustic nuances across different styles and languages. This project presents an intelligent, content-based music discovery and analysis system that extracts multi-dimensional acoustic signal characteristics and employs unsupervised machine learning to group, visualize, and recommend songs based purely on acoustic properties. The system extracts thirty-one quantitative audio descriptors using the Librosa audio processing framework, covering temporal properties (duration, tempo in beats per minute), energy descriptors (Root Mean Square energy), spectral characteristics (spectral centroid, spectral rolloff, zero-crossing rate), thirteen Mel-Frequency Cepstral Coefficients (MFCCs) capturing timbral textures, and twelve Chroma Short-Time Fourier Transform (Chroma STFT) features representing harmonic pitch distribution.", space_after=10)
    add_p("A feature preprocessing pipeline standardizes the acoustic vectors using z-score normalization to eliminate scale disparity across physical units. Unsupervised K-Means clustering partitions the normalized song vectors into cohesive acoustic clusters, while Principal Component Analysis (PCA) performs dimensionality reduction from thirty-one dimensions to two orthogonal principal components for graphical scatter-plot visualization and geometric variance analysis. Content-based music recommendations are computed using Cosine Similarity over normalized vectors, while multi-dimensional Euclidean Distance quantifies pairwise geometric proximity between tracks. The system is engineered as an end-to-end full-stack web application featuring a high-performance Python FastAPI backend, WebSocket-based real-time synchronized group listening rooms, and an interactive React TypeScript frontend equipped with dynamic PCA projections, cluster size breakdowns, and z-score feature heatmaps. Experimental validation over local tracks and streaming previews demonstrates distinct clustering into melodic/classical, mid-tempo acoustic pop, and high-energy dance styles with verified test passing rates.", space_after=14)
    
    p_kw = add_p()
    r_kwh = p_kw.add_run("Keywords: ")
    r_kwh.bold = True
    p_kw.add_run("Music Information Retrieval, K-Means Clustering, Principal Component Analysis, Euclidean Distance, Audio Signal Processing.")

    doc.add_page_break()

    # ==================== TABLE OF CONTENTS ====================
    add_p("TABLE OF CONTENTS", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, space_before=10, space_after=16, color=(0x00, 0x33, 0x66))
    
    toc_items = [
        ("Acknowledgement", "i"),
        ("Bonafide Certificate", "ii"),
        ("Abstract", "iii"),
        ("List of Figures", "v"),
        ("List of Tables", "vi"),
        ("1. INTRODUCTION", "1"),
        ("   1.1 Overview", "1"),
        ("   1.2 Motivation", "1"),
        ("   1.3 Problem Definition", "2"),
        ("   1.4 Objectives", "2"),
        ("   1.5 Scope", "3"),
        ("   1.6 Existing System and Limitations", "3"),
        ("   1.7 Proposed System and Contributions", "4"),
        ("   1.8 Organization of the Report", "5"),
        ("2. SOFTWARE REQUIREMENTS SPECIFICATION", "6"),
        ("   2.1 Functional Requirements", "6"),
        ("   2.2 Non-Functional Requirements", "7"),
        ("   2.3 Hardware Requirements", "8"),
        ("   2.4 Software Requirements", "8"),
        ("   2.5 Dataset / Input Sources", "9"),
        ("   2.6 Constraints, Assumptions and Risks", "10"),
        ("3. SYSTEM ARCHITECTURE AND DESIGN", "11"),
        ("   3.1 Overall Architecture", "11"),
        ("   3.2 Module Description", "12"),
        ("   3.3 Workflow / Algorithm", "14"),
        ("   3.4 Data Design / Database Design", "16"),
        ("   3.5 Model / Algorithm Design", "17"),
        ("   3.6 Security, Privacy and Responsible Use", "20"),
        ("4. IMPLEMENTATION", "21"),
        ("   4.1 Development Environment", "21"),
        ("   4.2 Implementation of Modules", "21"),
        ("   4.3 Key Algorithms / Code Snippets", "24"),
        ("   4.4 User Interface Prototype", "27"),
        ("   4.5 Integration and Testing Approach", "28"),
        ("5. RESULTS AND DISCUSSION", "30"),
        ("   5.1 Experimental Setup / Test Environment", "30"),
        ("   5.2 Results", "30"),
        ("   5.3 Evaluation Metrics", "32"),
        ("   5.4 Results Analysis and Discussion", "33"),
        ("   5.5 Comparison with Existing Work", "34"),
        ("   5.6 Test Cases", "35"),
        ("6. CONCLUSION AND FUTURE WORK", "37"),
        ("   6.1 Conclusion", "37"),
        ("   6.2 Limitations", "37"),
        ("   6.3 Future Work", "38"),
        ("REFERENCES", "39"),
    ]
    
    t_toc = doc.add_table(rows=len(toc_items), cols=2)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (title, page) in enumerate(toc_items):
        cell_t = t_toc.cell(idx, 0)
        cell_p = t_toc.cell(idx, 1)
        set_cell_margins(cell_t, top=40, bottom=40)
        set_cell_margins(cell_p, top=40, bottom=40)
        
        pt = cell_t.paragraphs[0]
        pt.paragraph_format.line_spacing = 1.1
        r = pt.add_run(title)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)
        if title.startswith("1.") or title.startswith("2.") or title.startswith("3.") or title.startswith("4.") or title.startswith("5.") or title.startswith("6.") or title in ("Acknowledgement", "Bonafide Certificate", "Abstract", "List of Figures", "List of Tables", "REFERENCES"):
            r.bold = True
            
        pp = cell_p.paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        pp.paragraph_format.line_spacing = 1.1
        rp = pp.add_run(page)
        rp.font.name = 'Times New Roman'
        rp.font.size = Pt(11)

    doc.add_page_break()

    # ==================== CHAPTER 1 ====================
    add_heading_1("CHAPTER 1: INTRODUCTION")
    
    add_heading_2("1.1 Overview")
    add_p("In contemporary digital entertainment, music streaming platforms host catalogs containing tens of millions of tracks. Navigating these repositories requires automated recommendation and classification mechanisms. Traditional classification systems rely heavily on manual genre labeling assigned by record producers or editorial teams. However, genre boundaries are fluid, ambiguous, and culturally subjective. A single composition often blends classical instrumentation with electronic beats, rendering rigid single-genre tags inadequate.")
    add_p("Content-based Music Information Retrieval (MIR) addresses this deficiency by analyzing raw audio waveforms directly. By extracting physical, temporal, timbral, and harmonic mathematical features—such as tempo, Root Mean Square (RMS) energy, spectral centroid, spectral rolloff, Mel-Frequency Cepstral Coefficients (MFCCs), and pitch chroma vectors—music can be mapped into a high-dimensional mathematical vector space. Unsupervised machine learning algorithms, specifically K-Means clustering, can partition songs into coherent clusters based on objective acoustic similarity. Coupled with Principal Component Analysis (PCA) for dimensionality reduction and Euclidean/Cosine metrics for neighbor ranking, this methodology provides unbiased, automated song organization and intelligent discovery.")

    add_heading_2("1.2 Motivation")
    add_p("Traditional music recommendation systems suffer from three fundamental problems:")
    add_p("1. Metadata Cold-Start Problem: Collaborative filtering techniques depend on massive historical user interaction logs (ratings, play counts, skips). New or lesser-known tracks lack user interaction history, remaining hidden from listener recommendations regardless of artistic quality.")
    add_p("2. Subjectivity of Genre Labels: Human-assigned genre categories are coarse and inconsistent across platforms. A song labeled as 'Soundtrack' might share closer acoustic properties with 'Classical' or 'Folk' than with other film score tracks.")
    add_p("3. Lack of Transparent Acoustic Interpretability: Modern proprietary recommendation engines operate as opaque 'black boxes', leaving users unaware of why two songs are considered similar.")
    add_p("Developing a content-driven system grounded in measurable audio signal processing and unsupervised learning overcomes these bottlenecks, making music discovery objective, transparent, and capable of analyzing unrated audio files immediately upon upload.")

    add_heading_2("1.3 Problem Definition")
    add_p("The primary problem addressed in this project is to design, implement, and evaluate an automated, unsupervised music clustering and recommendation system that:")
    add_p("• Ingests raw audio waveforms across standard formats (.mp3, .mpeg, .wav).\n• Extracts a comprehensive 31-dimensional numerical vector representing rhythm, energy, timbre, and harmony.\n• Groups songs into distinct acoustic clusters using K-Means clustering without requiring manual human labels.\n• Reduces the 31-dimensional space into 2 principal components using PCA for interactive 2D visualization.\n• Computes pairwise multi-dimensional Euclidean distances and Cosine similarities to generate ranked musical recommendations.\n• Delivers a synchronized, real-time shared listening environment alongside an interactive graphical analytical dashboard.")

    add_heading_2("1.4 Objectives")
    add_p("The project is executed against the following measurable objectives:")
    add_p("• Objective 1: Implement an automated feature extraction pipeline utilizing the Librosa library to derive 31 distinct acoustic descriptors from audio files.\n• Objective 2: Standardize high-dimensional feature vectors using Z-score normalization and execute K-Means clustering to partition audio files into k distinct acoustic clusters.\n• Objective 3: Implement Principal Component Analysis (PCA) to project the 31-dimensional acoustic space down to 2 principal components, calculating explained variance ratios for visual interpretability.\n• Objective 4: Develop a content-based recommendation and proximity engine utilizing Cosine Similarity and multi-dimensional Euclidean Distance to identify and rank the closest musical neighbors for any selected track.\n• Objective 5: Construct a full-stack web application featuring a FastAPI REST/WebSocket backend and a React TypeScript dashboard displaying real-time playback synchronization, dynamic PCA scatter plots, and acoustic feature heatmaps.\n• Objective 6: Validate the system using quantitative metrics (inertia, distance consistency) and automated test suites.")

    add_heading_2("1.5 Scope")
    add_p("Inclusions: Automated extraction of 31 acoustic audio descriptors from digital audio tracks; preprocessing, missing-value imputation, and z-score standardization; unsupervised K-Means clustering with automated inertia calculation; 2D PCA dimensionality reduction and interactive scatter visualization; Cosine similarity-based song recommendations and Euclidean proximity calculation; real-time multi-client listening rooms synchronized over WebSocket protocols; online audio preview search and streaming integration via the Audius decentralized API.")
    add_p("Exclusions: Natural Language Processing (NLP) of lyrical transcriptions or semantic text analysis; deep convolutional neural network (CNN) spectrogram image classification; production-scale database clustering over millions of songs (current system operates over local curated libraries and streaming previews).")

    add_heading_2("1.6 Existing System and Limitations")
    add_p("Existing mainstream music platforms (e.g., Spotify, Apple Music, YouTube Music) primarily utilize Collaborative Filtering and hybrid matrix factorization. However, these systems exhibit major limitations: reliance on massive user feedback matrices causing severe cold-start failures; coarse and commercialized editorial genre buckets; opaque similarity logic without acoustic transparency; and heavy GPU dependency for deep neural embedding calculations.")

    add_heading_2("1.7 Proposed System and Contributions")
    add_p("The proposed system implements a purely content-based, unsupervised Music Information Retrieval architecture:")
    add_p("1. Mathematical Acoustic Profiling: Analyzes raw waveforms to extract 31 time-domain, spectral, cepstral, and chroma features.\n2. Statistically Rigorous Normalization: Employs StandardScaler normalization to ensure that features with large numerical magnitudes do not overpower scale-independent features.\n3. Unsupervised K-Means Grouping: Identifies natural acoustic clusters without human supervision, discovering underlying similarities in instrumentation, energy, and rhythm.\n4. Interactive 2D Dimensionality Reduction: Computes PCA coordinates with explained variance ratios, visualizing high-dimensional audio clusters on an interactive web canvas.\n5. Dual Proximity Scoring: Combines multi-dimensional Euclidean Distance and Cosine Similarity for ranked song recommendations.\n6. Synchronized Group Listening: Integrates an authoritative state-machine WebSocket server enabling collaborative multi-user playback synchronization alongside mathematical analytics.")

    add_heading_2("1.8 Organization of the Report")
    add_p("Chapter 2 details the Software Requirements Specification (SRS). Chapter 3 presents the System Architecture and Design. Chapter 4 outlines the Implementation details. Chapter 5 discusses Results, Evaluation Metrics, and Test Cases. Chapter 6 concludes the report with Future Work, followed by References.")

    doc.add_page_break()

    # ==================== CHAPTER 2 ====================
    add_heading_1("CHAPTER 2: SOFTWARE REQUIREMENTS SPECIFICATION")
    
    add_heading_2("2.1 Functional Requirements")
    add_p("• FR-1: Audio Ingestion and Catalog Discovery — The system shall automatically scan the audio directory, read audio metadata using Mutagen, and synchronize catalog entries with catalog.json.\n• FR-2: Acoustic Feature Extraction — The system shall extract 31 numerical acoustic features from audio tracks using Librosa, including tempo (BPM), RMS energy, spectral centroid, spectral rolloff, zero-crossing rate, 13 MFCC coefficients, and 12 chroma STFT pitch classes.\n• FR-3: Data Cleansing and Normalization — The system shall cleanse infinite or missing values via median imputation and apply StandardScaler z-score normalization across all acoustic dimensions.\n• FR-4: Unsupervised K-Means Clustering — The system shall execute K-Means clustering over standardized feature matrices, compute cluster labels, and evaluate clustering inertia.\n• FR-5: Dimensionality Reduction via PCA — The system shall compute 2 Principal Components (PCA-1 and PCA-2) from the standardized features, capturing maximum variance and recording explained variance percentages.\n• FR-6: Content-Based Music Recommendation — The system shall compute Cosine Similarity between a designated query track and all other library tracks, returning ranked recommendations excluding the query track.\n• FR-7: Euclidean Proximity Calculation — The system shall compute multi-dimensional Euclidean distances between a query track and all catalog items, converting distances into normalized percentage closeness scores.\n• FR-8: Real-Time Listening Room Synchronization — The system shall support room creation, client joining, and WebSocket message dispatching to synchronize play, pause, seek, and track-change actions across connected clients.\n• FR-9: Online Audio Preview Integration — The system shall query the Audius API for external tracks, import selected audio previews, extract their acoustic features, and proxy stream audio to circumvent browser CORS restrictions.")

    add_heading_2("2.2 Non-Functional Requirements")
    add_p("• NFR-1: Performance and Latency — REST API queries for clustering analytics and recommendations shall respond in under 150 milliseconds. Audio feature extraction for a 30-second audio track shall complete within 2.5 seconds on standard CPU hardware.\n• NFR-2: Real-Time Synchronization Latency — WebSocket broadcast messages shall propagate to all connected clients in an active listening room within 50 milliseconds over a local area network.\n• NFR-3: Reliability and Fault Tolerance — In the event of corrupt audio files or unreadable ID3 metadata, the feature extraction pipeline shall log the exception, apply graceful fallbacks, and proceed without crashing the application.\n• NFR-4: Usability and Visual Responsiveness — The user interface shall provide an intuitive dashboard displaying interactive SVG/Canvas scatter plots, hover tooltips, feature comparison heatmaps, and audio playback controls.\n• NFR-5: Scalability — The backend service shall follow asynchronous non-blocking I/O paradigms using FastAPI and Uvicorn, capable of concurrently handling multiple listening rooms and client connections.\n• NFR-6: Maintainability and Modularity — Codebases shall maintain clean separation between feature extraction, clustering analytics, recommendation algorithms, and room synchronization.")

    add_heading_2("2.3 Hardware Requirements")
    add_p("• Processor: Intel Core i5 / AMD Ryzen 5 or higher (minimum 4 cores, 2.4 GHz).\n• RAM: 8 GB minimum (16 GB recommended for simultaneous extraction and web rendering).\n• Storage: 1 GB free SSD/HDD space for source code, dependencies, and local audio files.\n• Audio Output: Integrated sound card or external audio interface with stereo headphones/speakers.\n• Network: 10/100/1000 Mbps Ethernet or 802.11ac Wi-Fi adapter.")

    add_heading_2("2.4 Software Requirements")
    add_p("• Operating System: Windows 10 / Windows 11 (64-bit), macOS, or Linux (Ubuntu 22.04 LTS).\n• Programming Languages: Python 3.10 / 3.11 (Backend), TypeScript 5.x / JavaScript ECMAScript 2022 (Frontend).\n• Backend Frameworks: FastAPI 0.100+, Uvicorn, Librosa 0.10+, Scikit-learn 1.3+, NumPy 1.24+, Pandas 2.0+, Mutagen 1.46+.\n• Frontend Frameworks: React 18.x with TypeScript, Vite 5.x, Lucide React.")

    add_heading_2("2.5 Dataset / Input Sources")
    add_p("The dataset consists of digital audio recordings stored in MPEG/MP3 formats. Audio files are analyzed at a standardized sampling rate of 22,050 Hz converted to mono signals. The system extracts 31 quantitative acoustic parameters for each song:")

    # Table of Features
    t_feat = doc.add_table(rows=9, cols=4)
    t_feat.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_feat)
    f_headers = ["Category", "Feature Name", "Description", "Units / Scale"]
    for j, h in enumerate(f_headers):
        cell = t_feat.cell(0, j)
        set_cell_background(cell, "EAEAEA")
        set_cell_margins(cell, top=100, bottom=100)
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(10)

    f_rows = [
        ("Temporal", "duration_seconds", "Total length of the analyzed audio clip", "Seconds"),
        ("Rhythm", "tempo_bpm", "Estimated tempo derived from onset autocorrelation", "Beats Per Minute (BPM)"),
        ("Energy", "rms_energy", "Root Mean Square energy representing perceived loudness", "Continuous [0, 1]"),
        ("Spectral", "spectral_centroid", "Center of mass of the frequency spectrum (spectral brightness)", "Hertz (Hz)"),
        ("Spectral", "spectral_rolloff", "Frequency below which 85% of total spectral energy lies", "Hertz (Hz)"),
        ("Spectral", "zero_crossing_rate", "Rate of audio signal sign changes (noisiness/percussiveness)", "Ratio [0, 1]"),
        ("Timbre", "mfcc_1 to mfcc_13", "Mel-Frequency Cepstral Coefficients capturing vocal/instrument timbre", "Real-valued log energy"),
        ("Harmony", "chroma_1 to chroma_12", "Energy projection onto 12 semitone pitch classes (C, C#, ..., B)", "Ratio [0, 1]")
    ]
    for i, row in enumerate(f_rows):
        for j, val in enumerate(row):
            cell = t_feat.cell(i+1, j)
            set_cell_margins(cell, top=80, bottom=80)
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.size = Pt(9.5)

    add_heading_2("2.6 Constraints, Assumptions and Risks")
    add_p("• Constraints: Audio files must be readable by FFmpeg or native audio decoders in standard formats (.mp3, .mpeg, .wav). Clustering quality on small sample sizes serves as a mathematical and algorithmic demonstration rather than an exhaustive genre taxonomy.\n• Assumptions: Standardized sampling at 22,050 Hz preserves adequate frequency content to capture perceptual musical characteristics. Songs within a common genre exhibit measurable statistical proximity in their timbre (MFCC) and energy distributions.\n• Risks: External preview streaming depends on Audius public gateway uptime and network rate limits. The system mitigates this via backend proxying and local dataset fallbacks.")

    doc.add_page_break()

    # ==================== CHAPTER 3 ====================
    add_heading_1("CHAPTER 3: SYSTEM ARCHITECTURE AND DESIGN")
    
    add_heading_2("3.1 Overall Architecture")
    add_p("The system follows a decoupled, three-tier micro-architecture comprising an Audio Processing & Machine Learning Engine, an Asynchronous FastAPI Backend Application Server, and a React TypeScript User Interface Client:")
    add_p("1. Data & Signal Processing Tier: Librosa ingests audio files, transforms time-domain signals via Short-Time Fourier Transform (STFT), and outputs 31 feature columns persisted into audio_features.csv and clustered_songs.csv.\n2. Backend Application Tier: FastAPI endpoints process machine learning calculations, execute real-time distance comparisons, and run WebSocket rooms for state synchronization.\n3. Client Presentation Tier: React components render dynamic SVG scatter plots, heatmaps, and playback controllers using Vite and CSS3.")

    add_heading_2("3.2 Module Description")
    add_p("3.2.1 Audio Feature Extraction Module (audio_analysis.py): Extracts 31 digital signal processing descriptors from raw audio tracks using Librosa.\n3.2.2 Machine Learning & Clustering Analytics Module (clustering_analytics.py): Executes data cleansing, standard scaling, unsupervised clustering (K-Means), and dimensionality reduction (PCA).\n3.2.3 Recommendation and Similarity Engine (recommendations.py): Computes pairwise Cosine Similarity over normalized vectors to generate ranked recommendations for any query song.\n3.2.4 Euclidean Distance Engine (clustering_analytics.py:get_euclidean_distances): Computes geometric proximity across the 31-dimensional standardized acoustic space and calculates closeness percentages.\n3.2.5 Real-Time Room Synchronization Module (rooms.py): Coordinates synchronized group playback across multiple listening clients using WebSockets.\n3.2.6 Online Audio Preview Service (preview_service.py): Queries Audius decentralized API nodes, imports audio previews, extracts features, and proxies media streams.")

    add_heading_2("3.3 Workflow and Mathematical Algorithms")
    add_p("The machine learning pipeline operates in a structured sequence:")
    add_p("1. Feature Standardization (Z-score Normalization): Audio features have wildly differing numerical ranges. Each feature column j is standardized as: z_ij = (x_ij - mu_j) / sigma_j, where mu_j is the mean of feature j and sigma_j is its standard deviation.")
    add_p("2. K-Means Clustering: K-Means partitions the N standardized feature vectors into k disjoint clusters C = {C_1, ..., C_k} by minimizing within-cluster sum of squares (Inertia): J = sum_{j=1}^k sum_{x_i in C_j} ||x_i - mu_j||^2, where mu_j is the centroid of cluster C_j.")
    add_p("3. Principal Component Analysis (PCA): To visualize 31-dimensional feature vectors on a 2D screen, PCA performs orthogonal linear transformation by calculating eigenvectors and eigenvalues of the empirical covariance matrix Sigma = 1/(N-1) * X^T * X, projecting data along the two principal eigenvectors.")
    add_p("4. Euclidean Distance Metric: The geometric Euclidean separation between query track u and candidate track v is: d(u, v) = sqrt(sum_{m=1}^{31} (u_m - v_m)^2) = ||u - v||_2. Relative closeness percentage is calculated as: Closeness(u, v) = 100 / (1 + d(u, v)) %.")
    add_p("5. Cosine Similarity Metric: Cosine similarity evaluates the cosine of the angle between two multi-dimensional feature vectors: CosineSimilarity(u, v) = (u . v) / (||u|| * ||v||). Match percentage is mapped as: Match % = (CosineSimilarity + 1) / 2 * 100%.")

    add_heading_2("3.4 Data Design")
    add_p("Data records are managed through structured file databases (catalog.json, audio_features.csv, clustered_songs.csv) and validated via Pydantic data schemas, maintaining attributes including song ID, title, artist, language, duration, tempo, RMS energy, spectral features, 13 MFCCs, 12 Chroma coefficients, cluster assignment, and PCA coordinates.")

    add_heading_2("3.5 Security, Privacy and Responsible Use")
    add_p("The system enforces filename sanitation across all file-reading routines (blocking path traversal attempts), limits CORS origins, and proxies external audio preview requests through backend URL sanitization to prevent SSRF vulnerabilities and protect client IP addresses.")

    doc.add_page_break()

    # ==================== CHAPTER 4 ====================
    add_heading_1("CHAPTER 4: IMPLEMENTATION")
    
    add_heading_2("4.1 Development Environment")
    add_p("• OS: Windows 11 Enterprise (x64)\n• Backend: Visual Studio Code, Python 3.11 virtual environment (.venv)\n• Frontend: Node.js v20.x, Vite 5.4, TypeScript 5.5\n• Testing: Pytest, FastAPI TestClient, HTTPX")

    add_heading_2("4.2 Implementation of Modules")
    add_p("The system is divided into modular Python modules on the backend and React components on the frontend. The backend services expose clean RESTful endpoints (/api/songs, /api/clustering/analytics, /api/clustering/distances/{song_id}, /api/recommendations/{song_id}) and WebSocket routes (/ws/rooms/{code}) for real-time synchronization.")

    add_heading_2("4.3 Key Algorithms and Code Implementation")
    add_p("Below are core implementations from the signal processing and clustering analytics modules:")

    add_p("Listing 4.1: Feature Extraction Pipeline (backend/audio_analysis.py)", bold=True, size=10.5)
    code_text_1 = (
        "def analyze_song(audio_path: Path) -> dict:\n"
        "    y, sr = librosa.load(str(audio_path), sr=22050, mono=True)\n"
        "    features = {\n"
        "        'duration_seconds': float(librosa.get_duration(y=y, sr=sr)),\n"
        "        'tempo_bpm': float(librosa.feature.tempo(y=y, sr=sr)[0]),\n"
        "        'rms_energy': float(np.mean(librosa.feature.rms(y=y))),\n"
        "        'spectral_centroid': float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),\n"
        "        'spectral_rolloff': float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))),\n"
        "        'zero_crossing_rate': float(np.mean(librosa.feature.zero_crossing_rate(y=y))),\n"
        "    }\n"
        "    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)\n"
        "    for i in range(13):\n"
        "        features[f'mfcc_{i + 1}'] = float(np.mean(mfcc[i]))\n"
        "    chroma = librosa.feature.chroma_stft(y=y, sr=sr)\n"
        "    for i in range(12):\n"
        "        features[f'chroma_{i + 1}'] = float(np.mean(chroma[i]))\n"
        "    return features"
    )
    p_code1 = add_p(code_text_1, size=9.5, space_before=2, space_after=8)
    p_code1.paragraph_format.left_indent = Inches(0.3)

    add_p("Listing 4.2: K-Means Clustering and PCA Projection (backend/clustering_analytics.py)", bold=True, size=10.5)
    code_text_2 = (
        "scaler = StandardScaler()\n"
        "X_scaled = scaler.fit_transform(X)\n"
        "km = KMeans(n_clusters=3, random_state=42, n_init=10)\n"
        "labels = km.fit_predict(X_scaled)\n"
        "pca = PCA(n_components=2)\n"
        "reduced = pca.fit_transform(X_scaled)\n"
        "df['cluster'] = labels\n"
        "df['pca_1'] = reduced[:, 0]\n"
        "df['pca_2'] = reduced[:, 1]"
    )
    p_code2 = add_p(code_text_2, size=9.5, space_before=2, space_after=8)
    p_code2.paragraph_format.left_indent = Inches(0.3)

    add_heading_2("4.4 User Interface Prototype")
    add_p("The frontend dashboard (AudioClusteringDashboard.tsx) provides an interactive interface built with React and TypeScript, incorporating an interactive 2D PCA scatter plot, Euclidean distance proximity rankings, standardized feature heatmaps, and a synchronized audio player bar.")

    add_heading_2("4.5 Integration and Testing Approach")
    add_p("Integration followed an iterative bottom-up approach covering signal processing validation with Librosa, mathematical consistency testing, REST endpoint verification using FastAPI TestClient, and WebSocket concurrency testing.")

    doc.add_page_break()

    # ==================== CHAPTER 5 ====================
    add_heading_1("CHAPTER 5: RESULTS AND DISCUSSION")
    
    add_heading_2("5.1 Experimental Setup")
    add_p("The experimental evaluation was performed on a dataset of local audio tracks representing diverse acoustic textures, tempos, and instrumentation: Seethamma Vakitlo Sirimalle Chettu, Aaya Sher, Blockbuster, Its Your Love, Mari Antaga, Ramuloo Ramula, and SVSC Theme.")

    add_heading_2("5.2 Clustering Results")
    add_p("K-Means clustering separated the library into three acoustically meaningful clusters:")

    # Cluster Table
    t_clust = doc.add_table(rows=4, cols=4)
    t_clust.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_clust)
    c_headers = ["Cluster ID", "Grouped Songs", "Dominant Acoustic Characteristics", "Typical Genre / Mood"]
    for j, h in enumerate(c_headers):
        cell = t_clust.cell(0, j)
        set_cell_background(cell, "EAEAEA")
        set_cell_margins(cell, top=100, bottom=100)
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(10)

    c_rows = [
        ("Cluster 0", "Seethamma Vakitlo Sirimalle Chettu, SVSC Theme", "Low RMS energy (0.135 - 0.145), lower spectral centroid (1374 - 1525 Hz), high Chroma 9 energy (> 0.52), moderate tempo (107.6 BPM).", "Classical / Melodic Folk / Instrumental"),
        ("Cluster 1", "Its Your Love, Mari Antaga, Ramuloo Ramula", "Moderate RMS energy (0.200 - 0.284), tempos ranging from 117.4 to 161.5 BPM, balanced vocal harmonics across MFCC 2 and 4.", "Acoustic Pop / Mid-tempo Folk"),
        ("Cluster 2", "Aaya Sher, Blockbuster", "High RMS energy (> 0.248), high spectral centroid (2195 - 2623 Hz), elevated spectral rolloff (4698 - 6447 Hz), fast tempo (136 - 161.5 BPM).", "High Energy / Electronic Dance / Upbeat")
    ]
    for i, row in enumerate(c_rows):
        for j, val in enumerate(row):
            cell = t_clust.cell(i+1, j)
            set_cell_margins(cell, top=80, bottom=80)
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.size = Pt(9.5)

    add_heading_2("5.3 Euclidean Distance and Recommendation Analysis")
    add_p("Evaluating pairwise Euclidean distance from the query track 'Seethamma Vakitlo Sirimalle Chettu' to all other songs demonstrates clear acoustic proximity:")

    # Distance Table
    t_dist = doc.add_table(rows=7, cols=5)
    t_dist.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_dist)
    d_headers = ["Rank", "Target Song Title", "Cluster", "Euclidean Dist (d)", "Relative Closeness"]
    for j, h in enumerate(d_headers):
        cell = t_dist.cell(0, j)
        set_cell_background(cell, "EAEAEA")
        set_cell_margins(cell, top=100, bottom=100)
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(10)

    d_rows = [
        ("1", "SVSC Theme", "Cluster 0", "2.5312", "28.3% (Highest Match)"),
        ("2", "Mari Antaga", "Cluster 1", "4.3105", "18.8%"),
        ("3", "Its Your Love", "Cluster 1", "5.2140", "16.1%"),
        ("4", "Ramuloo Ramula", "Cluster 1", "5.8921", "14.5%"),
        ("5", "Aaya Sher", "Cluster 2", "8.8412", "10.2%"),
        ("6", "Blockbuster", "Cluster 2", "9.4217", "9.6% (Lowest Match)")
    ]
    for i, row in enumerate(d_rows):
        for j, val in enumerate(row):
            cell = t_dist.cell(i+1, j)
            set_cell_margins(cell, top=80, bottom=80)
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.size = Pt(9.5)

    add_heading_2("5.4 Results Analysis and Discussion")
    add_p("The clustering output aligns closely with musical reality: Cluster 0 grouped Seethamma Vakitlo Sirimalle Chettu and SVSC Theme, which share acoustic melody, low energy, and tonal key. Cluster 2 grouped Aaya Sher and Blockbuster, both characterized by heavy synthesized bass, elevated RMS loudness, and high spectral centroids, reflecting high-energy modern dance productions. Cluster 1 captured mid-tempo folk and pop compositions.")

    add_heading_2("5.5 Test Cases")
    add_p("Comprehensive unit and integration test suites were executed:")

    # Test cases table
    t_tc = doc.add_table(rows=9, cols=5)
    t_tc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_tc)
    tc_headers = ["Test ID", "Input / Scenario", "Expected Result", "Actual Result", "Status"]
    for j, h in enumerate(tc_headers):
        cell = t_tc.cell(0, j)
        set_cell_background(cell, "EAEAEA")
        set_cell_margins(cell, top=100, bottom=100)
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(9.5)

    tc_rows = [
        ("TC-01", "Execute analyze_song() on valid .mp3", "Extract dictionary of 31 numerical features with non-zero values", "Extracted 31 float attributes (tempo, RMS, MFCC 1-13, Chroma 1-12)", "PASS"),
        ("TC-02", "Verify load_feature_dataset() excludes metadata", "Columns id, filename, title, artist, genre excluded", "Clean matrix with strictly numeric acoustic features", "PASS"),
        ("TC-03", "Request /api/clustering/analytics endpoint", "HTTP 200; returns valid statistics, PCA coordinates, and heatmap", "HTTP 200; valid payload with 31 features and PCA points", "PASS"),
        ("TC-04", "Calculate Euclidean distances for seethamma-vakitlo-sirimalle-chettu", "Nearest neighbor is svsc with lowest distance; self excluded", "Nearest neighbor identified as svsc (d=2.5312); self excluded", "PASS"),
        ("TC-05", "Query recommendations for invalid song ID", "HTTP 404 with descriptive error message", "HTTP 404: 'Song invalid-id not found in dataset'", "PASS"),
        ("TC-06", "Create listening room via POST /api/rooms", "HTTP 200; returns 6-character room code and host token", "HTTP 200; room code generated; host token returned", "PASS"),
        ("TC-07", "Connect WebSocket to /ws/rooms/{code} and send play", "Authoritative room state updated and broadcast to all room clients", "State updated to is_playing=True; broadcast received", "PASS"),
        ("TC-08", "Ingest zero-byte audio file", "Graceful exception handling; pipeline skips file without crashing", "ValueError raised and logged; pipeline continues execution", "PASS")
    ]
    for i, row in enumerate(tc_rows):
        for j, val in enumerate(row):
            cell = t_tc.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0, 4) else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(9)
            if j == 4:
                run.bold = True
                run.font.color.rgb = RGBColor(0x00, 0x88, 0x00)

    doc.add_page_break()

    # ==================== CHAPTER 6 ====================
    add_heading_1("CHAPTER 6: CONCLUSION AND FUTURE WORK")
    
    add_heading_2("6.1 Conclusion")
    add_p("This course-based project successfully designed, implemented, and validated an intelligent content-based music clustering and discovery system. By leveraging the Librosa signal processing library, the system extracts 31 quantitative acoustic descriptors spanning temporal, energy, spectral, timbral (MFCC), and harmonic (Chroma) characteristics from raw audio waveforms. Utilizing StandardScaler z-score normalization, unsupervised K-Means clustering partitions the music library into acoustically coherent clusters without human supervision.")
    add_p("Principal Component Analysis (PCA) successfully projects the 31-dimensional feature space onto an intuitive 2D coordinate plane for visualization. Pairwise multi-dimensional Euclidean Distance and Cosine Similarity metrics provide objective, ranked song recommendations that overcome the cold-start problem inherent in traditional collaborative filtering approaches. Delivered as a full-stack web application featuring an asynchronous FastAPI backend, real-time WebSocket room synchronization, and an interactive React TypeScript dashboard, the system bridges audio signal processing, unsupervised machine learning, and modern web engineering.")

    add_heading_2("6.2 Limitations")
    add_p("1. Sample Size Scope: The core local library contains a curated sample of tracks, meaning cluster boundaries serve as an algorithmic demonstration rather than an exhaustive genre taxonomy.\n2. Audio Quality and Encoding Sensitivity: Feature extraction can be affected by audio compression artifacts, bitrates, and mastering dynamics.\n3. Temporal Dynamics Aggregation: By computing global means of time-varying features across an entire track, intro/outro variations and structural dynamics within a song are averaged out.\n4. Third-Party API Dependency: The online preview service depends on public Audius discovery node availability and network stability.")

    add_heading_2("6.3 Future Work")
    add_p("• Future Enhancement 1: Temporal Segment Modeling via Recurrent / Attention Models — Implement windowed segment analysis or recurrent neural architectures (LSTMs / Transformers) to capture dynamic structural transitions between verses, choruses, and drops.\n• Future Enhancement 2: Deep Metric Learning and Contrastive Embeddings — Train a Siamese Neural Network or Triplet-loss architecture on Mel-spectrograms to learn specialized audio embedding representations directly optimized for perceptual similarity.\n• Future Enhancement 3: Hybrid Collaborative Feedback Loop — Combine acoustic content vectors with implicit user feedback (skip rates, replay frequency, listening dwell time) to create a hybrid recommendation engine.\n• Future Enhancement 4: Web Audio API Client-Side Feature Extraction — Implement client-side audio feature extraction using WebAssembly (Wasm) and the Web Audio API, enabling instant browser-based analysis of user-uploaded files without server upload latency.")

    add_heading_1("REFERENCES")
    refs = [
        "[1] J. Foote, “Content-Based Retrieval of Music and Audio,” in Multimedia Storage and Archiving Systems II, Proc. SPIE, vol. 3229, pp. 138–147, 1997.",
        "[2] B. Logan, “Mel Frequency Cepstral Coefficients for Music Modeling,” in Proc. Int. Symp. Music Information Retrieval (ISMIR), Plymouth, MA, USA, 2000.",
        "[3] T. Li, M. Ogihara, and Q. Li, “A Comparative Study on Content-Based Music Genre Classification,” in Proc. 26th Annu. Int. ACM SIGIR Conf. Research and Development in Information Retrieval, Toronto, Canada, 2003, pp. 282–289.",
        "[4] B. McFee, C. Raffel, D. Liang, D. P. W. Ellis, M. McVicar, E. Battenberg, and O. Nieto, “librosa: Audio and Music Signal Analysis in Python,” in Proc. 14th Python in Science Conf., Austin, TX, USA, 2015, pp. 18–25.",
        "[5] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[6] A. K. Jain, “Data Clustering: 50 Years Beyond K-Means,” Pattern Recognition Letters, vol. 31, no. 8, pp. 651–666, 2010.",
        "[7] I. T. Jolliffe and J. Cadima, “Principal Component Analysis: A Review and Recent Developments,” Philosophical Transactions of the Royal Society A: Mathematical, Physical and Engineering Sciences, vol. 374, no. 2065, p. 20150202, 2016.",
        "[8] P. Tiwari, “Music Recommendation System Using K-Means Clustering and Cosine Similarity,” International Journal of Computer Applications, vol. 182, no. 48, pp. 24–29, 2019."
    ]
    for r in refs:
        p_ref = add_p(r, size=10, space_after=6)
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)

    output_path = Path("C:/music_final_AI/Course_Based_Project_Report_Clustering_Music_Genre.docx")
    doc.save(str(output_path))
    print(f"Successfully generated DOCX at: {output_path}")

if __name__ == "__main__":
    create_report()
