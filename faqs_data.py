FAQS = [
    {
        "id": 1,
        "question": "What is the difference between IPC and CrPC?",
        "category": "Criminal Law",
        "answer": "IPC (Indian Penal Code) defines criminal offenses and their punishments. CrPC (Criminal Procedure Code) defines the procedure for investigation, arrest, and trial. Simply put, IPC says what is crime, CrPC says how to handle it."
    },
    {
        "id": 2,
        "question": "What are my rights as a tenant in India?",
        "category": "Property Law",
        "answer": "Tenants have the right to: peaceful enjoyment of premises, protection against unlawful eviction, notice period (usually 1-3 months), fair rent, and timely repairs by the landlord as per the state's Tenancy Act."
    },
    {
        "id": 3,
        "question": "What is bail and how is it different from bond?",
        "category": "Criminal Law",
        "answer": "Bail is a release from custody with conditions. Bond is a financial security to ensure the accused appears in court. Bail is more lenient, bond requires money to be deposited or surety to be provided."
    },
    {
        "id": 4,
        "question": "What are the grounds for divorce in India?",
        "category": "Family Law",
        "answer": "Grounds include: adultery, cruelty, desertion (2+ years), imprisonment (7+ years), mental disorder, diseases, conversion to another religion, and mutual consent (separation for 6 months before filing)."
    },
    {
        "id": 5,
        "question": "What is the procedure for filing an FIR?",
        "category": "Criminal Law",
        "answer": "FIR is filed at the police station where the crime occurred. You can file it verbally or in writing by providing details about the crime. The police will register it and provide a copy. You can file it yourself or through a lawyer."
    },
    {
        "id": 6,
        "question": "What is consumer protection and how do I file a complaint?",
        "category": "Consumer Law",
        "answer": "Consumer Protection covers unfair trading practices, faulty products, and inadequate services. File complaints online at consumernet.nic.in or approach your nearest District Consumer Commission with proof of purchase and evidence of defect."
    },
    {
        "id": 7,
        "question": "What are my rights as an employee in India?",
        "category": "Labor Law",
        "answer": "Employees have rights to: minimum wages, reasonable working hours, safe workplace, health benefits, annual leave, maternity/paternity leave, protection against discrimination, and fair termination procedures under the Labor Code."
    },
    {
        "id": 8,
        "question": "What is the process for property registration in India?",
        "category": "Property Law",
        "answer": "Property registration includes: signing of deed, stamp duty payment, registration at Sub-Registrar office, verification of ownership, and obtaining registration certificate. It provides legal proof of ownership and prevents future disputes."
    },
    {
        "id": 9,
        "question": "What happens if I receive a legal notice?",
        "category": "General Law",
        "answer": "A legal notice is a warning before taking legal action. You should: acknowledge receipt immediately, consult a lawyer, prepare a reply, and respond within the specified time period to avoid default judgment."
    },
    {
        "id": 10,
        "question": "What is the difference between a will and a deed?",
        "category": "Property Law",
        "answer": "A will transfers property after death and can be changed anytime. A deed transfers property during lifetime and is permanent. A will requires witnessing and is probated, while a deed needs registration and is immediately effective."
    },
    {
        "id": 11,
        "question": "What is intellectual property and how is it protected?",
        "category": "Intellectual Property",
        "answer": "Intellectual Property includes patents, copyrights, trademarks, and designs. It's protected through registration, duration limits, and legal action against infringement. Rights vary by country and type of IP."
    }
]

def get_all_faqs():
    """Get all FAQs"""
    return FAQS

def search_faqs(query):
    """Search FAQs by question or category"""
    query = query.lower()
    results = []
    for faq in FAQS:
        if query in faq['question'].lower() or query in faq['category'].lower() or query in faq['answer'].lower():
            results.append(faq)
    return results

def get_faq_by_id(faq_id):
    """Get specific FAQ by ID"""
    for faq in FAQS:
        if faq['id'] == faq_id:
            return faq
    return None

def get_faqs_by_category(category):
    """Get FAQs by category"""
    return [faq for faq in FAQS if faq['category'].lower() == category.lower()]

def get_categories():
    """Get all FAQ categories"""
    categories = list(set(faq['category'] for faq in FAQS))
    return sorted(categories)
