import os
import time
import json
import logging
import secrets
import sys
import unittest
from flask import Flask, request, render_template_string, redirect, url_for, flash, session, abort # type: ignore
from faker import Faker # type: ignore
from cryptography.hazmat.primitives.ciphers.aead import AESGCM # type: ignore

# -----------------------------------------------------------------------------
# Logging Setup
# -----------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)

# -----------------------------------------------------------------------------
# Global Configuration
# -----------------------------------------------------------------------------
# Define roles for hospital workers.
ROLES = ["doctor", "nurse", "admin"]

# Predefined staff members with staff IDs, emails, and roles.
staff_members = {
    "DOC001": {"name": "Alice", "email": "alice@hospital.org", "role": "doctor"},
    "DOC002": {"name": "Evan", "email": "evan@hospital.org", "role": "doctor"},
    "NUR001": {"name": "Bob", "email": "bob@hospital.org", "role": "nurse"},
    "NUR002": {"name": "Fiona", "email": "fiona@hospital.org", "role": "nurse"},
    "ADM001": {"name": "Charlie", "email": "charlie@hospital.org", "role": "admin"},
    "ADM002": {"name": "Diana", "email": "diana@hospital.org", "role": "admin"}
}

# Initialize Faker for synthetic data generation.
fake = Faker()

# -----------------------------------------------------------------------------
# AES Key Management System (Role-Based)
# -----------------------------------------------------------------------------
class AESKeyManager:
    """
    Manages AES keys on a per-role basis.
    """
    def __init__(self):
        # Keys stored as: { role: (key, timestamp) }
        self.keys = {}

    def generate_key(self):
        """Generate a new 256-bit AES key."""
        return os.urandom(32)

    def add_role_key(self, role):
        """Generate and store an AES key for a role."""
        key = self.generate_key()
        self.keys[role] = (key, time.time())
        logging.info(f"[KMS] Key generated for role '{role}' at {time.ctime()}.")

    def rotate_key(self, role):
        """Rotate the AES key for a role."""
        if role in self.keys:
            new_key = self.generate_key()
            self.keys[role] = (new_key, time.time())
            logging.info(f"[KMS] Key rotated for role '{role}' at {time.ctime()}.")
        else:
            logging.warning(f"[KMS] No key found for role '{role}'.")

    def get_key(self, role):
        """Retrieve the AES key for the specified role."""
        return self.keys.get(role, (None, None))[0]

# Initialize key manager and generate keys for each role.
key_manager = AESKeyManager()
for role in ROLES:
    key_manager.add_role_key(role)

# -----------------------------------------------------------------------------
# Synthetic Data Generation (EHR Records) per Role
# -----------------------------------------------------------------------------
def generate_synthetic_ehr_records_by_role(role, num_records=100):
    """
    Generate synthetic Electronic Health Record (EHR) records for a given role.
    Each record contains:
      - ehr_id
      - patient_id
      - assigned_role: indicates which role the record is allocated to.
      - diagnosis, treatment, timestamp.
      - key_id: identifier for the encryption key.
      - patient_hash: a unique hash key assigned to the patient.
    """
    records = []
    for i in range(1, num_records + 1):
        record = {
            "ehr_id": i,
            "patient_id": f"{role.upper()}_PAT_{str(i).zfill(4)}",
            "assigned_role": role,
            "diagnosis": fake.sentence(nb_words=6),
            "treatment": fake.sentence(nb_words=8),
            "timestamp": fake.date_time_this_decade().isoformat(),
            "key_id": f"{role.upper()}_AES256",
            "patient_hash": secrets.token_hex(16)  # Unique hash key for the patient.
        }
        records.append(record)
    return records

# Create synthetic record sets for each role.
synthetic_records = {role: generate_synthetic_ehr_records_by_role(role, 100) for role in ROLES}

# Pre-encrypt the synthetic records for each role (store by role and ehr_id).
encrypted_records = {role: {} for role in ROLES}

def encrypt_record(record, key):
    """
    Encrypt a record (as JSON) using AES-GCM.
    Returns a dictionary with ciphertext, nonce, and key_id.
    """
    plaintext = json.dumps(record).encode('utf-8')
    nonce = os.urandom(12)  # 12-byte nonce for AES-GCM.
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

