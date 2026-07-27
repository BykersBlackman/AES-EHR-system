import os
import graphviz

# ---------------------------------------------------------------------------
# Set up Graphviz executable path (update as needed for your system)
# ---------------------------------------------------------------------------
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin"

# Set the output directory for diagrams (adjust to your desired folder)
output_dir = r'C:\Users\Blackman\Diagrams'
os.makedirs(output_dir, exist_ok=True)

# Global style attributes for all diagrams
global_graph_attr = {
    'nodesep': '1.0',
    'ranksep': '1.2',
    'bgcolor': 'white'
}
global_node_attr = {
    'shape': 'box',
    'style': 'filled,rounded',
    'fillcolor': 'lightgreen',
    'fontname': 'Helvetica Bold',  # Bold font for emphasis
    'fontsize': '24',              # Larger font size for better readability
    'fontcolor': 'black',
    'fixedsize': 'false',          # Allow nodes to resize dynamically
    'width': '0.0',                # Minimum width (auto-adjusted)
    'height': '0.0'                # Minimum height (auto-adjusted)
}
global_edge_attr = {
    'fontname': 'Helvetica Bold',
    'fontsize': '20',
    'fontcolor': 'black'
}

# =============================================================================
# Diagram 1: System Architecture Overview (Chapter 3, Section 3.2)
# =============================================================================
def diagram1_system_architecture_overview():
    """
    This diagram illustrates the complete system architecture in a layered,
    top-to-bottom manner. It includes:
      - User Interface (Flask Web App)
      - Authentication Module (OTP & Patient Hash Key Verification)
      - Dashboard / Record Access
      - Context-Aware Policy Engine
      - Key Management System (AESKeyManager)
      - AES-GCM Encryption/Decryption Module
      - Data Layer (Synthetic EHR Records)
    """
    dot = graphviz.Digraph(comment='Diagram 1: System Architecture Overview', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='14,16!')
    
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('UI', 'User Interface\n(Flask Web App)')
    dot.node('Auth', 'Authentication Module\n(OTP & Patient Hash Key)')
    dot.node('Dash', 'Dashboard\n/ Record Access')
    dot.node('Policy', 'Context-Aware\nPolicy Engine')
    dot.node('KMS', 'Key Management\nSystem')
    dot.node('Enc', 'AES-GCM\nEncryption/Decryption')
    dot.node('Data', 'Data Layer\n(Synthetic EHR Records)')
    
    dot.edge('UI', 'Auth')
    dot.edge('Auth', 'Dash')
    dot.edge('Dash', 'Policy')
    dot.edge('Policy', 'KMS')
    dot.edge('KMS', 'Enc')
    dot.edge('Enc', 'Data')
    
    diagram_path = os.path.join(output_dir, 'diagram1_system_architecture_overview')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 2: Key Management Flow (Chapter 3, Section 3.4)
# =============================================================================
def diagram2_key_management_flow():
    """
    This diagram details the lifecycle of cryptographic key management.
    Flow:
      - System Initialization
      - Generate a role-specific key
      - Securely store the key with a timestamp
      - Check if key rotation is triggered:
          • If yes: generate a new key and replace the old key
          • If no: maintain the current key
    """
    dot = graphviz.Digraph(comment='Diagram 2: Key Management Flow', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='LR', size='16,8!')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('Start', 'System Initialization')
    dot.node('Gen', 'Generate Key for Role')
    dot.node('Store', 'Store Key in Secure Memory\n(with Timestamp)')
    dot.node('Check', 'Key Rotation Triggered?')
    dot.node('Yes', 'Yes: Generate New Key')
    dot.node('Replace', 'Replace Old Key')
    dot.node('No', 'No: Maintain Existing Key')
    
    dot.edge('Start', 'Gen')
    dot.edge('Gen', 'Store')
    dot.edge('Store', 'Check')
    dot.edge('Check', 'Yes', label='Yes')
    dot.edge('Yes', 'Replace')
    dot.edge('Check', 'No', label='No')
    
    diagram_path = os.path.join(output_dir, 'diagram2_key_management_flow')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 3: OTP Authentication Workflow (Chapter 3, Section 3.5)
