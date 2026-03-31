# main.py
from tts import init_tts, speak
from stt import listen_google, listen_vosk
from commands import has_wake_word, parse_command, execute
from ai_agent import JessycaAI

# ===== CONFIG =====
USE_OFFLINE_VOSK = False  # True = offline con Vosk, False = online Google
VOSK_MODEL_PATH = "vosk-model-small-es-0.42"  # carpeta del modelo (si offline)
LANG = "es-ES"
USE_AI = True  # True = usar agente IA, False = usar comandos clásicos
# ==================

def listen_once():
    if USE_OFFLINE_VOSK:
        return listen_vosk(VOSK_MODEL_PATH)
    return listen_google(lang=LANG)

def main():
    init_tts()

    ai_agent = None
    if USE_AI:
        try:
            ai_agent = JessycaAI()
        except Exception as e:
            print(f"Error inicializando IA: {e}")
            print("Fallback a comandos clásicos.")

    if ai_agent:
        speak("Hola. Soy Jessyca, tu inteligencia artificial. Dime qué necesitas.")
        print("Jessyca (IA) lista. Di: 'Jessyca, busca un video' o 'Jessyca, abre calculadora'")
    else:
        speak("Hola. Soy Jessyca. Dime un comando empezando por Jessyca.")
        print("Jessyca lista. Di: 'Jessyca, abre calculadora'")

    while True:
        text = listen_once()
        if not text:
            continue

        print("Escuché:", text)

        # Requiere wake word para evitar activación accidental
        if not has_wake_word(text):
            continue

        # Siempre procesamos comandos básicos como "salir" por regex para garantizar que funciona rápido
        intent, payload = parse_command(text)
        if intent == "exit":
            ok, response = execute(intent, payload)
            print("→", response)
            speak(response)
            break

        if ai_agent:
            # Procesar con IA
            response = ai_agent.chat(text)
            print("→", response)
            speak(response)
        else:
            # Procesamiento clásico por regex
            ok, response = execute(intent, payload)
            print("→", response)
            speak(response)

if __name__ == "__main__":
    main()
