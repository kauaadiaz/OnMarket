OnMarket: arquitetura de um marketplace web para pequenos empreendedores com Flask e MySQL
Arthur Alexandre Montenegro Silvestre, Gabriel Vieira de Lima, Kauã Victor Dias de Lima, Paulo Bruno Santa Rosa, Ruan Miguel Correia dos Santos, Vinicius Vicente Ferreira
Curso de Sistemas de Informação – UNINASSAU
Olinda – PE – Brasil
[e-mail dos autores]
Abstract. Small entrepreneurs sell through social networks and messaging apps or pay high fees on large platforms. This paper presents the architecture of OnMarket, a web marketplace for local businesses built with Flask, SQLAlchemy and MySQL. The proposal combines the Application Factory pattern and Blueprints, role-based access control, a six-table relational model, security and compliance with the Brazilian LGPD, and a service layer prepared for seven extensions. A prototype demonstrates a catalog with search and filters and product registration. The study is design-oriented and includes no user evaluation.
Resumo. Pequenos empreendedores vendem por redes sociais e aplicativos de mensagens ou pagam taxas altas em grandes plataformas. Este trabalho apresenta a arquitetura do OnMarket, um marketplace web para o comércio local, construído com Flask, SQLAlchemy e MySQL. A proposta combina Application Factory e Blueprints, controle de acesso por papéis, modelo relacional de seis tabelas, segurança e conformidade com a LGPD, e uma camada de serviços preparada para sete expansões. Um protótipo demonstra o catálogo com busca e filtros e o cadastro de produtos. O estudo é projetual e não inclui avaliação com usuários.
1. Introdução
Muitos pequenos empreendedores dependem de redes sociais e de aplicativos de mensagens para vender, ou recorrem a grandes plataformas de comércio eletrônico e enfrentam taxas elevadas. Em ambos os casos encontram barreiras técnicas e financeiras: o catálogo fica disperso, o controle de estoque e de pedidos é manual e a visibilidade do negócio local é reduzida. Do lado do consumidor, faltam um catálogo unificado, a comparação de preços e uma compra segura em um só lugar.
Este trabalho apresenta o planejamento e a arquitetura do OnMarket, um marketplace web que busca reduzir essas barreiras. A pergunta que orienta o estudo é: como estruturar uma plataforma de vendas online simples, segura e extensível para pequenos produtores e comerciantes, com tecnologias de código aberto de fácil manutenção?
O objetivo geral é projetar a arquitetura de software e o modelo de dados dessa plataforma e validar a proposta com um protótipo. Os objetivos específicos são: (i) definir a organização modular da aplicação e os perfis de usuário com seus níveis de acesso; (ii) modelar o banco de dados relacional com regras de integridade para preços, estoque e pedidos; (iii) incorporar segurança e conformidade com a LGPD desde o projeto; e (iv) preparar a arquitetura para sete expansões futuras.
A contribuição principal é uma arquitetura de referência documentada, orientada por cinco pilares de impacto social: fortalecimento dos pequenos empreendedores, inclusão digital, geração de oportunidades, facilidade para os consumidores e desenvolvimento econômico local. O artigo está organizado da seguinte forma: a Seção 2 apresenta o referencial teórico; a Seção 3, a metodologia; as Seções 4 e 5, a arquitetura e o modelo de dados; a Seção 6, a segurança e a LGPD; a Seção 7, o protótipo; a Seção 8, a discussão; e a Seção 9, as considerações finais.
2. Referencial teórico
2.1. Marketplaces e pequenos negócios
Um marketplace reúne vendedores independentes em um mesmo catálogo e intermedeia a compra. Para o pequeno comerciante, o ganho está na visibilidade e na infraestrutura compartilhada; o custo está nas taxas e na dependência da plataforma, problema que motiva a proposta aqui apresentada.
2.2. Organização de aplicações web em camadas
A separação entre apresentação, lógica de negócio e persistência é prática consolidada de arquitetura corporativa [Fowler 2002]. No Flask, o padrão Application Factory cria a aplicação dentro de uma função, o que permite múltiplas configurações e instâncias e facilita os testes [Pallets s.d.a]. Os Blueprints dividem aplicações maiores em componentes modulares, com rotas, arquivos estáticos e templates próprios [Pallets s.d.b].
2.3. Segurança de aplicações web
O OWASP Top 10 é um documento de conscientização que reúne os riscos mais críticos a aplicações web, entre eles Broken Access Control (A01), Cryptographic Failures (A02) e Injection (A03) [OWASP 2021]. Esses três riscos correspondem, neste projeto, ao controle de acesso por papéis, ao armazenamento de senhas apenas como hash e ao uso de consultas parametrizadas por meio de ORM.
2.4. Dados de pagamento
O PCI Security Standards Council veda a retenção do código de verificação do cartão após a autorização da transação, mesmo que criptografado [PCI SSC s.d.]. Isso fundamenta a decisão arquitetural de não armazenar número, CVV ou validade de cartão.
2.5. Proteção de dados pessoais
A Lei nº 13.709/2018 (LGPD) dispõe sobre o tratamento de dados pessoais, inclusive nos meios digitais, para proteger os direitos fundamentais de liberdade e de privacidade [Brasil 2018]. Três pontos importam aqui: o consentimento do titular é uma das bases legais (art. 7º, I); o consentimento dado por escrito deve constar de cláusula destacada (art. 8º, § 1º); e os agentes de tratamento devem adotar medidas de segurança técnicas e administrativas contra acessos não autorizados (art. 46).
3. Metodologia
O trabalho segue uma abordagem de pesquisa projetual: a solução é construída como artefato (arquitetura, modelo de dados e protótipo) para responder a um problema prático, conforme a lógica da ciência do projeto em sistemas de informação [Hevner et al. 2004]. As etapas foram: (i) levantamento do problema e dos cinco pilares de impacto social; (ii) definição de requisitos funcionais por perfil de usuário; (iii) projeto da arquitetura e do banco de dados; (iv) definição de requisitos de segurança e LGPD; (v) construção de um protótipo; e (vi) planejamento das expansões.
A Tabela 1 reúne as tecnologias adotadas e suas funções, com as versões fixadas no arquivo de dependências do projeto. A camada visual usa HTML5, CSS3, JavaScript e templates Jinja2. Os requisitos funcionais estão organizados por perfil: o comprador busca produtos, usa carrinho e checkout e acompanha pedidos; o vendedor cadastra produtos, controla estoque e vê pedidos e vendas; o administrador gerencia usuários, categorias, produtos e pedidos.
Tabela 1. Tecnologias do projeto
Camada
Tecnologia (versão)
Função
Aplicação web
Flask 3.0.3; Werkzeug 3.0.4
Rotas, Blueprints e servidor de aplicação
Banco de dados
MySQL; PyMySQL 1.1.1; cryptography 43.0.1
Persistência relacional e conexão segura
ORM e migrações
SQLAlchemy 2.0.35; Flask-SQLAlchemy 3.1.1; Flask-Migrate 4.0.7
Mapeamento objeto-relacional e versionamento do esquema
Autenticação e formulários
Flask-Login 0.6.3; Flask-WTF 1.2.1; email-validator 2.2.0
Sessão, proteção CSRF e validação de e-mail
Configuração
python-dotenv 1.0.1
Variáveis de ambiente
Testes e produção
pytest 8.3.3; gunicorn 23.0.0
Testes automatizados e servidor de produção
 
