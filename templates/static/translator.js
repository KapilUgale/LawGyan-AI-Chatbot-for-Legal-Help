/**
 * UI Translation Handler for LawGyan AI
 * Manages multi-language support for the entire interface
 */

class UITranslator {
    constructor() {
        this.currentLanguage = 'en';
        this.translations = {};
        this.loadTranslations();
    }

    async loadTranslations() {
        try {
            const response = await fetch('/static/translations.json');
            this.translations = await response.json();
        } catch (error) {
            console.error('Error loading translations:', error);
        }
    }

    setLanguage(langCode) {
        if (this.translations[langCode]) {
            this.currentLanguage = langCode;
            localStorage.setItem('preferredLanguage', langCode);
            this.applyTranslations();
        }
    }

    getLanguage() {
        return localStorage.getItem('preferredLanguage') || 'en';
    }

    getText(path, defaultText = '') {
        const keys = path.split('.');
        let value = this.translations[this.currentLanguage];

        for (const key of keys) {
            if (value && typeof value === 'object' && key in value) {
                value = value[key];
            } else {
                return defaultText;
            }
        }

        return value || defaultText;
    }

    applyTranslations() {
        // Apply translations to elements with data-i18n attribute
        document.querySelectorAll('[data-i18n]').forEach(element => {
            const key = element.getAttribute('data-i18n');
            const text = this.getText(key);
            if (text) {
                if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                    if (element.hasAttribute('placeholder')) {
                        element.setAttribute('placeholder', text);
                    } else {
                        element.value = text;
                    }
                } else {
                    element.textContent = text;
                }
            }
        });

        // Apply to title attributes
        document.querySelectorAll('[data-i18n-title]').forEach(element => {
            const key = element.getAttribute('data-i18n-title');
            const text = this.getText(key);
            if (text) {
                element.setAttribute('title', text);
            }
        });

        // Emit custom event for components to react to language change
        window.dispatchEvent(new CustomEvent('languageChanged', { detail: this.currentLanguage }));
    }

    formatText(text, placeholders = {}) {
        let result = text;
        for (const [key, value] of Object.entries(placeholders)) {
            result = result.replace(`{{${key}}}`, value);
        }
        return result;
    }
}

// Initialize translator
const uiTranslator = new UITranslator();

// Load language on initialization
document.addEventListener('DOMContentLoaded', async () => {
    await uiTranslator.loadTranslations();
    const savedLanguage = uiTranslator.getLanguage();
    uiTranslator.setLanguage(savedLanguage);
    
    if (document.getElementById('languageSelect')) {
        document.getElementById('languageSelect').value = savedLanguage;
    }
});

// Create a global function for language change
async function changeUILanguage() {
    const langSelect = document.getElementById('languageSelect');
    if (langSelect) {
        const selectedLang = langSelect.value;
        uiTranslator.setLanguage(selectedLang);
    }
}

// Listen for language changes in the chatbot
window.addEventListener('languageChanged', (event) => {
    console.log('Language changed to:', event.detail);
    // Any additional logic needed when language changes
});
