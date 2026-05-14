/**
 * LibreTranslate Integration for Frontend
 * Handles dynamic language translation and page reload
 */

class PageTranslator {
    constructor() {
        this.currentLanguage = this.getStoredLanguage() || 'en';
        this.translations = {};
        this.init();
    }

    /**
     * Initialize translator and load current language
     */
    async init() {
        await this.loadLanguage(this.currentLanguage);
    }

    /**
     * Get stored language from localStorage
     */
    getStoredLanguage() {
        return localStorage.getItem('preferred_language') || 'en';
    }

    /**
     * Store language preference
     */
    storeLanguage(lang) {
        localStorage.setItem('preferred_language', lang);
        this.currentLanguage = lang;
    }

    /**
     * Load translations from server
     */
    async loadLanguage(targetLang) {
        try {
            if (targetLang === 'en') {
                // English is default, can use embedded translations
                this.translations = this.getEnglishTranslations();
                return true;
            }

            // For other languages, translate dynamically
            await this.translatePageContent(targetLang);
            return true;
        } catch (error) {
            console.error('Error loading language:', error);
            return false;
        }
    }

    /**
     * Translate entire page content
     */
    async translatePageContent(targetLang) {
        try {
            // Get all text content from the page
            const textNodes = this.getTextNodes(document.body);
            const textsToTranslate = [...new Set(textNodes)];

            if (textsToTranslate.length === 0) {
                console.warn('No text content found to translate');
                return;
            }

            // Translate texts in batches
            const batchSize = 50;
            for (let i = 0; i < textsToTranslate.length; i += batchSize) {
                const batch = textsToTranslate.slice(i, i + batchSize);
                const translated = await this.translateBatch(batch, 'en', targetLang);

                // Replace original text with translated text
                this.replaceTextInDOM(batch, translated);
            }

            return true;
        } catch (error) {
            console.error('Error translating page content:', error);
            return false;
        }
    }

    /**
     * Get all text nodes from an element
     */
    getTextNodes(element) {
        let texts = [];
        const walk = document.createTreeWalker(
            element,
            NodeFilter.SHOW_TEXT,
            null,
            false
        );

        let node;
        while (node = walk.nextNode()) {
            const text = node.textContent.trim();
            // Skip empty texts and script/style content
            if (text && text.length > 0 && !this.shouldSkipNode(node)) {
                texts.push(text);
            }
        }
        return texts;
    }

    /**
     * Check if node should be skipped
     */
    shouldSkipNode(node) {
        let parent = node.parentElement;
        while (parent) {
            if (parent.tagName === 'SCRIPT' || parent.tagName === 'STYLE') {
                return true;
            }
            if (parent.getAttribute('data-no-translate') === 'true') {
                return true;
            }
            parent = parent.parentElement;
        }
        return false;
    }

    /**
     * Translate a batch of texts
     */
    async translateBatch(texts, sourceLang, targetLang) {
        try {
            const response = await fetch('/api/translate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    text: texts.join(' ||| '),
                    source_lang: sourceLang,
                    target_lang: targetLang
                })
            });

            if (!response.ok) throw new Error('Translation API error');

            const data = await response.json();
            if (data.status === 'success') {
                return data.translated.split(' ||| ');
            }
            return texts;
        } catch (error) {
            console.error('Error in translation batch:', error);
            return texts;
        }
    }

    /**
     * Replace text in DOM
     */
    replaceTextInDOM(originalTexts, translatedTexts) {
        const walk = document.createTreeWalker(
            document.body,
            NodeFilter.SHOW_TEXT,
            null,
            false
        );

        let node;
        let replacementIndex = 0;

        while (node = walk.nextNode()) {
            const text = node.textContent.trim();
            const originalIndex = originalTexts.indexOf(text);

            if (originalIndex !== -1 && translatedTexts[originalIndex]) {
                node.textContent = translatedTexts[originalIndex];
            }
        }
    }

    /**
     * Change page language and reload
     */
    async changeLanguage(targetLang) {
        try {
            // Save language preference
            const saveResponse = await fetch('/api/set-language', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ language: targetLang })
            });

            if (!saveResponse.ok) {
                throw new Error('Failed to save language preference');
            }

            // Store in localStorage
            this.storeLanguage(targetLang);

            // Reload page to apply translation
            window.location.reload();
        } catch (error) {
            console.error('Error changing language:', error);
            alert('Failed to change language. Please try again.');
        }
    }

    /**
     * Get English translations (default)
     */
    getEnglishTranslations() {
        return {};
    }

    /**
     * Get supported languages
     */
    async getSupportedLanguages() {
        try {
            const response = await fetch('/api/supported-languages');
            const data = await response.json();
            if (data.status === 'success') {
                return data.languages;
            }
            return {};
        } catch (error) {
            console.error('Error fetching supported languages:', error);
            return {};
        }
    }

    /**
     * Translate specific element
     */
    async translateElement(element, targetLang) {
        try {
            const text = element.textContent;
            const response = await fetch('/api/translate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    text: text,
                    source_lang: 'en',
                    target_lang: targetLang
                })
            });

            if (response.ok) {
                const data = await response.json();
                if (data.status === 'success') {
                    element.textContent = data.translated;
                }
            }
        } catch (error) {
            console.error('Error translating element:', error);
        }
    }

    /**
     * Create language selector dropdown
     */
    createLanguageSelector() {
        const selector = document.createElement('select');
        selector.id = 'language-selector';
        selector.className = 'language-selector';

        const languages = {
            'en': 'English',
            'hi': 'हिंदी',
            'mr': 'मराठी',
            'ta': 'தமிழ்',
            'te': 'తెలుగు',
            'ka': 'ಕನ್ನಡ',
            'ml': 'മലയാളം',
            'pa': 'ਪੰਜਾਬੀ',
            'gu': 'ગુજરાતી'
        };

        // Add options
        Object.keys(languages).forEach(code => {
            const option = document.createElement('option');
            option.value = code;
            option.textContent = languages[code];
            if (code === this.currentLanguage) {
                option.selected = true;
            }
            selector.appendChild(option);
        });

        // Add change event listener
        selector.addEventListener('change', (e) => {
            this.changeLanguage(e.target.value);
        });

        return selector;
    }
}

// Initialize translator on page load
let pageTranslator = null;

document.addEventListener('DOMContentLoaded', () => {
    pageTranslator = new PageTranslator();
});

/**
 * Helper function to translate text
 */
async function translateText(text, targetLang = 'hi') {
    if (!pageTranslator) {
        pageTranslator = new PageTranslator();
    }
    return await pageTranslator.translateElement(
        { textContent: text },
        targetLang
    );
}

/**
 * Helper function to change language
 */
function changeLanguage(targetLang) {
    if (!pageTranslator) {
        pageTranslator = new PageTranslator();
    }
    pageTranslator.changeLanguage(targetLang);
}

/**
 * Helper function to get current language
 */
function getCurrentLanguage() {
    return pageTranslator ? pageTranslator.currentLanguage : 'en';
}

/**
 * Export for use in modules
 */
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        PageTranslator,
        translateText,
        changeLanguage,
        getCurrentLanguage
    };
}
