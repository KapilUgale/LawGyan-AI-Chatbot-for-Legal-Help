"""
Legal Document Loader for Indian Legal Content
Loads and manages legal documents like IPC, Constitution, etc.
"""

import os
import pickle
from pathlib import Path
from typing import List, Dict, Tuple

class LegalDocument:
    """Represents a legal document with chapters and sections"""
    
    def __init__(self, name: str, filename: str, category: str):
        self.name = name
        self.filename = filename
        self.category = category  # 'ipc', 'constitution', 'crpc', etc.
        self.content = ""
        self.sections = {}  # {section_number: section_text}
    
    def load_from_file(self, filepath: str) -> bool:
        """Load document from file"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    self.content = f.read()
                print(f"✅ Loaded document: {self.name}")
                return True
            else:
                print(f"⚠️  File not found: {filepath}")
                return False
        except Exception as e:
            print(f"❌ Error loading {self.name}: {e}")
            return False
    
    def parse_sections(self) -> Dict[str, str]:
        """
        Parse document into sections
        Assumes format like: "Section 123: Title\nContent..."
        """
        sections = {}
        lines = self.content.split('\n')
        
        current_section = None
        current_content = []
        
        for line in lines:
            # Check if line starts a new section
            if 'Section' in line or 'Article' in line or 'Chapter' in line:
                # Save previous section
                if current_section:
                    sections[current_section] = '\n'.join(current_content)
                
                current_section = line.strip()
                current_content = []
            else:
                if current_section and line.strip():
                    current_content.append(line)
        
        # Save last section
        if current_section:
            sections[current_section] = '\n'.join(current_content)
        
        self.sections = sections
        return sections


class LegalDocumentLoader:
    """Loads multiple legal documents for RAG system"""
    
    def __init__(self, documents_dir: str = "legal_documents"):
        self.documents_dir = documents_dir
        self.documents: List[LegalDocument] = []
        self.all_content = ""
        
        # Create directory if not exists
        Path(documents_dir).mkdir(exist_ok=True)
    
    def add_document(self, name: str, filename: str, category: str) -> LegalDocument:
        """Add a legal document"""
        doc = LegalDocument(name, filename, category)
        filepath = os.path.join(self.documents_dir, filename)
        
        if doc.load_from_file(filepath):
            doc.parse_sections()
            self.documents.append(doc)
            self.all_content += f"\n\n### {name} ###\n{doc.content}"
        
        return doc
    
    def get_all_documents_text(self) -> str:
        """Get concatenated text of all documents"""
        return self.all_content
    
    def search_section(self, query: str) -> List[Tuple[str, str]]:
        """
        Search for relevant sections
        Returns list of (section_name, section_content)
        """
        results = []
        query_lower = query.lower()
        
        for doc in self.documents:
            for section_name, section_content in doc.sections.items():
                if query_lower in section_name.lower() or query_lower in section_content.lower():
                    results.append((section_name, section_content))
        
        return results
    
    def get_document_by_category(self, category: str) -> List[LegalDocument]:
        """Get all documents of a specific category"""
        return [doc for doc in self.documents if doc.category == category]
    
    def create_sample_ipc_file(self):
        """Create a sample IPC document for testing"""
        ipc_content = """
# Indian Penal Code (IPC) - Selected Sections

## Chapter I: General Provisions

### Section 1: Title, extent and commencement
This Code may be called the Indian Penal Code, and extends to the whole of India except the State of Jammu and Kashmir.

### Section 2: Punishment and confinement
Whoever, being legally bound by oath or legal obligation to state the truth, makes any statement which is false and which he knows or believes to be false or does not believe to be true, is said to give false evidence.

## Chapter III: General Exceptions

### Section 84: Act of a person who, at the time of doing it by reason of unsoundness of mind
Nothing is an offence which is committed by a person who, at the time of doing it, by reason of unsoundness of mind, is incapable of knowing either the nature of the act, or that he is doing what is either wrong or contrary to law.

### Section 86: Act of a person under twelve years of age
Nothing is an offence by reason of any harm which it may cause to a person above eighteen years of age, who has given his consent in writing to suffer that harm, or who has consented to take the risk of that harm.

## Chapter IXA: Theft and Related Offences

### Section 378: Theft
Whoever, intending to take dishonestly any movable property out of the possession of any person without that person's consent, moves that property in order to such taking, is said to commit theft.

