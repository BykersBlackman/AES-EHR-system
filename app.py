# app.py
# Ensure required packages are installed
required_packages = ["flask", "faker", "cryptography"]
for package in required_packages:
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package]) # type: ignore

from flask import Flask, request, render_template_string, redirect, url_for, flash, session # type: ignore
import os, time, json
from faker import Faker # type: ignore
from cryptography.hazmat.primitives.ciphers.aead import AESGCM # type: ignore

app = Flask(__name__)
app.secret_key = 'your_static_secret_key'  # Replace with a secure, static key for production

# Initialize Faker for synthetic data generation
fake = Faker()

###########################
# AES Key Management System
###########################

class AESKeyManager:
    def __init__(self):
        self.keys = {}  # Dictionary to hold keys: {'Oncology': (key, timestamp), ...}
    
    def generate_key(self):
        """Generate a new 256-bit AES key."""
        return os.urandom(32)
    
    def add_department_key(self, department):
        """Create and store a key for a specific department."""
        key = self.generate_key()
        self.keys[department] = (key, time.time())
        print(f"Key generated for {department} at {time.ctime()}")
    
    def rotate_key(self, department):
        """Rotate the key for a given department."""
        if department in self.keys:
            new_key = self.generate_key()
            self.keys[department] = (new_key, time.time())
            print(f"Key rotated for {department} at {time.ctime()}")
        else:
            print(f"No key found for {department}.")
    
    def get_key(self, department):
        """Retrieve the key for a given department."""
        return self.keys.get(department, (None, None))[0]

# Predefined departments
departments = ["Oncology", "ER", "Cardiology", "ICU", "Radiology"]
key_manager = AESKeyManager()
for dept in departments:
    key_manager.add_department_key(dept)

##############################
# Synthetic Data Generation
##############################

def generate_synthetic_ehr_records(num_records=10):
    """Generate synthetic EHR records with Faker."""
    records = []
    for i in range(num_records):
        department = fake.random_element(elements=departments)
        record = {
            "ehr_id": i + 1,
            "patient_id": f"pat_{str(i+1).zfill(4)}",
            "department": department,
            "diagnosis": fake.sentence(nb_words=6),
            "treatment": fake.sentence(nb_words=8),
            "timestamp": fake.date_time_this_decade().isoformat(),
            "key_id": f"{department}_AES256"
        }
        records.append(record)
    return records

synthetic_records = generate_synthetic_ehr_records(10)

###################################
# AES Encryption / Decryption Logic
###################################

def encrypt_record(record, key):
    """
    Encrypt a record (dict) using AES-GCM.
    Returns a dict with ciphertext, nonce, and key_id.
    """
    plaintext = json.dumps(record).encode('utf-8')
    nonce = os.urandom(12)  # 12 bytes for AES-GCM
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    return {
        "ciphertext": ciphertext,
        "nonce": nonce,
        "key_id": record["key_id"]
    }

def decrypt_record(encrypted_record, key):
    """
    Decrypt a record (dict) using AES-GCM.
    Returns the original record as a dict.
    """
    nonce = encrypted_record["nonce"]
    ciphertext = encrypted_record["ciphertext"]
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return json.loads(plaintext.decode('utf-8'))

# Pre-encrypt all synthetic records and store them in a global list
encrypted_records = []
for record in synthetic_records:
    dept = record["department"]
    key = key_manager.get_key(dept)
    if key:
        encrypted_records.append(encrypt_record(record, key))

#############################
# Context-Aware Policy Engine
#############################

class ContextAwareEngine:
    def __init__(self, kms):
        self.kms = kms
        # Example policy rules: In real-world, these would be more dynamic and stored in a DB.
        self.rules = {
            "doctor": {"allowed_departments": departments, "override": True},
            "nurse": {"allowed_departments": ["ER", "ICU", "Radiology"], "override": False},
            "admin": {"allowed_departments": departments, "override": True}
        }

    def evaluate_access(self, user_role, department):
        """
        Evaluate if the user with given role can access data from the specified department.
        Returns the AES key if allowed, or None if denied.
        """
        if user_role in self.rules:
            allowed = self.rules[user_role]["allowed_departments"]
            if department in allowed:
                return self.kms.get_key(department)
            else:
                return None
        else:
            return None

