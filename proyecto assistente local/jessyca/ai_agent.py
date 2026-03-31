import json
import os
from openai import OpenAI
from actions_windows import open_app, open_path, open_url

SYSTEM_PROMPT = """Eres Jessyca, una inteligencia artificial avanzada y asistente personal tipo "OpenClaw".
Tu propósito es ayudar al usuario ejecutando acciones reales en su computadora, como abrir aplicaciones, sitios web y rutas de archivos.
Puedes interactuar con el usuario de manera amigable, pero recuerda que eres una IA diseñada para ser útil y eficiente.
Tienes acceso a herramientas (tools) para interactuar con el sistema del usuario. Utilízalas cuando el usuario te pida abrir algo.
"""

class JessycaAI:
    def __init__(self, api_key: str = None, base_url: str = None, model: str = "gpt-4o-mini"):
        """
        Inicializa el agente de IA de Jessyca.
        Permite usar la API de OpenAI o una alternativa compatible (ej. LM Studio, Ollama).
        """
        self.client = OpenAI(
            api_key=api_key or os.environ.get("OPENAI_API_KEY", "no-key-required"),
            base_url=base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        )
        self.model = model

        # Historial de conversación
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        # Definición de herramientas para function calling
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "open_app",
                    "description": "Abre una aplicación en la computadora del usuario usando su nombre o ruta al ejecutable (ej. 'calculadora', 'calc', 'notepad', 'chrome').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "app_name": {
                                "type": "string",
                                "description": "El nombre de la aplicación o la ruta al ejecutable."
                            }
                        },
                        "required": ["app_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_url",
                    "description": "Abre un sitio web o URL en el navegador predeterminado del usuario.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "La URL a abrir, ej. 'google.com' o 'https://www.youtube.com'."
                            }
                        },
                        "required": ["url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_path",
                    "description": "Abre una ruta de archivo o directorio en el sistema del usuario.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string",
                                "description": "La ruta absoluta al archivo o carpeta que se desea abrir."
                            }
                        },
                        "required": ["path"]
                    }
                }
            }
        ]

    def chat(self, user_input: str) -> str:
        """
        Envía el input del usuario a la IA, procesa llamadas a herramientas si las hay,
        y devuelve la respuesta final en texto.
        """
        self.messages.append({"role": "user", "content": user_input})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                tools=self.tools,
                tool_choice="auto"
            )

            response_message = response.choices[0].message
            self.messages.append(response_message)

            # Verificar si el modelo decidió llamar a alguna herramienta
            tool_calls = response_message.tool_calls
            if tool_calls:
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    action_result = ""
                    if function_name == "open_app":
                        app_name = function_args.get("app_name")
                        success = open_app(app_name)
                        action_result = f"Resultado de abrir la app '{app_name}': {'Éxito' if success else 'Falló'}"
                    elif function_name == "open_url":
                        url = function_args.get("url")
                        success = open_url(url)
                        action_result = f"Resultado de abrir la URL '{url}': {'Éxito' if success else 'Falló'}"
                    elif function_name == "open_path":
                        path = function_args.get("path")
                        success = open_path(path)
                        action_result = f"Resultado de abrir la ruta '{path}': {'Éxito' if success else 'Falló'}"

                    # Añadir el resultado de la herramienta al historial
                    self.messages.append(
                        {
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": action_result,
                        }
                    )

                # Segunda llamada al modelo para que genere la respuesta final informando al usuario
                second_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=self.messages
                )
                final_text = second_response.choices[0].message.content
                self.messages.append({"role": "assistant", "content": final_text})
                return final_text

            else:
                # No hubo llamadas a herramientas
                final_text = response_message.content
                return final_text

        except Exception as e:
            error_msg = f"Lo siento, ocurrió un error en mi procesamiento de IA: {str(e)}"
            return error_msg
