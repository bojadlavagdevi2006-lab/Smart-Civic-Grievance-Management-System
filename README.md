# An Intelligent and Geo-Enabled Smart Civic Grievance Management System Using Machine Learning

## 1. Project Overview

The **Smart Civic Grievance Management System** is a web-based application developed to simplify and improve the process of reporting and managing public complaints.

Citizens can report civic issues such as garbage accumulation, road damage, water supply problems, drainage issues, streetlight failures, and electrical problems.

The system uses Machine Learning and geolocation technologies to classify complaints, identify potential duplicate complaints, prioritize issues, and support efficient complaint management.

The main objective is to improve communication between citizens, administrators, and field workers through an intelligent and location-based platform.

## 2. Objectives

- Provide an easy platform for citizens to report civic problems.
- Automatically classify complaints using Machine Learning.
- Identify potential duplicate complaints.
- Support urgency identification and prioritization.
- Display complaint locations on an interactive map.
- Improve coordination between administrators and field workers.
- Enable citizens to track complaint progress.

## 3. Key Features

- **Online Complaint Registration:** Citizens can submit complaints about public issues.
- **AI-Based Complaint Classification:** TF-IDF and Logistic Regression classify complaint categories.
- **Urgency Identification:** Predefined keywords and rules help identify complaint urgency.
- **Duplicate Complaint Detection:** Cosine Similarity identifies potentially similar complaints.
- **Geo-Location Mapping:** Leaflet.js and OpenStreetMap display complaint locations.
- **Complaint Tracking:** Citizens can monitor complaint status.
- **Admin Dashboard:** Administrators can manage and monitor complaints.
- **Worker Management:** Administrators can assign complaints to field workers.
- **GPS-Based Proof-of-Fix:** Checks whether the submitted completion location is within the configured 200-metre proximity of the original complaint location.

## 4. Technologies Used

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Database | SQLite |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Classification Algorithm | Logistic Regression |
| Similarity Detection | Cosine Similarity |
| Frontend | HTML, CSS, JavaScript |
| Map Integration | Leaflet.js |
| Map Data | OpenStreetMap |
| Location Services | Browser Geolocation API |

## 5. System Modules

1. Citizen Module
2. Complaint Registration Module
3. Machine Learning Classification Module
4. Duplicate Detection Module
5. Urgency Identification Module
6. Admin Dashboard Module
7. Field Worker Management Module
8. Geo-Location and Map Module
9. Complaint Tracking Module

## 6. Project Structure

```text
Smart-Civic-Grievance-Management-System/
│
├── templates/
├── app.py
├── ai.py
├── ai_features.py
├── dashboards.py
├── extra.py
├── features.py
├── fraud.py
├── hotspot_prediction_lib.py
├── innovate.py
├── more.py
├── multilang.py
├── plus.py
├── pro.py
├── smart.py
├── speech.py
├── summary_lib.py
├── test_app.py
├── trends.py
├── wow.py
├── requirements.txt
└── README.md
```

## 7. Installation and Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/bojadlavagdevi2006-lab/Smart-Civic-Grievance-Management-System.git
```

### Step 2: Open the Project Folder

```bash
cd Smart-Civic-Grievance-Management-System
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

Open the local URL displayed in the terminal in your web browser.

**Note:** The local SQLite database and uploaded complaint files are excluded from the public repository. Follow the application's database initialization requirements before running it on a fresh installation.

## 8. Limitations

- Classification performance depends on the available training data.
- Urgency identification currently uses predefined rules and keywords.
- Duplicate detection identifies possible matches rather than guaranteed duplicates.
- GPS proximity checking does not independently confirm the quality of completed repairs.
- Further testing with real-world datasets is required.

## 9. Future Enhancements

- Advanced Natural Language Processing.
- Improved multilingual complaint processing.
- Image-based civic issue classification.
- Enhanced duplicate complaint detection.
- SMS and email notifications.
- Advanced complaint analytics and prediction.
- Cloud deployment.
- Mobile application integration.

## 10. Expected Impact

The proposed system aims to improve civic complaint reporting, transparency, complaint tracking, and coordination between citizens and municipal authorities.

It provides a foundation for more intelligent and location-aware civic service management.

## 11. GitHub Repository

[View Source Code on GitHub](https://github.com/bojadlavagdevi2006-lab/Smart-Civic-Grievance-Management-System)

## 12. Project Team

Developed as an academic project by a team of four students from the Department of Computer Science and Engineering.

**Institution:** Kalasalingam Academy of Research and Education

**Project Guide:** Dr. J. Bharath Singh