import customtkinter as ctk
from tkinter import ttk, messagebox
from models import Fatura, Cliente, Servico
from datetime import date


class FaturasView(ctk.CTkFrame):
    def __init__(self, parent, usuario):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.usuario = usuario
        
        self.cores = {
            'bg': "#f5f6fa",
            'card': "#ffffff",
            'primary': "#0f3460",
            'success': "#00b894",
            'danger': "#e17055",
            'warning': "#fdcb6e",
            'info': "#0984e3",
            'text': "#2d3436",
            'text_light': "#888888",
        }
        
        self.pack(fill="both", expand=True)
        self.criar_interface()
        self.carregar_faturas()
    
    def criar_interface(self):
        """Cria a interface de faturas."""
        # Container principal
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # ========== CABEÇALHO ==========
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent", height=50)
        header_frame.pack(fill="x", pady=(0, 15))
        header_frame.pack_propagate(False)
        
        # Título à esquerda
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", fill="y")
        
        ctk.CTkLabel(
            title_frame,
            text="📄 Gestão de Faturas",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.cores['text']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_frame,
            text="Emita e gerencie todas as faturas",
            font=ctk.CTkFont(size=12),
            text_color=self.cores['text_light']
        ).pack(anchor="w")
        
        # Botão Nova Fatura à direita - BEM VISÍVEL
        btn_nova = ctk.CTkButton(
            header_frame,
            text="📄 NOVA FATURA",
            command=self.nova_fatura,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=40,
            width=180,
            corner_radius=8,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        btn_nova.pack(side="right", padx=(10, 0))
        
        # ========== TABELA ==========
        table_card = ctk.CTkFrame(main_container, fg_color=self.cores['card'], corner_radius=10)
        table_card.pack(fill="both", expand=True)
        
        # Estilo da tabela
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
            background=self.cores['card'],
            foreground=self.cores['text'],
            rowheight=35,
            fieldbackground=self.cores['card'],
            borderwidth=0,
            font=('Segoe UI', 11)
        )
        style.configure("Treeview.Heading",
            background="#f8f9fa",
            foreground=self.cores['text'],
            font=('Segoe UI', 11, 'bold'),
            borderwidth=0,
            padding=10
        )
        style.map("Treeview",
            background=[('selected', self.cores['primary'])],
            foreground=[('selected', 'white')]
        )
        
        # Treeview
        columns = ('ID', 'Número', 'Cliente', 'Data', 'Estado', 'Total')
        self.tree = ttk.Treeview(table_card, columns=columns, show='headings', height=10)
        
        colunas_config = {
            'ID': 50,
            'Número': 140,
            'Cliente': 250,
            'Data': 120,
            'Estado': 120,
            'Total': 150,
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=colunas_config.get(col, 100), anchor='w')
        
        self.tree.column('Total', anchor='e')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=10)
        
        # Bind duplo clique
        self.tree.bind('<Double-1>', self.visualizar_fatura)
        
        # ========== BOTÕES DE AÇÃO ==========
        actions_frame = ctk.CTkFrame(main_container, fg_color="transparent", height=45)
        actions_frame.pack(fill="x", pady=(10, 0))
        actions_frame.pack_propagate(False)
        
        # Contador
        self.contador_label = ctk.CTkLabel(
            actions_frame,
            text="Total: 0 fatura(s)",
            font=ctk.CTkFont(size=12),
            text_color=self.cores['text_light']
        )
        self.contador_label.pack(side="left", pady=10)
        
        # Botões à direita
        btn_visualizar = ctk.CTkButton(
            actions_frame,
            text="👁️ Visualizar",
            command=lambda: self.visualizar_fatura(None),
            fg_color=self.cores['info'],
            hover_color="#0873c7",
            height=35,
            width=120,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        )
        btn_visualizar.pack(side="right", padx=5)
        
        btn_anular = ctk.CTkButton(
            actions_frame,
            text="❌ Anular",
            command=self.anular_fatura,
            fg_color=self.cores['danger'],
            hover_color="#c0392b",
            height=35,
            width=100,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        )
        btn_anular.pack(side="right", padx=5)
        
        # Também adicionar botão Nova Fatura no topo da tabela
        btn_frame_top = ctk.CTkFrame(table_card, fg_color="transparent")
        btn_frame_top.pack(fill="x", padx=10, pady=(10, 0))
        
        ctk.CTkButton(
            btn_frame_top,
            text="➕ Nova Fatura",
            command=self.nova_fatura,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=32,
            width=140,
            corner_radius=6,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left")
    
    def carregar_faturas(self):
        """Carrega a lista de faturas."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        faturas = Fatura.todos()
        for i, fatura in enumerate(faturas):
            total = Fatura.total_com_iva(fatura['id'])
            
            estado_icon = {
                'EMITIDA': '✅',
                'ANULADA': '❌',
                'CORRIGIDA': '🔄',
            }.get(fatura['estado'], '')
            
            tag = 'even' if i % 2 == 0 else 'odd'
            if fatura['estado'] == 'ANULADA':
                tag = 'anulada'
            
            self.tree.insert('', 'end', values=(
                fatura['id'],
                fatura['numero'],
                fatura.get('cliente_nome', 'N/A'),
                fatura['data_emissao'][:10] if fatura['data_emissao'] else 'N/A',
                f"{estado_icon} {fatura['estado']}",
                f"{total:,.2f} AOA",
            ), tags=(tag,))
        
        self.tree.tag_configure('even', background='#ffffff')
        self.tree.tag_configure('odd', background='#f8f9fa')
        self.tree.tag_configure('anulada', background='#ffeaa7')
        self.contador_label.configure(text=f"Total: {len(faturas)} fatura(s)")
    
    def nova_fatura(self):
        """Abre formulário para nova fatura."""
        print("DEBUG: Abrindo formulário de nova fatura...")
        dialog = FaturaFormDialog(self, usuario=self.usuario)
        self.wait_window(dialog)  # Esperar o diálogo fechar
        self.carregar_faturas()
        print("DEBUG: Fatura criada, lista atualizada.")
    
    def visualizar_fatura(self, event):
        """Visualiza detalhes de uma fatura."""
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("⚠️ Aviso", "Selecione uma fatura primeiro!")
            return
        
        item = self.tree.item(selecionado[0])
        fatura_id = item['values'][0]
        FaturaDetalheDialog(self, fatura_id)
    
    def anular_fatura(self):
        """Anula uma fatura."""
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("⚠️ Aviso", "Selecione uma fatura primeiro!")
            return
        
        item = self.tree.item(selecionado[0])
        fatura_id = item['values'][0]
        fatura_numero = item['values'][1]
        estado = item['values'][4]
        
        if 'ANULADA' in estado:
            messagebox.showwarning("⚠️ Aviso", "Esta fatura já está anulada!")
            return
        
        if messagebox.askyesno(
            "❌ Confirmar Anulação",
            f"Tem certeza que deseja anular a fatura:\n\n{fatura_numero}?\n\nEsta ação não pode ser desfeita!"
        ):
            Fatura.anular(fatura_id)
            self.carregar_faturas()
            messagebox.showinfo("✅ Sucesso", "Fatura anulada com sucesso!")


class FaturaFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, usuario):
        super().__init__(parent)
        
        self.parent = parent
        self.usuario = usuario
        self.itens = []
        
        self.cores = {
            'primary': "#0f3460",
            'success': "#00b894",
            'danger': "#e17055",
            'bg': "#f5f6fa",
            'card': "#ffffff",
        }
        
        self.title("📄 Nova Fatura")
        self.geometry("800x600")
        self.resizable(False, False)
        self.configure(fg_color=self.cores['bg'])
        
        # Centralizar
        self.update_idletasks()
        x = self.winfo_screenwidth() // 2 - 400
        y = self.winfo_screenheight() // 2 - 300
        self.geometry(f"+{x}+{y}")
        
        self.grab_set()
        self.criar_interface()
        self.focus()
    
    def criar_interface(self):
        """Cria a interface do formulário de fatura."""
        # Frame principal com scroll
        main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            main_frame,
            text="📄 EMITIR NOVA FATURA",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.cores['primary']
        ).pack(pady=(0, 20))
        
        # ========== SEÇÃO CLIENTE E DATA ==========
        section1 = ctk.CTkFrame(main_frame, fg_color=self.cores['card'], corner_radius=10)
        section1.pack(fill="x", pady=(0, 10))
        
        sec1_content = ctk.CTkFrame(section1, fg_color="transparent")
        sec1_content.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            sec1_content,
            text="👤 Selecione o Cliente",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#555"
        ).pack(anchor="w", pady=(0, 5))
        
        # Carregar clientes
        clientes = Cliente.todos()
        print(f"DEBUG: {len(clientes)} clientes encontrados")
        
        if not clientes:
            ctk.CTkLabel(
                sec1_content,
                text="⚠️ Nenhum cliente cadastrado! Cadastre clientes primeiro.",
                text_color="red"
            ).pack(anchor="w")
            self.cliente_combo = None
            self.clientes = []
        else:
            cliente_nomes = [f"{c['nome']} - {c.get('telefone', 'Sem tel')}" for c in clientes]
            self.cliente_combo = ctk.CTkComboBox(
                sec1_content,
                values=cliente_nomes,
                height=38,
                corner_radius=6,
                font=ctk.CTkFont(size=13)
            )
            self.cliente_combo.pack(fill="x", pady=(0, 10))
            if cliente_nomes:
                self.cliente_combo.set(cliente_nomes[0])
            self.clientes = clientes
        
        # Data
        ctk.CTkLabel(
            sec1_content,
            text="📅 Data da Prestação do Serviço",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#555"
        ).pack(anchor="w", pady=(10, 5))
        
        self.data_entry = ctk.CTkEntry(
            sec1_content,
            height=38,
            corner_radius=6,
            font=ctk.CTkFont(size=13)
        )
        self.data_entry.insert(0, date.today().isoformat())
        self.data_entry.pack(fill="x")
        
        # ========== SEÇÃO ITENS ==========
        section2 = ctk.CTkFrame(main_frame, fg_color=self.cores['card'], corner_radius=10)
        section2.pack(fill="x", pady=(0, 10))
        
        sec2_content = ctk.CTkFrame(section2, fg_color="transparent")
        sec2_content.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            sec2_content,
            text="🔧 Serviços Prestados",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#555"
        ).pack(anchor="w", pady=(0, 5))
        
        # Frame para itens
        self.itens_frame = ctk.CTkFrame(sec2_content, fg_color="transparent")
        self.itens_frame.pack(fill="x", pady=5)
        
        # Botão adicionar
        ctk.CTkButton(
            sec2_content,
            text="➕ ADICIONAR SERVIÇO",
            command=self.adicionar_item,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=35,
            corner_radius=6,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=(10, 5))
        
        # Adicionar primeiro item automaticamente
        self.adicionar_item()
        
        # ========== TOTAL ==========
        section3 = ctk.CTkFrame(main_frame, fg_color=self.cores['primary'], corner_radius=10)
        section3.pack(fill="x", pady=(0, 10))
        
        self.total_label = ctk.CTkLabel(
            section3,
            text="💰 TOTAL: 0,00 AOA",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white"
        )
        self.total_label.pack(padx=15, pady=15)
        
        # ========== OBSERVAÇÕES ==========
        section4 = ctk.CTkFrame(main_frame, fg_color=self.cores['card'], corner_radius=10)
        section4.pack(fill="x", pady=(0, 10))
        
        sec4_content = ctk.CTkFrame(section4, fg_color="transparent")
        sec4_content.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            sec4_content,
            text="📝 Observações",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#555"
        ).pack(anchor="w", pady=(0, 5))
        
        self.obs_entry = ctk.CTkEntry(
            sec4_content,
            height=38,
            corner_radius=6,
            font=ctk.CTkFont(size=13),
            placeholder_text="Observações adicionais (opcional)..."
        )
        self.obs_entry.pack(fill="x")
        
        # ========== BOTÕES FINAIS ==========
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="❌ Cancelar",
            command=self.destroy,
            fg_color="#95a5a6",
            hover_color="#7f8c8d",
            height=40,
            width=120,
            corner_radius=8,
            font=ctk.CTkFont(size=13)
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="✅ EMITIR FATURA",
            command=self.emitir_fatura,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=40,
            width=180,
            corner_radius=8,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="right", padx=5)
    
    def adicionar_item(self):
        """Adiciona um novo item à fatura."""
        servicos = Servico.todos()
        
        if not servicos:
            ctk.CTkLabel(
                self.itens_frame,
                text="⚠️ Nenhum serviço cadastrado!",
                text_color="red"
            ).pack()
            return
        
        servico_nomes = [f"{s['nome']} ({(s['preco_base']):,.0f} AOA)" for s in servicos]
        
        # Card do item
        item_card = ctk.CTkFrame(self.itens_frame, fg_color="#f0f0f0", corner_radius=6)
        item_card.pack(fill="x", pady=3)
        
        item_content = ctk.CTkFrame(item_card, fg_color="transparent")
        item_content.pack(fill="x", padx=10, pady=8)
        
        # Combo de serviço
        combo = ctk.CTkComboBox(
            item_content,
            values=servico_nomes,
            width=350,
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        )
        combo.pack(side="left", padx=(0, 10))
        if servico_nomes:
            combo.set(servico_nomes[0])
        
        # Quantidade
        qtd_frame = ctk.CTkFrame(item_content, fg_color="transparent")
        qtd_frame.pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(qtd_frame, text="Qtd:", font=ctk.CTkFont(size=11)).pack(side="left", padx=(0, 3))
        qtd_entry = ctk.CTkEntry(qtd_frame, width=60, height=32, corner_radius=6, font=ctk.CTkFont(size=12))
        qtd_entry.insert(0, "1")
        qtd_entry.pack(side="left")
        
        # Botão remover
        remover_btn = ctk.CTkButton(
            item_content,
            text="🗑️",
            width=35,
            height=32,
            fg_color=self.cores['danger'],
            hover_color="#c0392b",
            corner_radius=6,
            command=lambda f=item_card: self.remover_item(f)
        )
        remover_btn.pack(side="right")
        
        self.itens.append({
            'frame': item_card,
            'combo': combo,
            'qtd': qtd_entry,
            'servicos': servicos
        })
        
        # Atualizar total quando mudar seleção
        combo.configure(command=self.atualizar_total)
        qtd_entry.bind('<KeyRelease>', lambda e: self.atualizar_total())
        
        self.atualizar_total()
    
    def remover_item(self, frame):
        """Remove um item da fatura."""
        if len(self.itens) <= 1:
            messagebox.showwarning("⚠️ Aviso", "A fatura deve ter pelo menos um item!")
            return
        frame.destroy()
        self.itens = [i for i in self.itens if i['frame'].winfo_exists()]
        self.atualizar_total()
    
    def atualizar_total(self, *args):
        """Atualiza o total da fatura."""
        total = 0
        for item in self.itens:
            try:
                selecionado = item['combo'].get()
                qtd = float(item['qtd'].get() or 0)
                
                for servico in item['servicos']:
                    nome_curto = servico['nome']
                    if nome_curto in selecionado:
                        preco_iva = servico['preco_base'] * (1 + servico['taxa_iva'] / 100)
                        total += preco_iva * qtd
                        break
            except (ValueError, AttributeError):
                pass
        
        self.total_label.configure(text=f"💰 TOTAL: {total:,.2f} AOA")
    
    def emitir_fatura(self):
        """Emite a fatura."""
        # Validar cliente
        if not self.cliente_combo:
            messagebox.showwarning("⚠️ Aviso", "Nenhum cliente disponível! Cadastre clientes primeiro.")
            return
        
        cliente_texto = self.cliente_combo.get()
        if not cliente_texto:
            messagebox.showwarning("⚠️ Aviso", "Selecione um cliente!")
            return
        
        # Extrair nome do cliente do texto
        cliente_nome = cliente_texto.split(' - ')[0]
        cliente = next((c for c in self.clientes if c['nome'] == cliente_nome), None)
        
        if not cliente:
            messagebox.showwarning("⚠️ Aviso", f"Cliente '{cliente_nome}' não encontrado!")
            return
        
        # Validar itens
        if not self.itens:
            messagebox.showwarning("⚠️ Aviso", "Adicione pelo menos um serviço!")
            return
        
        print(f"DEBUG: Emitindo fatura para cliente: {cliente['nome']} (ID: {cliente['id']})")
        
        # Criar fatura
        fatura = Fatura.criar({
            'cliente_id': cliente['id'],
            'data_prestacao': self.data_entry.get() or date.today().isoformat(),
            'observacoes': self.obs_entry.get(),
            'usuario_id': self.usuario.get('id', 1)
        })
        
        print(f"DEBUG: Fatura criada: {fatura}")
        
        if not fatura:
            messagebox.showerror("❌ Erro", "Não foi possível criar a fatura. Verifique os dados.")
            return
        
        # Adicionar itens
        for item in self.itens:
            try:
                selecionado = item['combo'].get()
                qtd = float(item['qtd'].get() or 1)
                
                # Encontrar o serviço
                servico = None
                for s in item['servicos']:
                    if s['nome'] in selecionado:
                        servico = s
                        break
                
                if servico:
                    print(f"DEBUG: Adicionando item: {servico['nome']} x{qtd}")
                    Fatura.adicionar_item(fatura['id'], {
                        'servico_id': servico['id'],
                        'descricao': servico['nome'],
                        'quantidade': qtd,
                        'preco_unitario': servico['preco_base'],
                        'taxa_iva': servico.get('taxa_iva', 14.0)
                    })
            except Exception as e:
                print(f"DEBUG: Erro ao adicionar item: {e}")
        
        total = Fatura.total_com_iva(fatura['id'])
        messagebox.showinfo("✅ Sucesso", f"Fatura {fatura['numero']} emitida com sucesso!\n\nTotal: {total:,.2f} AOA")
        self.destroy()


class FaturaDetalheDialog(ctk.CTkToplevel):
    def __init__(self, parent, fatura_id):
        super().__init__(parent)
        
        self.title("👁️ Detalhes da Fatura")
        self.geometry("600x500")
        self.resizable(False, False)
        self.configure(fg_color="#f5f6fa")
        
        # Centralizar
        self.update_idletasks()
        x = self.winfo_screenwidth() // 2 - 300
        y = self.winfo_screenheight() // 2 - 250
        self.geometry(f"+{x}+{y}")
        
        self.grab_set()
        
        fatura = Fatura.obter(fatura_id)
        itens = Fatura.itens(fatura_id)
        total = Fatura.total_com_iva(fatura_id)
        
        self.criar_interface(fatura, itens, total)
    
    def criar_interface(self, fatura, itens, total):
        """Cria a interface de detalhes."""
        main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Cabeçalho
        header = ctk.CTkFrame(main_frame, fg_color="#ffffff", corner_radius=10)
        header.pack(fill="x", pady=(0, 10))
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            header_content,
            text=f"📄 {fatura['numero']}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#0f3460"
        ).pack(anchor="w")
        
        estado_emoji = {'EMITIDA': '✅', 'ANULADA': '❌', 'CORRIGIDA': '🔄'}
        estado_cor = {'EMITIDA': '#00b894', 'ANULADA': '#e17055', 'CORRIGIDA': '#fdcb6e'}
        
        ctk.CTkLabel(
            header_content,
            text=f"{estado_emoji.get(fatura['estado'], '')} {fatura['estado']}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=estado_cor.get(fatura['estado'], '#000')
        ).pack(anchor="w", pady=(5, 0))
        
        # Informações
        info_card = ctk.CTkFrame(main_frame, fg_color="#ffffff", corner_radius=10)
        info_card.pack(fill="x", pady=(0, 10))
        
        info_content = ctk.CTkFrame(info_card, fg_color="transparent")
        info_content.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(info_content, text=f"👤 Cliente: {fatura.get('cliente_nome', 'N/A')}", font=ctk.CTkFont(size=13)).pack(anchor="w", pady=2)
        ctk.CTkLabel(info_content, text=f"📅 Emissão: {fatura.get('data_emissao', 'N/A')[:10]}", font=ctk.CTkFont(size=13)).pack(anchor="w", pady=2)
        ctk.CTkLabel(info_content, text=f"🔧 Prestação: {fatura.get('data_prestacao', 'N/A')}", font=ctk.CTkFont(size=13)).pack(anchor="w", pady=2)
        
        # Itens
        itens_card = ctk.CTkFrame(main_frame, fg_color="#ffffff", corner_radius=10)
        itens_card.pack(fill="x", pady=(0, 10))
        
        itens_content = ctk.CTkFrame(itens_card, fg_color="transparent")
        itens_content.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(itens_content, text="📋 Itens:", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0f3460").pack(anchor="w", pady=(0, 10))
        
        for item in itens:
            com_iva = item['quantidade'] * item['preco_unitario'] * (1 + item['taxa_iva'] / 100)
            ctk.CTkLabel(
                itens_content,
                text=f"  • {item['descricao']} ×{item['quantidade']} = {com_iva:,.2f} AOA",
                font=ctk.CTkFont(size=12)
            ).pack(anchor="w", pady=2)
        
        # Total
        total_frame = ctk.CTkFrame(main_frame, fg_color="#0f3460", corner_radius=10)
        total_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            total_frame,
            text=f"💰 TOTAL: {total:,.2f} AOA",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white"
        ).pack(padx=20, pady=15)
        
        # Observações
        if fatura.get('observacoes'):
            obs_card = ctk.CTkFrame(main_frame, fg_color="#ffffff", corner_radius=10)
            obs_card.pack(fill="x", pady=(0, 10))
            obs_content = ctk.CTkFrame(obs_card, fg_color="transparent")
            obs_content.pack(fill="x", padx=20, pady=15)
            ctk.CTkLabel(obs_content, text="📝 Observações:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(obs_content, text=fatura['observacoes'], font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(5, 0))
        
        # Botão fechar
        ctk.CTkButton(
            main_frame,
            text="Fechar",
            command=self.destroy,
            fg_color="#95a5a6",
            hover_color="#7f8c8d",
            height=35,
            corner_radius=8
        ).pack(pady=(10, 0))