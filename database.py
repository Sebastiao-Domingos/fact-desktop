import sqlite3
import os
from datetime import datetime, date

# ============================================
# INSTÂNCIA GLOBAL DO BANCO DE DADOS
# ============================================
db = None  # Será inicializado abaixo

class Database:
    def __init__(self, db_name="faturacao_ac.db"):
        """Inicializa a conexão com o banco de dados."""
        self.db_name = db_name
        self.conn = None
        self.cursor = None
    
    def conectar(self):
        """Estabelece conexão com o banco."""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        return self.conn
    
    def criar_tabelas(self):
        """Cria as tabelas do sistema."""
        self.conectar()
        
        # Tabela de Usuários
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL,
                nome_completo TEXT NOT NULL,
                email TEXT,
                is_admin INTEGER DEFAULT 0,
                ativo INTEGER DEFAULT 1,
                criado_em TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        # Tabela de Clientes
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone TEXT,
                email TEXT,
                morada TEXT,
                nif TEXT,
                ativo INTEGER DEFAULT 1,
                criado_em TEXT DEFAULT (datetime('now', 'localtime')),
                atualizado_em TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        # Tabela de Serviços
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS servicos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT DEFAULT 'OUTRO',
                descricao TEXT,
                preco_base REAL NOT NULL,
                taxa_iva REAL DEFAULT 14.0,
                ativo INTEGER DEFAULT 1,
                criado_em TEXT DEFAULT (datetime('now', 'localtime')),
                atualizado_em TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        # Tabela de Faturas
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS faturas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT UNIQUE NOT NULL,
                cliente_id INTEGER NOT NULL,
                data_emissao TEXT DEFAULT (datetime('now', 'localtime')),
                data_prestacao TEXT NOT NULL,
                estado TEXT DEFAULT 'EMITIDA',
                observacoes TEXT,
                usuario_id INTEGER,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id),
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        """)
        
        # Tabela de Itens da Fatura
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS itens_fatura (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fatura_id INTEGER NOT NULL,
                servico_id INTEGER,
                descricao TEXT NOT NULL,
                quantidade REAL DEFAULT 1,
                preco_unitario REAL NOT NULL,
                taxa_iva REAL DEFAULT 14.0,
                FOREIGN KEY (fatura_id) REFERENCES faturas (id),
                FOREIGN KEY (servico_id) REFERENCES servicos (id)
            )
        """)
        
        self.conn.commit()
        self.fechar()
    
    def fechar(self):
        """Fecha a conexão com o banco."""
        if self.conn:
            self.conn.close()
    
    def executar(self, query, params=None):
        """Executa uma query e retorna os resultados."""
        self.conectar()
        if params:
            self.cursor.execute(query, params)
        else:
            self.cursor.execute(query)
        self.conn.commit()
        resultados = self.cursor.fetchall()
        self.fechar()
        return resultados
    
    def executar_many(self, query, params_list):
        """Executa uma query com múltiplos parâmetros."""
        self.conectar()
        self.cursor.executemany(query, params_list)
        self.conn.commit()
        self.fechar()
    
    def ultimo_id(self):
        """Retorna o último ID inserido."""
        return self.cursor.lastrowid


# ============================================
# INICIALIZAR INSTÂNCIA GLOBAL
# ============================================
db = Database()


# ============================================
# MODELO DE USUÁRIO
# ============================================
class Usuario:
    @staticmethod
    def autenticar(username, senha):
        """Autentica um usuário."""
        resultado = db.executar(
            "SELECT * FROM usuarios WHERE username=? AND senha=? AND ativo=1",
            (username, senha)
        )
        return dict(resultado[0]) if resultado else None
    
    @staticmethod
    def criar(usuario_data):
        """Cria um novo usuário."""
        db.executar("""
            INSERT INTO usuarios (username, senha, nome_completo, email, is_admin)
            VALUES (?, ?, ?, ?, ?)
        """, (
            usuario_data['username'],
            usuario_data['senha'],
            usuario_data['nome_completo'],
            usuario_data.get('email', ''),
            usuario_data.get('is_admin', 0)
        ))