4. Arquitetura proposta
A aplicação usa o padrão Application Factory (app/__init__.py), que inicializa Flask, SQLAlchemy, Flask-Migrate, Flask-Login e a proteção CSRF. As rotas ficam em seis Blueprints (auth, main, buyer, seller, admin e api), e uma camada de serviços desacoplada reserva um módulo para cada expansão prevista. O fluxo de cada requisição aparece na Figura 1.

Figura 1. Ciclo requisição-resposta e módulos da aplicação
O backend concentra três controles antes de qualquer acesso ao banco: autenticação, permissão por perfil (decoradores @buyer_required, @seller_required e @admin_required) e validação dos dados (preço maior que zero, estoque maior ou igual a zero e consentimento LGPD). O ORM gera consultas parametrizadas, e as operações críticas, como o checkout, ocorrem em transações ACID.
5. Modelo de dados e regras de integridade
O esquema relacional do MySQL tem seis tabelas. Um usuário com papel de vendedor se relaciona a muitos produtos; uma categoria classifica muitos produtos; um comprador faz muitos pedidos; cada pedido contém um ou mais itens e registra um ou mais pagamentos; e cada produto pode compor muitos itens de pedido. A Tabela 2 resume as chaves e as regras de negócio aplicadas.
Tabela 2. Entidades, chaves e regras de integridade
Tabela
Chave estrangeira
Regras de negócio e segurança
users
não há
E-mail único; senha apenas como hash (pbkdf2:sha256 ou scrypt); papel restrito a comprador, vendedor ou administrador; registro do aceite da LGPD
categories
não há
Nome único; pré-populada com Roupas, Eletrônicos, Alimentos e Acessórios
products
category_id, seller_id
Preço maior que zero; estoque maior ou igual a zero; vínculo obrigatório ao vendedor responsável
orders
buyer_id
Comprador, data, total maior ou igual a zero e status: Pendente, Pago, Em separação, Enviado, Entregue ou Cancelado
order_items
order_id, product_id
Quantidade maior que zero; preço unitário congelado no momento da compra, preservando o histórico se o vendedor alterar o preço depois
payments
order_id
Valor maior que zero; método (Pix, Boleto, Cartão de Crédito ou Débito); situação (Aguardando, Aprovado, Recusado ou Estornado); referência externa sem dados sensíveis de cartão
 
