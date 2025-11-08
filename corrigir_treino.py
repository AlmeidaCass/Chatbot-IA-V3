# corrigir_treino.py (Versão com Debug)

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import joblib

print("Iniciando o treinamento do modelo de intenção...")

# 2. Nossos dados de treinamento (CONTAGEM 98/98 VERIFICADA)
dados_de_treino = {
    "frases": [
        # Intenção: saudacao (7)
        "oi", "olá", "bom dia", "boa tarde", "boa noite", "e aí", "opa",
        
        # Intenção: despedida (7)
        "tchau", "até logo", "valeu", "obrigado", "obrigada", "até mais", "flw",
        
        # Intenção: acesso_sistemas (11)
        "estoque", "orçamento", "autonomo", "sistema fora do ar",
        "não consigo logar no sistema", "link não funciona", "link do estoque", "link do orcamento",
        "usuário e senha inválidos no sistema", "não consigo fazer as Ops", "ops",
        
        # Intenção: problema_conexao (9)
        "sem internet", "internet caiu", "internet caindo muito", "sem wi-fi", "wifi nao funciona",
        "computador sem internet", "não conecta", "problema de rede", "nao consigo acessar nada",
        
        # Intenção: problema_excel (9)
        "excel", "planilha", "excel travou", "excel congelou", "ação OLÉ", "ole",
        "não consigo abrir arquivo excel", "excel está aguardando", "excel parou de funcionar",
        
        # Intenção: suporte_sala_aula (16)
        "professor", "sala 218", "sala CT2", "sala 200B", "preciso de ajuda na sala", "aula", "palestra",
        "sem áudio na sala", "microfone", "microfone de lapela", "problema na projeção",
        "não consigo projetar", "filme", "adblock", "notebook para sala", "transmissão", "youtube",
        
        # Intenção: problema_hardware (13)
        "mouse", "mouse ruim", "trocar mouse", "cabo do monitor", "mau contato",
        "computador não liga", "PC não liga", "meu pc nao quer ligar",
        "sem áudio no computador", "saída de som", "adaptador HDMI", "scanner", "instalar câmera",
        
        # Intenção: problema_impressora (6)
        "impressora", "impressora não funciona", "instalar impressora", "configurar impressora",
        "impressora sem tinta", "não imprime",
        
        # Intenção: problema_login_pc (8)
        "login", "senha", "nao consigo logar no pc", "nao entro no windows", "login no computador",
        "usuário e senha inválidos no PC", "senha do pc", "resetar senha do pc",
        
        # Intenção: problema_email (7)
        "email", "academicoffice", "pedindo código", "autenticação de dois fatores",
        "email nao funciona", "outlook travou", "nao recebo email",
        
        # Intenção: solicitar_vpn (5)
        "preciso de acesso a vpn", "como instalar a vpn?",
        "onde eu baixo a vpn?", "problema com a vpn"
    ],
    "intencoes": [
        # Intenção: saudacao (7)
        "saudacao", "saudacao", "saudacao", "saudacao", "saudacao", "saudacao", "saudacao",
        
        # Intenção: despedida (7)
        "despedida", "despedida", "despedida", "despedida", "despedida", "despedida", "despedida",
        
        # Intenção: acesso_sistemas (11)
        "acesso_sistemas", "acesso_sistemas", "acesso_sistemas", "acesso_sistemas", "acesso_sistemas",
        "acesso_sistemas", "acesso_sistemas", "acesso_sistemas", "acesso_sistemas", "acesso_sistemas", "acesso_sistemas",
        
        # Intenção: problema_conexao (9)
        "problema_conexao", "problema_conexao", "problema_conexao", "problema_conexao", "problema_conexao",
        "problema_conexao", "problema_conexao", "problema_conexao", "problema_conexao",
        
        # Intenção: problema_excel (9)
        "problema_excel", "problema_excel", "problema_excel", "problema_excel", "problema_excel", "problema_excel",
        "problema_excel", "problema_excel", "problema_excel",
        
        # Intenção: suporte_sala_aula (16)
        "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula",
        "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula",
        "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula", "suporte_sala_aula",
        "suporte_sala_aula",
        
        # Intenção: problema_hardware (13)
        "problema_hardware", "problema_hardware", "problema_hardware", "problema_hardware", "problema_hardware",
        "problema_hardware", "problema_hardware", "problema_hardware", "problema_hardware", "problema_hardware",
        "problema_hardware", "problema_hardware", "problema_hardware",
        
        # Intenção: problema_impressora (6)
        "problema_impressora", "problema_impressora", "problema_impressora", "problema_impressora",
        "problema_impressora", "problema_impressora",
        
        # Intenção: problema_login_pc (8)
        "problema_login_pc", "problema_login_pc", "problema_login_pc", "problema_login_pc", "problema_login_pc",
        "problema_login_pc", "problema_login_pc", "problema_login_pc",
        
        # Intenção: problema_email (7)
        "problema_email", "problema_email", "problema_email", "problema_email", "problema_email", "problema_email",
        "problema_email",
        
        # Intenção: solicitar_vpn (5)
        "solicitar_vpn", "solicitar_vpn", "solicitar_vpn", "solicitar_vpn", "solicitar_vpn"
    ]
}

# --- NOSSO TESTE DE DEBUG ---
num_frases = len(dados_de_treino["frases"])
num_intencoes = len(dados_de_treino["intencoes"])

print(f"\n--- DEBUG ---")
print(f"Número de Frases: {num_frases}")
print(f"Número de Intenções: {num_intencoes}")

if num_frases != num_intencoes:
    print("\nERRO DE CONTAGEM DETECTADO! As listas têm tamanhos diferentes.")
    print("Por favor, verifique o código.")
    exit() # Para o script aqui se estiver errado

print("Contagem verificada. Listas têm o mesmo tamanho.\n")
# --- FIM DO DEBUG ---


# 3. Criar o DataFrame
df = pd.DataFrame(dados_de_treino)

X = df['frases']
y = df['intencoes']

# 4. Criar o "Pipeline" do Modelo
model = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000, C=1.0))

print("Treinando o modelo com os novos dados...")
model.fit(X, y)

# 5. Salvar o Modelo (O Pipeline Inteiro)
joblib.dump(model, 'bot_model.joblib')

print("Treinamento concluído!")
print("Modelo salvo como 'bot_model.joblib'")

# --- Teste rápido para ver se funcionou ---
print("\n--- Testando o modelo treinado ---")
frases_teste = [
    "bom dia",
    "o link do estoque nao funciona",
    "excel congelou de novo",
    "o pc nao liga"
]
previsoes = model.predict(frases_teste)
for frase, intencao in zip(frases_teste, previsoes):
    print(f"Frase: '{frase}' -> Intenção: {intencao}")