# Encrypt and store records for each role.
for role, records in synthetic_records.items():
    key = key_manager.get_key(role)
    for record in records:
        encrypted_records[role][record["ehr_id"]] = encrypt_record(record, key)

# -----------------------------------------------------------------------------
# Context-Aware Policy Engine
# -----------------------------------------------------------------------------
class ContextAwareEngine:
    """
    Evaluates whether a user (based on role) is allowed to access a particular record.
    A user may only access records assigned to their own role.
    """
    def __init__(self, key_manager):
        self.key_manager = key_manager

    def evaluate_access(self, user_role, record_role):
        """
        Returns the AES key if the user_role matches the record_role; else None.
        """
        if user_role == record_role:
            return self.key_manager.get_key(user_role)
        else:
            logging.warning(f"[Policy] Access denied. User role '{user_role}' does not match record role '{record_role}'.")
            return None

# Initialize policy engine.
policy_engine = ContextAwareEngine(key_manager)

# -----------------------------------------------------------------------------
# Flask Application Factory for Testing & Deployment
# -----------------------------------------------------------------------------
def create_app():
    app = Flask(__name__)
    app.secret_key = os.urandom(24)  # Secure secret for session management.

    # -------------------------------------------------------------------------
    # HTML Templates
    # -------------------------------------------------------------------------
    home_template = """
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <title>Hospital System - Role Selection</title>
      <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
      <div class="container mt-5">
        <h3 class="text-center mb-4">Select Your Role to Login</h3>
        <form method="get" action="{{ url_for('select_role') }}">
          <div class="mb-3">
            <label for="role" class="form-label">Role:</label>
            <select class="form-select" name="role" id="role" required>
              {% for r in roles %}
                <option value="{{ r }}">{{ r.capitalize() }}</option>
              {% endfor %}
            </select>
          </div>
          <div class="d-grid">
            <button type="submit" class="btn btn-primary">Proceed</button>
          </div>
        </form>
      </div>
    </body>
    </html>
    """

    login_template = """
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <title>{{ role.capitalize() }} Login</title>
      <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
      <div class="container mt-5">
        <h3 class="text-center">Login for {{ role.capitalize() }}</h3>
        <p class="text-center">Enter your Staff ID and request an OTP.</p>
        <!-- Form to request OTP -->
        <div class="card mb-3">
          <div class="card-body">
            <form method="post" action="{{ url_for('request_otp', role=role) }}">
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
            <form method="post" action="{{ url_for('login_role', role=role) }}">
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
      <title>{{ staff.role.capitalize() }} Dashboard</title>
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
        <p>Displaying 100 synthetic EHR records for role: <strong>{{ staff.role }}</strong></p>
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
              <!-- Link now goes to the new route that prompts for the patient hash key -->
              <td><a href="{{ url_for('view_patient', ehr_id=rec.ehr_id) }}" class="btn btn-sm btn-info">View</a></td>
            </tr>
          {% endfor %}
          </tbody>
        </table>
        {% if staff.role == 'admin' %}
        <hr>
        <h4>Admin: Rotate Role Key</h4>
        <form method="post" action="{{ url_for('rotate_key') }}">
          <div class="mb-3">
            <label for="role" class="form-label">Select Role for Key Rotation:</label>
            <select class="form-select" name="role" id="role">
              {% for r in roles %}
                <option value="{{ r }}">{{ r.capitalize() }}</option>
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
      <title>Record Details - EHR {{ record.ehr_id }}</title>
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
          <li class="list-group-item"><strong>Assigned Role:</strong> {{ record.assigned_role }}</li>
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

    # New template for prompting the patient hash key.
    patient_hash_template = """
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <title>Enter Patient Hash Key</title>
      <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
      <div class="container mt-5">
        <h3>Additional Verification</h3>
        <p>An email with the Patient Hash Key has been sent to your registered email address.
           Please enter it below to view the record.</p>
        <form method="post" action="{{ url_for('verify_patient_hash', ehr_id=ehr_id) }}">
          <div class="mb-3">
            <label for="patient_hash" class="form-label">Patient Hash Key</label>
            <input type="text" class="form-control" name="patient_hash" placeholder="Enter Patient Hash Key" required>
          </div>
          <button type="submit" class="btn btn-primary">Verify & View Record</button>
        </form>
        <br>
        <a href="{{ url_for('dashboard') }}" class="btn btn-secondary">Cancel</a>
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

    # -------------------------------------------------------------------------
    # Flask Routes
    # -------------------------------------------------------------------------
    @app.route('/')
    def home():
        return render_template_string(home_template, roles=ROLES)

    @app.route('/select_role')
    def select_role():
        role = request.args.get('role')
        if role not in ROLES:
            flash("Invalid role selected.")
            return redirect(url_for('home'))
        return redirect(url_for('login_page', role=role))

    @app.route('/login/<role>', methods=['GET'])
    def login_page(role):
        if role not in ROLES:
            abort(404)
        return render_template_string(login_template, role=role)

    @app.route('/request_otp/<role>', methods=['POST'])
    def request_otp(role):
        if role not in ROLES:
            abort(404)
        staff_id = request.form.get('staff_id')
        if not staff_id or staff_id not in staff_members or staff_members[staff_id]["role"] != role:
            flash("Invalid Staff ID for role '{}'.".format(role))
            return redirect(url_for('login_page', role=role))
        # Generate a secure OTP (6-digit hex string).
        otp = secrets.token_hex(3)
        session['otp'] = otp
        session['otp_staff_id'] = staff_id
        session['otp_role'] = role
        logging.info(f"[OTP] Generated OTP for {staff_id} ({role}): {otp} sent to {staff_members[staff_id]['email']}")
        flash("OTP has been sent to your registered email.")
        return redirect(url_for('login_page', role=role))

    @app.route('/login/<role>', methods=['POST'])
    def login_role(role):
        if role not in ROLES:
            abort(404)
        staff_id = request.form.get('staff_id')
        otp_input = request.form.get('otp')
        stored_otp = session.get('otp')
        otp_staff_id = session.get('otp_staff_id')
        otp_role = session.get('otp_role')
        if not staff_id or staff_id not in staff_members or staff_members[staff_id]["role"] != role:
            flash("Invalid Staff ID. Please request an OTP first.")
            return redirect(url_for('login_page', role=role))
        if not stored_otp or not otp_input or staff_id != otp_staff_id or otp_input != stored_otp or role != otp_role:
            flash("Invalid OTP. Please try again or request a new OTP.")
            return redirect(url_for('login_page', role=role))
        # Successful login.
        session['staff'] = {
            "id": staff_id,
            "name": staff_members[staff_id]["name"],
            "email": staff_members[staff_id]["email"],
            "role": staff_members[staff_id]["role"]
        }
        session.pop('otp', None)
        session.pop('otp_staff_id', None)
        session.pop('otp_role', None)
        return redirect(url_for('dashboard'))

    @app.route('/dashboard')
    def dashboard():
        staff = session.get('staff')
        if not staff:
            flash("Please log in first.")
            return redirect(url_for('home'))
        role = staff["role"]
        records = synthetic_records.get(role, [])
        return render_template_string(dashboard_template, staff=staff, records=records, roles=ROLES)

    # New route: When a user clicks "View", they are first prompted to enter the patient hash key.
    @app.route('/view_patient/<int:ehr_id>', methods=['GET'])
    def view_patient(ehr_id):
        staff = session.get('staff')
        if not staff:
            flash("Please log in first.")
            return redirect(url_for('home'))
        role = staff["role"]
        # Check if the record exists in the synthetic set.
        record = next((rec for rec in synthetic_records.get(role, []) if rec["ehr_id"] == ehr_id), None)
        if not record:
            flash("Record not found.")
            return redirect(url_for('dashboard'))
        # Evaluate access using the context-aware engine.
        key = policy_engine.evaluate_access(staff["role"], record["assigned_role"])
        if key is None:
            flash("Access denied.")
            return redirect(url_for('dashboard'))
        # Simulate sending the patient hash key to the user's email.
        logging.info(f"[Patient Hash] Sent patient hash for EHR {ehr_id} to {staff['email']}: {record['patient_hash']}")
        flash("A patient hash key has been sent to your registered email.")
        return render_template_string(patient_hash_template, ehr_id=ehr_id)

    # New route: Verify patient hash key and display record if correct.
    @app.route('/verify_patient_hash/<int:ehr_id>', methods=['POST'])
    def verify_patient_hash(ehr_id):
        staff = session.get('staff')
        if not staff:
            flash("Please log in first.")
            return redirect(url_for('home'))
        role = staff["role"]
        # Retrieve the record.
        record = next((rec for rec in synthetic_records.get(role, []) if rec["ehr_id"] == ehr_id), None)
        if not record:
            flash("Record not found.")
            return redirect(url_for('dashboard'))
        # Check the submitted patient hash.
        submitted_hash = request.form.get('patient_hash')
        if submitted_hash != record["patient_hash"]:
            flash("Incorrect Patient Hash Key. Please try again.")
            return redirect(url_for('view_patient', ehr_id=ehr_id))
        # Patient hash is correct. Now retrieve and decrypt the record.
        key = policy_engine.evaluate_access(staff["role"], record["assigned_role"])
        if key is None:
            flash("Access denied.")
            return redirect(url_for('dashboard'))
        enc_record = encrypted_records.get(role, {}).get(ehr_id)
        if not enc_record:
            flash("Encrypted record not found.")
            return redirect(url_for('dashboard'))
        try:
            decrypted_record = decrypt_record(enc_record, key)
        except Exception as e:
            logging.error("Decryption error: " + str(e))
            flash("Decryption failed.")
            return redirect(url_for('dashboard'))
        decrypted_record["ehr_id"] = ehr_id
        return render_template_string(record_template, record=decrypted_record)

    @app.route('/rotate_key', methods=['POST'])
    def rotate_key():
        staff = session.get('staff')
        if not staff or staff.get("role") != "admin":
            flash("Only admin users can rotate keys.")
            return redirect(url_for('dashboard'))
        role = request.form.get('role')
        if role in ROLES:
            key_manager.rotate_key(role)
            flash(f"Encryption key for role '{role}' has been rotated.")
        else:
            flash("Invalid role selected.")
        return redirect(url_for('dashboard'))

    @app.route('/logout')
    def logout():
        session.clear()
        return redirect(url_for('home'))

    return app

