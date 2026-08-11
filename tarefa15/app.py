import os
import base64
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for

load_dotenv()

app = Flask(__name__)
app.debug = True
app.secret_key = os.getenv("FLASK_SECRET_KEY")

oauth = OAuth(app)

oauth.register(
    name='suap',
    client_id=os.getenv("SUAP_CLIENT_ID"),       
    client_secret=os.getenv("SUAP_CLIENT_SECRET"), 
    api_base_url='https://suap.ifrn.edu.br/api/',
    request_token_url=None,
    access_token_method='POST',
    access_token_url='https://suap.ifrn.edu.br/o/token/',
    authorize_url='https://suap.ifrn.edu.br/o/authorize/',
    fetch_token=lambda: session.get('suap_token') if isinstance(session.get('suap_token'), dict) else None
)

# Função auxiliar interna para limpar URLs de imagens corrompidas vindas do SUAP e gerar Base64
def obter_foto_base64(url_foto_relativa):
    if not url_foto_relativa:
        return None
        
    # CORREÇÃO CRÍTICA: Trata caminhos com //, http absoluto ou relativo puro para evitar erros de DNS/Conexão
    if url_foto_relativa.startswith('//'):
        url_completa_foto = f"https:{url_foto_relativa}"
    elif url_foto_relativa.startswith('http'):
        url_completa_foto = url_foto_relativa
    else:
        url_completa_foto = f"https://suap.ifrn.edu.br{url_foto_relativa}"
        
    try:
        img_response = oauth.suap.get(url_completa_foto)
        if img_response.status_code == 200:
            encoded_img = base64.b64encode(img_response.content).decode('utf-8')
            return f"data:image/jpeg;base64,{encoded_img}"
    except Exception:
        pass # Fallback seguro: se falhar o download da foto, o template renderiza o placeholder de letra
    return None


@app.route('/')
def index():
    if 'suap_token' in session:
        return redirect(url_for('perfil'))
    return render_template('index.html')


@app.route('/login')
def login():
    redirect_uri = url_for('auth', _external=True)
    return oauth.suap.authorize_redirect(redirect_uri)


@app.route('/logout')
def logout():
    session.pop('suap_token', None)
    return redirect(url_for('index'))


@app.route('/login/authorized')
def auth():
    token = oauth.suap.authorize_access_token()
    session['suap_token'] = token
    return redirect(url_for('perfil'))


@app.route('/perfil')
def perfil():
    if 'suap_token' not in session:
        return redirect(url_for('index'))
        
    response = oauth.suap.get('https://suap.ifrn.edu.br/api/rh/eu/')
    response_curso = oauth.suap.get('https://suap.ifrn.edu.br/api/rh/meus-dados/')
    
    if response.status_code != 200:
        return f"Erro ao acessar dados do SUAP v1: {response.status_code}", response.status_code
        
    user_data = response.json()
    
    curso_data = {}
    if response_curso.status_code == 200:
        curso_data = response_curso.json()
    
    # Acopla os dados de curso que estavam faltando para o card de dados cadastrais

    vinculo_dados = curso_data.get('vinculo', {}) if isinstance(curso_data.get('vinculo'), dict) else curso_data
    
    nome_do_curso = (
        curso_data.get('curso') or 
        vinculo_dados.get('curso') or 
        vinculo_dados.get('nome_curso') or 
        "Não informado"
    )
    
    # Criamos ambas as chaves para não ter erro no HTML
    user_data['curso'] = nome_do_curso
    user_data['vinculo'] = {
        'curso': nome_do_curso,
        'tipo_usuario': curso_data.get('tipo_usuario') or vinculo_dados.get('tipo_usuario') or 'Aluno'
    }
    
    # Preserva o nome_formal ou nome_usual caso venha apenas em um dos endpoints
    if 'nome_usual' not in user_data and 'nome_usual' in curso_data:
        user_data['nome_usual'] = curso_data['nome_usual']
    if 'identificacao' not in user_data and 'identificacao' in curso_data:
        user_data['identificacao'] = curso_data['identificacao']

    # Processa a foto em Base64 de forma blindada
    url_foto_relativa = user_data.get('url_foto') or curso_data.get('url_foto_150x200') or user_data.get('foto')
    foto_base64 = obter_foto_base64(url_foto_relativa)

    return render_template('perfil.html', user_data=user_data, foto_base64=foto_base64)


@app.route('/boletim')
def boletim():
    if 'suap_token' not in session:
        return redirect(url_for('index'))
        
    ano = request.args.get('ano', '2026')
    periodo = "1" 
    
    response_boletim = oauth.suap.get(f'https://suap.ifrn.edu.br/api/ensino/meu-boletim/{ano}/{periodo}/')
    response_user = oauth.suap.get('https://suap.ifrn.edu.br/api/rh/eu/')
    response_curso = oauth.suap.get('https://suap.ifrn.edu.br/api/rh/meus-dados/')
    
    if response_boletim.status_code != 200:
        return f"Erro ao acessar boletim v1: {response_boletim.status_code}", response_boletim.status_code
        
    boletim_data = response_boletim.json()
    user_data = response_user.json()
    
    curso_data = {}
    if response_curso.status_code == 200:
        curso_data = response_curso.json()
        
    # Garante a persistência de chaves de identificação da Navbar na rota do Boletim também
    if 'nome_usual' not in user_data and 'nome_usual' in curso_data:
        user_data['nome_usual'] = curso_data['nome_usual']
    if 'identificacao' not in user_data and 'identificacao' in curso_data:
        user_data['identificacao'] = curso_data['identificacao']

    # Mantém o avatar ativo no topo enquanto o aluno consulta as notas
    url_foto_relativa = user_data.get('url_foto') or curso_data.get('url_foto_150x200') or user_data.get('foto')
    foto_base64 = obter_foto_base64(url_foto_relativa)
        
    return render_template(
        'boletim.html', 
        boletim_data=boletim_data, 
        user_data=user_data, 
        foto_base64=foto_base64,
        ano_selecionado=ano
    )


if __name__ == '__main__':
    app.run(debug=True)