<!DOCTYPE html>
<html lang="PT-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ quiz.titulo }} - Quizzer</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="quiz-container">
        <main class="card-questao">
            <div class="topo-questao">
                <span id="badge-topico">Tópico</span>
                <span id="contador">Questão 1 de {{ quiz.questoes | length }}</span>
            </div>

            <h1>{{ quiz.titulo }}</h1>
            <p id="enunciado">Carregando pergunta...</p>

            <div id="lista-alternativa">
                <button class="alternativa" id="alternativaA" onclick="verificarResposta(0)">alternativa A</button>
                <button class="alternativa" id="alternativaB" onclick="verificarResposta(1)">alternativa B</button>
                <button class="alternativa" id="alternativaC" onclick="verificarResposta(2)">alternativa C</button>
                <button class="alternativa" id="alternativaD" onclick="verificarResposta(3)">alternativa D</button>
            </div>

            <div id="caixa-explicacao" style="display: none;">
                <strong id="status-resposta"></strong>
                <p id="explicacao"></p>
            </div>


            <div class="navegacao-questao">
                
                <button id="proxima-questao" onclick="proximaQuestao()">Próxima Questão</button>
                <button id="questao-anterior" onclick="questaoAnterior()">Questão Anterior</button>
            </div>

        </main>

        <div class="cartao-resposta">
            <div id="grade-questoes"></div>
        </div>
    </div>

    <form id="form-resultado" action="/congratulations" method="POST", display="none">
       <input type="hidden" 
       name="dados_quiz" 
       id="input-dados-resultado">
    </form>

    <!-- AQUI: Logo antes de fechar o </body> -->
    <script id="dados-quiz" type="application/json">
        {{ quiz | tojson }}
    </script>

    <script>
       const quiz = JSON.parse(document.getElementById('dados-quiz').textContent);
        const questoes = quiz.questoes;
        let questaoAtual = 0;
        let respostasUsuario = new Array(questoes.length).fill(null);

        const idsBotoes = ['alternativaA', 'alternativaB', 'alternativaC', 'alternativaD'];
        const letras = ['A', 'B', 'C', 'D'];

        function carregarQuestao() {
            const questao = questoes[questaoAtual];
            document.getElementById('enunciado').textContent = questao.enunciado;
            document.getElementById('badge-topico').textContent = questao.topico;
            document.getElementById('contador').textContent = `Questão ${questaoAtual + 1} de ${questoes.length}`;

            for (let i = 0; i < 4; i++) {
                const botao = document.getElementById(idsBotoes[i]);
                botao.textContent = questao.alternativas[i];
                botao.disabled = false;
                botao.classList.remove('correta', 'incorreta');
            }

            document.getElementById('caixa-explicacao').style.display = 'none';

            // Agora roda toda vez que troca de questão
            document.getElementById('questao-anterior').disabled = questaoAtual === 0;
            const btnProxima = document.getElementById('proxima-questao');
            btnProxima.textContent = questaoAtual < questoes.length - 1
                ? 'Próxima Questão'
                : 'Finalizar Quiz';
        }

        function verificarResposta(indiceEscolhido) {
            const questao = questoes[questaoAtual];
            const acertou = indiceEscolhido === questao.indice_correta;

            respostasUsuario[questaoAtual] = indiceEscolhido;

            for (let i = 0; i < 4; i++) {
                const botao = document.getElementById(idsBotoes[i]);
                botao.disabled = true;

                if (i === questao.indice_correta) {
                    botao.classList.add('correta');
                } else if (i === indiceEscolhido) {
                    botao.classList.add('incorreta');
                }
            }

            document.getElementById('status-resposta').textContent = acertou
                ? 'Correto!'
                : 'Incorreta! A resposta correta é: ' + letras[questao.indice_correta];
            document.getElementById('explicacao').textContent = questao.explicacao;
            document.getElementById('caixa-explicacao').style.display = 'block';
        }

        function proximaQuestao() {
            if (questaoAtual < questoes.length - 1) {
                questaoAtual++;
                carregarQuestao();
            } else {
                finalizarQuiz();
            }
        }

        function questaoAnterior() {
            if (questaoAtual > 0) {
                questaoAtual--;
                carregarQuestao();
            }
        }

        function finalizarQuiz() {
            let acertos = 0;
            const erros = [];

            questoes.forEach((q, i) => {
                if (respostasUsuario[i] === q.indice_correta) {
                    acertos.push = 0;
                } else {
                    erros.push({
                        topico: q.topico,
                        enunciado: q.enunciado
                    });
                }
            });

            const payload = {
                titulo: quiz.titulo,
                total: questoes.length,
                acertos: acertos,
                erros: erros
            };

            document.getElementById('input-dados-resultado').value = JSON.stringify(payload);
            document.getElementById('form-resultado').submit();
        }

        if (quiz.erro) {
            document.getElementById('enunciado').textContent = quiz.erro;
        } else if (questoes && questoes.length > 0) {
            carregarQuestao();
        } else {
            document.getElementById('enunciado').textContent = 'Nenhuma questão disponível.';
        }

    </script>
</body>
</html>
