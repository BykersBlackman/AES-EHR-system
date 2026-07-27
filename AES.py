import os
import time
import json
import logging
import secrets
from flask import Flask, request, render_template_string, redirect, url_for, flash, session
from faker import Faker
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Set up logging
logging.basicConfig(level=logging.INFO)

#############################
# Global Configuration & Staff Setup
#############################
# Predefined staff members with their staff IDs, registered emails, roles, and departments.
staff_members = {
    "STAFF001": {"name": "Alice", "email": "alice@hospital.org", "role": "doctor", "department": "Cardiology"},
    "STAFF002": {"name": "Bob", "email": "bob@hospital.org", "role": "nurse", "department": "ER"},
    "STAFF003": {"name": "Charlie", "email": "charlie@hospital.org", "role": "admin", "department": "Oncology"},
    "STAFF004": {"name": "Diana", "email": "diana@hospital.org", "role": "doctor", "department": "Radiology"}
}

departments = ["Oncology", "ER", "Cardiology", "ICU", "Radiology"]
fake = Faker()

#############################
# AES Key Management System (KMS)
#############################
class AESKeyManager:
    """
    Key Management System for generating, storing, and rotating AES keys.
    Keys are generated per department.
    """
    def __init__(self):
        self.keys = {}  # Format: { 'Department': (key, timestamp) }

    def generate_key(self):
        """Generate a new 256-bit AES key."""
        return os.urandom(32)

    def add_department_key(self, department):
        """Generate and store an AES key for a department."""
        key = self.generate_key()
        self.keys[department] = (key, time.time())
        logging.info(f"[KMS] Key generated for {department} at {time.ctime()}.")

    def rotate_key(self, department):
        """Rotate the AES key for a department."""
        if department in self.keys:
            new_key = self.generate_key()
            self.keys[department] = (new_key, time.time())
            logging.info(f"[KMS] Key rotated for {department} at {time.ctime()}.")
        else:
            logging.warning(f"[KMS] No key found for {department}.")

    def get_key(self, department):
        """Retrieve the AES key for the specified department."""
        return self.keys.get(department, (None, None))[0]

# Initialize key manager and add keys for each department
key_manager = AESKeyManager()
for dept in departments:
    key_manager.add_department_key(dept)

#############################
# Synthetic Data Generation for EHR Records
#############################
def generate_synthetic_ehr_records(num_records=1000):
    """
    Generate synthetic Electronic Health Records (EHRs).
    Each record contains details such as patient ID, department, diagnosis, treatment, etc.
    """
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

# Generate synthetic records
synthetic_records = generate_synthetic_ehr_records(1000)

#############################
# AES Encryption / Decryption Functions
#############################
def encrypt_record(record, key):
    """
    Encrypt a record (JSON) using AES-GCM.
    Returns a dictionary with ciphertext, nonce, and key_id.
    """
    plaintext = json.dumps(record).encode('utf-8')
    nonce = os.urandom(12)  # 12-byte nonce for AES-GCM
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    return {"ciphertext": ciphertext, "nonce": nonce, "key_id": record["key_id"]}

def decrypt_record(encrypted_record, key):
    """
    Decrypt an AES-GCM encrypted record.
    Returns the original record as a dictionary.
    """
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(encrypted_record["nonce"], encrypted_record["ciphertext"], None)
    return json.loads(plaintext.decode('utf-8'))

# Pre-encrypt records and store them by their EHR ID for quick lookup
encrypted_records = {}
for record in synthetic_records:
    dept = record["department"]
    key = key_manager.get_key(dept)
    if key:
        encrypted_records[record["ehr_id"]] = encrypt_record(record, key)
    else:
        logging.warning(f"[Encryption] No key found for department: {dept}")

#############################
# Context-Aware Policy Engine
#############################
class ContextAwareEngine:
    """
    Simple policy engine that determines if a user (based on role) can access data
    from a particular department.
    """
    def __init__(self, kms):
        self.kms = kms
        self.rules = {
            "doctor": {"allowed_departments": departments, "override": True},
            "nurse": {"allowed_departments": ["ER", "ICU", "Radiology"], "override": False},
            "admin": {"allowed_departments": departments, "override": True}
        }

    def evaluate_access(self, user_role, requested_department):
        """
        Check access based on user role and requested department.
        Returns the AES key if allowed; otherwise, returns None.
        """
        if user_role in self.rules:
            allowed = self.rules[user_role]["allowed_departments"]
            if requested_department in allowed:
                return self.kms.get_key(requested_department)
            else:
                logging.warning(f"[Policy] Access denied for {user_role} to {requested_department}.")
                return None
        else:
            logging.warning("[Policy] Invalid user role.")
            return None

