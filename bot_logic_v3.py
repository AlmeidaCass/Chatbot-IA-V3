# bot_logic_v3.py (Atualizado com Análise de Logs)

import joblib
import time

# --- 1. Carregar o nosso modelo de ML (treinado com 'train_model.py') ---
try:
    model = joblib.load('bot_model.joblib')
    print("Modelo de ML (bot_model.joblib) carregado com sucesso.")
except FileNotFoundError:
    print("ERRO: Arquivo 'bot_model.joblib' não encontrado.")
    print("Por favor, rode o script 'train_model.py' primeiro.")
    model = None

# --- 2. Dicionário de Respostas (BASEADO NA SUA ANÁLISE) ---
intent_para_resposta = {
    # --- Intenções Básicas ---
    "saudacao": "Olá! Sou o bot de suporte de TI. Como posso ajudar?",
    "despedida": "Até mais! Qualquer coisa, é só chamar.",
    "nao_entendeu": "Desculpe, não entendi. Você pode tentar reformular? Eu respondo sobre sistemas (Estoque, Orçamento), conexão, Excel, salas de aula, hardware e logins.",

    # --- Intenções Específicas da Empresa (da sua análise) ---
    "acesso_sistemas": "Olá! Houve uma atualização nos links de acesso aos sistemas. Por favor, certifique-se de que está usando os novos endereços da intranet:\n"
                       "ORÇAMENTO: http://orcamento:8089/orcamento-web\n"
                       "ESTOQUE: http://estoque:8089/estoque-web\n"
                       "AUTÔNOMO: http://autonomo:8089/autonomo-web\n"
                       "Os links antigos (na nuvem) foram desativados. Se mesmo usando os links novos o problema persistir, por favor, me avise.",

    "problema_conexao": "Entendido. Por favor, tente este passo simples primeiro: reinicie o seu computador.\n"
                        "Se você estiver conectado via Wi-Fi, tente se conectar à rede cabeada (se disponível) ou vice-versa.\n"
                        "Se o problema continuar após reiniciar, por favor, me informe sua localização (sala/andar) para eu verificar se é um problema geral ou apenas no seu equipamento.",

    "problema_excel": "Problemas com o Excel podem ser complexos, mas vamos tentar o básico:\n"
                      "1. Tente fechar o Excel completamente. Se ele travou, use o 'Gerenciador de Tarefas' (Ctrl + Shift + Esc) para finalizar o processo 'Excel'.\n"
                      "2. Reinicie o seu computador. Isso costuma resolver o erro da 'Ação OLÉ'.\n"
                      "3. Se você não consegue abrir um arquivo específico, tente abrir o Excel primeiro e, em seguida, vá em 'Arquivo' > 'Abrir' e localize o documento.\n"
                      "Se o problema persistir, um técnico precisará verificar.",

    "suporte_sala_aula": "Recebido. Estamos enviando um técnico para a sala informada para prestar suporte ao evento/aula. Por favor, aguarde.",

    "problema_hardware": "Para problemas de hardware (equipamentos físicos como mouse, cabos, monitor ou computador que não liga), precisarei enviar um técnico ao local.\n"
                         "(Se for áudio no PC): Por favor, verifique se o som não está no 'Mudo' e se o dispositivo de saída correto (ícone de alto-falante) está selecionado.\n"
                         "(Se for outro hardware): Por favor, confirme sua sala/localização.",

    "problema_impressora": "Para problemas na impressora (como instalação, falta de tinta ou não imprimir), precisarei de mais detalhes ou enviar um técnico.\n"
                           "Por favor, confirme sua sala/localização e o código da impressora (ex: 'HP-FINAN').",
    
    "problema_login_pc": "Se você não consegue logar no computador (PC/notebook), verifique se a tecla 'Caps Lock' não está ativa e tente digitar a senha novamente.\n"
                         "Se persistir, um técnico precisará verificar.",
    
    "problema_email": "Se o seu e-mail (Outlook/AcademicOffice) está pedindo um código, trata-se da autenticação de dois fatores; verifique seu aplicativo autenticador ou SMS.\n"
                      "Se o Outlook não abre ou travou, tente reiniciar o computador. Se não funcionar, por favor, me avise.",

    "solicitar_vpn": "Para instalar ou configurar a VPN, siga o guia completo em [link-do-guia-da-vpn].",

    # --- Intenções de Contexto (para perguntas de seguimento) ---
    "configurar_impressora": "Para configurar a impressora no seu notebook, siga o guia em [link-do-guia-de-impressoras].",
    "configurar_vpn": "Para configurar a VPN, o guia de instalação é o [link-do-guia-da-vpn]. Está com algum problema específico?"
}


# --- 3. O Gestor de Contexto (A "Memória") ---
# (Sem alterações aqui, o código é o mesmo de antes)
conversation_contexts = {}
CONTEXT_TIMEOUT_SECONDS = 300 # O contexto expira em 5 minutos

def get_contexto(user_id):
    contexto_atual = conversation_contexts.get(user_id, {})
    agora = time.time()
    ultimo_uso = contexto_atual.get('timestamp', 0)
    
    if (agora - ultimo_uso) > CONTEXT_TIMEOUT_SECONDS:
        conversation_contexts[user_id] = {}
        return {}
        
    return contexto_atual

def set_contexto(user_id, ultimo_topico):
    conversation_contexts[user_id] = {
        'ultimo_topico': ultimo_topico,
        'timestamp': time.time()
    }

# --- 4. A Função Principal de Processamento ---
def processar_mensagem(user_id, texto_mensagem):
    if model is None:
        return "Erro: O modelo de IA não está carregado. Contate o administrador."

    texto_limpo = texto_mensagem.lower()
    
    # 1. Prever a intenção (usando o modelo de ML)
    intencao = model.predict([texto_limpo])[0]
    
    # 2. Lógica de Contexto
    contexto_atual = get_contexto(user_id)
    ultimo_topico = contexto_atual.get('ultimo_topico')

    if intencao == "nao_entendeu": 
        if ("configurar" in texto_limpo or "instalar" in texto_limpo):
            if ultimo_topico == "problema_impressora":
                intencao = "configurar_impressora"
            elif ultimo_topico == "solicitar_vpn":
                intencao = "configurar_vpn"
    
    # 3. Buscar a resposta
    resposta = intent_para_resposta.get(intencao, intent_para_resposta["nao_entendeu"])
    
    # 4. Atualizar o contexto ANTES de responder
    # (Adicionei as suas novas intenções à lista de "tópicos")
    topicos_principais = [
        "acesso_sistemas", "problema_conexao", "problema_excel", 
        "suporte_sala_aula", "problema_hardware", "problema_impressora",
        "problema_login_pc", "problema_email", "solicitar_vpn"
    ]
    
    if intencao in topicos_principais:
        set_contexto(user_id, intencao)
    elif intencao == "despedida" or intencao == "saudacao":
        set_contexto(user_id, None) # Limpa o contexto
        
    return resposta