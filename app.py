import os
import json
from google import genai
from dotenv import load_dotenv
# from openai import OpenAI   # 🔹 Descomentar si se usa la API

# =========================================================
# 🔹 CONFIGURACIÓN GLOBAL
# =========================================================
USE_AI = True  # 🔹 Cambia a True cuando tengas API activa

# =========================================================
# 🔹 INICIALIZACIÓN
# =========================================================
load_dotenv()

# 🔹 Cliente Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"api_version": "v1"}
)

"""
print("🔎 Modelos disponibles:")
for m in client.models.list():
    print(m.name)
"""

# 🔹 Cliente OpenAI (solo si USE_AI = True)
# if USE_AI:
#     client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# =========================================================
# 🔹 LECTURA DE ARCHIVO
# =========================================================
def read_txt_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    except FileNotFoundError:
        print(f"❌ Error: El archivo '{file_path}' no fue encontrado.")
        return None

    except Exception as e:
        print(f"⚠️ Ocurrió un error inesperado: {e}")
        return None


# =========================================================
# 🔹 MOCK LOCAL
# =========================================================
def extract_with_mock(text_content):
    simulated_response = {
        "client_name": None,
        "amount": None,
        "date": None,
        "request_type": None
    }

    lines = text_content.split("\n")

    for line in lines:
        if "Cliente:" in line:
            simulated_response["client_name"] = line.replace("Cliente:", "").strip()

        elif "Monto:" in line:
            simulated_response["amount"] = line.replace("Monto:", "").strip()

        elif "Fecha:" in line:
            simulated_response["date"] = line.replace("Fecha:", "").strip()

        elif "Tipo:" in line:
            simulated_response["request_type"] = line.replace("Tipo:", "").strip()

    return simulated_response


# =========================================================
# 🔹 OPENAI (PREPARADO PERO DESACTIVADO)
# =========================================================
"""
def extract_with_openai(text_content):

    prompt = f\"\"\"
    You are a financial data extraction system.

    Extract the following fields:
    - client_name
    - amount
    - date
    - request_type

    Return ONLY valid JSON.
    If missing, use null.

    Text:
    {text_content}
    \"\"\"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You extract structured financial data."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    ai_output = response.choices[0].message.content.strip()
    return json.loads(ai_output)
"""

# =========================================================
# 🔹 SIMULACIÓN DE RESPUESTA IA (puede devolver texto inválido)
# =========================================================
def simulate_ai_response(text_content, force_invalid=False):
    """
    Simula respuesta de una IA.
    Si force_invalid=True, devuelve texto normal (no JSON).
    """

    if force_invalid:
        return "El cliente Juan Pérez envió una factura por 1500 pesos el 14 de febrero."

    # Respuesta JSON válida simulada
    return json.dumps({
        "client_name": "Juan Pérez",
        "amount": "1,500 MXN",
        "date": "14/02/2026",
        "request_type": "Factura"
    })


# =========================================================
# 🔹 GEMINI
# =========================================================
def extract_with_gemini(text_content, max_retries=2):
    print("🤖 Usando Gemini REAL con SDK nuevo...")

    prompt = f"""
    Extrae la siguiente información del texto fiscal mexicano.

    Devuelve EXCLUSIVAMENTE un JSON válido.
    No agregues explicaciones.
    No agregues texto adicional.
    No uses markdown.
    No uses ```json.
    Solo devuelve el objeto JSON puro.

    Formato exacto esperado:

    {{
     "client_name": "",
     "amount": "",
     "date": "",
     "request_type": ""
    }}

    Texto:
    {text_content}
    """


    for attempt in range(max_retries + 1):
        print(f"🤖 Intento {attempt + 1} con Gemini...")

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        print("📦 RESPUESTA CRUDA GEMINI:")
        print(response.text)


        raw_text = response.text.strip()

        # Si viene con ```json lo limpiamos
        if raw_text.startswith("```"):
            raw_text = raw_text.split("```")[1]

        try:
            data = json.loads(raw_text)
            print("✅ JSON válido recibido.")
            return data
        except json.JSONDecodeError:
            print("❌ Gemini devolvió texto no estructurado.")

    raise ValueError("🚨 Error: Gemini no devolvió JSON válido después de reintentos.")



# =========================================================
# 🔹 EXTRACCIÓN CON CONTROL DE JSON ESTRICTO
# =========================================================
def extract_with_simulated_ai(text_content, max_retries=1, force_invalid=False):
    """
    Intenta convertir respuesta IA en JSON.
    Reintenta si falla.
    """

    attempts = 0

    while attempts <= max_retries:
        print(f"🤖 Intento {attempts + 1} de extracción con IA simulada...")

        ai_output = simulate_ai_response(text_content, force_invalid=force_invalid)

        try:
            parsed = json.loads(ai_output)
            return parsed

        except json.JSONDecodeError:
            print("❌ La IA devolvió texto no estructurado.")
            attempts += 1

    raise ValueError("🚨 Error: La IA no devolvió JSON válido después de reintentos.")


# =========================================================
# 🔹 FUNCIÓN PRINCIPAL DE EXTRACCIÓN
# =========================================================
def extract_data(text_content):
    """
    Decide automáticamente si usar IA real o mock local.
    """

    if USE_AI:
        print("🤖 Usando IA simulada con validación estricta...")
        return extract_with_gemini(text_content)
        #return extract_with_simulated_ai(text_content, max_retries=1, force_invalid=True)
    else:
        print("🧪 Usando extracción mock local...")
        return extract_with_mock(text_content)


# =========================================================
# 🔹 VALIDACIÓN SIMPLE
# =========================================================
def validate_data(data):
    """
    Validación básica:
    - Verifica que los campos existan
    - Imprime advertencia si están vacíos
    """

    required_fields = ["client_name", "amount", "date", "request_type"]

    missing_fields = []

    for field in required_fields:
        if not data.get(field):
            missing_fields.append(field)

    if missing_fields:
        print(f"⚠️ Campos faltantes: {', '.join(missing_fields)}")

    return data


# =========================================================
# 🔹 MAIN
# =========================================================
if __name__ == "__main__":

    file_content = read_txt_file("sample.txt")

    if file_content:
        print("📄 Archivo leído correctamente.\n")

    try:
        extracted_data = extract_data(file_content)

        if extracted_data:
            extracted_data = validate_data(extracted_data)

            print("\n✅ Datos estructurados:")
            print(json.dumps(extracted_data, indent=4, ensure_ascii=False))
        else:
            print("No se pudieron extraer datos.")

    except ValueError as e:
        print(f"\n🚨 Error controlado: {e}")

else:
    print("No se pudo leer el archivo.")