Duas decisões merecem destaque. Primeiro, o preço congelado em order_items garante que o histórico de compras não mude com reajustes. Segundo, as restrições de preço, estoque e quantidade ficam no próprio banco, o que protege os dados mesmo que uma validação da aplicação falhe.
6. Segurança, privacidade e conformidade com a LGPD
A Tabela 3 relaciona cada risco ou exigência à medida adotada no projeto. Os riscos de acesso, criptografia e injeção correspondem às categorias A01, A02 e A03 do OWASP Top 10:2021 [OWASP 2021].
Tabela 3. Medidas de segurança e de conformidade
Risco ou exigência
Medida adotada
Acesso indevido (OWASP A01)
Controle de acesso por papéis, com decoradores por perfil e módulos de rotas separados
Falhas criptográficas (OWASP A02)
Senhas armazenadas apenas como hash (pbkdf2:sha256 ou scrypt); suporte a HTTPS por variável de ambiente
Injeção de SQL (OWASP A03)
Acesso ao banco pelo ORM, com consultas parametrizadas
Falsificação de requisição (CSRF)
Token CSRF em todos os formulários, via Flask-WTF
Dados de cartão
Nenhum número, CVV ou validade é armazenado; a tabela de pagamentos guarda apenas valor, método, situação e referência externa
Consentimento (LGPD, art. 7º, I)
Campo de aceite no cadastro e banner ou modal no layout base
Medidas de segurança (LGPD, art. 46)
Validação e sanitização dos dados, perfis de acesso e backup automatizado do banco com mysqldump
Segredos e ambientes
Credenciais e chave secreta em variáveis de ambiente, com configurações separadas para desenvolvimento, teste e produção
 
A decisão de não armazenar dados de cartão é coerente com a orientação do PCI SSC, que não permite reter o código de verificação após a autorização [PCI SSC s.d.]. Em vez de assumir esse risco, o projeto delega o processamento a provedores de pagamento, previstos como expansão. Ressalva-se que a aderência à LGPD exige, além dessas medidas técnicas, políticas de privacidade e procedimentos organizacionais que este trabalho não detalha.
7. Protótipo e resultados parciais
Para validar a proposta de interface, foi construído um protótipo demonstrativo em Flask, HTML e CSS, identificado na tela como “Demo Flask + HTML + CSS”. A Figura 2 mostra a página principal. Na coluna da esquerda estão a busca por produto ou empreendedor, o filtro por categoria e o catálogo, em que cada cartão exibe a categoria, o estoque, o vendedor, uma descrição curta, o preço e o botão de compra com seletor de quantidade. Na coluna da direita, o vendedor cadastra um produto informando nome, comércio, categoria, preço, estoque e descrição, e o publica no catálogo. Abaixo do formulário há uma área de pedidos recentes.

