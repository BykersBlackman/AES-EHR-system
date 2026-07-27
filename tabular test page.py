from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

# Create a new Word Document
doc = Document()

# Set a title for the document
doc.add_heading('Appendix C.3: Test Case Descriptions', level=1)

# Add a brief introduction
doc.add_paragraph(
    "This appendix provides a detailed description of each test scenario used in the evaluation of the secure hospital "
    "login system. Each test case is presented with a scenario description, a summary of the testing procedures, the "
    "expected outcome, and the observed results."
)

# Define the table columns
columns = ["Test Case ID", "Scenario Description", "Procedure Summary", "Expected Outcome", "Observed Outcome"]

# Define the test case data in a list of dictionaries:
test_cases = [
    {
        "Test Case ID": "TC1",
        "Scenario Description": "Home Page Accessibility",
        "Procedure Summary": ("Send a GET request to the home page ('/'). Verify the response status and check for the text "
                              "\"Select Your Role to Login\"."),
        "Expected Outcome": ("The home page loads successfully (HTTP 200) and the role selection interface is visible with "
                             "the appropriate text and dropdown options."),
        "Observed Outcome": ("The home page loaded with a 200 OK response, and the text 'Select Your Role to Login' was confirmed "
                             "along with the role selection interface.")
    },
    {
        "Test Case ID": "TC2",
        "Scenario Description": "Invalid Role Redirect",
        "Procedure Summary": ("Send a GET request to '/login/invalidrole'."),
        "Expected Outcome": ("The system should return a 404 error status code, preventing further processing."),
        "Observed Outcome": ("The system returned a 404 error, confirming that invalid roles are handled correctly.")
    },
    {
        "Test Case ID": "TC3",
        "Scenario Description": "OTP Request Failure (Invalid Staff ID)",
        "Procedure Summary": ("Submit a POST request to '/request_otp/doctor' with an invalid staff ID (e.g., 'INVALID')."),
        "Expected Outcome": ("The system flashes a message indicating 'Invalid Staff ID for role 'doctor'' and redirects "
                             "to the login page."),
        "Observed Outcome": ("The flash message appeared as expected, and no OTP was generated for the invalid staff ID.")
    },
    {
        "Test Case ID": "TC4",
        "Scenario Description": "OTP Request and Login Failure",
        "Procedure Summary": ("1. Request an OTP using a valid staff ID (e.g., 'DOC001').\n"
                              "2. Retrieve the OTP from the session.\n"
                              "3. Submit a login request via '/login/doctor' with the correct staff ID but an incorrect OTP (e.g., '000000')."),
        "Expected Outcome": ("The user should not be authenticated; a flash message indicates 'Invalid OTP. Please try again or request a new OTP.'"),
        "Observed Outcome": ("The system rejected the login attempt and displayed the appropriate error message.")
    },
    {
        "Test Case ID": "TC5",
        "Scenario Description": "Successful Login and Patient Hash Verification",
        "Procedure Summary": ("1. Request an OTP with a valid staff ID ('DOC001') and retrieve it from the session.\n"
                              "2. Submit the correct OTP to '/login/doctor'.\n"
                              "3. Select a valid EHR record from the dashboard and retrieve it via '/view_patient/<ehr_id>'.\n"
                              "4. Retrieve and submit the correct patient hash key using '/verify_patient_hash/<ehr_id>'."),
        "Expected Outcome": ("The user should be successfully authenticated, the dashboard displays the records, and upon correct patient hash key entry, the decrypted record details are displayed."),
        "Observed Outcome": ("The complete flow was executed successfully, and the decrypted record was accurately displayed.")
    },
    {
        "Test Case ID": "TC6",
        "Scenario Description": "Encryption/Decryption Performance",
        "Procedure Summary": ("For a selected EHR record from 'doctor', run 1,000 iterations of encryption and decryption, "
                              "measuring each operation's time using time.perf_counter()."),
        "Expected Outcome": ("Average encryption time should be around 3–4 milliseconds and decryption times similar or slightly lower."),
        "Observed Outcome": ("The observed processing times were within the expected range, confirming the efficiency of AES-GCM.")
    },
    {
        "Test Case ID": "TC7",
        "Scenario Description": "Scalability Testing",
        "Procedure Summary": ("Generate synthetic EHR datasets for 'doctor' with sizes ranging from 100 to 2000 records and, for each size, "
                              "measure the average encryption time per record over multiple trials."),
        "Expected Outcome": ("A linear or near-linear increase in average encryption time is expected as the dataset size increases."),
        "Observed Outcome": ("The results demonstrated a moderate linear increase in average encryption time, indicating efficient scalability.")
    },
    {
        "Test Case ID": "TC8",
        "Scenario Description": "Brute Force OTP Simulation",
        "Procedure Summary": ("Simulate a brute force attack by generating a fixed number of random OTPs (using secrets.token_hex(3)) over a set time "
                              "and tracking the cumulative attempt count."),
        "Expected Outcome": ("A linear growth curve is expected, demonstrating that while many attempts can accumulate, the short OTP lifespan "
                             "and session clearance make successful attacks impractical."),
        "Observed Outcome": ("The simulation produced a linear growth curve, confirming that OTP attempts accumulate quickly under unrestrained conditions.")
    },
    {
        "Test Case ID": "TC9",
        "Scenario Description": "Usability Flow Duration",
        "Procedure Summary": ("Simulate an end-to-end flow using Flask’s test client, measuring the total duration (from OTP request to record access) over 50 trials."),
        "Expected Outcome": ("The average flow duration should be under one second—ideally around 750–800 milliseconds—with low variability."),
        "Observed Outcome": ("The average duration was approximately 750 milliseconds, with consistent timings across trials.")
    }
]

# Create a table in the Word document with the appropriate number of rows and columns
table = doc.add_table(rows=1, cols=len(columns))
table.style = 'Table Grid'

# Create the header row.
hdr_cells = table.rows[0].cells
for idx, col in enumerate(columns):
    hdr_cells[idx].text = col
    # Bold the header text.
    for paragraph in hdr_cells[idx].paragraphs:
        for run in paragraph.runs:
            run.font.bold = True
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

# Populate the table with test case data.
for test_case in test_cases:
    row_cells = table.add_row().cells
    row_cells[0].text = test_case["Test Case ID"]
    row_cells[1].text = test_case["Scenario Description"]
    row_cells[2].text = test_case["Procedure Summary"]
    row_cells[3].text = test_case["Expected Outcome"]
    row_cells[4].text = test_case["Observed Outcome"]

# Optionally, add some spacing after the table.
doc.add_paragraph("\n")

# Save the document
doc.save("Appendix_C3_Test_Case_Descriptions.docx")

print("Appendix_C3_Test_Case_Descriptions.docx has been generated successfully.")
