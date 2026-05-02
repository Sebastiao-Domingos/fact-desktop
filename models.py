from database import db
from datetime import datetime, date


class Cliente:
    @staticmethod
    def todos(ativos=True):
        """Retorna todos os clientes."""
        query = "SELECT * FROM clientes"
        if ativos:
            query += " WHERE ativo=1"
        query += " ORDER BY nome"
        return [dict(row) for row in db.executar(query)]
    
    @staticmethod
    def buscar(termo):
        """Busca clientes por termo."""
        termo = f"%{termo}%"
        return [dict(row) for row in db.executar("""
            SELECT * FROM clientes 
            WHERE ativo=1 AND (
                nome LIKE ? OR telefone LIKE ? OR email LIKE ? OR nif LIKE ?
            )
            ORDER BY nome
        """, (termo, termo, termo, termo))]
    
    @staticmethod
    def obter(cliente_id):
        """Obtém um cliente pelo ID."""
        resultado = db.executar("SELECT * FROM clientes WHERE id=?", (cliente_id,))
        return dict(resultado[0]) if resultado else None
    
    @staticmethod
    def criar(cliente_data):
        """Cria um novo cliente."""
        db.executar("""
            INSERT INTO clientes (nome, telefone, email, morada, nif)
            VALUES (?, ?, ?, ?, ?)
        """, (
            cliente_data['nome'],
            cliente_data.get('telefone', ''),
            cliente_data.get('email', ''),
            cliente_data.get('morada', ''),
            cliente_data.get('nif', '')
        ))
    
    @staticmethod
    def atualizar(cliente_id, cliente_data):
        """Atualiza um cliente."""
        db.executar("""
            UPDATE clientes 
            SET nome=?, telefone=?, email=?, morada=?, nif=?,
                atualizado_em=datetime('now','localtime')
            WHERE id=?
        """, (
            cliente_data['nome'],
            cliente_data.get('telefone', ''),
            cliente_data.get('email', ''),
            cliente_data.get('morada', ''),
            cliente_data.get('nif', ''),
            cliente_id
        ))
    
    @staticmethod
    def excluir(cliente_id):
        """Desativa um cliente (soft delete)."""
        db.executar("""
            UPDATE clientes SET ativo=0, atualizado_em=datetime('now','localtime')
            WHERE id=?
        """, (cliente_id,))


class Servico:
    @staticmethod
    def todos(ativos=True):
        """Retorna todos os serviços."""
        query = "SELECT * FROM servicos"
        if ativos:
            query += " WHERE ativo=1"
        query += " ORDER BY nome"
        return [dict(row) for row in db.executar(query)]
    
    @staticmethod
    def obter(servico_id):
        """Obtém um serviço pelo ID."""
        resultado = db.executar("SELECT * FROM servicos WHERE id=?", (servico_id,))
        return dict(resultado[0]) if resultado else None
    
    @staticmethod
    def criar(servico_data):
        """Cria um novo serviço."""
        db.executar("""
            INSERT INTO servicos (nome, tipo, descricao, preco_base, taxa_iva)
            VALUES (?, ?, ?, ?, ?)
        """, (
            servico_data['nome'],
            servico_data.get('tipo', 'OUTRO'),
            servico_data.get('descricao', ''),
            servico_data['preco_base'],
            servico_data.get('taxa_iva', 14.0)
        ))
    
    @staticmethod
    def atualizar(servico_id, servico_data):
        """Atualiza um serviço."""
        db.executar("""
            UPDATE servicos 
            SET nome=?, tipo=?, descricao=?, preco_base=?, taxa_iva=?,
                atualizado_em=datetime('now','localtime')
            WHERE id=?
        """, (
            servico_data['nome'],
            servico_data.get('tipo', 'OUTRO'),
            servico_data.get('descricao', ''),
            servico_data['preco_base'],
            servico_data.get('taxa_iva', 14.0),
            servico_id
        ))
    
    @staticmethod
    def excluir(servico_id):
        """Desativa um serviço (soft delete)."""
        db.executar("""
            UPDATE servicos SET ativo=0, atualizado_em=datetime('now','localtime')
            WHERE id=?
        """, (servico_id,))


