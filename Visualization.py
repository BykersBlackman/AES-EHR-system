import os
import graphviz

# Ensure the output directory exists
output_dir = 'C:/Users/Blackman/Diagrams'
os.makedirs(output_dir, exist_ok=True)

# =============================================================================
# Diagram 1: System Architecture Overview (Chapter 3, Section 3.2)
# =============================================================================
def diagram1_system_architecture_overview():
    dot = graphviz.Digraph(comment='Diagram 1: System Architecture Overview', format='png')
    dot.attr(rankdir='TB', size='8,10!', nodesep='0.6', ranksep='0.8')
    dot.node('UI', 'User Interface\n(Flask Web App)')
    dot.node('Auth', 'Authentication Module\n(OTP & Patient Hash Key)')
    dot.node('Dash', 'Dashboard\n/ Record Access')
    dot.node('Policy', 'Context-Aware\nPolicy Engine')
    dot.node('KMS', 'Key Management System\n(AESKeyManager)')
    dot.node('Enc', 'AES-GCM\nEncryption/Decryption Module')
    dot.node('Data', 'Data Layer\n(Synthetic EHR Records)')
    dot.edge('UI', 'Auth')
    dot.edge('Auth', 'Dash')
    dot.edge('Dash', 'Policy')
    dot.edge('Policy', 'KMS')
    dot.edge('KMS', 'Enc')
    dot.edge('Enc', 'Data')
    dot.render(f'{output_dir}/diagram1_system_architecture_overview', cleanup=True)

# =============================================================================
# Diagram 2: Key Management Flow (Chapter 3, Section 3.4)
# =============================================================================
def diagram2_key_management_flow():
    dot = graphviz.Digraph(comment='Diagram 2: Key Management Flow', format='png')
    dot.attr(rankdir='LR', size='10,4!', nodesep='1.0', ranksep='1.0')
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
    dot.render(f'{output_dir}/diagram2_key_management_flow', cleanup=True)

# =============================================================================
# Diagram 3: OTP Authentication Workflow (Chapter 3, Section 3.5)
# =============================================================================
def diagram3_otp_auth_workflow():
    """
    Diagram 3 maps the OTP authentication process:
      - The user requests an OTP.
      - The system generates a secure OTP using secrets.token_hex.
      - The OTP is stored in the session and (simulated) sent to the user.
      - The user then enters the OTP.
      - The system verifies the submitted OTP against the session value.
      - Successful verification grants access; failure leads to denial.
    This workflow reinforces the use of a two-factor mechanism.
    """
    dot = graphviz.Digraph(comment='Diagram 3: OTP Authentication Workflow', format='png')
    dot.attr(rankdir='TB', size='8,10!', nodesep='0.8', ranksep='1.0')
    
    # Nodes for the OTP process.
    dot.node('Req', 'User Requests OTP')
    dot.node('Gen', 'Generate OTP\n(secrets.token_hex(3))')
    dot.node('Store', 'Store OTP\nin Session')
    dot.node('Send', 'Simulate Sending OTP\n(via email/log)')
    dot.node('Enter', 'User Enters OTP')
    dot.node('Verify', 'Verify OTP Against\nSession Value')
    dot.node('Grant', 'Grant Access (on Match)')
    dot.node('Deny', 'Deny Access (on Mismatch)')
    
    # Edges showing the process flow.
    dot.edge('Req', 'Gen')
    dot.edge('Gen', 'Store')
    dot.edge('Store', 'Send')
    dot.edge('Send', 'Enter')
    dot.edge('Enter', 'Verify')
    dot.edge('Verify', 'Grant', label='Match')
    dot.edge('Verify', 'Deny', label='Mismatch')
    
    dot.render(f'{output_dir}/diagram3_otp_auth_workflow', cleanup=True)

# =============================================================================
# Diagram 4: Patient Hash Key Verification Process (Chapter 3, Section 3.6)
# =============================================================================
def diagram4_patient_hash_verification():
    """
    Diagram 4 illustrates the secondary verification layer:
      - Upon selecting a record, the system sends the unique patient hash key (simulated).
      - The user is prompted to enter this patient hash key.
      - The system compares the submitted key with the correct patient hash.
      - A match results in record decryption and display; a mismatch prompts an error and retry.
    This diagram emphasizes the additional layer that secures EHR access.
    """
    dot = graphviz.Digraph(comment='Diagram 4: Patient Hash Key Verification Process', format='png')
    dot.attr(rankdir='TB', size='8,10!', nodesep='0.8', ranksep='1.0')
    
    # Define nodes.
    dot.node('Select', 'User Clicks "View Record"')
    dot.node('SendHash', 'System Sends Patient\nHash Key (Simulated)')
    dot.node('Prompt', 'Display Input Form\nfor Patient Hash')
    dot.node('Input', 'User Enters Patient Hash Key')
    dot.node('Check', 'Verify Patient Hash Key')
    dot.node('Success', 'If Match, Decrypt & Display\nRecord')
    dot.node('Fail', 'If Mismatch, Prompt Retry')
    
    # Define edges.
    dot.edge('Select', 'SendHash')
    dot.edge('SendHash', 'Prompt')
    dot.edge('Prompt', 'Input')
    dot.edge('Input', 'Check')
    dot.edge('Check', 'Success', label='Match')
    dot.edge('Check', 'Fail', label='Mismatch')
    
    dot.render(f'{output_dir}/diagram4_patient_hash_verification', cleanup=True)

