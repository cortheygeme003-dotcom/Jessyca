# stt.py
import json
from typing import Optional

_recognizer = None
_ambient_noise_adjusted = False

def get_recognizer(source=None) -> 'speech_recognition.Recognizer':
    global _recognizer, _ambient_noise_adjusted
    if _recognizer is None:
        import speech_recognition as sr
        _recognizer = sr.Recognizer()

    if not _ambient_noise_adjusted and source is not None:
        _recognizer.adjust_for_ambient_noise(source, duration=0.6)
        _ambient_noise_adjusted = True

    return _recognizer


def listen_google(lang: str = "es-ES", timeout: int = 5, phrase_time_limit: int = 6) -> Optional[str]:
    import speech_recognition as sr
    with sr.Microphone() as source:
        r = get_recognizer(source)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            return r.recognize_google(audio, language=lang)
        except sr.WaitTimeoutError:
            # Es normal que esto ocurra si no se habla, no es un error fatal.
            return None
        except Exception:
            return None

def listen_vosk(model_path: str, timeout: int = 6) -> Optional[str]:
    """
    Offline. Requiere modelo Vosk descargado.
    """
    import speech_recognition as sr
    from vosk import Model, KaldiRecognizer

    with sr.Microphone() as source:
        r = get_recognizer(source)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=timeout)
            data = audio.get_raw_data(convert_rate=16000, convert_width=2)

            # Cargar modelo y reconocer
            model = Model(model_path)
            rec = KaldiRecognizer(model, 16000)
            rec.AcceptWaveform(data)
            result = json.loads(rec.Result())
            text = (result.get("text") or "").strip()
            return text if text else None
        except sr.WaitTimeoutError:
            # Es normal que esto ocurra si no se habla, no es un error fatal.
            return None
        except Exception:
            return None
