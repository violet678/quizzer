import json
import os
from dotenv import load_dotenv
from flask import Flask, render_template, request
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel

load_dotenv()

app = Flask(__name__)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELOS = ["gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash"
    ]


class Questao(BaseModel):
    enunciado: str
    alternativas: list[str]
    indice_correta: int
    topico: str
    explicacao: str


class QuizGerado(BaseModel):
    titulo: str
    questoes: list[Questao]


def gerar_questoes_gemini(
    serie: str,
    materia: str,
    assunto: str,
    conhecimento: str,
    num_perguntas: int,
) -> dict:
    prompt = f"""
    Crie um quiz educativo em português do Brasil com {num_perguntas} questões
    de múltipla escolha (4 alternativas cada, sem letras A/B/C/D no texto).
    - Série/Nível: {serie}
    - Matéria: {materia}
    - Assunto: {assunto}
    - Nível de dificuldade: {conhecimento}

    Para cada questão, informe:
    - enunciado: a pergunta clara e bem formulada
    - alternativas: lista com exatamente 4 opções
    - indice_correta: número de 0 a 3 indicando qual alternativa é a certa
    - topico: o subtema específico daquela questão
    - explicacao: explicação curta e direta (máximo 2 frases) do porquê a
      resposta está certa
    """

    for modelo in MODELOS:
        print(f"tentando gerar quiz com o modelo: {modelo}")
        
        try:
            resposta = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=QuizGerado,
                    temperature=0.7,
                    thinking_config=types.ThinkingConfig(thinking_budget=0),
                ),
            )
            return json.loads(resposta.text or "{}")
        except APIError as e:
            print(f"Erro real: {e}")
            continue

    return {
        "erro": "Servidores em desenvolvimento no momento. Tente novamente em instantes."
    }


@app.route("/")
def inicio():
    return render_template("menu.html")


@app.route("/gerar_quiz", methods=["POST"])
def gerar_quiz():
    serie = request.form.get("serie", "")
    materia = request.form.get("materia", "")
    assunto = request.form.get("assunto", "")
    conhecimento = request.form.get("conhecimento", "iniciante")
    num_perguntas = int(request.form.get("num_perguntas", 5))

    quiz = gerar_questoes_gemini(
        serie, materia, assunto, conhecimento, num_perguntas
    )
    return render_template("quiz.html", quiz=quiz)


if __name__ == "__main__":
    app.run(debug=True)