# =============================================================================
# Diagram 5: Context-Aware Policy Engine (Chapter 3, Section 3.7)
# =============================================================================
def diagram5_context_aware_policy_engine():
    """
    Diagram 5 illustrates the decision-making process in the context-aware policy engine:
      - The engine retrieves the user’s attributes (role, department, grade).
      - It retrieves the corresponding attributes from the EHR record.
      - It checks:
          • If the user’s role matches the record’s assigned role.
          • If the user’s department matches the record’s department.
          • If the user’s grade is greater than or equal to the record’s min_grade.
      - If all conditions are met, the engine returns the decryption key; otherwise, access is denied.
    This flowchart demonstrates the multi-factor contextual validations.
    """
    dot = graphviz.Digraph(comment='Diagram 5: Context-Aware Policy Engine', format='png')
    dot.attr(rankdir='TB', size='8,11!', nodesep='0.7', ranksep='1.0')
    
    dot.node('UserAttr', 'Retrieve User Attributes\n(role, department, grade)')
    dot.node('RecordAttr', 'Retrieve Record Attributes\n(assigned_role, department, min_grade)')
    dot.node('RoleCheck', 'Check: Role Match?')
    dot.node('DeptCheck', 'Check: Department Match?')
    dot.node('GradeCheck', 'Check: Grade >= Min_Grade?')
    dot.node('Grant', 'If Yes, Return\nDecryption Key')
    dot.node('Deny', 'Otherwise, Deny Access')
    
    dot.edge('UserAttr', 'RecordAttr')
    dot.edge('RecordAttr', 'RoleCheck')
    dot.edge('RoleCheck', 'DeptCheck', label='Match')
    dot.edge('RoleCheck', 'Deny', label='Mismatch')
    dot.edge('DeptCheck', 'GradeCheck', label='Match')
    dot.edge('DeptCheck', 'Deny', label='Mismatch')
    dot.edge('GradeCheck', 'Grant', label='Satisfied')
    dot.edge('GradeCheck', 'Deny', label='Not Satisfied')
    
    dot.render(f'{output_dir}/diagram5_context_aware_policy_engine', cleanup=True)

# =============================================================================
# Diagram 6: Synthetic Data Generation Process (Chapter 3, Section 3.8)
# =============================================================================
def diagram6_synthetic_data_generation():
    """
    Diagram 6 details the synthetic data generation process:
      - Initialize the Faker library.
      - Generate random patient data (name, diagnosis, treatment, timestamp).
      - Assign unique identifiers (ehr_id, patient_id) and additional fields:
            • Department (randomly assigned for doctor/nurse records)
            • Unique patient hash
            • Minimum required grade for record access.
      - Store the generated records in the synthetic data repository.
    This diagram shows how realistic test data is created while maintaining patient anonymity.
    """
    dot = graphviz.Digraph(comment='Diagram 6: Synthetic Data Generation Process', format='png')
    dot.attr(rankdir='TB', size='8,10!', nodesep='0.8', ranksep='1.0')
    
    dot.node('Init', 'Initialize Faker Library')
    dot.node('GenData', 'Generate Random Patient Data\n(Name, Diagnosis, Treatment)')
    dot.node('AssignIDs', 'Assign Unique IDs\n(ehr_id, patient_id)')
    dot.node('AddFields', 'Add Additional Fields\n(Department, Patient Hash, Min Grade)')
    dot.node('Store', 'Store Records\nin Data Repository')
    
    dot.edge('Init', 'GenData')
    dot.edge('GenData', 'AssignIDs')
    dot.edge('AssignIDs', 'AddFields')
    dot.edge('AddFields', 'Store')
    
    dot.render(f'{output_dir}/diagram6_synthetic_data_generation', cleanup=True)

# =============================================================================
# Generate All Diagrams
# =============================================================================
def generate_all_diagrams():
    diagram1_system_architecture_overview()
    diagram2_key_management_flow()
    diagram3_otp_auth_workflow()
    diagram4_patient_hash_verification()
    diagram5_context_aware_policy_engine()
    diagram6_synthetic_data_generation()

if __name__ == '__main__':
    generate_all_diagrams()
