"""
Additional Features Module for LawGyan AI
Includes document processing, case search, legal templates, etc.
"""

import os
import json
from datetime import datetime

try:
    import PyPDF2
except ImportError:
    print("Warning: PyPDF2 not installed. PDF processing will not work.")
    print("Install with: pip install PyPDF2")

try:
    from docx import Document
except ImportError:
    print("Warning: python-docx not installed. DOCX processing will not work.")
    print("Install with: pip install python-docx")

class DocumentProcessor:
    """Process and analyze legal documents"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.txt', '.docx']
    
    def extract_text(self, file_path):
        """Extract text from documents"""
        try:
            import PyPDF2
            
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.pdf':
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text()
                    return text
            elif file_ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            else:
                return "Unsupported file format. Please use PDF, TXT, or DOCX."
        except Exception as e:
            return f"Error processing document: {str(e)}"
    
    def summarize_document(self, text, max_words=150):
        """Generate summary of document text"""
        sentences = text.split('.')
        words = text.split()
        
        if len(words) > max_words:
            # Simple extractive summarization
            return '. '.join(sentences[:3]) + '...'
        return text


class CaseLawSearch:
    """Search and retrieve case law information"""
    
    def __init__(self):
        self.cases_database = self._load_cases()
    
    def _load_cases(self):
        """Load case law database"""
        return {
            'landmark_cases': [
                {
                    'name': 'Maneka Gandhi v. Union of India',
                    'year': 1978,
                    'category': 'Constitutional Law',
                    'subject': 'Right to Personal Liberty',
                    'principle': 'Expanded interpretation of right to life and liberty'
                },
                {
                    'name': 'Kesavananda Bharati v. State of Kerala',
                    'year': 1973,
                    'category': 'Constitutional Law',
                    'subject': 'Basic Structure Doctrine',
                    'principle': 'Parliament cannot alter basic structure of Constitution'
                },
                {
                    'name': 'AIR 1978 SC 597',
                    'year': 1978,
                    'category': 'Criminal Law',
                    'subject': 'IPC Section 377',
                    'principle': 'Judicial precedent on criminal matters'
                }
            ],
            'important_judgments': [
                {'name': 'Bhasin v. Hrithik Roshan', 'year': 2015, 'type': 'Defamation'},
                {'name': 'Aadhaar Case', 'year': 2018, 'type': 'Right to Privacy'},
                {'name': 'Triple Talaq Case', 'year': 2017, 'type': 'Family Law'}
            ]
        }
    
    def search_by_name(self, case_name):
        """Search case by name"""
        for case in self.cases_database['landmark_cases']:
            if case_name.lower() in case['name'].lower():
                return case
        return None
    
    def search_by_subject(self, subject):
        """Search cases by subject"""
        results = []
        for case in self.cases_database['landmark_cases']:
            if subject.lower() in case['subject'].lower():
                results.append(case)
        return results
    
    def get_all_cases(self):
        """Get all available cases"""
        return self.cases_database


class LegalTemplateGenerator:
    """Generate common legal documents and templates"""
    
    def __init__(self):
        self.templates = self._load_templates()
    
    def _load_templates(self):
        """Load legal document templates"""
        return {
            'complaint': '''COMPLAINT LETTER

[sender_name]
[sender_address]
Date: [date]

To,
[receiver_name]
[receiver_address]

Subject: Complaint regarding [subject]

Dear [receiver_name],

I am writing to lodge a formal complaint regarding the following matter.

DETAILS OF COMPLAINT:

Issue: [issue_description]

Required Action: [required_action]

I request you to take immediate action on this matter and provide me with necessary relief.

Yours faithfully,

[sender_name]
''',
            'agreement': '''AGREEMENT

This Agreement is made on [date]

BETWEEN:

[party_1_name], hereinafter referred to as "First Party"

AND

[party_2_name], hereinafter referred to as "Second Party"

WHEREAS: This agreement is entered into between the above parties;

NOW IT IS HEREBY AGREED AS FOLLOWS:

1. SUBJECT MATTER:
Subject of Agreement: [agreement_subject]

2. DURATION:
Duration: [duration]

3. TERMS AND CONDITIONS:
The parties hereby agree to the terms and conditions as mentioned above.

4. CONSIDERATION:
Both parties acknowledge that they have received valuable consideration for this agreement.

5. GOVERNING LAW:
This agreement shall be governed by the laws of India.

IN WITNESS WHEREOF, the parties have executed this agreement on the date mentioned above.

First Party: [party_1_name]
Signature: _________________

Second Party: [party_2_name]
Signature: _________________
''',
            'notice': '''LEGAL NOTICE

[your_name]
[your_address]
Date: [date]

To,
[recipient_name]
[recipient_address]

LEGAL NOTICE

Dear [recipient_name],

TAKE NOTICE that [issue].

You are hereby given notice to [required_action] within [time_period] days from the date of this notice.

In case you fail to comply with this notice, we shall pursue all legal remedies available under law without any further notice.

Yours faithfully,

[your_name]
Signature: _________________
''',
            'petition': '''PETITION TO THE COURT

IN THE [court_name]

PETITION NO.: [petition_number]

PETITIONER: [petitioner_name]

V/S

RESPONDENT: [respondent_name]

In the matter of: [petition_subject]

Respectfully submitted:

1. BACKGROUND:
That the petitioner [petitioner_background].

2. GROUNDS FOR PETITION:
[petition_grounds]

3. FACTS OF THE CASE:
[case_facts]

4. PRAYERS:
The petitioner humbly prays for the following relief:

[relief_sought]

Wherefore, the petitioner requests this Hon'ble Court to grant the relief as prayed above.

Yours faithfully,

[petitioner_name]
Through Counsel: [advocate_name]
Date: [date]
''',
            'affidavit': '''AFFIDAVIT

I, [affiant_name], son/daughter of [father_name], resident of [affiant_address], do hereby solemnly affirm and declare as follows:

1. That I am the applicant in the above matter and I am competent to make this affidavit.

2. The facts and circumstances of the case are as follows:

[affidavit_details]

3. I further submit that [additional_facts].

4. I am aware of the consequences of making false statements in this affidavit.

Wherefore, I solemnly affirm that the contents of this affidavit are true and correct to the best of my knowledge and belief.

Signed this [day] day of [month], [year].

Signature: _________________
Name: [affiant_name]

Verification:
Verified at [place] on [date].
''',
            'power_of_attorney': '''POWER OF ATTORNEY

KNOW ALL MEN BY THESE PRESENTS

That I, [principal_name], residing at [principal_address], being of sound mind and body, do hereby nominate, constitute, and appoint [attorney_name], residing at [attorney_address], to be my true and lawful attorney-in-fact.

POWERS GRANTED:

I hereby give and grant unto my said attorney full power and authority to do and perform all and every act, deed, and thing whatsoever in and about [scope_of_authority], as fully and effectually as I might or could do if personally present.

This power of attorney shall be valid for a period of [duration] from the date hereof.

IN WITNESS WHEREOF, I have hereunto set my hand on this [day] day of [month], [year].

Principal: [principal_name]
Signature: _________________

Attorney: [attorney_name]
Signature: _________________

Witness: [witness_name]
Signature: _________________
''',
            'lease_agreement': '''LEASE AGREEMENT

This Lease Agreement is made on [date]

BETWEEN:

[landlord_name], residing at [landlord_address], hereinafter called "Landlord"

AND

[tenant_name], residing at [tenant_address], hereinafter called "Tenant"

WHEREAS: The Landlord owns the property described below and desires to lease it to the Tenant;

NOW IT IS HEREBY AGREED AS FOLLOWS:

1. PROPERTY DETAILS:
Property Address: [property_address]
Property Type: [property_type]

2. LEASE PERIOD:
Commencement Date: [lease_start_date]
Duration: [lease_duration]
Termination Date: [lease_end_date]

3. RENT AND DEPOSIT:
Monthly Rent: [monthly_rent]
Security Deposit: [security_deposit]
Rent Due: [rent_due_date]

4. TERMS AND CONDITIONS:
[lease_terms]

5. MAINTENANCE RESPONSIBILITIES:
[maintenance_terms]

IN WITNESS WHEREOF, the parties have executed this agreement on the date mentioned above.

Landlord: [landlord_name]
Signature: _________________

Tenant: [tenant_name]
Signature: _________________
''',
            'settlement': '''SETTLEMENT AGREEMENT

This Settlement Agreement is executed on [date]

BETWEEN:

[party_a_name], hereinafter referred to as "Party A"

AND

[party_b_name], hereinafter referred to as "Party B"

RECITAL:

WHEREAS, the above parties were involved in a dispute regarding [dispute_subject], and

WHEREAS, both parties desire to settle the dispute amicably;

NOW IT IS HEREBY AGREED AS FOLLOWS:

1. SETTLEMENT TERMS:
The parties hereby agree to the following settlement terms:

[settlement_terms]

2. PAYMENT:
Party A agrees to pay Party B the sum of [settlement_amount] on or before [payment_date].

3. DISCHARGE:
Upon payment, both parties release and discharge each other from all claims and liabilities.

4. CONFIDENTIALITY:
Both parties agree to maintain confidentiality regarding this settlement.

IN WITNESS WHEREOF, the parties have executed this agreement.

Party A: [party_a_name]
Signature: _________________

Party B: [party_b_name]
Signature: _________________
''',
            'noc': '''NO OBJECTION CERTIFICATE (NOC)

Date: [date]

To Whom It May Concern,

This is to certify that [certificate_issuer_name] residing at [issuer_address] has no objection to [noc_subject].

It is hereby certified that [certificate_details].

The beneficiary [beneficiary_name] is free to [permission_granted].

This certificate is valid from [start_date] to [end_date].

Issued at [issued_at] on [date].

Signature: _________________
Name: [certificate_issuer_name]
Designation: [issuer_designation]
Contact: [issuer_contact]
'''
        }
    
    def generate_template(self, template_type, **kwargs):
        """Generate a legal document template"""
        if template_type in self.templates:
            template = self.templates[template_type]
            # Replace placeholders with actual values
            for key, value in kwargs.items():
                # Replace [field_name] with the value
                template = template.replace(f'[{key}]', str(value))
            return template
        return f"Template '{template_type}' not found."
    
    def get_available_templates(self):
        """Get list of available templates"""
        return list(self.templates.keys())


class QuickReference:
    """Provide quick legal references and act sections"""
    
    def __init__(self):
        self.references = self._load_references()
    
    def _load_references(self):
        """Load legal references"""
        return {
            'ipc': {
                'title': 'Indian Penal Code',
                'sections': {
                    '300': 'Murder - Punishment: Death or life imprisonment',
                    '304': 'Causing death by negligence',
                    '376': 'Rape - Punishment: Imprisonment, fine',
                    '494': 'Bigamy - Punishment: Imprisonment up to 7 years',
                    '509': 'Word, gesture or act intended to insult modesty'
                }
            },
            'cpc': {
                'title': 'Civil Procedure Code',
                'sections': {
                    '2': 'Definitions',
                    '8': 'Jurisdiction',
                    '65': 'Suit to be instituted where defendant resides',
                    '100': 'Date of hearing'
                }
            },
            'crpc': {
                'title': 'Criminal Procedure Code',
                'sections': {
                    '41': 'When police can arrest without warrant',
                    '67': 'Bail in case of non-bailable offences',
                    '161': 'Examination of witnesses by police'
                }
            },
            'constitution': {
                'title': 'Indian Constitution',
                'articles': {
                    '12': 'Definition of State',
                    '14': 'Equality before law',
                    '15': 'Prohibition of discrimination',
                    '21': 'Right to life and liberty',
                    '32': 'Right to constitutional remedies'
                }
            }
        }
    
    def get_section_details(self, act, section):
        """Get details of a specific section"""
        if act.lower() in self.references:
            ref = self.references[act.lower()]
            sections = ref.get('sections', {}) or ref.get('articles', {})
            return sections.get(str(section), f"Section {section} not found.")
        return f"Act {act} not found in database."
    
    def search_reference(self, query):
        """Search for references matching query"""
        results = []
        query = query.lower()
        for act, data in self.references.items():
            for key, value in data.get('sections', {}).items():
                if query in value.lower() or query in key:
                    results.append({
                        'act': act.upper(),
                        'section': key,
                        'detail': value
                    })
        return results


# Initialize feature modules
doc_processor = DocumentProcessor()
case_search = CaseLawSearch()
template_gen = LegalTemplateGenerator()
quick_ref = QuickReference()
