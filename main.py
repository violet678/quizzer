import json
import os
import uuid
import plotly.express as px
from dotenv import load_dotenv
from flask import Flask, flash, redirect, url_for, render_template, request
from google import genai
from google.genai import types 
from google.genai.errors import APIError 
from pydantic import BaseModel
from werkzeug.utils import secure_filename

load_dotenv()


app = Flask(__name__)
UPLOAD_FOLDER = os.path.join(app.root_path, 'uploads')
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER




MODELOS = ["gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash"
    ]

ARQUIVO_QUESTOES = "histórico.json"

ALLOWED_EXTENSIONS = {'pdf', 'txt'}


class Questao(BaseModel):
    enunciado: str
    alternativas: list[str]
    indice_correta: int
    topico: str
    explicacao: str


class QuizGerado(BaseModel):
    titulo: str
    questoes: list[Questao]

def salvar_historico(registro: dict):
    historico = []
    if os.path.exists(ARQUIVO_QUESTOES):
        with open(ARQUIVO_QUESTOES, "r", encoding="utf-8") as f:
            historico = json.load(f)

    historico.append(registro)

    with open(ARQUIVO_QUESTOES, "w", encoding="utf-8") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)



def gerar_feedback_gemini(quiz_titulo: str, acertos: int, total_questoes: int, erros: list) -> str:
    if erros:
        lista_erros = "\n".join([f"- {erro}" for erro in erros])
        [f"-({e['topico']}) {e['enunciado']}" for e in erros]
        bloco_erros = f"\n\nQuestões que você errou:\n{lista_erros}"
    else:
        bloco_erros = "\n\nParabéns! Você acertou todas as questões!"



    prompt = f"""
    Crie um feedback motivacional em português do Brasil para um quiz educativo.
    - Título do Quiz: {quiz_titulo}
    - Número de Acertos: {acertos}
    - Total de Questões: {total_questoes}

    O feedback deve ser encorajador, positivo e motivador, destacando o esforço do usuário e incentivando-o a continuar aprendendo.
    evite usar palavras a ecaracteres genenricos como: "aqui vai uma sugestão", geralmente use "mas não desanime" e voce "dominou o tema", e 
    "procure revisar" o tema que a pessoa errou, e não use caracteres como "***" "###" e "**" soltos
    """

    for modelo in MODELOS:
        print(f"tentando gerar feedback com o modelo: {modelo}")
        
        try:
            resposta = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="text/plain",
                    temperature=0.7,
                    thinking_config=types.ThinkingConfig(thinking_budget=0),
                ),
            )
            return resposta.text or ""
        except APIError as e:
            print(f"Erro real: {e}")
            continue

    return "Servidores em desenvolvimento no momento. Tente novamente em instantes."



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
    return render_template("home.html")



@app.route("/menu")
def config_quiz():
    return render_template("menu.html")



def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS #f iltro de segurança para fazer upload de arquivos

@app.route("/biblioteca", methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
      if 'file' not in request.files:
          flash('sem arquivos na biblioteca')
          return  redirect(request.url)
      file = request.files['file']
     
      if file.filename == '' :
          flash('voloque um nome em seu arquivo')          
          return redirect(request.url)
      
      if file and allowed_file(file.filename):
          filename = secure_filename(file.filename)
          file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
          return redirect(url_for('download_file', name=filename))

    arquivos = os.listdir(app.config['UPLOAD_FOLDER'])
    return render_template("biblioteca.html", arquivos=arquivos)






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
    
    quiz["id"] = str(uuid.uuid4())[:8]  # <-- adicione só essa linha aqui
    salvar_historico(quiz)
    return render_template("quiz.html", quiz=quiz)



@app.route("/quiz/<quiz_id>") #opção de refazer o quiz
def refazer_quiz(quiz_id):
    if not os.path.exists(ARQUIVO_QUESTOES):
        return render_template ("erro.html", mensagem="Histórico de quizzes não encontrado."), 404

    with open(ARQUIVO_QUESTOES, "r", encoding="utf-8") as f:
        historico = json.load(f)

    for item in historico:
        if item.get("id") == quiz_id and "questoes" in item:
            return render_template("quiz.html", quiz=item)

        return render_template("erro.html", mensagem="Esse quiz não foi encontrado ou não existe mais."), 404



@app.route("/congratulations", methods=["POST"])
def congratulations():

    dados = json.loads(request.form.get("dados_resultado", "{}"))


    dados = json.loads(request.form.get("dados_quiz", "{}"))
    quiz_id = dados.get("quiz_id", "")
    titulo = dados.get("titulo", "Quiz")
    acertos = int(dados.get("acertos", 0))
    total = int(dados.get("total", 0))
    erros = dados.get("erros", [])


    registro = {
        "data": ("%Y-%m-%d %H:%M"),
        "titulo": titulo, 
        "acertos": acertos, 
        "total": total,
        "percentual": round((acertos / total) * 100, 1) if total > 0 else 0,
    }
    salvar_historico(registro)

    feedback = gerar_feedback_gemini(titulo, acertos, total, erros)



    return render_template (
        "congratulations.html",
        registro=registro,
        feedback=feedback,
        erros=erros,
        quiz_id= quiz_id,
    )





@app.route("/desempenho")
def desempenho():
    if os.path.exists(ARQUIVO_QUESTOES):
        with open(ARQUIVO_QUESTOES, "r", encoding="utf-8") as arquivo:
            historico = json.load(arquivo)
    else:
        historico = []

    # Filtra apenas os quizzes concluídos (ignora os gerados com "questoes")
    resultados = [item for item in historico if "percentual" in item]

    if not resultados:
        return render_template(
            "desempenho.html",
            grafico_tempo=None,
            grafico_materias=None,
        )

    notas = [item["percentual"] for item in resultados]
    # Usa "materia" se existir; caso contrário, cai para "titulo"
    rotulos = [
        item.get("materia")
        for item in resultados
    ]
    tentativas = list(range(1, len(notas) + 1))

    fig_tempo = px.line(
        x=tentativas,
        y=notas,
        labels={"x": "Tentativa", "y": "Nota (%)"},
        title="Desempenho ao longo do tempo",
        markers=False,
    )
    fig_tempo.update_yaxes(range=[0, 105])
    grafico_tempo = fig_tempo.to_html(
        full_html=False,
        include_plotlyjs="cdn" \
        "",
        config={"displayModeBar": False},
    )

    notas_por_categoria = {}
    for item in resultados:
        chave = item.get("materia") or item.get("titulo", "Sem título")
        if chave not in notas_por_categoria:
            notas_por_categoria[chave] = []
        notas_por_categoria[chave].append(item["percentual"])

    categorias = list(notas_por_categoria.keys())
    medias = [
        round(sum(lista) / len(lista), 1)
        for lista in notas_por_categoria.values()
    ]

    fig_materias = px.bar(
        x=categorias,
        y=medias,
        labels={"x": "Matéria / Quiz", "y": "Média (%)"},
        title="Média por matéria",
    )
    fig_materias.update_yaxes(range=[0, 100])
    grafico_materias_html = fig_materias.to_html(
        full_html=False,
        include_plotlyjs=False,
        config={"displayModeBar": False},
    )

    return render_template(
        "desempenho.html",
        grafico_tempo=grafico_tempo,
        grafico_materias=grafico_materias_html,
    )






if __name__ == "__main__":
    app.run(debug=True)