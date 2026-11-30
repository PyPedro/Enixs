from app import create_app, db
from app.category import categoria_por_nome
from app.models import Produto, Visita


def test_categoria_automatica_normaliza_acentos_e_separa_palavras():
    assert categoria_por_nome('Calça Jeans Cargo') == 'calcas'
    assert categoria_por_nome('Saia Midi') == 'saias'
    assert categoria_por_nome('Bermuda feminina') == 'shorts'
    assert categoria_por_nome('T-Shirt básica') == 'camisas-blusas'
    assert categoria_por_nome('Vestido Midi') == 'vestidos-conjuntos'
    assert categoria_por_nome('Conjunto Macacão') == 'vestidos-conjuntos'
    assert categoria_por_nome('Conjunto short e blusa') == 'vestidos-conjuntos'
    assert categoria_por_nome('Laptop') == 'outros'


def test_homepage_hero_destaca_atacado_e_cadastro_lojista(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'sqlite://')
    app = create_app()

    with app.test_client() as client:
        resposta = client.get('/')

    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    assert 'class="hero-section home-hero-section"' in html
    assert 'aria-label="Campanha principal Enixs Jeans"' in html
    assert 'aria-label="Campanha da coleção casual"' in html
    assert 'aria-label="Campanha da coleção em destaque"' in html
    assert 'home-hero-prev' in html
    assert 'home-hero-next' in html
    assert 'home-hero-pagination' in html
    assert 'Moda jeans<br>feita para vender.' in html
    assert 'Qualidade direto da fábrica, grade completa e condições especiais para lojistas.' in html
    assert 'Ver Coleção Atacado' in html
    assert "alternarAbaAuth('cadastro')" in html
    assert 'Cadastrar como Lojista' in html
    assert 'hero-slider.js' in html
    assert 'Vitrine Promoção' not in html


def test_homepage_exibe_oferta_com_preco_promocional_e_filtros_com_estoque(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'sqlite://')
    app = create_app()

    with app.app_context():
        db.session.add_all([
            Produto(
                codigo='PROMO-001',
                nome='Calça jeans cargo',
                preco=80,
                etiqueta='NOVO',
                imagem_url='img/produto.jpg',
                em_promocao=True,
                preco_promocional=55,
                variantes='[{"cor":"Preto","tamanhos":[{"nome":"M","estoque":2,"preco":80}]}]',
            ),
            Produto(
                codigo='PROMO-002',
                nome='Saia midi sem estoque',
                preco=60,
                etiqueta='NOVO',
                imagem_url='img/produto.jpg',
                em_promocao=True,
                preco_promocional=45,
                variantes='[{"cor":"Preto","tamanhos":[{"nome":"M","estoque":0,"preco":60}]}]',
            ),
        ])
        db.session.commit()

    with app.test_client() as client:
        resposta = client.get('/')

    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    assert 'Vitrine Promoção' in html
    assert '55,00' in html
    assert '80,00' in html
    assert html.count('class="promotion-card"') == 1
    assert 'categoria=calcas' in html
    assert 'categoria=saias' not in html
    assert 'aria-label="Ver categoria Calças"' in html
    assert 'aria-label="Ver categoria Saias"' not in html
    assert 'class="cat-item" href="/?categoria=calcas#loja"' in html


def test_admin_atualiza_preco_promocional_e_api_retorna_os_campos(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'sqlite://')
    app = create_app()

    with app.app_context():
        produto = Produto(
            codigo='PROMO-003',
            nome='Blusa básica',
            preco=80,
            etiqueta='NOVO',
            imagem_url='img/produto.jpg',
            variantes='[{"cor":"Preto","tamanhos":[{"nome":"M","estoque":1,"preco":80}]}]',
        )
        db.session.add(produto)
        db.session.commit()
        produto_id = produto.id

    with app.test_client() as client:
        with client.session_transaction() as sessao:
            sessao['admin_logado'] = True
        resposta = client.post(f'/api/admin/produtos/editar/{produto_id}', data={
            'codigo': 'PROMO-003',
            'nome': 'Blusa básica',
            'preco': '80',
            'grade': '[{"nome":"M","estoque":1,"preco":80}]',
            'cores': '["Preto"]',
            'variantes': '[{"cor":"Preto","tamanhos":[{"nome":"M","estoque":1,"preco":80}]}]',
            'eh_conjunto': 'false',
            'referencia_conjunto': '',
            'em_promocao': 'true',
            'preco_promocional': '55',
        })
        produtos = client.get('/api/admin/produtos').get_json()

    assert resposta.status_code == 200
    assert resposta.get_json()['sucesso'] is True
    produto_api = next(produto for produto in produtos if produto['id'] == produto_id)
    assert produto_api['em_promocao'] is True
    assert produto_api['preco_promocional'] == 55


def test_catalogo_e_publico_e_ignora_estoque(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'sqlite://')
    app = create_app()

    with app.app_context():
        db.session.add(Produto(
            codigo='CAT-001',
            nome='Produto sem estoque',
            preco=49.9,
            etiqueta='NOVO',
            imagem_url='img/produto.jpg',
            variantes='[{"cor":"Preto","tamanhos":[{"nome":"M","estoque":0,"preco":49.9}]}]',
        ))
        db.session.commit()

    with app.test_client() as client:
        resposta = client.get('/catalogo')

    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    assert 'Produto sem estoque' in html
    assert 'catalogo.js' in html
    assert 'authModal' not in html
    assert 'ENTRAR / CADASTRAR' not in html
    assert 'catalogCheckoutModal' in html
    assert 'Disponibilidade do item ou tamanhos estão sujeita a confirmação' in html
    assert 'catalogCartError' in html
    with app.app_context():
        assert Visita.query.count() == 0


def test_script_do_catalogo_usa_carrinho_local_e_checkout_whatsapp(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'sqlite://')
    app = create_app()

    with app.test_client() as client:
        resposta = client.get('/static/catalogo.js')

    assert resposta.status_code == 200
    script = resposta.get_data(as_text=True)
    assert 'localStorage.setItem' in script
    assert 'localStorage.getItem(CHAVE_CARRINHO_CATALOGO)' in script
    assert 'encodeURIComponent(mensagem)' in script
    assert 'https://wa.me/5581996967175?text=' in script
    assert "fetch(" not in script
    assert 'window.prompt' not in script
    assert 'window.alert' not in script
    assert 'if (total < 500)' in script
    assert 'confirmarEnvioPedido' in script
