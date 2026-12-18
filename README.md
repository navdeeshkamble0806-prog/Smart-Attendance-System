‎# Smart Attendance System
‎
‎An IoT-based Smart Attendance System using RFID, ESP8266, ESP32-CAM, Python, Flask, and Face Recognition.
‎
‎Project Overview
‎
‎The Smart Attendance System is designed to automate student attendance using RFID technology and face recognition.
‎
‎When a student scans an RFID card, the ESP8266 reads the card UID and sends it to the Python Flask server. The system verifies the student details, captures an image using ESP32-CAM, and compares the captured face with the registered face.
‎
‎If the face matches, attendance is marked. If the face does not match, the system detects unauthorized access.
‎
‎Attendance records, including date, time, and status, are stored in an Excel file.
‎
‎Technologies Used:- 
‎
‎Software:
‎
‎- Python
‎- Flask
‎- OpenCV
‎- Face Recognition
‎- Pandas
‎- NumPy
‎- Requests
‎- OpenPyXL
‎- Arduino IDE
‎- Microsoft Excel
‎
‎Hardware:
‎
‎- ESP8266 NodeMCU
‎- ESP32-CAM
‎- RFID RC522 Module
‎- RFID Cards
‎- 16x2 I2C LCD Display
‎- Buzzer
‎
‎Main Features:-
‎
‎- RFID-based student identification
‎- Student information verification
‎- Face recognition using ESP32-CAM
‎- Automatic attendance recording
‎- Date and time tracking
‎- Unauthorized access detection
‎- Excel-based attendance storage
‎
‎Working Process:-
‎
‎1. A student scans an RFID card.
‎2. ESP8266 reads the card UID.
‎3. The UID is sent to the Flask server.
‎4. Python checks the student details using the student database file ("users.csv").
‎5. ESP32-CAM captures the student's image.
‎6. Face recognition compares the captured image with the registered face.
‎7. The system determines the attendance status.
‎8. If the captured face does not match the registered face, the system detects unauthorized access.
‎9. The registered face and scanned face images are saved for unauthorized attempts.
‎10. Attendance information and the corresponding status are stored in an Excel file.
‎
‎Project Structure:-
‎
‎Smart-Attendance-System/
‎│
‎├── ESP8266/
‎│   └── ESP8266_code.ino
‎│
‎├── ESP32-CAM/
‎│   └── ESP_32_CAM_code.ino
‎│
‎├── app.py
‎├── requirements.txt
‎├── README.md
‎└── .gitignore
‎
‎The following folders and files are created or used when running the Python application:-
‎
‎- "stored_faces/" – Contains registered student face images.
‎- "scanned_faces/" – Stores captured images of unauthorized attempts.
‎- "users.csv" – Contains student UID, roll number, and name.
‎- "attendance.xlsx" – Stores attendance records.
‎
‎Installation and Setup:-
‎
‎1. Clone the Repository
‎
‎git clone https://github.com/navdeeshkamble0806-prog/Smart-Attendance-System.git
‎
‎2. Open the Project Folder
‎
‎cd Smart-Attendance-System
‎
‎3. Install Required Python Libraries
‎
‎pip install -r requirements.txt
‎
‎4. Configure the Hardware:-
‎
‎- Connect the RFID RC522 module to ESP8266.
‎- Connect the LCD display and buzzer.
‎- Configure ESP32-CAM.
‎- Update Wi-Fi credentials and server IP addresses in the Arduino programs.
‎
‎5. Prepare Student Data:-
‎
‎- Create the "users.csv" file with the required student details.
‎- Add registered student face images to the "stored_faces/" folder.
‎- Ensure the registered face image filenames match the corresponding RFID UIDs.
‎
‎6. Run the Python Application:-
‎
‎python app.py
‎
‎7. Test the System:-
‎
‎- Scan an RFID card.
‎- The system captures the student's image.
‎- Face recognition verifies the student.
‎- The attendance status is recorded in Excel.
‎- Unauthorized attempts are detected and their images are saved.
‎
‎Output:-
‎
‎The system records attendance information in an Excel file, including:
‎
‎- Date
‎- Time-In
‎- Roll Number
‎- Student Name
‎- Attendance Status
‎- Time-Out
‎
‎For unauthorized attempts, the system also stores the registered face image and scanned face image.
‎
‎Future Improvements:- 
‎
‎- Web-based attendance dashboard.
‎- Cloud-based attendance storage.
‎- Admin login and student management.
‎- Improved reporting and attendance analytics.
‎
‎Author
‎
‎Developed as a B.Sc. Computer Science Project
‎
## Project Images

### 1. Hardware Setup
![Hardware Setup](images/Hardware-Setup.jpg)

### 2. LCD Display
![LCD Display](images/LCD.jpg)

### 3. Attendance Terminal
![Attendance Terminal](images/Attendance-Terminal.jpg)

### 4. Excel Attendance Output
![Excel Attendance](images/Excel-Attendance.jpg)

### 5. Unauthorized Access Detection
![Unauthorized Access](images/Unauthorized-Access.jpg)
