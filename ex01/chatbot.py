from config import API_KEY

from google import genai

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
    # Lista de dicionarios contendo o contexto 
    context = []

    # Realiza a primeira pergunta    
    print("Q:", end=" ")
    question = input()

    # Enquanto a pergunta não for bye, continua aguardando
    while(question != "bye"):
            # Apresenta resposta pra questão
            answer = consultaIA(f"Verifique o contexto {context} e caso não encontre a informação no contexto, busque e adicione o dado a ele. Aqui temos os papeis system (comportamento esperado do modelo), user (representa a pergunta do usuário) e assistant (representa a resposta gerada pelo modelo). Portanto, informe com no máximo 20 palavras e de forma direta: {question}")
            print(f"A: {answer}\n")

            # Adiciona o dicionario ao contexto
            context.append({
                    "system": "Informe de forma breve e responda de forma direta a pergunta apresentada depois de 'informe'",
                    "user": question,
                    "assistant": answer
            })

            print("Q:", end=" ")
            question = input()