# =============================================================================
def diagram3_otp_auth_workflow():
    """
    This diagram outlines the OTP-based authentication process:
      1. User requests an OTP.
      2. System generates a secure OTP (secrets.token_hex(3)) and stores it in the session.
      3. The OTP is (simulated) sent to the user.
      4. The user enters the OTP.
      5. The system verifies the OTP against the session.
      6. If the OTP matches, access is granted; otherwise, access is denied.
    """
    dot = graphviz.Digraph(comment='Diagram 3: OTP Authentication Workflow', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='16,18!')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('Req', 'User Requests OTP')
    dot.node('Gen', 'Generate OTP\n(secrets.token_hex(3))')
    dot.node('Store', 'Store OTP in Session')
    dot.node('Send', 'Simulate Sending OTP\n(via email/log)')
    dot.node('Enter', 'User Enters OTP')
    dot.node('Verify', 'Verify OTP\nAgainst Session')
    dot.node('Grant', 'Grant Access')
    dot.node('Deny', 'Deny Access')
    
    dot.edge('Req', 'Gen')
    dot.edge('Gen', 'Store')
    dot.edge('Store', 'Send')
    dot.edge('Send', 'Enter')
    dot.edge('Enter', 'Verify')
    dot.edge('Verify', 'Grant', label='Match')
    dot.edge('Verify', 'Deny', label='Mismatch')
    
    diagram_path = os.path.join(output_dir, 'diagram3_otp_auth_workflow')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 4: Patient Hash Key Verification Process (Chapter 3, Section 3.6)
# =============================================================================
def diagram4_patient_hash_verification():
    """
    This diagram shows the patient hash key verification process:
      - User clicks "View Record"
      - System sends (simulated) the unique patient hash key
      - User is prompted to enter the hash key
      - System verifies the hash key:
           • On a match: decrypts & displays the record
           • On a mismatch: prompts a retry.
    """
    dot = graphviz.Digraph(comment='Diagram 4: Patient Hash Key Verification Process', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='16,18!')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('Select', 'User Clicks "View Record"')
    dot.node('Send', 'System Sends\nPatient Hash Key (Simulated)')
    dot.node('Prompt', 'Display Hash Key\nInput Form')
    dot.node('Input', 'User Enters\nPatient Hash Key')
    dot.node('Check', 'Verify Patient\nHash Key')
    dot.node('Success', 'Match:\nDecrypt & Display Record')
    dot.node('Fail', 'Mismatch:\nPrompt Retry')
    
    dot.edge('Select', 'Send')
    dot.edge('Send', 'Prompt')
    dot.edge('Prompt', 'Input')
    dot.edge('Input', 'Check')
    dot.edge('Check', 'Success', label='Match')
    dot.edge('Check', 'Fail', label='Mismatch')
    
    diagram_path = os.path.join(output_dir, 'diagram4_patient_hash_verification')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 5: Context-Aware Policy Engine (Chapter 3, Section 3.7)
