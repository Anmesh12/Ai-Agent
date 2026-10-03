import os
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY was not found!")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

app = FastAPI()


class ChatRequest(BaseModel):
    message: str


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Ada AI</title>

    <style>
        body {
            background: #111;
            color: white;
            font-family: Arial;
            text-align: center;
            padding: 30px;
        }

        h1 {
            font-size: 40px;
        }

        #status {
            margin: 20px;
            color: #aaa;
        }

        button {
            border: none;
            border-radius: 50%;
            width: 100px;
            height: 100px;
            font-size: 45px;
            cursor: pointer;
        }

        #chat {
            margin: 30px auto;
            max-width: 700px;
            text-align: left;
            min-height: 100px;
        }

        input {
            width: 70%;
            padding: 15px;
            border-radius: 10px;
            border: none;
        }

        #send {
            width: auto;
            height: auto;
            border-radius: 10px;
            padding: 15px;
            font-size: 16px;
        }
    </style>
</head>

<body>

    <h1>ADA</h1>

    <div id="status">Press the microphone and speak</div>

    <button id="mic">🎙️</button>

    <div id="chat"></div>

    <br>

    <input id="text" placeholder="Type something...">
    <button id="send">Send</button>


<script>

const status = document.getElementById("status");
const mic = document.getElementById("mic");
const chat = document.getElementById("chat");
const text = document.getElementById("text");


// -------------------------
// VOICE RECOGNITION
// -------------------------

const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

let recognition;

if (SpeechRecognition) {

    recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = function() {
        status.innerText = "🎙️ Listening...";
    };

    recognition.onresult = function(event) {

        const message =
            event.results[0][0].transcript;

        status.innerText =
            "You said: " + message;

        sendMessage(message);
    };

    recognition.onerror = function(event) {

        status.innerText =
            "Voice error: " + event.error;
    };

    recognition.onend = function() {

        if (status.innerText === "🎙️ Listening...") {
            status.innerText =
                "Press the microphone and speak";
        }
    };

} else {

    status.innerText =
        "Voice recognition is not supported in this browser.";
}


// -------------------------
// MICROPHONE BUTTON
// -------------------------

mic.onclick = function() {

    if (!recognition) {
        alert("Use Chrome or another supported browser.");
        return;
    }

    recognition.start();
};


// -------------------------
// SEND MESSAGE
// -------------------------

async function sendMessage(message) {

    if (!message) return;

    chat.innerHTML +=
        "<p><b>You:</b> " +
        escapeHTML(message) +
        "</p>";

    status.innerText = "🧠 Ada is thinking...";

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        chat.innerHTML +=
            "<p><b>Ada:</b> " +
            escapeHTML(data.reply) +
            "</p>";

        status.innerText = "🔊 Ada is speaking...";

        speak(data.reply);

    } catch (error) {

        status.innerText =
            "Connection error.";

        console.error(error);
    }
}


// -------------------------
// TEXT BUTTON
// -------------------------

document.getElementById("send").onclick = function() {

    const message = text.value.trim();

    if (message) {
        sendMessage(message);
        text.value = "";
    }
};


// -------------------------
// ADA VOICE
// -------------------------

function speak(message) {

    window.speechSynthesis.cancel();

    const voice = new SpeechSynthesisUtterance(message);

    voice.lang = "en-IN";
    voice.rate = 1.0;
    voice.pitch = 1.15;
    voice.volume = 1.0;

    window.speechSynthesis.speak(voice);
}


// -------------------------
// SECURITY
// -------------------------

function escapeHTML(text) {

    return text
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

</script>

</body>
</html>
"""


@app.post("/chat")
def chat(request: ChatRequest):

    try:

        response = client.chat.completions.create(

            model="openai/gpt-oss-120b",

            messages=[
                {
                    "role": "system",
                    "content": """
You are Ada, the main AI assistant.

You are friendly, intelligent and helpful.
You are the central agent of a future multi-agent system.

Speak naturally and keep responses useful.
"""
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        )

        answer = response.choices[0].message.content

        return {
            "reply": answer
        }

    except Exception as error:

        return {
            "reply": "Sorry, I encountered an error: " + str(error)
        }