class Fatura:
    @staticmethod
    def gerar_numero():
        """Gera o próximo número de fatura."""
        ano = datetime.now().year
        prefixo = f"FT-{ano}-"
        
        resultado = db.executar("""
            SELECT MAX(numero) as max_num FROM faturas 
            WHERE numero LIKE ?
        """, (f"{prefixo}%",))
        
        if resultado and resultado[0]['max_num']:
            ultimo = int(resultado[0]['max_num'].split('-')[-1])
            return f"{prefixo}{ultimo + 1:05d}"
        else:
            return f"{prefixo}00001"
    
    @staticmethod
    def todos(estado=None):
        """Retorna todas as faturas."""
        query = """
            SELECT f.*, c.nome as cliente_nome 
            FROM faturas f
            JOIN clientes c ON f.cliente_id = c.id
        """
        params = []
        if estado:
            query += " WHERE f.estado=?"
            params.append(estado)
        query += " ORDER BY f.data_emissao DESC"
        
        return [dict(row) for row in db.executar(query, params)]
    
    @staticmethod
    def obter(fatura_id):
        """Obtém uma fatura pelo ID."""
        resultado = db.executar("""
            SELECT f.*, c.nome as cliente_nome 
            FROM faturas f
            JOIN clientes c ON f.cliente_id = c.id
            WHERE f.id=?
        """, (fatura_id,))
        return dict(resultado[0]) if resultado else None
    
    @staticmethod
    def criar(fatura_data):
        """Cria uma nova fatura e retorna os dados."""
        numero = Fatura.gerar_numero()
        
        db.executar("""
            INSERT INTO faturas (numero, cliente_id, data_prestacao, observacoes, usuario_id)
            VALUES (?, ?, ?, ?, ?)
        """, (
            numero,
            fatura_data['cliente_id'],
            fatura_data.get('data_prestacao', date.today().isoformat()),
            fatura_data.get('observacoes', ''),
            fatura_data.get('usuario_id')
        ))
        
        # Retornar a fatura criada
        resultado = db.executar("SELECT * FROM faturas WHERE numero=?", (numero,))
        return dict(resultado[0]) if resultado else None
    
    @staticmethod
    def adicionar_item(fatura_id, item_data):
        """Adiciona um item à fatura."""
        db.executar("""
            INSERT INTO itens_fatura (fatura_id, servico_id, descricao, quantidade, preco_unitario, taxa_iva)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            fatura_id,
            item_data.get('servico_id'),
            item_data['descricao'],
            item_data.get('quantidade', 1),
            item_data['preco_unitario'],
            item_data.get('taxa_iva', 14.0)
        ))
    
    @staticmethod
    def itens(fatura_id):
        """Retorna os itens de uma fatura."""
        return [dict(row) for row in db.executar("""
            SELECT * FROM itens_fatura WHERE fatura_id=?
            ORDER BY id
        """, (fatura_id,))]
    
    @staticmethod
    def total_sem_iva(fatura_id):
        """Calcula o total sem IVA."""
        resultado = db.executar("""
            SELECT COALESCE(SUM(quantidade * preco_unitario), 0) as total
            FROM itens_fatura WHERE fatura_id=?
        """, (fatura_id,))
        return resultado[0]['total'] if resultado else 0
    
    @staticmethod
    def total_iva(fatura_id):
        """Calcula o total de IVA."""
        resultado = db.executar("""
            SELECT COALESCE(SUM(quantidade * preco_unitario * taxa_iva / 100), 0) as total
            FROM itens_fatura WHERE fatura_id=?
        """, (fatura_id,))
        return resultado[0]['total'] if resultado else 0
    
    @staticmethod
    def total_com_iva(fatura_id):
        """Calcula o total com IVA."""
        return Fatura.total_sem_iva(fatura_id) + Fatura.total_iva(fatura_id)
    
    @staticmethod
    def anular(fatura_id):
        """Anula uma fatura."""
        db.executar("UPDATE faturas SET estado='ANULADA' WHERE id=? AND estado='EMITIDA'", (fatura_id,))
    
    @staticmethod
    def estatisticas():
        """Retorna estatísticas gerais."""
        hoje = date.today()
        mes_atual = hoje.replace(day=1).isoformat()
        
        total_clientes = db.executar("SELECT COUNT(*) as total FROM clientes WHERE ativo=1")[0]['total']
        total_servicos = db.executar("SELECT COUNT(*) as total FROM servicos WHERE ativo=1")[0]['total']
        
        faturas_mes = db.executar("""
            SELECT COUNT(*) as total FROM faturas 
            WHERE data_emissao >= ? AND estado='EMITIDA'
        """, (mes_atual,))[0]['total']
        
        return {
            'total_clientes': total_clientes,
            'total_servicos': total_servicos,
            'faturas_mes': faturas_mes,
        }