# =============================================================================
def diagram5_context_aware_policy_engine():
    """
    This diagram demonstrates how the context-aware policy engine enforces access control by:
      - Retrieving user attributes (role, department, grade)
      - Retrieving record attributes (assigned_role, department, min_grade)
      - Checking:
           • If the roles match
           • If the departments match
           • If the user's grade is >= record's min_grade
      - Granting access (return AES key) if all conditions are met; otherwise, denying access.
    """
    dot = graphviz.Digraph(comment='Diagram 5: Context-Aware Policy Engine', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='16,20!', nodesep='0.8', ranksep='1.2')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('UserAttr', 'Retrieve User Attributes\n(role, department, grade)')
    dot.node('RecAttr', 'Retrieve Record Attributes\n(assigned_role, department, min_grade)')
    dot.node('RoleCheck', 'Compare Roles')
    dot.node('DeptCheck', 'Compare Departments')
    dot.node('GradeCheck', 'Check Grade\n(>= min_grade)')
    dot.node('Grant', 'If Valid:\nReturn AES Key')
    dot.node('Deny', 'Else:\nDeny Access')
    
    dot.edge('UserAttr', 'RecAttr')
    dot.edge('RecAttr', 'RoleCheck')
    dot.edge('RoleCheck', 'DeptCheck', label='Match')
    dot.edge('RoleCheck', 'Deny', label='Mismatch')
    dot.edge('DeptCheck', 'GradeCheck', label='Match')
    dot.edge('DeptCheck', 'Deny', label='Mismatch')
    dot.edge('GradeCheck', 'Grant', label='Valid')
    dot.edge('GradeCheck', 'Deny', label='Invalid')
    
    diagram_path = os.path.join(output_dir, 'diagram5_context_aware_policy_engine')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 6: Synthetic Data Generation Process (Chapter 3, Section 3.8)
# =============================================================================
def diagram6_synthetic_data_generation():
    """
    This diagram outlines the process of generating synthetic EHR records:
      - Initialize the Faker library.
      - Generate random patient data (name, diagnosis, treatment, timestamp).
      - Assign unique IDs and additional fields (department, patient hash, min_grade).
      - Store the records in the synthetic data repository.
    """
    dot = graphviz.Digraph(comment='Diagram 6: Synthetic Data Generation Process', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='16,18!', nodesep='0.8', ranksep='1.0')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('Init', 'Initialize Faker Library')
    dot.node('GenData', 'Generate Random Patient Data\n(Name, Diagnosis, Treatment)')
    dot.node('AssignIDs', 'Assign Unique IDs\n(ehr_id, patient_id)')
    dot.node('Extra', 'Add Additional Fields\n(Department, Patient Hash, Min Grade)')
    dot.node('Store', 'Store Records\nin Data Repository')
    
    dot.edge('Init', 'GenData')
    dot.edge('GenData', 'AssignIDs')
    dot.edge('AssignIDs', 'Extra')
    dot.edge('Extra', 'Store')
    
    diagram_path = os.path.join(output_dir, 'diagram6_synthetic_data_generation')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 7: Overall System Architecture (Chapter 4, Section 4.1)
# =============================================================================
def diagram7_overall_system_architecture():
    """
    This high-level diagram integrates the entire system into one unified flow:
      - User Interface for role selection and login,
      - OTP authentication and patient hash verification,
      - Dashboard for record access,
      - Context-aware policy engine for access validation,
      - Key management for providing the AES key,
      - AES-GCM decryption of records,
      - and the Data Layer containing synthetic EHR records.
    """
    dot = graphviz.Digraph(comment='Diagram 7: Overall System Architecture', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='16,20!', nodesep='1.0', ranksep='1.2')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('UI', 'User Interface\n(Flask)')
    dot.node('OTP', 'OTP Authentication')
    dot.node('Hash', 'Patient Hash Verification')
    dot.node('Dash', 'Dashboard\n(Record Access)')
    dot.node('Policy', 'Context-Aware\nPolicy Engine')
    dot.node('KMS', 'Key Management\nSystem')
    dot.node('Enc', 'AES-GCM\nEncryption/Decryption')
    dot.node('Data', 'Synthetic EHR\nData Layer')
    
    dot.edge('UI', 'OTP', label='Request/Verify OTP')
    dot.edge('OTP', 'Hash', label='Trigger Hash Verification')
    dot.edge('Hash', 'Dash', label='Proceed to Dashboard')
    dot.edge('Dash', 'Policy', label='Select Record')
    dot.edge('Policy', 'KMS', label='Retrieve AES Key')
    dot.edge('KMS', 'Enc', label='Provide Key')
    dot.edge('Enc', 'Data', label='Decrypt Record')
    dot.edge('Data', 'Enc', label='Return Data', constraint='false')
    dot.edge('Enc', 'UI', label='Display Record Details')
    
    diagram_path = os.path.join(output_dir, 'diagram7_overall_system_architecture')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 8: Detailed Key Management Process (Chapter 4, Section 4.3)
