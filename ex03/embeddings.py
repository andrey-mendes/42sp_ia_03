import sys
import torch
from sentence_transformers import SentenceTransformer

# MAIN
if __name__ == "__main__":

    # Lista de frases modelo
    frases = [
        "O cachorro correu pelo parque atrás da bola azul.",
        "Ontem a bolsa de valores fechou em queda após anúncio do governo.",
        "O vulcão entrou em erupção, iluminando o céu noturno com lava.",
        "Aprender programação em Python pode abrir muitas portas no mercado de trabalho.",
        "O café recém-moído tem um aroma que desperta memórias da infância.",
        "Cientistas descobriram uma nova espécie de peixe em águas profundas.",
        "A final da Copa foi decidida nos pênaltis, com muita emoção na torcida.",
        "O conceito de buracos negros desafia nossa compreensão do espaço-tempo.",
        "O artista usou realidade aumentada para criar uma exposição interativa.",
        "A meditação diária ajuda a reduzir o estresse e aumentar a concentração."
    ]

    if len(sys.argv) > 1:
        # Definição do modelo "paraphrase-multilingual-MiniLM-L12-v2"
        model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
        # Calcula embeddings chamando o modelo
        embeddings = model.encode(frases)
        user_embeddings = model.encode(sys.argv[1])

        # Calcula as 'embedding similarities'
        similarities = model.similarity(user_embeddings, embeddings)
        # Verifica os maiores valores retornados na similaridade comparando o input com as frases
        values, indexes = torch.topk(similarities, 3)

        # Converte para lista
        values = values.tolist()
        indexes = indexes.tolist()

        # Converte para lista e apresenta mensagem no prompt
        for i in range(3):
            value = values[0][i]
            index = indexes[0][i]
            # Apresenta mensagens
            print(f"{frases[index]} (score {value:.4f})")
    else:
        print("Aguardando formato:\n > python3 embeddings.py <tema>")