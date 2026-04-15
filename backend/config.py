import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(override=True)  # 覆盖系统环境变量


class Config:
    # 数据库配置（支持MySQL/ SQLite）
    DB_TYPE = os.getenv("DB_TYPE", "sqlite")  # 默认sqlite
    DB_USER = os.getenv("DB_USER", "root")
    DB_PWD = os.getenv("DB_PWD", "123456")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "memories")

    if DB_TYPE == "mysql":
        SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PWD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    else:
        # 本地SQLite（无需额外配置，快速开发）
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'memories.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,  # 连接池大小
        "pool_recycle": 3600,  # 连接回收时间
        "pool_pre_ping": True  # 检查连接可用性
    }
    SECRET_KEY = os.getenv("SECRET_KEY") or "dev_secret_key_123456_secure"
    JSON_AS_ASCII = False  # 支持中文
    JSON_SORT_KEYS = False  # 不排序JSON键


# 开发环境配置
class DevelopmentConfig(Config):
    DEBUG = True
    LOG_LEVEL = "DEBUG"


# 生产环境配置
class ProductionConfig(Config):
    DEBUG = False
    LOG_LEVEL = "WARNING"
    # 生产环境强制使用MySQL
    DB_TYPE = os.getenv("DB_TYPE", "mysql")


# 配置映射
config_map = {
    "dev": DevelopmentConfig,
    "prod": ProductionConfig
}