# =============================================================================
def diagram8_detailed_key_management():
    """
    This diagram provides a detailed view of the key management lifecycle:
      - Define user role and call add_role_key(role).
      - Generate a secure 256-bit key and store it with a timestamp.
      - Check if key rotation is required.
      - If yes, generate a new key and replace the old key.
      - If no, maintain the current key.
    """
    dot = graphviz.Digraph(comment='Diagram 8: Detailed Key Management Process', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='LR', size='18,8!', nodesep='1.2', ranksep='1.0')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('Define', 'User Role Defined')
    dot.node('Call', 'Call add_role_key(role)')
    dot.node('Gen', 'Generate 256-bit Key')
    dot.node('Store', 'Store Key (with Timestamp)')
    dot.node('Check', 'Key Rotation Triggered?')
    dot.node('Rotate', 'Yes: Generate New Key')
    dot.node('Replace', 'Replace Old Key')
    dot.node('No', 'No: Maintain Existing Key')
    
    dot.edge('Define', 'Call')
    dot.edge('Call', 'Gen')
    dot.edge('Gen', 'Store')
    dot.edge('Store', 'Check')
    dot.edge('Check', 'Rotate', label='Yes')
    dot.edge('Rotate', 'Replace')
    dot.edge('Check', 'No', label='No', style='dotted')
    
    diagram_path = os.path.join(output_dir, 'diagram8_detailed_key_management')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 9: OTP Flow Chart (Chapter 4, Section 4.5)
# =============================================================================
def diagram9_otp_flow_chart():
    """
    This diagram provides a step-by-step view of the OTP process:
      - The user requests an OTP.
      - The system generates and stores the OTP.
      - The OTP is delivered (simulated) to the user.
      - The user submits the OTP.
      - The system verifies the OTP:
          • If correct, access is granted.
          • If incorrect, access is denied.
    """
    dot = graphviz.Digraph(comment='Diagram 9: OTP Flow Chart', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='18,16!', nodesep='1.0', ranksep='1.0')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('Req', 'User Requests OTP')
    dot.node('Gen', 'Generate OTP')
    dot.node('Store', 'Store OTP in Session')
    dot.node('Deliver', 'Deliver OTP\n(via email/log)')
    dot.node('Input', 'User Submits OTP')
    dot.node('Verify', 'Verify OTP')
    dot.node('Success', 'Grant Access')
    dot.node('Failure', 'Deny Access')
    
    dot.edge('Req', 'Gen')
    dot.edge('Gen', 'Store')
    dot.edge('Store', 'Deliver')
    dot.edge('Deliver', 'Input')
    dot.edge('Input', 'Verify')
    dot.edge('Verify', 'Success', label='Correct')
    dot.edge('Verify', 'Failure', label='Incorrect')
    
    diagram_path = os.path.join(output_dir, 'diagram9_otp_flow_chart')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 10: Patient Hash Verification Flow (Chapter 4, Section 4.5)
# =============================================================================
def diagram10_patient_hash_flow():
    """
    This diagram details the patient hash verification process:
      - When a user selects a record, the system sends the unique patient hash key (simulated).
      - The user is prompted to enter this key.
      - The system verifies the key:
          • If the key matches, the record is decrypted and displayed.
          • If not, the user is prompted to try again.
    """
    dot = graphviz.Digraph(comment='Diagram 10: Patient Hash Verification Flow', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='18,16!', nodesep='1.0', ranksep='1.0')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('View', 'User Clicks "View Record"')
    dot.node('Send', 'Send Patient Hash Key\n(Simulated)')
    dot.node('Prompt', 'Prompt for\nPatient Hash Key')
    dot.node('Input', 'User Inputs Hash Key')
    dot.node('Check', 'Verify Patient Hash Key')
    dot.node('Match', 'If Match:\nDecrypt & Display Record')
    dot.node('NoMatch', 'If Mismatch:\nPrompt Retry')
    
    dot.edge('View', 'Send')
    dot.edge('Send', 'Prompt')
    dot.edge('Prompt', 'Input')
    dot.edge('Input', 'Check')
    dot.edge('Check', 'Match', label='Match')
    dot.edge('Check', 'NoMatch', label='Mismatch')
    
    diagram_path = os.path.join(output_dir, 'diagram10_patient_hash_flow')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 11: Context-Aware Access Control Flow (Chapter 4, Section 4.6)