# -----------------------------------------------------------------------------
# Testing Environment using unittest and Flask's test client
# -----------------------------------------------------------------------------
class HospitalLoginTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.app.testing = True

    def test_home_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Select Your Role", response.data)

    def test_invalid_role_redirect(self):
        response = self.client.get('/login/invalidrole')
        self.assertEqual(response.status_code, 404)

    def test_otp_request_and_login_failure(self):
        response = self.client.post('/request_otp/doctor', data={"staff_id": "INVALID"}, follow_redirects=True)
        self.assertIn(b"Invalid Staff ID", response.data)
        response = self.client.post('/login/doctor', data={"staff_id": "DOC001", "otp": "000000"}, follow_redirects=True)
        self.assertIn(b"Invalid OTP", response.data)

    def test_successful_login_and_patient_hash_verification(self):
        with self.client as c:
            response = c.post('/request_otp/doctor', data={"staff_id": "DOC001"}, follow_redirects=True)
            self.assertIn(b"OTP has been sent", response.data)
            with c.session_transaction() as sess:
                otp = sess.get('otp')
            self.assertIsNotNone(otp)
            response = c.post('/login/doctor', data={"staff_id": "DOC001", "otp": otp}, follow_redirects=True)
            self.assertIn(b"Dashboard", response.data)
            # Assume we get a valid EHR id from the synthetic data.
            ehr_id = 1
            response = c.get(f'/view_patient/{ehr_id}', follow_redirects=True)
            self.assertIn(b"Additional Verification", response.data)
            # Retrieve the expected patient hash from the synthetic record.
            staff = staff_members["DOC001"]
            record = next((rec for rec in synthetic_records["doctor"] if rec["ehr_id"] == ehr_id), None)
            self.assertIsNotNone(record)
            patient_hash = record["patient_hash"]
            response = c.post(f'/verify_patient_hash/{ehr_id}', data={"patient_hash": patient_hash}, follow_redirects=True)
            self.assertIn(b"Record Details", response.data)

# -----------------------------------------------------------------------------
# Main Execution
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    if '--test' in sys.argv:
        unittest.main(argv=[sys.argv[0]])
    else:
        app = create_app()
        app.run(debug=True)