### Section 379: Punishment for theft
Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine which may extend to five hundred rupees, or with both.

### Section 380: Theft in a dwelling house or building, etc
Whoever commits theft in any building which is a dwelling-house or the building appurtenant to or within the curtilage of a dwelling-house, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.

### Section 406: Criminal breach of trust
Whoever, being in any manner entrusted with property, or with any dominion over property, in his capacity of a public servant or in the way of his business as a banker, merchant, factor, broker, attorney or agent, commits criminal breach of trust in respect of that property, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.

### Section 420: Cheating and dishonestly inducing delivery of property
Whoever cheats and by means of the cheating dishonestly induces the person deceived to deliver any property to any person, or to make, alter or destroy the whole or any part of a valuable security, or anything which is signed or sealed, and which is capable of being converted into a valuable security, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.

## Chapter XVI: Of Offences Relating to Elections - Omitted

## Chapter XVII: Of Offences Relating to Coins and Seals

### Section 489A: Counterfeited coin
Whoever counterfeits, or knowingly makes, or knowingly uses or transports, or knowingly has in his custody or possession, any coin, intending that he or any other person shall use or employ, or shall offer, dispose of, or put off such coin as genuine, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine not exceeding one thousand rupees.

## Chapter XX: Of Offences Relating to Religion

### Section 295: Injuring or defiling place of worship with intent to insult the religion of any class
Whoever destroys, damages or defiles any place of worship, or any object held sacred by any class of persons with the intention of thereby insulting the religion of any class of persons, or knowing that any class of persons hold it sacred, shall be punished with imprisonment of either description for a term which may extend to two years, or with fine which may extend to five hundred rupees, or with both.

### Section 298: Uttering words, etc., with deliberate intent to wound the religious feelings of any person
Whoever, with the deliberate intention of wounding the religious feelings of any person, utters any word, makes any sound or gesture, or exhibits any object, intending or knowing that such word, sound, gesture or object will be heard or seen by that person, or leaves any word, sound, gesture or object with the intention that it shall be heard, seen or known by that person, shall be punished with simple imprisonment for a term which may extend to three months, or with fine which may extend to two hundred and fifty rupees, or with both.

## Chapter XXI: Of Offences Relating to Elections

### Section 171: Definitions
For the purposes of this Code, the following definitions shall apply in this Chapter:

(a) "candidate" means a person who, being qualified under any law for the time being in force or under any constitutional law, is duly nominated as a candidate, or who is deemed to be
"""
        
        ipc_path = os.path.join(self.documents_dir, "ipc.txt")
        try:
            with open(ipc_path, 'w', encoding='utf-8') as f:
                f.write(ipc_content)
            print(f"✅ Created sample IPC file: {ipc_path}")
        except Exception as e:
            print(f"❌ Error creating IPC file: {e}")
    
    def create_sample_constitution_file(self):
        """Create a sample Constitution document for testing"""
        constitution_content = """
# Constitution of India - Selected Articles

## Part I: The Union and its Territory

### Article 1: Name and territory of the Union
1. India, that is Bharat, shall be a Union of States.
2. The States and the territories thereof shall be as specified in the First Schedule.
3. The territory of India shall comprise:
   (a) the territories of the States;
   (b) the Union territories specified in the First Schedule; and
   (c) such other territories as may be acquired.

### Article 2: Admission or establishment of new States
Parliament may by law admit into the Union, or establish, new States on such terms and conditions as it thinks fit.

## Part III: Fundamental Rights

### Article 12: Definition
In this Part, unless the context otherwise requires, "the State" includes the Government and Parliament of India and the Government and the Legislature of each of the States and all local or other authorities within the territory of India or under the control of the Government of India.

### Article 13: Laws inconsistent with or in derogation of the fundamental rights to be void
1. All laws in force in the territory of India before the commencement of this Constitution, in so far as they are inconsistent with the provisions of this Part, shall, to the extent of such inconsistency, be void.
2. The State shall not make any law which takes away or abridges the rights conferred by this Part, and any law made in contravention of this clause shall, to the extent of the contravention, be void.

### Article 14: Equality before law
The State shall not deny to any person equality before the law or the equal protection of the laws within the territory of India.

