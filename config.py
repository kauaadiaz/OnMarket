import os
from datetime import timedelta
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, ".env"))


class Config:
    """Configuração base da Plataforma de Vendas Online em Flask."""
    SECRET_KEY = os.environ.get("SECRET_KEY") or "chave-secreta-desenvolvimento-trocar-em-producao-2026"

    # Conexão com o Banco de Dados MySQL
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "mysql+pymysql://root:root@localhost:3306/flask_marketplace?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    # Upload de Imagens dos Produtos
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER") or (
    "/tmp/uploads" if os.environ.get("VERCEL")
    else os.path.join(basedir, "app", "static", "uploads")
)
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # Máximo 5MB por foto
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    # Segurança de Sessão e Cookies (HTTPS e LGPD)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Conformidade com a LGPD
    LGPD_POLICY_VERSION = "1.0.0"
    LGPD_DATA_PURPOSE = (
        "Os dados pessoais coletados (nome, e-mail, telefone e endereço) são utilizados "
        "exclusivamente para identificação na plataforma, processamento de pedidos, "
        "comunicação entre comprador e vendedor e entrega das mercadorias adquiridas. "
        "Dados sensíveis de cartões de pagamento jamais são armazenados pela plataforma."
    )


class DevelopmentConfig(Config):
    DEBUG = True
    SESSION_COOKIE_SECURE = False


class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False
    SQLALCHEMY_DATABASE_URI = os.environ.get("TEST_DATABASE_URL") or "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}