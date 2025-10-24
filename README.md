# Projeto QS - Sistema Faculdade (Flask + SQLite)

Como executar (local):

1. Crie e ative um virtualenv:
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Unix / Mac
   source .venv/bin/activate
2. Instale dependências:
   pip install -r requirements.txt
3. Crie o banco (opcional, o projeto já inclui um arquivo SQLite com as tabelas):
   python init_db.py
4. Execute o servidor Flask:
   python app.py
5. Abra no navegador: http://127.0.0.1:5000

Observações:
- Para integrar com Groq AI, edite o trecho em app.teacher_create_test e adicione a chamada HTTP para a API do Groq com sua chave.
- Em produção, use HTTPS, proteções CSRF e melhorias de segurança.
