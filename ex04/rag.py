import sys
import torch
# IA
from config import API_KEY
from google import genai

from sentence_transformers import SentenceTransformer

# Função para realizar a chamada da IA para o modelo Gemini Flash 2.5
def consultaIA(prompt):
    # Busca a chave API no arquivo de configuração
    client = genai.Client(api_key=API_KEY)
    # Realiza a chamada enviando o modelo Gemini Flash 2.5
    response = client.models.generate_content(
        model = "gemini-2.5-flash",
        contents = prompt
    )
    # Retorna a resposta retornada pela IA
    return response.text

# MAIN
if __name__ == "__main__":
    # Declaração de variáveis
    context = []

    if len(sys.argv) > 1:
        # Lista de frases
        frases = []
        with open('ex04/orbit_motordrones.txt', 'r') as f:
            for row in f:
                # Adiciona as linhas do arquivo na lista
                frases.append(row.strip())
            
        # Definição do modelo "paraphrase-multilingual-MiniLM-L12-v2"
        model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
        # Calcula embeddings chamando o modelo
        embeddings = model.encode(frases)
        user_embeddings = model.encode(sys.argv[1])

        # Calcula as 'embedding similarities' comparando o input com as linhas do arquivo
        similarities = model.similarity(user_embeddings, embeddings)
        # Verifica os maiores valores retornados na similaridade
        values, indexes = torch.topk(similarities, 5)

        # Converte para lista
        values = values.tolist()
        indexes = indexes.tolist()

        print("--- Linhas relevantes recuperadas: ----")
        # Converte para lista e apresenta mensagem no prompt
        for i in range(3):
            index = indexes[0][i]
            # Apresenta mensagens
            print(f"{frases[index]}")
            context.append(frases[index])

        print("----------------------------------------")

        # Chama o GEMINI passando os contextos recuperados do arquivo
        response = consultaIA(f"Você é um Representante Comercial da empresa 'Orbit Motordrones' e está recebendo as seguintes informações do contexto '{context}'. Tendo essa base, responda a pergunta de forma direta e breve: {sys.argv[1]}")

        print(response)


        
    else:
        print("Aguardando formato:\n > python3 rag.py <pergunta>")