# Initialize the policy engine
policy_engine = ContextAwareEngine(key_manager)

#############################
# Flask Web UI Setup with OTP-based Staff Login
#############################
app = Flask(__name__)
app.secret_key = os.urandom(24)  # Secure session management

# HTML Templates using Bootstrap

login_template = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Hospital Staff Login</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
  <div class="container mt-5">
    <h3 class="text-center">Hospital Staff Login</h3>
    <!-- Form to request OTP -->
    <div class="card mb-3">
      <div class="card-body">
        <form method="post" action="{{ url_for('request_otp') }}">
          <div class="mb-3">
            <label for="staff_id" class="form-label">Staff ID</label>
            <input type="text" class="form-control" name="staff_id" placeholder="Enter your Staff ID" required>
          </div>
          <button type="submit" class="btn btn-secondary">Request OTP</button>
        </form>
      </div>
    </div>
    <!-- Form to login using OTP -->
    <div class="card">
      <div class="card-body">
        <form method="post" action="{{ url_for('login') }}">
          <div class="mb-3">
            <label for="staff_id" class="form-label">Staff ID</label>
            <input type="text" class="form-control" name="staff_id" placeholder="Enter your Staff ID" required>
          </div>
          <div class="mb-3">
            <label for="otp" class="form-label">OTP</label>
            <input type="text" class="form-control" name="otp" placeholder="Enter the OTP received" required>
          </div>
          <button type="submit" class="btn btn-primary">Login</button>
        </form>
      </div>
    </div>
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <div class="alert alert-warning mt-3">
          {% for message in messages %}
            <div>{{ message }}</div>
          {% endfor %}
        </div>
      {% endif %}
    {% endwith %}
  </div>
</body>
</html>
"""

dashboard_template = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Dashboard</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
    <div class="container-fluid">
      <a class="navbar-brand" href="#">Hospital Dashboard</a>
      <div class="d-flex">
        <a class="btn btn-outline-light" href="{{ url_for('logout') }}">Logout</a>
      </div>
    </div>
  </nav>
  <div class="container mt-4">
    <h3>Welcome, {{ staff.name }} ({{ staff.role.capitalize() }})</h3>
    <p>Department: {{ staff.department }}</p>
    <p>Available EHR Records:</p>
    <table class="table table-bordered table-hover">
      <thead>
        <tr>
          <th>EHR ID</th>
          <th>Patient ID</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
      {% for rec in records %}
        <tr>
          <td>{{ rec.ehr_id }}</td>
          <td>{{ rec.patient_id }}</td>
          <td><a href="{{ url_for('view_record', ehr_id=rec.ehr_id) }}" class="btn btn-sm btn-info">View</a></td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
    
    {% if staff.role == 'admin' %}
    <hr>
    <h4>Admin: Rotate Department Key</h4>
    <form method="post" action="{{ url_for('rotate_key') }}">
      <div class="mb-3">
        <label for="department" class="form-label">Select Department to Rotate Key:</label>
        <select class="form-select" name="department" id="department">
          {% for dept in departments %}
            <option value="{{ dept }}">{{ dept }}</option>
          {% endfor %}
        </select>
      </div>
      <button type="submit" class="btn btn-warning">Rotate Key</button>
    </form>
    {% endif %}
    
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <div class="alert alert-info mt-3">
          {% for message in messages %}
            <div>{{ message }}</div>
          {% endfor %}
        </div>
      {% endif %}
    {% endwith %}
  </div>
</body>
</html>
"""

record_template = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Record Details</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
    <div class="container-fluid">
      <a class="navbar-brand" href="#">Hospital Dashboard</a>
      <div class="d-flex">
        <a class="btn btn-outline-light" href="{{ url_for('logout') }}">Logout</a>
      </div>
    </div>
  </nav>
  <div class="container mt-4">
    {% if record %}
    <h3>Record Details for EHR ID: {{ record.ehr_id }}</h3>
    <ul class="list-group">
      <li class="list-group-item"><strong>Patient ID:</strong> {{ record.patient_id }}</li>
      <li class="list-group-item"><strong>Department:</strong> {{ record.department }}</li>
      <li class="list-group-item"><strong>Diagnosis:</strong> {{ record.diagnosis }}</li>
      <li class="list-group-item"><strong>Treatment:</strong> {{ record.treatment }}</li>
      <li class="list-group-item"><strong>Timestamp:</strong> {{ record.timestamp }}</li>
    </ul>
    {% else %}
    <div class="alert alert-danger">Access Denied or Record Not Found.</div>
    {% endif %}
    <br>
    <a href="{{ url_for('dashboard') }}" class="btn btn-secondary">Back to Dashboard</a>
  </div>
