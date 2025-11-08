# app.py (Versão 3.1 - Forçando UTF-8)

from flask import Flask, request, Response
import json # Importamos a biblioteca JSON nativa
from bot_logic_v3 import processar_mensagem 

app = Flask(__name__)
# Não precisamos mais daquela linha de config

@app.route('/', methods=['POST'])
def on_event():
    """ Processa eventos vindos do Google Chat. """
    event_data = request.get_json()

    if event_data['type'] == 'MESSAGE':
        
        texto_da_mensagem = event_data['message'].get('text', '')
        user_id = event_data['message']['sender']['name']
        
        # (Lembre-se de trocar "@NomeDoSeuBotAqui" pelo nome real do seu bot)
        texto_limpo = texto_da_mensagem.replace("@Botzinho", "").strip()

        resposta_texto = processar_mensagem(user_id, texto_limpo)
        
        # --- MUDANÇA AQUI ---
        # Em vez de 'jsonify', vamos construir a resposta manualmente
        
        # 1. Criar o dicionário de resposta
        resposta_dict = {
            "text": resposta_texto
        }
        
        # 2. Converter o dicionário para uma string JSON,
        #    forçando a não usar ASCII (ensure_ascii=False)
        json_string = json.dumps(resposta_dict, ensure_ascii=False)
        
        # 3. Criar e retornar um objeto Response,
        #    definindo manualmente o 'mimetype' e o 'charset'
        return Response(json_string, content_type='application/json; charset=utf-8')

    return Response('{}', content_type='application/json; charset=utf-8')

if __name__ == '__main__':
    app.run(port=5000, debug=True)