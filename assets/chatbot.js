/**
 * AdhikarSahayak - AI Guide for AdhikarAtlas
 * -----------------------------------------
 * Features:
 * - Multilingual Support (Pan-India)
 * - Voice Input (Speech-to-Text)
 * - Voice Output (Text-to-Speech)
 * - Project-aware AI responder
 */

const AdhikarSahayak = {
    isOpen: false,
    currentLang: 'en-IN',
    isListening: false,
    synth: window.speechSynthesis,
    recognition: null,

    // Language Mappings for Pan-India Support
    languages: {
        'en-IN': { name: 'English', greeting: 'Hello! I am AdhikarSahayak. How can I help you?' },
        'hi-IN': { name: 'हिंदी (Hindi)', greeting: 'नमस्ते! मैं अधिकारसहायक हूँ। मैं आपकी क्या मदद कर सकता हूँ?' },
        'bn-IN': { name: 'বাংলা (Bengali)', greeting: 'হ্যালো! আমি অধিকার সহায়ক। আমি আপনাকে কিভাবে সাহায্য করতে পারি?' },
        'te-IN': { name: 'తెలుగు (Telugu)', greeting: 'హలో! నేను అధికార సహాయక్. నేను మీకు ఎలా సహాయం చేయగలను?' },
        'mr-IN': { name: 'मराठी (Marathi)', greeting: 'हॅलो! मी अधिकार सहाय्यक आहे. मी तुम्हाला कशी मदत करू शकतो?' },
        'ta-IN': { name: 'தமிழ் (Tamil)', greeting: 'வணக்கம்! நான் அதிகார் சஹாயக். நான் உங்களுக்கு எப்படி உதவ முடியும்?' },
        'ur-IN': { name: 'اردو (Urdu)', greeting: 'ہیلو! میں ادھیکار سہایک ہوں۔ میں آپ کی کیسے مدد کر سکتا ہوں؟' },
        'kn-IN': { name: 'ಕನ್ನಡ (Kannada)', greeting: 'ಹಲೋ! ನಾನು ಅಧಿಕಾರ್ ಸಹಾಯಕ್. ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?' },
        'gu-IN': { name: 'ગુજરાતી (Gujarati)', greeting: 'હેલો! હું અધિકાર સહાયક છું. હું તમને કેવી રીતે મદદ કરી શકું?' },
        'ml-IN': { name: 'മലയാളം (Malayalam)', greeting: 'ഹലോ! ഞാൻ അധികാര സഹായക്. എനിക്ക് എങ്ങനെ നിങ്ങളെ സഹായിക്കാനാകും?' },
        'or-IN': { name: 'ଓଡ଼ିଆ (Odia)', greeting: 'ନମସ୍କାର! ମୁଁ ଅଧିକାର ସହାୟକ। ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାଯ୍ୟ କରିପାରିବି?' },
        'pa-IN': { name: 'ਪੰਜਾਬੀ (Punjabi)', greeting: 'ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਅਧਿਕਾਰ ਸਹਾਇਕ ਹਾਂ। ਮੈਂ ਤੁਹਾਡੀ ਕੀ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?' }
    },

    init() {
        this.renderUI();
        this.addEventListeners();
        this.initSpeech();
    },

    renderUI() {
        const container = document.createElement('div');
        container.id = 'chatbot-container';
        
        let langOptions = '';
        for (let code in this.languages) {
            langOptions += `<option value="${code}">${this.languages[code].name}</option>`;
        }

        container.innerHTML = `
            <div id="chatbot-window">
                <div id="chatbot-header">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 rounded-full bg-gradient-to-r from-green-400 to-blue-500 flex items-center justify-center text-white text-xs font-bold shadow-lg">AS</div>
                        <div>
                            <div class="text-white text-sm font-bold">AdhikarSahayak</div>
                            <div class="text-green-400 text-[10px] animate-pulse">● Online Guide</div>
                        </div>
                    </div>
                    <div class="flex items-center gap-3">
                        <select id="lang-selector">
                            ${langOptions}
                        </select>
                        <button id="close-chat" class="chat-btn"><i class="fa-solid fa-xmark"></i></button>
                    </div>
                </div>
                <div id="chatbot-messages"></div>
                <div id="chatbot-input-container">
                    <div id="chatbot-input-wrapper">
                        <input type="text" id="chat-input" placeholder="Type or use mic..." autocomplete="off">
                        <button id="mic-btn" class="chat-btn" title="Speak"><i class="fa-solid fa-microphone"></i></button>
                        <button id="send-btn" class="chat-btn" title="Send"><i class="fa-solid fa-paper-plane text-blue-400"></i></button>
                    </div>
                </div>
            </div>
            <div id="chatbot-fab" title="AI Guide">
                <i class="fa-solid fa-robot"></i>
            </div>
        `;
        document.body.appendChild(container);
    },

    addEventListeners() {
        const fab = document.getElementById('chatbot-fab');
        const closeBtn = document.getElementById('close-chat');
        const sendBtn = document.getElementById('send-btn');
        const input = document.getElementById('chat-input');
        const micBtn = document.getElementById('mic-btn');
        const langSelector = document.getElementById('lang-selector');

        fab.addEventListener('click', () => this.toggleWindow());
        closeBtn.addEventListener('click', () => this.toggleWindow());
        
        sendBtn.addEventListener('click', () => this.handleUserMessage());
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleUserMessage();
        });

        micBtn.addEventListener('click', () => this.toggleMic());
        
        langSelector.addEventListener('change', (e) => {
            this.currentLang = e.target.value;
            this.addBotMessage(this.languages[this.currentLang].greeting);
        });

        // Initial Greeting
        setTimeout(() => {
            this.addBotMessage(this.languages[this.currentLang].greeting);
        }, 1000);
    },

    toggleWindow() {
        const win = document.getElementById('chatbot-window');
        this.isOpen = !this.isOpen;
        win.style.display = this.isOpen ? 'flex' : 'none';
        
        if (this.isOpen) {
            gsap.from(win, { 
                scale: 0.5, 
                opacity: 0, 
                duration: 0.3, 
                ease: 'back.out(1.7)'
            });
            document.getElementById('chat-input').focus();
        }
    },

    addBotMessage(text) {
        const msgDiv = document.getElementById('chatbot-messages');
        const bubble = document.createElement('div');
        bubble.className = 'chat-bubble bot-bubble';
        
        // Simple Markdown-like bolding support
        const formattedText = text.replace(/\*\*(.*?)\*\*/g, '<b class="text-white">$1</b>');
        bubble.innerHTML = formattedText;
        
        msgDiv.appendChild(bubble);
        msgDiv.scrollTop = msgDiv.scrollHeight;
        
        // Voice response
        this.speak(text);
    },

    addUserMessage(text) {
        const msgDiv = document.getElementById('chatbot-messages');
        const bubble = document.createElement('div');
        bubble.className = 'chat-bubble user-bubble';
        bubble.textContent = text;
        msgDiv.appendChild(bubble);
        msgDiv.scrollTop = msgDiv.scrollHeight;
    },

    async handleUserMessage() {
        const input = document.getElementById('chat-input');
        const text = input.value.trim();
        if (!text) return;

        this.addUserMessage(text);
        input.value = '';

        // Show typing indicator
        const typingId = 'typing-' + Date.now();
        const msgDiv = document.getElementById('chatbot-messages');
        const typingBubble = document.createElement('div');
        typingBubble.id = typingId;
        typingBubble.className = 'chat-bubble bot-bubble italic text-gray-400';
        typingBubble.textContent = "typing...";
        msgDiv.appendChild(typingBubble);
        msgDiv.scrollTop = msgDiv.scrollHeight;

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: text, lang: this.currentLang })
            });
            
            const data = await response.json();
            document.getElementById(typingId).remove();
            
            if (data.reply) {
                this.addBotMessage(data.reply);
            } else {
                this.addBotMessage("Sorry, I encountered an error. Could you repeat that?");
            }
        } catch (e) {
            document.getElementById(typingId).remove();
            this.addBotMessage("Network error. Please make sure the server is running.");
        }
    },

    initSpeech() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;

            this.recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                document.getElementById('chat-input').value = transcript;
                this.handleUserMessage();
            };

            this.recognition.onend = () => {
                this.isListening = false;
                document.getElementById('mic-btn').classList.remove('active');
            };
        } else {
            console.warn("Speech recognition not supported in this browser.");
            document.getElementById('mic-btn').style.display = 'none';
        }
    },

    toggleMic() {
        if (!this.recognition) return;
        
        if (this.isListening) {
            this.recognition.stop();
        } else {
            this.recognition.lang = this.currentLang;
            this.recognition.start();
            this.isListening = true;
            document.getElementById('mic-btn').classList.add('active');
        }
    },

    speak(text) {
        if (!this.synth) return;
        
        // Clean text of markdown for voice
        const cleanText = text.replace(/\*\*(.*?)\*\*/g, '$1');
        
        this.synth.cancel(); // Stop talking before starting
        const utter = new SpeechSynthesisUtterance(cleanText);
        utter.lang = this.currentLang;
        
        // Attempt to find a native regional voice
        const voices = this.synth.getVoices();
        const voice = voices.find(v => v.lang.startsWith(this.currentLang.split('-')[0]));
        if (voice) utter.voice = voice;
        
        utter.rate = 0.9; // Slightly slower for better clarity
        utter.pitch = 1.0;
        
        this.synth.speak(utter);
    }
};

// Initialize once page is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => AdhikarSahayak.init());
} else {
    AdhikarSahayak.init();
}