# =============================================================================
def diagram11_context_aware_access_flow():
    """
    This diagram demonstrates the multi-factor context-aware access control.
    The process:
      - Retrieve user attributes (role, department, grade)
      - Retrieve record attributes (assigned_role, department, min_grade)
      - Compare the attributes:
           • If the user’s role matches the record’s role,
           • and if the user’s department matches the record’s department,
           • and if the user’s grade >= record’s minimum grade,
      - Then, return the AES key to grant access; otherwise, deny access.
    """
    dot = graphviz.Digraph(comment='Diagram 11: Context-Aware Access Control Flow', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='18,20!', nodesep='1.0', ranksep='1.2')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('UserAttr', 'Retrieve User Attributes\n(role, department, grade)')
    dot.node('RecAttr', 'Retrieve Record Attributes\n(assigned_role, department, min_grade)')
    dot.node('RoleCheck', 'Compare Roles')
    dot.node('DeptCheck', 'Compare Departments')
    dot.node('GradeCheck', 'Check Grade\n(>= min_grade)')
    dot.node('Grant', 'If All Valid:\nReturn AES Key')
    dot.node('Deny', 'Else:\nDeny Access')
    
    dot.edge('UserAttr', 'RecAttr')
    dot.edge('RecAttr', 'RoleCheck')
    dot.edge('RoleCheck', 'DeptCheck', label='Match')
    dot.edge('RoleCheck', 'Deny', label='Mismatch')
    dot.edge('DeptCheck', 'GradeCheck', label='Match')
    dot.edge('DeptCheck', 'Deny', label='Mismatch')
    dot.edge('GradeCheck', 'Grant', label='Valid')
    dot.edge('GradeCheck', 'Deny', label='Invalid')
    
    diagram_path = os.path.join(output_dir, 'diagram11_context_aware_access_flow')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 12: User Interface Flow (Chapter 4, Section 4.7)
# =============================================================================
def diagram12_user_interface_flow():
    """
    This diagram maps the complete UI flow:
      - Starts at the Role Selection page.
      - Goes to a role-specific Login page (with OTP request/entry).
      - Upon successful login, the Dashboard displays synthetic EHR records.
      - The user selects a record to view, triggering a Patient Hash Key prompt.
      - A correct hash key leads to decryption and display of the record.
    """
    dot = graphviz.Digraph(comment='Diagram 12: User Interface Flow', format='png')
    dot.attr(**global_graph_attr)
    dot.attr(rankdir='TB', size='18,20!', nodesep='1.0', ranksep='1.2')
    dot.attr('node', **global_node_attr)
    dot.attr('edge', **global_edge_attr)
    
    dot.node('RoleSel', 'Role Selection Page')
    dot.node('Login', 'Role-Specific Login Page')
    dot.node('OTP', 'OTP Request/Entry')
    dot.node('Dash', 'Dashboard\n(EHR Records List)')
    dot.node('ViewReq', 'User Clicks "View Record"')
    dot.node('HashPrompt', 'Prompt: Enter\nPatient Hash Key')
    dot.node('Verify', 'Verify Patient\nHash Key')
    dot.node('Display', 'Display Decrypted\nRecord Details')
    
    dot.edge('RoleSel', 'Login')
    dot.edge('Login', 'OTP')
    dot.edge('OTP', 'Dash')
    dot.edge('Dash', 'ViewReq')
    dot.edge('ViewReq', 'HashPrompt')
    dot.edge('HashPrompt', 'Verify')
    dot.edge('Verify', 'Display', label='Correct', style='bold')
    dot.edge('Verify', 'HashPrompt', label='Incorrect', style='dotted')
    
    diagram_path = os.path.join(output_dir, 'diagram12_user_interface_flow')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Diagram 13: System Integration Sequence (Chapter 4, Section 4.8)
