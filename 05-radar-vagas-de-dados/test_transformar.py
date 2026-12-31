import pytest

from transformar import ferramentas, nivel, relevante


@pytest.mark.parametrize("titulo, esperado", [
    ("Analista de Dados Pl -Power BI - Barueri", "Pleno"),
    ("ANALISTA BI SR", "Sênior"),
    ("Analista de Dados I - PcD", "Júnior"),
    ("Analista de Dados III", "Sênior"),
    ("Product Analytics Analyst II", "Pleno"),
    ("Especialista de BI", "Liderança/Especialista"),
    ("Analista de Dados (Foco em ML/IA)", "Não informado"),
])
def test_nivel(titulo, esperado):
    assert nivel(titulo) == esperado


def test_ferramentas_nao_confunde_palavras():
    assert ferramentas("Buscamos excelência e NoSQL") == []
    assert ferramentas("PowerBI, PostgreSQL e Estatística") == ["SQL", "Power BI", "Estatística"]


def test_relevante():
    assert relevante("Analista de BI Pleno")
    assert not relevante("ANALISTA DE PRIVACIDADE DE DADOS SR")