### Article 15: Prohibition of discrimination on grounds of religion, race, caste, sex or place of birth
1. The State shall not discriminate against any citizen on grounds only of religion, race, caste, sex, place of birth or any of them.
2. No citizen shall, on grounds only of religion, race, caste, sex, place of birth or any of them, be subject to any disability, liability, restriction or condition with regard to:
   (a) access to shops, public restaurants, public entertainments; or
   (b) the use of wells, tanks, bathing ghats, roads and places of public resort maintained wholly or partly out of State funds or dedicated to the use of the general public.

### Article 16: Equality of opportunity in matters of public employment
1. There shall be equality of opportunity for all citizens in matters relating to employment or appointment to any office under the State.
2. No citizen shall, on grounds only of religion, race, caste, sex, descent, place of birth, residence or any of them, be ineligible for, or discriminated against in relation to, any employment or office under the State.

### Article 19: Protection of certain rights regarding freedom of speech, etc.
1. All citizens shall have the right
   (a) to freedom of speech and expression;
   (b) to assemble peaceably and without arms;
   (c) to form associations or unions;
   (d) to move freely throughout the territory of India;
   (e) to reside and settle in any part of the territory of India; and
   (f) to practice any profession, or to carry on any occupation, trade or business.

### Article 20: Protection in respect of conviction for offences
1. No person shall be convicted of any offence except for violation of a law in force at the time of the commission of the act charged as an offence, nor be subjected to a penalty greater than that which might have been inflicted under the law in force at the time of the commission of the offence.
2. No person shall be prosecuted and punished for the same offence more than once.
3. No person accused of any offence shall be compelled to be a witness against himself.

### Article 21: Protection of life and personal liberty
No person shall be deprived of his life or personal liberty except according to procedure established by law.

### Article 21A: Right to free and compulsory education
The State shall provide free and compulsory education to all children of the age of six to fourteen years in such manner as the State may, by law, determine.

### Article 25: Freedom of conscience and free profession, practice and propagation of religion
1. Subject to public order, morality and health and to the other provisions of this Part, all persons shall equally have the right to freedom of conscience and the right freely to profess, practise and propagate religion.
2. Nothing in this article shall affect the operation of any existing law or prevent the State from making any law
   (a) regulating or restricting any economic, political or other secular activity which may be associated with religious practice;
   (b) providing for social welfare and reform or the throwing open of Hindu religious institutions of a public character to all classes and sections of Hindus.

## Part IV: Directive Principles of State Policy

### Article 36: Definition
In this Part, unless the context otherwise requires, "the State" has the same meaning as in Part III.

### Article 37: Application of the principles contained in this Part
The provisions contained in this Part shall not be enforceable by any court, but the principles therein laid down are nevertheless fundamental in the governance of the country and it shall be the duty of the State to apply these principles in making laws.

### Article 38: State to secure a social order for the promotion of welfare of the people
1. The State shall strive to promote the welfare of the people by securing and protecting as effectively as it may a social order in which justice—social, economic and political—shall inform all the institutions of the national life.
2. The State shall, in particular, strive to minimize the inequalities in income, and endeavour to eliminate inequalities in status, facilities and opportunities, not only amongst individuals but also amongst groups of people residing in different areas or engaged in different vocations.

### Article 39: Certain principles of policy to be followed by the State
The State shall, in particular, direct its policy towards securing
(a) that the citizens, men and women equally, have the right to an adequate means of livelihood;
(b) that the ownership and control of the material resources of the community are so distributed as best to subserve the common good;
(c) that the operation of the economic system does not result in the concentration of wealth and means of production to the common detriment.
"""
        
        constitution_path = os.path.join(self.documents_dir, "constitution.txt")
        try:
            with open(constitution_path, 'w', encoding='utf-8') as f:
                f.write(constitution_content)
            print(f"✅ Created sample Constitution file: {constitution_path}")
        except Exception as e:
            print(f"❌ Error creating Constitution file: {e}")


def initialize_legal_documents() -> LegalDocumentLoader:
    """Initialize and load legal documents"""
    loader = LegalDocumentLoader("legal_documents")
    
    # Create sample files if they don't exist
    loader.create_sample_ipc_file()
    loader.create_sample_constitution_file()
    
    # Load documents
    loader.add_document("Indian Penal Code", "ipc.txt", "ipc")
    loader.add_document("Constitution of India", "constitution.txt", "constitution")
    
    return loader