# =============================================================================
def diagram13_system_integration_sequence():
    """
    This sequence diagram represents the end-to-end integration of the system:
      - The User initiates login via the Flask interface.
      - The Authentication Module handles OTP verification.
      - The Patient Hash Engine processes secondary verification.
      - The Context-Aware Policy Engine validates the user's role, department, and grade.
      - The Key Management System supplies the AES key.
      - The Encryption Module decrypts the record.
      - The Data Layer returns the decrypted record for display.
    """
    dot = graphviz.Digraph(comment='Diagram 13: System Integration Sequence', format='png')
    
    # Adjust graph attributes for a taller and narrower layout
    dot.attr(rankdir='TB', size='10,20!', nodesep='1.2', ranksep='1.5')
    
    # Adjust node attributes for wider, circular nodes
    dot.attr('node', shape='ellipse', style='filled', fillcolor='lightgreen', 
             fontname='Helvetica Bold', fontsize='24', width='2.5', height='1.5')
    dot.attr('edge', fontname='Helvetica Bold', fontsize='20')

    # Define the nodes
    dot.node('User', 'User')
    dot.node('UI', 'Flask Interface')
    dot.node('Auth', 'Authentication Module\n(OTP)')
    dot.node('Hash', 'Patient Hash Engine')
    dot.node('Policy', 'Context-Aware\nPolicy Engine')
    dot.node('KMS', 'Key Management\nSystem')
    dot.node('Enc', 'AES-GCM\nEncryption/Decryption')
    dot.node('Data', 'Data Layer\n(EHR Records)')

    # Connect the nodes
    dot.edge('User', 'UI', label='Select Role / Login')
    dot.edge('UI', 'Auth', label='OTP Request/Verification')
    dot.edge('Auth', 'Hash', label='Trigger Patient Hash Verification')
    dot.edge('Hash', 'Policy', label='Pass Hash Validation')
    dot.edge('Policy', 'KMS', label='Retrieve AES Key')
    dot.edge('KMS', 'Enc', label='Provide Key')
    dot.edge('Enc', 'Data', label='Decrypt Record')
    dot.edge('Data', 'Enc', label='Return Decrypted Record', constraint='false')
    dot.edge('Enc', 'UI', label='Display Record Details')

    # Render the diagram
    diagram_path = os.path.join(output_dir, 'diagram13_system_integration_sequence')
    dot.render(diagram_path, cleanup=True)
    return f'{diagram_path}.png'

# =============================================================================
# Generate All Diagrams
# =============================================================================
def generate_all_diagrams():
    print("Generating Diagram 1...")
    print(diagram1_system_architecture_overview())
    print("Generating Diagram 2...")
    print(diagram2_key_management_flow())
    print("Generating Diagram 3...")
    print(diagram3_otp_auth_workflow())
    print("Generating Diagram 4...")
    print(diagram4_patient_hash_verification())
    print("Generating Diagram 5...")
    print(diagram5_context_aware_policy_engine())
    print("Generating Diagram 6...")
    print(diagram6_synthetic_data_generation())
    print("Generating Diagram 7...")
    print(diagram7_overall_system_architecture())
    print("Generating Diagram 8...")
    print(diagram8_detailed_key_management())
    print("Generating Diagram 9...")
    print(diagram9_otp_flow_chart())
    print("Generating Diagram 10...")
    print(diagram10_patient_hash_flow())
    print("Generating Diagram 11...")
    print(diagram11_context_aware_access_flow())
    print("Generating Diagram 12...")
    print(diagram12_user_interface_flow())
    print("Generating Diagram 13...")
    print(diagram13_system_integration_sequence())

if __name__ == '__main__':
    generate_all_diagrams()
