# 📌 Medical Cabinet Management System


## 📖 Description
This project is a web app developed to manage a medical cabinet's daily operations.
It aims to digitize and centralize patient records, appointments, and consultations by providing a simple and efficient solution for medical staff.
This project was developed collaboratively by two contributors, with a clear division of responsibilities:
- Backend: Christelle Fares  
- Frontend: Maria Kayssar



## 🚀 Technologies Used
- Python (main language)
- Flask (web framework)
- SQLite (database)
- Flask-Mail (email/password reset system)
- Werkzeug (password security)
- HTML / CSS + Jinja2 (frontend templates)
- Git & GitHub



## ✨ Features
- Secure login system with admin registration code and password reset via email
- Full patient management: add, search, update profiles with photo and government ID
- Appointment (RDV) scheduling with status tracking and pricing
- Consultation records with symptoms, diagnosis, treatment, and assigned doctor
- Doctor directory management with specialty and contact info
- Patient data export to CSV (full history: RDVs + consultations)



## 👤 What Users Can Do
- Perform full CRUD operations on patients, appointments, consultations, and doctors
- Manage patient records including personal info, photos, and medical history
- Interact with a session-protected dashboard organized by tabs
- Get a complete patient stats summary (total appointments, total amount paid)



## 🛠️ Development Process
This project was developed collaboratively.

Steps:
1. Defined the project idea and objectives
2. Designed the database schema (patients, rdv, consultations, doctors, users)
3. Implemented core functionalities (CRUD, authentication, email reset)
4. Tested and debugged the system
5. Improved usability and performance


## 🧠 What I Learned
- Writing cleaner and more structured Python code
- Working with SQLite databases and Flask routing
- Using Git for version control and collaboration
- Integrating email functionality with Flask-Mail and Gmail SMTP
- Debugging and problem-solving strategies



## 🔧 Possible Improvements
- Improve user interface (UI/UX) with a modern CSS framework like Bootstrap
- Add role-based access control (doctor vs. receptionist vs. admin)
- Optimize database queries and add pagination for large datasets
- Enhance security (hashed passwords, CSRF protection, input validation)


## 📁 Project Structure
- app.py → main application file (backend) 
- /templates → contains html files: forgot_password / index / list_view / login / register / reset_password
- /static → pictures +   css file (style)

## ▶️ How to Run the Project

### 1. Clone the repository
```bash
git clone https://github.com/christellefares/mini_medical_cabinet.git
```

### 2. Navigate to the project folder
```bash
cd mini_medical_cabinet
```

### 3. Install dependencies
```bash
pip install flask flask-mail
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in your browser
```
http://127.0.0.1:5000
```
