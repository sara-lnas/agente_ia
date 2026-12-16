"""
banco.py  -  O "SISTEMA SIMULADO" do agente.

O enunciado pede ferramentas simuladas e dados INVENTADOS. Aqui criamos um banco SQLite
pequeno com vagas fictícias (empresas inventadas, e-mails sempre @exemplo.com).
É a mesma ideia do MCP de vagas, só que com dados de teste que podem ser recriados
a qualquer momento com resetar() - assim os testes sempre começam do mesmo ponto.
"""
import sqlite3
from pathlib import Path

PASTA_DADOS = Path(__file__).parent / "dados"
CAMINHO_DB = PASTA_DADOS / "vagas.db"

# Perfil de quem procura emprego (inventado). Usado para calcular a compatibilidade.
PERFIL = {
    "habilidades": "python, sql, docker, excel",
    "modalidades_preferidas": "híbrido, remoto",
}

# (id, título, empresa, modalidade, local, salário, tecnologias, status, e-mail do recrutamento)
VAGAS = [
    (1, "Analista de Dados Júnior", "Alfa Dados", "híbrido", "São Paulo", "R$ 5.000",
     "sql, python, power bi, excel", "interessada", "talentos.alfa@exemplo.com"),
    (2, "Engenheiro(a) de Dados Júnior", "Beta Pagamentos", "híbrido", "São Paulo", "a combinar",
     "sql, python, databricks, etl, apis", "interessada", "rh.beta@exemplo.com"),
    (3, "Analista de BI Júnior", "Gama Varejo", "remoto", "", "R$ 4.800",
     "sql, power bi, excel, power query", "interessada", "vagas.gama@exemplo.com"),
    (4, "Analista de Compras e Dados", "Delta Serviços", "presencial", "Piracicaba", "a combinar",
     "excel, erp", "interessada", "rh.delta@exemplo.com"),
    (5, "Desenvolvedor(a) Backend Júnior", "Épsilon Soft", "remoto", "", "R$ 6.000",
     "python, docker, apis, sql", "candidatado", "dev.epsilon@exemplo.com"),
    (6, "Analista de Dados Pleno", "Zeta Logística", "híbrido", "Barueri", "R$ 8.500",
     "sql, python, data warehouse, power bi", "entrevista", "rh.zeta@exemplo.com"),
    (7, "Analista de Dados Júnior (Operations)", "Ômega Marketplace", "híbrido", "São Paulo",
     "não informado", "sql, excel, google sheets, python, data warehouse", "interessada",
     "talentos.omega@exemplo.com"),
    (8, "Cientista de Dados Júnior", "Sigma Saúde", "remoto", "", "R$ 7.000",
     "python, sql, machine learning, docker", "descartada", "rh.sigma@exemplo.com"),
    (9, "Analista de Dados Pleno", "Nimbus Tech", "remoto", "", "R$ 9.000",
     "sql, python, power bi, docker", "interessada", "vagas.nimbus@exemplo.com"),
]


def conectar():
    """Abre uma conexão com o banco. Quem chamar deve fechar (usamos closing())."""
    c = sqlite3.connect(CAMINHO_DB)
    c.row_factory = sqlite3.Row  # permite ler colunas pelo nome: linha["titulo"]
    return c


def resetar():
    """Apaga e recria o banco com os dados de teste (sempre o mesmo ponto de partida)."""
    PASTA_DADOS.mkdir(exist_ok=True)
    if CAMINHO_DB.exists():
        CAMINHO_DB.unlink()
    c = sqlite3.connect(CAMINHO_DB)
    c.executescript(
        """
        CREATE TABLE vagas (
            id INTEGER PRIMARY KEY, titulo TEXT, empresa TEXT, modalidade TEXT, local TEXT,
            salario TEXT, tecnologias TEXT, status TEXT, contato_email TEXT);
        CREATE TABLE perfil (chave TEXT PRIMARY KEY, valor TEXT);
        -- "caixa de saída" simulada: aqui ficam as candidaturas "enviadas" (nenhum e-mail real sai)
        CREATE TABLE candidaturas (
            id INTEGER PRIMARY KEY AUTOINCREMENT, vaga_id INTEGER,
            destinatario TEXT, mensagem TEXT, data TEXT);
        """
    )
    c.executemany("INSERT INTO vagas VALUES (?,?,?,?,?,?,?,?,?)", VAGAS)
    c.executemany("INSERT INTO perfil VALUES (?,?)", PERFIL.items())
    c.commit()
    c.close()


def garantir_banco():
    """Cria o banco na primeira execução."""
    if not CAMINHO_DB.exists():
        resetar()
