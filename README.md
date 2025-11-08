# Projeto Avançado: Chatbot Conversacional com Gestão de Contexto (Memória)

Este projeto é a terceira e mais avançada iteração do meu chatbot de suporte de TI. O objetivo foi resolver a maior limitação dos bots de FAQ tradicionais: a falta de memória.

Este bot é capaz de manter um **diálogo contextual**, compreendendo perguntas de seguimento ambíguas (como "e como configuro *ela*?") com base no tópico da conversa anterior.

## O Problema do Bot v2 (Sem Estado)

O bot v2 (baseado em intenção) era "stateless" (sem estado). Cada mensagem era tratada de forma 100% independente.

* **Usuário:** "Onde fica a impressora do financeiro?"
* **Bot (v2):** "Fica no 3º andar, ao lado da sala de reunião."
* **Usuário:** "E como eu configuro *ela*?"
* **Bot (v2):** `Desculpe, não entendi.` (Falha: o bot não sabe o que "ela" significa).

## A Solução do Bot v3 (Com Contexto)

Implementei um **Gestor de Contexto** diretamente na lógica do bot (`bot_logic_v3.py`).

1.  **Identificação do Utilizador:** O servidor Flask (`app.py`) agora extrai o `user_id` (`sender['name']`) de cada mensagem recebida.
2.  **Memória de Curto Prazo:** Foi criado um dicionário global (`conversation_contexts`) que armazena o "último tópico principal" de cada utilizador (`user_id`).
    * `'users/1111111': {'ultimo_topico': 'problema_impressora', 'timestamp': 167...}`
3.  **Expiração do Contexto:** Para evitar que o contexto fique "preso" para sempre, ele expira automaticamente após 300 segundos (5 minutos) de inatividade.
4.  **Lógica de Decisão Avançada:**
    * Se o modelo de ML (`TfidfVectorizer` + `LogisticRegression`) falhar em encontrar uma intenção (`nao_entendeu`)...
    * ...o bot verifica o contexto. Se a mensagem contiver "configurar" e o `ultimo_topico` for "problema_impressora", a intenção é **sobrescrita** para `configurar_impressora`.
    * Isto permite que o bot responda corretamente à pergunta "e como configuro *ela*?".

## Melhorias Adicionais

Durante este upgrade, duas outras melhorias importantes foram implementadas:

1.  **Upgrade do Modelo (TF-IDF):** O `train_model.py` foi atualizado para usar `TfidfVectorizer` em vez de `CountVectorizer`. O TF-IDF é mais inteligente, pois dá mais peso a palavras raras e importantes (como "senha") e menos peso a palavras comuns (como "problema").
2.  **Correção de Encoding (UTF-8):** O `app.py` foi modificado para parar de usar `jsonify` e, em vez disso, construir um objeto `Response` manualmente, forçando a codificação `charset=utf-8` e `ensure_ascii=False`. Isto corrige a exibição de caracteres especiais (ç, ã, á) em clientes de API.

## Estrutura de Ficheiros

* **`train_model.py`:** Script de treino. Agora usa `TfidfVectorizer`. Deve ser executado 1 vez (ou sempre que os dados de treino mudarem) para criar o `bot_model.joblib`.
* **`bot_model.joblib`:** O "cérebro" de ML treinado e salvo.
* **`bot_logic_v3.py`:** O novo cérebro. Contém toda a lógica de processamento, incluindo o carregamento do modelo e a gestão de contexto.
* **`app.py`:** O servidor Flask. Agora extrai o `user_id`, importa do `bot_logic_v3` e gere o encoding UTF-8.
* **`teste.http`:** Ficheiro de teste para o REST Client (VS Code) simular uma conversa em dois passos.

## Tecnologias Utilizadas

* **Python 3**
* **Flask**: Para o servidor web/API.
* **Scikit-learn**:
    * `TfidfVectorizer`: Para vetorização de texto avançada.
    * `LogisticRegression`: O modelo de ML para classificação.
    * `Pipeline`: Para unir o vetorizador e o modelo.
* **Pandas**: Usado no script de treino.
* **Joblib**: Para salvar e carregar o modelo de ML.

## Como Executar o Projeto

### 1. Pré-requisitos (Numa máquina nova)

```bash
# Instala todas as dependências do projeto
pip install flask pandas scikit-learn joblib
```

### 2. Treinar o Modelo

Execute este comando **uma vez** para criar o ficheiro `bot_model.joblib`:

```bash
python train_model.py
```

### 3. Iniciar o Servidor

Após o treino, inicie o servidor Flask:

```bash
python app.py
```
*O servidor estará a "ouvir" em `http://localhost:5000/`*

### 4. Testar o Contexto (com REST Client)

Use um ficheiro `teste.http` para simular uma conversa. Note o uso do **mesmo `sender.name`** nas duas requisições.

**Requisição 1: Estabelecer o Contexto**
```http
### TESTE 1: Estabelecer o contexto "Impressora"
POST http://localhost:5000/
Content-Type: application/json

{
    "type": "MESSAGE",
    "message": {
        "text": "@MeuBot a impressora do financeiro não funciona",
        "sender": {
            "name": "users/123456" 
        }
    }
}
```
*(Resposta esperada: A ajuda normal sobre impressoras)*

**Requisição 2: Usar o Contexto**
```http
### TESTE 2: Fazer pergunta ambígua (mesmo user)
POST http://localhost:5000/
Content-Type: application/json

{
    "type": "MESSAGE",
    "message": {
        "text": "@MeuBot como eu faço para instalar ela?",
        "sender": {
            "name": "users/123456"
        }
    }
}
```
*(Resposta esperada: A resposta específica de `configurar_impressora`!)*