</body>
</html>
"""

#############################
# Flask Routes
#############################
@app.route('/')
def index():
    return redirect(url_for('login'))

# Route to handle OTP requests
@app.route('/request_otp', methods=['POST'])
def request_otp():
    staff_id = request.form.get('staff_id')
    if not staff_id or staff_id not in staff_members:
        flash("Invalid Staff ID. Please try again.")
        return redirect(url_for('login'))
    
    # Generate a 6-digit OTP (hex string of 3 bytes)
    otp = secrets.token_hex(3)
    session['otp'] = otp
    session['otp_staff_id'] = staff_id
    # In production, here you would send the OTP to staff_members[staff_id]["email"]
    logging.info(f"[OTP] Generated OTP for {staff_id}: {otp} (sent to {staff_members[staff_id]['email']})")
    flash("OTP has been sent to your registered email.")
    return redirect(url_for('login'))

# Route to handle login using staff ID and OTP
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        staff_id = request.form.get('staff_id')
        otp_input = request.form.get('otp')
        stored_otp = session.get('otp')
        otp_staff_id = session.get('otp_staff_id')
        
        if not staff_id or staff_id not in staff_members:
            flash("Invalid Staff ID. Please request an OTP first.")
            return redirect(url_for('login'))
        
        if not stored_otp or not otp_input or staff_id != otp_staff_id or otp_input != stored_otp:
            flash("Invalid OTP. Please try again or request a new OTP.")
            return redirect(url_for('login'))
        
        # Successful login; store staff info in session
        session['staff'] = {
            "id": staff_id,
            "name": staff_members[staff_id]["name"],
            "email": staff_members[staff_id]["email"],
            "role": staff_members[staff_id]["role"],
            "department": staff_members[staff_id]["department"]
        }
        # Clear OTP details from session
        session.pop('otp', None)
        session.pop('otp_staff_id', None)
        return redirect(url_for('dashboard'))
    return render_template_string(login_template)

@app.route('/dashboard', methods=['GET'])
def dashboard():
    staff = session.get('staff')
    if not staff:
        flash("Please login first.")
        return redirect(url_for('login'))
    
    # Show only the records corresponding to the staff's department
    available_records = [rec for rec in synthetic_records if rec["department"] == staff["department"]]
    return render_template_string(dashboard_template, staff=staff, records=available_records, departments=departments)

@app.route('/record/<int:ehr_id>', methods=['GET'])
def view_record(ehr_id):
    staff = session.get('staff')
    if not staff:
        flash("Please login first.")
        return redirect(url_for('login'))
    
    # Locate the record by EHR ID
    record = next((rec for rec in synthetic_records if rec["ehr_id"] == ehr_id), None)
    if not record:
        flash("Record not found.")
        return redirect(url_for('dashboard'))
    
    # Evaluate access using the context-aware policy engine
    key = policy_engine.evaluate_access(staff["role"], record["department"])
    if key is None:
        flash("Access Denied: You are not authorized to access this record.")
        return redirect(url_for('dashboard'))
    
    encrypted_record = encrypted_records.get(ehr_id)
    if not encrypted_record:
        flash("Encrypted record not found.")
        return redirect(url_for('dashboard'))
    
    try:
        decrypted_record = decrypt_record(encrypted_record, key)
    except Exception as e:
        logging.error("Decryption error: " + str(e))
        flash("Decryption failed. Possible context mismatch or key error.")
        return redirect(url_for('dashboard'))
    
    decrypted_record["ehr_id"] = ehr_id
    return render_template_string(record_template, record=decrypted_record)

@app.route('/rotate_key', methods=['POST'])
def rotate_key():
    staff = session.get('staff')
    if not staff or staff.get("role") != "admin":
        flash("Only admin users can rotate keys.")
        return redirect(url_for('dashboard'))
    
    department = request.form.get('department')
    if department in departments:
        key_manager.rotate_key(department)
        flash(f"Key rotated for {department}.")
        # Note: In a production system, existing records would need re-encryption or key versioning.
    else:
        flash("Invalid department selected.")
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
