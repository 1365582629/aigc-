# tests/conftest.py
import os
import pytest
from flask import Flask
from models.database import db
from app import app as flask_app

@pytest.fixture(scope='session')
def test_app():
    # 使用测试数据库（如SQLite内存数据库）
    flask_app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    flask_app.config["TESTING"] = True

    with flask_app.app_context():
        db.drop_all()
        db.create_all()
    yield flask_app

@pytest.fixture
def client(test_app):
    return test_app.test_client()

@pytest.fixture
def app_context(test_app):
    with test_app.app_context():
        yield