# ============================================
# FUNÇÃO PARA CRIAR SEEDS
# ============================================
def criar_seeds():
    """Cria dados iniciais se o banco estiver vazio."""
    
    # Verificar se já existem dados
    clientes = db.executar("SELECT COUNT(*) as total FROM clientes WHERE ativo=1")
    servicos = db.executar("SELECT COUNT(*) as total FROM servicos WHERE ativo=1")
    
    total_clientes = clientes[0]['total'] if clientes else 0
    total_servicos = servicos[0]['total'] if servicos else 0
    
    if total_clientes > 0 and total_servicos > 0:
        print("✅ Dados já existem no banco.")
        return
    
    print("🌱 Criando dados de teste...")
    
    # Criar usuário admin
    admin = Usuario.autenticar("admin", "admin123")
    if not admin:
        Usuario.criar({
            'username': 'admin',
            'senha': 'admin123',
            'nome_completo': 'Administrador',
            'email': 'admin@empresa.co.ao',
            'is_admin': 1
        })
        print("  ✅ admin / admin123")
    
    # Criar técnico
    tecnico = Usuario.autenticar("tecnico", "tecnico123")
    if not tecnico:
        Usuario.criar({
            'username': 'tecnico',
            'senha': 'tecnico123',
            'nome_completo': 'Técnico de AC',
            'email': 'tecnico@empresa.co.ao',
            'is_admin': 0
        })
        print("  ✅ tecnico / tecnico123")
    
    # Criar clientes se não existirem
    if total_clientes == 0:
        clientes_data = [
            ('João Manuel dos Santos', '923000001', 'joao@email.com', 'Rua das Flores, 123, Ingombota, Luanda', '123456789LA001'),
            ('Maria da Silva Pereira', '923000002', 'maria@email.com', 'Avenida de Portugal, 456, Maianga, Luanda', '123456789LA002'),
            ('Pedro Costa Oliveira', '923000003', 'pedro@email.com', 'Condomínio Talatona, Bloco B, Ap 12, Luanda', ''),
            ('Ana Beatriz Fernandes', '923000004', 'ana@email.com', 'Rua do Comércio, 789, Belas, Luanda', '123456789LA004'),
            ('Carlos Miguel Rodrigues', '923000005', 'carlos@email.com', 'Urbanização Nova Vida, Rua 5, Casa 23, Luanda', ''),
            ('Empresa ABC Ltda', '923000006', 'contato@abc.co.ao', 'Edifício Presidente, 10º andar, Sala 1001, Luanda', '5001234567'),
            ('Restaurante Sabor Caseiro', '923000007', 'contato@saborcaseiro.co.ao', 'Marginal de Luanda, Casa Azul, Luanda', ''),
            ('Fernanda Lopes Martins', '923000008', 'fernanda@email.com', 'Bairro Azul, Rua 3, Casa 45, Luanda', '123456789LA005'),
        ]
        for nome, tel, email, morada, nif in clientes_data:
            db.executar(
                "INSERT INTO clientes (nome, telefone, email, morada, nif) VALUES (?, ?, ?, ?, ?)",
                (nome, tel, email, morada, nif)
            )
        print(f"  ✅ {len(clientes_data)} clientes criados")
    
    # Criar serviços se não existirem
    if total_servicos == 0:
        servicos_data = [
            ('Instalação de AC Split 9000 BTU', 'INSTALACAO', 'Instalação completa de AC split 9000 BTU', 45000, 14.0),
            ('Instalação de AC Split 12000 BTU', 'INSTALACAO', 'Instalação completa de AC split 12000 BTU', 50000, 14.0),
            ('Instalação de AC Split 18000 BTU', 'INSTALACAO', 'Instalação completa de AC split 18000 BTU', 65000, 14.0),
            ('Instalação de AC Split 24000 BTU', 'INSTALACAO', 'Instalação completa de AC split 24000 BTU', 80000, 14.0),
            ('Manutenção Preventiva Básica', 'MANUTENCAO', 'Limpeza de filtros e verificação geral', 15000, 14.0),
            ('Manutenção Preventiva Completa', 'MANUTENCAO', 'Limpeza completa e verificação de componentes', 25000, 14.0),
            ('Reparação de Fuga de Gás', 'REPARACAO', 'Detecção e reparação de fuga de gás refrigerante', 35000, 14.0),
            ('Reparação de Placa Eletrônica', 'REPARACAO', 'Diagnóstico e reparação de placa eletrônica', 45000, 14.0),
            ('Substituição de Compressor', 'REPARACAO', 'Substituição do compressor danificado', 85000, 14.0),
            ('Limpeza Completa do AC', 'LIMPEZA', 'Desmontagem e limpeza profunda', 20000, 14.0),
            ('Limpeza com Produtos Especiais', 'LIMPEZA', 'Limpeza com produtos bactericidas e fungicidas', 30000, 14.0),
            ('Visita Técnica de Avaliação', 'DESLOCACAO', 'Deslocação para avaliação do local', 5000, 14.0),
            ('Orçamento no Local', 'DESLOCACAO', 'Deslocação para realização de orçamento', 3000, 14.0),
        ]
        for nome, tipo, desc, preco, iva in servicos_data:
            db.executar(
                "INSERT INTO servicos (nome, tipo, descricao, preco_base, taxa_iva) VALUES (?, ?, ?, ?, ?)",
                (nome, tipo, desc, preco, iva)
            )
        print(f"  ✅ {len(servicos_data)} serviços criados")
    
    print("✅ Dados de teste criados com sucesso!")