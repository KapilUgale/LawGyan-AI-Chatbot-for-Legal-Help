async function sendMessage() {
    let input = document.getElementById("input");
    let text = input.value;

    if (!text) return;

    addMessage(text, "user");

    let res = await fetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: text})
    });

    let data = await res.json();
    addMessage(data.response, "bot");

    input.value = "";
}

function addMessage(text, sender) {
    let box = document.getElementById("chat-box");

    let div = document.createElement("div");
    div.className = "message " + sender;
    div.innerText = text;

    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}

// 🎤 Voice typing
function startVoice() {
    let recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.lang = "en-US";

    recognition.onresult = function(event) {
        document.getElementById("input").value = event.results[0][0].transcript;
    };

    recognition.start();
}

// 📋 FAQ MODAL FUNCTIONS
let FAQs = [
    {
        category: "Getting Started",
        question: "How do I start a conversation with the chatbot?",
        answer: "Simply type your legal question in the message input field and press Enter or click Send. The AI will analyze your question and provide relevant legal information."
    },
    {
        category: "Getting Started",
        question: "Can I use voice input?",
        answer: "Yes! Click the microphone icon to use voice typing. Speak your question, and it will be converted to text automatically."
    },
    {
        category: "Chat Management",
        question: "How do I start a new chat?",
        answer: "Click the '+' button or 'New Chat' button on the left sidebar to start a fresh conversation. Your previous chats will be saved in the history."
    },
    {
        category: "Chat Management",
        question: "Can I rename my chats?",
        answer: "Yes! Right-click on any chat in the history sidebar and select 'Rename' to give it a custom name."
    },
    {
        category: "Chat Management",
        question: "How do I delete a chat?",
        answer: "Right-click on the chat in the history and select 'Delete'. You can also clear all chat history using the settings menu."
    },
    {
        category: "Features",
        question: "What topics can I ask about?",
        answer: "You can ask questions about various legal topics including contract law, constitutional law, criminal law, civil rights, property law, and more."
    },
    {
        category: "Features",
        question: "Is the AI a substitute for a real lawyer?",
        answer: "No. This AI is an educational tool providing information to help you understand legal concepts. For legal advice on specific matters, consult with a qualified attorney."
    },
    {
        category: "Features",
        question: "How accurate is the information provided?",
        answer: "The information is based on legal documents and training data. While efforts are made to ensure accuracy, laws vary by jurisdiction and change over time. Always verify important information with official sources."
    },
    {
        category: "Privacy & Security",
        question: "Is my conversation data private?",
        answer: "Your conversations are processed securely. Review our privacy policy for detailed information about data usage and storage."
    },
    {
        category: "Privacy & Security",
        question: "Can I export my chat history?",
        answer: "You can download chat transcripts to keep records of your conversations. Use the export feature in the menu."
    },
    {
        category: "Troubleshooting",
        question: "What should I do if I'm not getting good answers?",
        answer: "Try rephrasing your question more specifically. Provide context about your situation. If issues persist, try starting a new chat or refreshing the page."
    },
    {
        category: "Troubleshooting",
        question: "Why is the response taking so long?",
        answer: "Complex questions may take longer to process. The system is analyzing your question and searching relevant legal information. Please wait a moment."
    }
];

function openFaqModal() {
    // Populate category filter
    const categories = [...new Set(FAQs.map(faq => faq.category))];
    const categorySelect = document.getElementById('faqModalCategoryFilter');
    
    // Clear existing options (except the first one)
    while (categorySelect.options.length > 1) {
        categorySelect.remove(1);
    }
    
    categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat;
        option.textContent = cat;
        categorySelect.appendChild(option);
    });
    
    displayFaqsModal(FAQs);
    document.getElementById('faqModal').style.display = 'flex';
}

function closeFaqModal() {
    document.getElementById('faqModal').style.display = 'none';
}

function displayFaqsModal(faqs) {
    const faqList = document.getElementById('faqModalList');
    faqList.innerHTML = '';
    
    if (faqs.length === 0) {
        faqList.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">No FAQs found</p>';
        return;
    }
    
    faqs.forEach((faq, index) => {
        const faqItem = document.createElement('div');
        faqItem.style.cssText = `
            background: rgba(255,215,0,0.05);
            border: 1px solid rgba(255,215,0,0.2);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
        `;
        
        faqItem.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
                <div style="flex: 1;">
                    <span style="display: inline-block; background: rgba(255,215,0,0.2); color: #ffd700; padding: 3px 8px; border-radius: 4px; font-size: 11px; margin-right: 8px; font-weight: bold;">${faq.category}</span>
                    <h4 style="margin: 8px 0 5px 0; color: #ffd700; font-size: 14px;">${faq.question}</h4>
                </div>
                <span style="color: #ffd700; font-size: 18px; font-weight: bold;">+</span>
            </div>
            <div class="faq-answer" style="display: none; color: #e5e5e5; font-size: 13px; line-height: 1.6; margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,215,0,0.1);">
                ${faq.answer}
            </div>
        `;
        
        faqItem.addEventListener('click', function() {
            const answer = this.querySelector('.faq-answer');
            const toggle = this.querySelector('span:last-child');
            if (answer.style.display === 'none') {
                answer.style.display = 'block';
                toggle.textContent = '−';
            } else {
                answer.style.display = 'none';
                toggle.textContent = '+';
            }
        });
        
        faqItem.addEventListener('mouseenter', function() {
            this.style.backgroundColor = 'rgba(255,215,0,0.1)';
            this.style.borderColor = 'rgba(255,215,0,0.4)';
        });
        
        faqItem.addEventListener('mouseleave', function() {
            this.style.backgroundColor = 'rgba(255,215,0,0.05)';
            this.style.borderColor = 'rgba(255,215,0,0.2)';
        });
        
        faqList.appendChild(faqItem);
    });
}

function searchFaqsModal() {
    const searchTerm = document.getElementById('faqModalSearchInput').value.toLowerCase();
    const categoryFilter = document.getElementById('faqModalCategoryFilter').value;
    
    let filtered = FAQs.filter(faq => {
        const matchesSearch = faq.question.toLowerCase().includes(searchTerm) || 
                             faq.answer.toLowerCase().includes(searchTerm);
        const matchesCategory = categoryFilter === '' || faq.category === categoryFilter;
        return matchesSearch && matchesCategory;
    });
    
    displayFaqsModal(filtered);
}

function filterFaqsModal() {
    searchFaqsModal(); // Reuse the search function to apply both filters
}