policy_engine = ContextAwareEngine(key_manager)

#####################
# Flask Web UI System
#####################

# Define HTML templates inline for simplicity.

login_template = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Mini Hospital Login</title>
</head>
<body>
  <h2>Hospital System Login</h2>
  <form action="{{ url_for('login') }}" method="post">
    <label for="user_role">Select Role:</label>
    <select name="user_role" id="user_role">
      <option value="doctor">Doctor</option>
      <option value="nurse">Nurse</option>
      <option value="admin">Admin</option>
    </select><br><br>
    <label for="department">Select Your Department:</label>
    <select name="department" id="department">
      {% for dept in departments %}
        <option value="{{ dept }}">{{ dept }}</option>
      {% endfor %}
    </select><br><br>
    <input type="submit" value="Login">
  </form>
</body>
</html>
"""

dashboard_template = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Hospital Dashboard</title>
</head>
<body>
  <h2>Welcome, {{ user_role.capitalize() }} from {{ department }}</h2>
  <h3>Available EHR Records (Encrypted Data)</h3>
  <ul>
    {% for rec in records %}
      <li>
        Record ID: {{ rec.patient_id }}, Department: {{ rec.department }} 
        - <a href="{{ url_for('view_record', ehr_id=rec.ehr_id) }}">View Record</a>
      </li>
    {% endfor %}
  </ul>
  <br>
  <a href="{{ url_for('logout') }}">Logout</a>
</body>
</html>
"""

record_template = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>View EHR Record</title>
</head>
<body>
  <h2>Record Details</h2>
  {% if record %}
    <ul>
      <li><strong>Patient ID:</strong> {{ record.patient_id }}</li>
      <li><strong>Department:</strong> {{ record.department }}</li>
      <li><strong>Diagnosis:</strong> {{ record.diagnosis }}</li>
      <li><strong>Treatment:</strong> {{ record.treatment }}</li>
      <li><strong>Timestamp:</strong> {{ record.timestamp }}</li>
    </ul>
  {% else %}
    <p>Access Denied or Record Not Found.</p>
  {% endif %}
  <br>
  <a href="{{ url_for('dashboard') }}">Back to Dashboard</a>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_role = request.form['user_role']
        department = request.form['department']
        # For simplicity, we "log in" the user by saving role and department in the session
        session['user_role'] = user_role
        session['department'] = department
        return redirect(url_for('dashboard'))
    return render_template_string(login_template, departments=departments)

@app.route('/dashboard', methods=['GET'])
def dashboard():
    user_role = session.get('user_role', None)
    department = session.get('department', None)
    if not user_role or not department:
        return redirect(url_for('login'))
    
    # Filter synthetic records to show only records from the logged-in user's department
    available_records = [rec for rec in synthetic_records if rec['department'] == department]
    return render_template_string(dashboard_template, user_role=user_role, department=department, records=available_records)

@app.route('/view_record/<int:ehr_id>', methods=['GET'])
def view_record(ehr_id):
    user_role = session.get('user_role', None)
    department = session.get('department', None)
    if not user_role or not department:
        return redirect(url_for('login'))
    
    # Find the requested record from synthetic records
    record = next((rec for rec in synthetic_records if rec['ehr_id'] == ehr_id), None)
    if not record:
        flash("Record not found.")
        return redirect(url_for('dashboard'))
    
    # Evaluate context: Check if the user's role is allowed to access the requested record's department.
    # Here, for simplicity, we use our context-aware policy engine.
    key = policy_engine.evaluate_access(user_role, record['department'])
    if key is None:
        flash("Access Denied: You are not permitted to view records from this department.")
        return redirect(url_for('dashboard'))
    
    # Get the corresponding encrypted record (simulate matching by patient_id)
    encrypted_record = next((enc for enc, rec in zip(encrypted_records, synthetic_records) if rec['ehr_id'] == ehr_id), None)
    if encrypted_record is None:
        flash("Encrypted record not found.")
        return redirect(url_for('dashboard'))
    
    # Decrypt the record using the key from the KMS (if context passed)
    try:
        decrypted = decrypt_record(encrypted_record, key)
    except Exception as e:
        flash("Decryption failed. Possibly due to context mismatch or key issues.")
        return redirect(url_for('dashboard'))
    
    return render_template_string(record_template, record=decrypted)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)