Figura 2. Tela principal do protótipo OnMarket
O protótipo materializa três dos cinco pilares. O vendedor aparece identificado em cada produto (fortalecimento dos pequenos empreendedores); o formulário tem poucos campos e exemplos de preenchimento (inclusão digital); e busca e filtros reunidos em uma só tela atendem ao consumidor (facilidade para os consumidores). O catálogo de demonstração traz quatro produtos, um de cada categoria inicial: Ecobag Artesanal Bordada (Acessórios), Carregador Portátil 10.000mAh (Eletrônicos), Camiseta Algodão Sustentável (Roupas) e Mel Orgânico da Serra 500g (Alimentos).
Cabe delimitar o alcance: o protótipo demonstra a interface e os fluxos principais, mas não foi submetido a testes de usabilidade nem a medições de desempenho, de modo que não há resultados quantitativos a reportar.
8. Discussão, limitações e trabalhos futuros
A arquitetura responde à pergunta de pesquisa em três frentes. A simplicidade vem de uma pilha enxuta de código aberto e de fluxos guiados. A segurança vem de controles aplicados em camadas, do perfil de acesso às restrições do banco. A extensibilidade vem da camada de serviços, em que cada expansão já tem um módulo reservado. A Tabela 4 relaciona as sete expansões previstas aos módulos correspondentes.
Tabela 4. Expansões previstas e módulos reservados
Nº
Expansão
Módulo reservado
1
Pagamentos com Pix e cartões
payment_gateway.py
2
Entrega e rastreamento
shipping_service.py
3
Avaliações de 1 a 5 estrelas e comentários
review_service.py
4
Recomendações personalizadas
recommendation_engine.py
5
Busca semântica com inteligência artificial
ai_search_service.py
6
Aplicativo móvel
Blueprint api (endpoints JSON/REST)
7
Painéis e métricas de vendas para o comerciante
analytics_service.py
 
Limitações. O estudo não inclui avaliação empírica: não há testes de usabilidade com pequenos empreendedores, medições de desempenho sob carga nem análise de custo comparada às taxas de outras plataformas. Os impactos sociais descritos nos cinco pilares são objetivos de projeto, não efeitos medidos. A suíte de testes automatizados (autenticação, controle de acesso, estoque e checkout) está prevista para uma etapa posterior.
Trabalhos futuros. Os próximos passos são implementar a suíte de testes, realizar testes de usabilidade com comerciantes e consumidores da região, medir o desempenho e implementar as expansões da Tabela 4, começando pela integração com um provedor de pagamentos.
9. Considerações finais
Este artigo apresentou a arquitetura do OnMarket, um marketplace web para pequenos empreendedores baseado em Flask, SQLAlchemy e MySQL. A proposta reúne organização modular com Application Factory e Blueprints, três perfis com acesso controlado, um modelo relacional de seis tabelas com regras de integridade, segurança e LGPD incorporadas ao projeto e uma camada de serviços pronta para sete expansões. O protótipo demonstra a interface do catálogo e o cadastro de produtos pelo vendedor.
A contribuição é uma arquitetura de referência que equipes pequenas podem reutilizar para construir plataformas de venda locais. O próximo passo é passar do projeto à evidência: implementar a suíte de testes, avaliar o uso com comerciantes reais e medir se a plataforma reduz de fato as barreiras descritas na introdução.
Referências
Brasil (2018) “Lei nº 13.709, de 14 de agosto de 2018: Lei Geral de Proteção de Dados Pessoais (LGPD)”, Presidência da República, Brasília, DF, https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm, acesso em 30 nov. 2026.
Fowler, M. (2002) Patterns of Enterprise Application Architecture, Addison-Wesley, Boston.
Hevner, A. R., March, S. T., Park, J. e Ram, S. (2004) “Design Science in Information Systems Research”, MIS Quarterly, v. 28, n. 1, p. 75-105, https://doi.org/10.2307/25148625.
OWASP (2021) “OWASP Top 10:2021”, https://owasp.org/Top10/2021/, acesso em 30 nov. 2026.
Pallets (s.d.a) “Application Factories”, Flask Documentation, https://flask.palletsprojects.com/en/stable/patterns/appfactories/, acesso em 30 nov. 2026.
Pallets (s.d.b) “Modular Applications with Blueprints”, Flask Documentation, https://flask.palletsprojects.com/en/stable/blueprints/, acesso em 30 nov. 2026.
PCI SSC (s.d.) “Can card verification codes be stored for card-on-file or recurring transactions?”, PCI Security Standards Council, Frequently Asked Questions, https://www.pcisecuritystandards.org/faqs/1280/, acesso em 30 nov. 2026.