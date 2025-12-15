import sqlite3

DB_NAME = 'database.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. CLEANUP
    cursor.execute("DROP TABLE IF EXISTS users")
    cursor.execute("DROP TABLE IF EXISTS faculty")
    cursor.execute("DROP TABLE IF EXISTS schedule")

    # 2. CREATE TABLES
    cursor.execute('''
        CREATE TABLE users (
            username TEXT PRIMARY KEY,
            password TEXT,
            role TEXT, 
            faculty_id INTEGER
        )
    ''')

    # --- NEW: Added 'image_file' column ---
    cursor.execute('''
        CREATE TABLE faculty (
            id INTEGER PRIMARY KEY,
            name TEXT,
            department TEXT,
            email TEXT,
            is_active INTEGER DEFAULT 0,
            image_file TEXT DEFAULT 'default.jpg'
        )
    ''')

    cursor.execute('''
        CREATE TABLE schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT,
            time TEXT,
            subject TEXT,
            batch TEXT, 
            faculty_id INTEGER,
            room TEXT
        )
    ''')

    # 3. FACULTY DATA (With Images!)
    faculty_data = [
        # THE MAIN TRIO (Specific Images)
        (1, 'Dr. Nishant Jain', 'CSE (Core)', 'nishant@mits.ac.in', 0, 'nishant.jpg'),
        (2, 'Prof. Ashish', 'CSE (BlockChain)', 'ashish@mits.ac.in', 0, 'ashish.jpg'),
        (3, 'Prof. Kirtiraj', 'CSE (CyberSecurity)', 'kirtiraj@mits.ac.in', 0, 'kirtiraj.jpg'),
        
        # THE FILLER FACULTY (Default Image)
        (4, 'Dr. Akhilesh Tiwari', 'IT Department', 'akhilesh@mits.ac.in', 0, 'default.jpg'),
        (5, 'Dr. Manish Dixit', 'CSE (AI/ML)', 'dixit@mits.ac.in', 0, 'default.jpg'),
        (6, 'Dr. R.S. Jadon', 'Computer Applications', 'rsjadon@mits.ac.in', 0, 'default.jpg'),
        (7, 'Dr. Sanjiv Sharma', 'CSE (Core)', 'sanjiv@mits.ac.in', 0, 'default.jpg'),
        (8, 'Dr. Anjula Mehto', 'CSE (Data Science)', 'anjula@mits.ac.in', 0, 'default.jpg'),
        (9, 'Prof. Jaimala Jha', 'IT Department', 'jaimala@mits.ac.in', 0, 'default.jpg'),
        (10, 'Prof. Khushboo Agarwal', 'CSE (Core)', 'khushboo@mits.ac.in', 0, 'default.jpg'),
        (11, 'Prof. Jamvant Singh', 'CSE (IoT)', 'jamvant@mits.ac.in', 0, 'default.jpg'),
        (12, 'Prof. Vikas Sejwar', 'IT Department', 'vikas@mits.ac.in', 0, 'default.jpg'),
        (13, 'Prof. Neha Bhardwaj', 'CSE (AI)', 'neha@mits.ac.in', 0, 'default.jpg'),
        (14, 'Prof. Amit Kumar Manjhvar', 'IT Department', 'amit.k@mits.ac.in', 0, 'default.jpg'),
        (15, 'Prof. Punit Kumar Johari', 'CSE (Core)', 'punit@mits.ac.in', 0, 'default.jpg'),
        (16, 'Prof. Sneha Garg', 'CSE (Core)', 'sneha@mits.ac.in', 0, 'default.jpg'),
        (17, 'Dr. Laxmi Shrivastava', 'Electronics', 'laxmi@mits.ac.in', 0, 'default.jpg'),
        (18, 'Dr. Vandana Vikas Thakre', 'Electronics', 'vandana@mits.ac.in', 0, 'default.jpg'),
        (19, 'Dr. Sulochana Wadhwani', 'Electrical', 'sulochana@mits.ac.in', 0, 'default.jpg'),
        (20, 'Dr. M.K. Trivedi', 'Civil Engg.', 'trivedi@mits.ac.in', 0, 'default.jpg'),
        (21, 'Dr. C.S. Malvi', 'Mechanical', 'malvi@mits.ac.in', 0, 'default.jpg'),
        (22, 'Ar. Anjali Patil', 'Architecture', 'anjali.p@mits.ac.in', 0, 'default.jpg'),
        (23, 'Dr. Abhay Mishra', 'Applied Science', 'abhay@mits.ac.in', 0, 'default.jpg'),
        (24, 'Prof. D.K. Jain', 'Mathematics', 'dkjain@mits.ac.in', 0, 'default.jpg'),
        (25, 'Dr. Shishir Dixit', 'Electrical', 'shishir@mits.ac.in', 0, 'default.jpg')
    ]
    cursor.executemany("INSERT INTO faculty VALUES (?,?,?,?,?,?)", faculty_data)

    # 4. CREDENTIALS
    users_data = [
        ('nishant', '1234', 'faculty', 1),
        ('ashish',  '1234', 'faculty', 2),
        ('kirtiraj','1234', 'faculty', 3),
        ('admin',   'admin', 'admin', None) 
    ]
    cursor.executemany("INSERT INTO users VALUES (?,?,?,?)", users_data)

    # 5. SCHEDULE (Same as before)
    schedule_data = [
        ('Monday', '10:00', 'Emerging Trends (ETCS)', 'CSE-I-Sec-A', 1, 'Room-101'), 
        ('Monday', '12:00', 'Operating Systems', 'CSE-II-Sec-A', 1, 'LH-3'),
        ('Monday', '14:00', 'Comp. Programming Lab', 'CSE-I-Batch-B1', 1, 'PL1'),
        ('Monday', '15:00', 'Comp. Programming Lab', 'CSE-I-Batch-B1', 1, 'PL1'),
        ('Monday', '16:00', 'OS Lab (Linux)', 'CSE-II-Batch-B1', 1, 'Lab-Linux'),
        ('Tuesday', '09:00', 'Operating Systems', 'CSD-II-Sec-A', 1, 'LH-4'),
        ('Tuesday', '10:00', 'Emerging Trends (ETCS)', 'CSE-I-Sec-B', 1, 'Room-102'),
        ('Tuesday', '12:00', 'Operating Systems', 'CSE-II-Sec-B', 1, 'LH-3'),
        ('Tuesday', '14:00', 'Comp. Programming Lab', 'CSE-I-Batch-B2', 1, 'PL2'),
        ('Tuesday', '15:00', 'Comp. Programming Lab', 'CSE-I-Batch-B2', 1, 'PL2'),
        ('Tuesday', '16:00', 'OS Lab (Linux)', 'CSD-II-Batch-B1', 1, 'Lab-Linux'),
        ('Wednesday', '10:00', 'Emerging Trends (ETCS)', 'CSE-I-Sec-A', 1, 'Room-101'),
        ('Wednesday', '11:00', 'Operating Systems', 'CSD-II-Sec-B', 1, 'LH-4'),
        ('Wednesday', '12:00', 'Operating Systems', 'CSE-II-Sec-A', 1, 'LH-3'),
        ('Wednesday', '14:00', 'Comp. Programming Lab', 'CSE-I-Batch-B3', 1, 'PL3'),
        ('Wednesday', '15:00', 'Comp. Programming Lab', 'CSE-I-Batch-B3', 1, 'PL3'),
        ('Thursday', '09:00', 'Operating Systems', 'CSD-II-Sec-A', 1, 'LH-4'),
        ('Thursday', '10:00', 'Emerging Trends (ETCS)', 'CSE-I-Sec-B', 1, 'Room-102'),
        ('Thursday', '11:00', 'Operating Systems', 'CSD-II-Sec-B', 1, 'LH-4'),
        ('Thursday', '12:00', 'Operating Systems', 'CSE-II-Sec-B', 1, 'LH-3'),
        ('Thursday', '14:00', 'Comp. Programming Lab', 'CSE-I-Batch-B4', 1, 'PL4'),
        ('Thursday', '15:00', 'Comp. Programming Lab', 'CSE-I-Batch-B4', 1, 'PL4'),
        ('Friday', '09:00', 'Advanced AI', 'CSE-III-Year', 1, 'Smart-Class'),
        ('Friday', '10:00', 'OS Lab (Linux)', 'CSE-II-Batch-B2', 1, 'Lab-Linux'),
        ('Friday', '11:00', 'Project Mentoring', 'CSE-IV-Year', 1, 'Cabin-4'),
        ('Friday', '14:00', 'Research Paper Workshop', 'All-Faculty', 1, 'Seminar-Hall'),
        ('Friday', '15:00', 'Research Paper Workshop', 'All-Faculty', 1, 'Seminar-Hall'),
        ('Monday', '11:00', 'Eng. Physics', 'CSE-I-Sec-A', 2, 'Room-205'),
        ('Monday', '15:00', 'Blockchain Tech', 'CSE-III-Year', 2, 'LH-5'),
        ('Tuesday', '10:00', 'Micro Project Lab', 'CSE-II-Batch-B3', 2, 'Lab-IoT'),
        ('Tuesday', '11:00', 'Micro Project Lab', 'CSE-II-Batch-B3', 2, 'Lab-IoT'),
        ('Wednesday', '09:00', 'Human Values (UHVPE)', 'CSE-I-Sec-B', 2, 'Room-102'),
        ('Wednesday', '14:00', 'Blockchain Tech', 'CSE-III-Year', 2, 'LH-5'),
        ('Friday', '14:00', 'Micro Project Lab', 'CSE-III-Year', 2, 'Lab-IoT'),
        ('Friday', '15:00', 'Micro Project Lab', 'CSE-III-Year', 2, 'Lab-IoT'),
        ('Monday', '09:00', 'Cybercrime & Laws', 'CSE-IV-Year', 3, 'Smart-Class'),
        ('Monday', '11:00', 'Comp. Networks', 'CSE-II-Sec-B', 3, 'LH-2'),
        ('Tuesday', '11:00', 'Comp. Networks', 'CSE-II-Sec-A', 3, 'LH-1'),
        ('Tuesday', '14:00', 'CN Lab', 'CSE-II-Batch-B4', 3, 'Lab-Network'),
        ('Wednesday', '10:00', 'Cybercrime & Laws', 'CSE-IV-Year', 3, 'Smart-Class'),
        ('Thursday', '16:00', 'CN Lab', 'CSE-II-Batch-B1', 3, 'Lab-Network'),
        ('Friday', '10:00', 'Comp. Networks', 'CSE-II-Sec-A', 3, 'LH-1'),
    ]
    
    cursor.executemany("INSERT INTO schedule (day, time, subject, batch, faculty_id, room) VALUES (?,?,?,?,?,?)", schedule_data)

    conn.commit()
    conn.close()
    print("✅ Database Updated with Images!")

if __name__ == '__main__':
    init_db()