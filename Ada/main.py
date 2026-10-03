import os

from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError(
        "OPENROUTER_API_KEY was not found in the .env file."
    )


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

app = FastAPI()


# ============================================================
# REQUEST MODEL
# ============================================================

class ChatRequest(BaseModel):
    message: str


# ============================================================
# MAIN HTML PAGE
# ============================================================

@app.get("/", response_class=HTMLResponse)
def home():

    return """
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta
    name="viewport"
    content="width=device-width, initial-scale=1.0"
>

<title>Ada AI</title>

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 0;
    background: #0b0f19;
    color: white;
    font-family: Arial, sans-serif;
}

.container {
    width: 100%;
    max-width: 700px;
    margin: auto;
    min-height: 100vh;
    padding: 20px;
    display: flex;
    flex-direction: column;
}

.header {
    text-align: center;
    margin-bottom: 20px;
}

.header h1 {
    font-size: 42px;
    margin: 10px 0;
}

.header p {
    color: #9ca3af;
    margin: 0;
}

.controls {
    background: #151b2b;
    border-radius: 18px;
    padding: 15px;
    margin-bottom: 15px;
}

label {
    display: block;
    margin-top: 10px;
    margin-bottom: 6px;
    color: #cbd5e1;
}

select,
input {
    width: 100%;
    padding: 13px;
    border: none;
    border-radius: 10px;
    background: #252d40;
    color: white;
    font-size: 15px;
}

#mic {
    width: 90px;
    height: 90px;
    border-radius: 50%;
    border: none;
    display: block;
    margin: 20px auto;
    font-size: 38px;
    cursor: pointer;
    background: #334155;
    color: white;
}

#mic:active {
    transform: scale(0.95);
}

#status {
    text-align: center;
    color: #94a3b8;
    min-height: 24px;
}

.chat {
    flex: 1;
    overflow-y: auto;
    padding: 10px 0;
}

.message {
    padding: 13px 15px;
    border-radius: 14px;
    margin: 10px 0;
    line-height: 1.5;
    word-wrap: break-word;
}

.user {
    background: #1e293b;
}

.ada {
    background: #172554;
}

.sender {
    font-weight: bold;
    margin-bottom: 5px;
}

.input-area {
    display: flex;
    gap: 8px;
    margin-top: 10px;
}

.input-area input {
    flex: 1;
}

#send {
    border: none;
    border-radius: 10px;
    padding: 0 18px;
    background: #334155;
    color: white;
    cursor: pointer;
}

#send:active {
    transform: scale(0.97);
}

</style>

</head>


<body>

<div class="container">

    <div class="header">

        <h1>ADA</h1>

        <p>Your AI assistant</p>

    </div>


    <div class="controls">

        <label for="language">
            Speech Recognition Language
        </label>

        <select id="language">

            <option value="en-IN">
                English (India)
            </option>

            <option value="hi-IN">
                Hindi (India)
            </option>

        </select>


        <label for="voiceSelect">
            Ada Voice
        </label>

        <select id="voiceSelect">
            <option>
                Loading voices...
            </option>
        </select>


        <button id="mic">
            🎙️
        </button>


        <div id="status">
            Press the microphone and speak
        </div>

    </div>


    <div id="chat" class="chat"></div>


    <div class="input-area">

        <input
            id="text"
            type="text"
            placeholder="Type something..."
        >

        <button id="send">
            Send
        </button>

    </div>

</div>


<script>


// ============================================================
// ELEMENTS
// ============================================================

const mic = document.getElementById("mic");
const status = document.getElementById("status");
const chat = document.getElementById("chat");
const textInput = document.getElementById("text");
const sendButton = document.getElementById("send");
const language = document.getElementById("language");
const voiceSelect = document.getElementById("voiceSelect");


// ============================================================
// SPEECH RECOGNITION
// ============================================================

const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

let recognition = null;


if (SpeechRecognition) {

    recognition = new SpeechRecognition();

    recognition.continuous = false;

    recognition.interimResults = false;


    recognition.onstart = function() {

        status.innerText = "🎙️ Listening...";

        mic.innerText = "🔴";

    };


    recognition.onresult = function(event) {

        const message =
            event.results[0][0].transcript;

        status.innerText =
            "You said: " + message;

        sendMessage(message);

    };


    recognition.onerror = function(event) {

        console.error(
            "Speech recognition error:",
            event.error
        );

        status.innerText =
            "Voice error: " + event.error;

        mic.innerText = "🎙️";

    };


    recognition.onend = function() {

        mic.innerText = "🎙️";

        if (
            status.innerText ===
            "🎙️ Listening..."
        ) {

            status.innerText =
                "Press the microphone and speak";

        }

    };

} else {

    status.innerText =
        "Voice recognition is not supported in this browser.";

}


// ============================================================
// MICROPHONE BUTTON
// ============================================================

mic.onclick = function() {

    if (!recognition) {

        alert(
            "Voice recognition is not supported. Try Chrome."
        );

        return;

    }


    recognition.lang =
        language.value;


    try {

        recognition.start();

    } catch (error) {

        console.log(error);

    }

};


// ============================================================
// LOAD AVAILABLE BROWSER VOICES
// ============================================================

let voices = [];


function loadVoices() {

    voices =
        window.speechSynthesis.getVoices();


    voiceSelect.innerHTML = "";


    if (voices.length === 0) {

        const option =
            document.createElement("option");

        option.textContent =
            "No voices available";

        voiceSelect.appendChild(option);

        return;

    }


    voices.forEach(function(voice, index) {

        const option =
            document.createElement("option");

        option.value = index;

        option.textContent =
            voice.name + " — " + voice.lang;

        voiceSelect.appendChild(option);

    });


    // Try to select an Indian English voice first.

    let preferredIndex =
        voices.findIndex(function(voice) {

            return voice.lang === "en-IN";

        });


    // Otherwise find any English voice.

    if (preferredIndex === -1) {

        preferredIndex =
            voices.findIndex(function(voice) {

                return voice.lang.startsWith("en");

            });

    }


    if (preferredIndex >= 0) {

        voiceSelect.value =
            preferredIndex;

    }

}


// Some browsers load voices asynchronously.

window.speechSynthesis.onvoiceschanged =
    loadVoices;


loadVoices();


// ============================================================
// TEXT TO SPEECH
// ============================================================

function speak(message) {

    if (!window.speechSynthesis) {

        return;

    }


    window.speechSynthesis.cancel();


    const utterance =
        new SpeechSynthesisUtterance(message);


    const selectedIndex =
        parseInt(voiceSelect.value);


    const selectedVoice =
        voices[selectedIndex];


    if (selectedVoice) {

        utterance.voice =
            selectedVoice;

        utterance.lang =
            selectedVoice.lang;

    } else {

        utterance.lang =
            language.value;

    }


    // Ada's speaking style

    utterance.rate = 0.95;

    utterance.pitch = 1.12;

    utterance.volume = 1.0;


    utterance.onstart = function() {

        status.innerText =
            "🔊 Ada is speaking...";

    };


    utterance.onend = function() {

        status.innerText =
            "Press the microphone and speak";

    };


    window.speechSynthesis.speak(
        utterance
    );

}


// ============================================================
// SEND MESSAGE TO ADA
// ============================================================

async function sendMessage(message) {

    message = message.trim();


    if (!message) {

        return;

    }


    // Show user message.

    addMessage(
        "You",
        message,
        "user"
    );


    status.innerText =
        "🧠 Ada is thinking...";


    try {

        const response =
            await fetch(
                "/chat",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        message: message
                    })
                }
            );


        if (!response.ok) {

            throw new Error(
                "Server returned " +
                response.status
            );

        }


        const data =
            await response.json();


        const reply =
            data.reply ||
            "I couldn't generate a response.";


        // Show Ada's response.

        addMessage(
            "Ada",
            reply,
            "ada"
        );


        // Speak the response.

        speak(reply);


    } catch (error) {

        console.error(error);


        status.innerText =
            "❌ Connection error.";


        addMessage(
            "Ada",
            "Sorry, I couldn't connect to the AI server.",
            "ada"
        );

    }

}


// ============================================================
// ADD MESSAGE TO CHAT
// ============================================================

function addMessage(
    sender,
    message,
    type
) {

    const wrapper =
        document.createElement("div");

    wrapper.className =
        "message " + type;


    const senderElement =
        document.createElement("div");

    senderElement.className =
        "sender";

    senderElement.innerText =
        sender + ":";


    const messageElement =
        document.createElement("div");

    messageElement.innerText =
        message;


    wrapper.appendChild(
        senderElement
    );

    wrapper.appendChild(
        messageElement
    );


    chat.appendChild(
        wrapper
    );


    // Automatically scroll down.

    chat.scrollTop =
        chat.scrollHeight;

}


// ============================================================
// SEND BUTTON
// ============================================================

sendButton.onclick =
    function() {

        const message =
            textInput.value.trim();


        if (!message) {

            return;

        }


        sendMessage(message);


        textInput.value = "";

    };


// ============================================================
// ENTER KEY
// ============================================================

textInput.addEventListener(
    "keydown",
    function(event) {

        if (event.key === "Enter") {

            event.preventDefault();

            sendButton.click();

        }

    }
);

</script>

</body>

</html>
"""


# ============================================================
# CHAT API
# ============================================================

@app.post("/chat")
def chat(request: ChatRequest):

    try:

        response = client.chat.completions.create(

            model="openai/gpt-oss-120b",

            messages=[

                {
                    "role": "system",

                    "content": """
You are Ada, a personal AI assistant.

Your personality:
- Friendly
- Helpful
- Intelligent
- Calm
- Warm
- Slightly playful
- Natural and conversational

You are the central AI of a future multi-agent assistant system.

The user may communicate with you in:
- English
- Hindi
- Hinglish

Understand mixed Hindi-English naturally.

If the user speaks Hindi, you may respond in Hindi.
If the user speaks English, respond in English.
If the user uses Hinglish, respond naturally in Hinglish.

Keep responses useful and reasonably concise unless the user asks for detail.

Do not pretend to have abilities or tools that you do not actually have.
"""
                },

                {
                    "role": "user",

                    "content": request.message

                }

            ]

        )


        answer =
            response.choices[0].message.content


        if not answer:

            answer =
                "I couldn't generate a response."


        return {
            "reply": answer
        }


    except Exception as error:

        print(
            "OpenRouter error:",
            error
        )


        return {
            "reply":
                "Sorry, I encountered an error while connecting to my AI model."
        }
