# IA
from config import API_KEY
from google import genai
# Formatos
from datetime import datetime
# Banco de dados
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy import Integer, String, Text, DateTime, desc
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy import select

# Classe base
class Base(DeclarativeBase):
    pass

# Classe de mensagens
class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role: Mapped[str] = mapped_column(String(10), nullable=False) # 'user' or 'assistant'
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

# Classe de resumos
class Summary(Base):
    __tablename__ = "summaries"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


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

# Função para incluir registro da tabela no BD
def addTable(session, db_name, role, content) -> None:
    # Cria a mensagem e adiciona a tabela
    if db_name == "Message":
        new_register = Message(role=role, content=content)
    elif db_name == "Summary":
        new_register = Summary(content=content)

    session.add(new_register)
    session.commit()

# Função para retornar os últimos N registros da tabela no BD
def readLastRegisters(session, db_name, number):
    rows = []
    last_rows = {}

    # Lê e apresenta todas as mensagens da tabela Message
    if db_name == "Message":
        last_rows = session.query(Message).order_by(desc(Message.id)).limit(number).all()
        # Transforma o retorno em um dicionário
        for reg in last_rows:
            rows.append({
                "id": reg.id,
                "role": reg.role,
                "content": reg.content
            })
    # Lê e apresenta todas as mensagens da tabela Summary
    elif db_name == "Summary":
        last_rows = session.query(Summary).order_by(desc(Summary.id)).limit(number).all()
        # Transforma o retorno em um dicionário
        for reg in last_rows:
            rows.append({
                "id": reg.id,
                "content": reg.content
            })
    
    return rows

# Função para deletar registros da tabela no banco de dados
def dropMessages(session) -> None:
    # Remove todas as linhas da tabela
    session.query(Message).delete(synchronize_session='fetch') 
    session.commit()

# MAIN
if __name__ == "__main__":
    # Lista de dicionarios contendo o contexto 
    context = []

    # Criação da engine
    engine = create_engine("sqlite:///42sp_ex02.db", echo=False)
    # Criação das tabelas
    Base.metadata.create_all(engine)
    # Inicia sessão
    session = Session(engine)

    # Lê as últimas 10 mensagens/interacoes
    curtoPrazo = readLastRegisters(session, "Message", 10)
    msgCount = len(curtoPrazo)
    # Lê as últimos 10 resumos
    longoPrazo = readLastRegisters(session, "Summary", 10)
    summaryCount = len(longoPrazo)

    # Realiza a primeira pergunta
    print("Q:", end=" ")
    question = input()

    # Enquanto a pergunta não for bye, continua incrementando
    while(question != "bye"):
        curtoPrazo = readLastRegisters(session, "Message", 10)
        msgCount = len(curtoPrazo)

        # Verifica se é o momento de realizar o resumo
        if (msgCount >= 10):
            curtoPrazo = readLastRegisters(session, "Message", 10)
            summary = consultaIA(f"Você recebeu o contexto {curtoPrazo} com os papeis/roles 'user' (pergunta do usuário) e 'assistant' (resposta gerada pela IA). Portanto, gere um resumo do contexto apresentado utilizando o conteudo/content e considere os id como ordem dos fatos (ex: id 2 é resposta da pergunta id 1, etc.)")
            print(f"S: {summary}\n")
            # Adiciona o resumo a tabela no banco de dados
            addTable(session, "Summary", "", summary)
            # Remove as mensagens que foram resumidas da tabela
            dropMessages(session)
            # Lê as últimos 10 resumos
            longoPrazo = readLastRegisters(session, "Summary", 10)
            summaryCount = len(longoPrazo)

        # Apresenta resposta pra questão
        answer = consultaIA(f"<instrucoes>Você recebeu os contexto de curto prazo {curtoPrazo} e longo prazo {longoPrazo}. Caso não encontre a informação no contexto você deve buscar em outras fontes e responder a pergunta. Aqui temos os papeis/roles 'user' (pergunta do usuário) e 'assistant' (resposta gerada pela IA).</instrucoes>\n Portanto, responda com no máximo 20 palavras e de forma direta a pergunta: {question}")
        print(f"A: {answer}\n")
        # Adiciona pergunta e resposta ao banco de dados
        addTable(session, "Message", "user", question)
        addTable(session, "Message", "assistant", answer)

        print("Q:", end=" ")
        question = input()
