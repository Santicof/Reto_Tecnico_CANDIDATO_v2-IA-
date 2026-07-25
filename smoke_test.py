"""
Smoke test: verifica que el cliente Groq responde correctamente.
Uso: python smoke_test.py
"""
from config import client, MODEL


def main():
    print(f"Usando modelo: {MODEL}")
    print("Enviando petición a Groq...\n")

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": "Respondé solo con 'OK' si podés leer este mensaje.",
            }
        ],
        max_tokens=10,
    )

    reply = response.choices[0].message.content.strip()
    print(f"Respuesta del modelo: {reply}")
    print("\n✓ Conexión con Groq verificada correctamente.")


if __name__ == "__main__":
    main()
