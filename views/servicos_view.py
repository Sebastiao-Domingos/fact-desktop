import customtkinter as ctk
from tkinter import ttk, messagebox
from models import Servico


class ServicosView(ctk.CTkFrame):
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
            'info': "#0984e3",
            'text': "#2d3436",
            'text_light': "#888888",
            'warning': "#fdcb6e",
        }
        
        self.pack(fill="both", expand=True)
        self.criar_interface()
        self.carregar_servicos()
    
    def criar_interface(self):
        """Cria a interface de serviços."""
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Cabeçalho
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="Catálogo de Serviços",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.cores['text']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_frame,
            text="Gerencie os serviços prestados pela empresa",
            font=ctk.CTkFont(size=12),
            text_color=self.cores['text_light']
        ).pack(anchor="w")
        
        ctk.CTkButton(
            header_frame,
            text="➕ Novo Serviço",
            command=self.novo_servico,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="right")
        
        # Tabela
        table_card = ctk.CTkFrame(main_container, fg_color=self.cores['card'], corner_radius=10)
        table_card.pack(fill="both", expand=True)
        
        # Estilo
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
        
        columns = ('ID', 'Nome', 'Tipo', 'Preço Base', 'IVA', 'Preço c/ IVA')
        self.tree = ttk.Treeview(table_card, columns=columns, show='headings', height=12)
        
        colunas_config = {
            'ID': 50,
            'Nome': 280,
            'Tipo': 120,
            'Preço Base': 120,
            'IVA': 70,
            'Preço c/ IVA': 130,
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=colunas_config.get(col, 100), anchor='w')
        
        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=10)
        
        self.tree.bind('<Double-1>', self.editar_servico)
        
        # Ações
        actions_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        actions_frame.pack(fill="x", pady=(10, 0))
        
        self.contador_label = ctk.CTkLabel(
            actions_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=self.cores['text_light']
        )
        self.contador_label.pack(side="left")
        
        ctk.CTkButton(
            actions_frame,
            text="✏️ Editar",
            command=lambda: self.editar_servico(None),
            fg_color=self.cores['info'],
            hover_color="#0873c7",
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            actions_frame,
            text="🗑️ Excluir",
            command=self.excluir_servico,
            fg_color=self.cores['danger'],
            hover_color="#c0392b",
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        ).pack(side="right", padx=5)
    
    def carregar_servicos(self):
        """Carrega a lista de serviços."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        servicos = Servico.todos()
        for i, servico in enumerate(servicos):
            preco_iva = servico['preco_base'] * (1 + servico['taxa_iva'] / 100)
            tipo_display = {
                'INSTALACAO': '🔧 Instalação',
                'MANUTENCAO': '🔨 Manutenção',
                'REPARACAO': '🔩 Reparação',
                'LIMPEZA': '🧹 Limpeza',
                'DESLOCACAO': '🚗 Deslocação',
                'OUTRO': '📦 Outro',
            }.get(servico['tipo'], servico['tipo'])
            
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', 'end', values=(
                servico['id'],
                servico['nome'],
                tipo_display,
                f"{servico['preco_base']:,.2f} AOA",
                f"{servico['taxa_iva']:.0f}%",
                f"{preco_iva:,.2f} AOA",
            ), tags=(tag,))
        
        self.tree.tag_configure('even', background='#ffffff')
        self.tree.tag_configure('odd', background='#f8f9fa')
        self.contador_label.configure(text=f"Total: {len(servicos)} serviço(s)")
    
    def novo_servico(self):
        """Abre formulário para novo serviço."""
        dialog = ServicoFormDialog(self, titulo="Novo Serviço")
        if dialog.resultado:
            Servico.criar(dialog.resultado)
            self.carregar_servicos()
            messagebox.showinfo("✅ Sucesso", "Serviço criado com sucesso!")
    
    def editar_servico(self, event):
        """Abre formulário para editar serviço."""
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("⚠️ Aviso", "Selecione um serviço primeiro!")
            return
        
        item = self.tree.item(selecionado[0])
        servico_id = item['values'][0]
        servico = Servico.obter(servico_id)
        
        dialog = ServicoFormDialog(self, titulo="Editar Serviço", servico=servico)
        if dialog.resultado:
            Servico.atualizar(servico_id, dialog.resultado)
            self.carregar_servicos()
            messagebox.showinfo("✅ Sucesso", "Serviço atualizado com sucesso!")
    
    def excluir_servico(self):
        """Exclui um serviço."""
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("⚠️ Aviso", "Selecione um serviço primeiro!")
            return
        
        item = self.tree.item(selecionado[0])
        servico_id = item['values'][0]
        servico_nome = item['values'][1]
        
        if messagebox.askyesno(
            "🗑️ Confirmar Exclusão",
            f"Tem certeza que deseja excluir o serviço:\n\n{servico_nome}?"
        ):
            Servico.excluir(servico_id)
            self.carregar_servicos()
            messagebox.showinfo("✅ Sucesso", "Serviço excluído com sucesso!")


class ServicoFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, titulo="Serviço", servico=None):
        super().__init__(parent)
        
        self.resultado = None
        self.title(titulo)
        self.geometry("500x520")
        self.resizable(False, False)
        
        self.cores = {
            'primary': "#0f3460",
            'success': "#00b894",
            'bg': "#f5f6fa",
            'card': "#ffffff",
        }
        
        self.configure(fg_color=self.cores['bg'])
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (500 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (520 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.grab_set()
        self.criar_formulario(servico)
    
    def criar_formulario(self, servico):
        """Cria o formulário estilizado."""
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)
        
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        icon = "➕" if not servico else "✏️"
        ctk.CTkLabel(
            header,
            text=f"{icon} {self.title()}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.cores['primary']
        ).pack()
        
        form_card = ctk.CTkFrame(main_frame, fg_color=self.cores['card'], corner_radius=10)
        form_card.pack(fill="both", expand=True)
        
        form_content = ctk.CTkFrame(form_card, fg_color="transparent")
        form_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Nome
        ctk.CTkLabel(form_content, text="🔧 Nome do Serviço *", font=ctk.CTkFont(size=12, weight="bold"), text_color="#555").pack(anchor="w", pady=(10, 2))
        self.nome_entry = ctk.CTkEntry(form_content, height=38, corner_radius=6, border_color="#ddd", font=ctk.CTkFont(size=13))
        self.nome_entry.pack(fill="x", pady=(0, 10))
        
        # Tipo
        ctk.CTkLabel(form_content, text="📂 Tipo", font=ctk.CTkFont(size=12, weight="bold"), text_color="#555").pack(anchor="w", pady=(0, 2))
        self.tipo_combo = ctk.CTkComboBox(
            form_content,
            values=['INSTALACAO', 'MANUTENCAO', 'REPARACAO', 'LIMPEZA', 'DESLOCACAO', 'OUTRO'],
            height=38,
            corner_radius=6,
            font=ctk.CTkFont(size=13)
        )
        self.tipo_combo.pack(fill="x", pady=(0, 10))
        self.tipo_combo.set('INSTALACAO')
        
        # Preço e IVA lado a lado
        row_frame = ctk.CTkFrame(form_content, fg_color="transparent")
        row_frame.pack(fill="x", pady=(0, 10))
        
        left_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ctk.CTkLabel(left_frame, text="💰 Preço Base (AOA) *", font=ctk.CTkFont(size=12, weight="bold"), text_color="#555").pack(anchor="w", pady=(0, 2))
        self.preco_entry = ctk.CTkEntry(left_frame, height=38, corner_radius=6, border_color="#ddd", font=ctk.CTkFont(size=13))
        self.preco_entry.pack(fill="x")
        
        right_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="x", expand=True, padx=(5, 0))
        
        ctk.CTkLabel(right_frame, text="📊 IVA (%)", font=ctk.CTkFont(size=12, weight="bold"), text_color="#555").pack(anchor="w", pady=(0, 2))
        self.iva_entry = ctk.CTkEntry(right_frame, height=38, corner_radius=6, border_color="#ddd", font=ctk.CTkFont(size=13))
        self.iva_entry.insert(0, "14.0")
        self.iva_entry.pack(fill="x")
        
        # Descrição
        ctk.CTkLabel(form_content, text="📝 Descrição", font=ctk.CTkFont(size=12, weight="bold"), text_color="#555").pack(anchor="w", pady=(10, 2))
        self.descricao_entry = ctk.CTkEntry(form_content, height=38, corner_radius=6, border_color="#ddd", font=ctk.CTkFont(size=13))
        self.descricao_entry.pack(fill="x", pady=(0, 10))
        
        # Preencher se edição
        if servico:
            self.nome_entry.insert(0, servico.get('nome', ''))
            self.tipo_combo.set(servico.get('tipo', 'INSTALACAO'))
            self.preco_entry.insert(0, str(servico.get('preco_base', '')))
            self.iva_entry.delete(0, 'end')
            self.iva_entry.insert(0, str(servico.get('taxa_iva', 14.0)))
            self.descricao_entry.insert(0, servico.get('descricao', ''))
        
        # Botões
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="Cancelar",
            command=self.destroy,
            fg_color="#95a5a6",
            hover_color="#7f8c8d",
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(size=13)
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Salvar",
            command=self.salvar,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="right", padx=5)
    
    def salvar(self):
        """Salva os dados do formulário."""
        nome = self.nome_entry.get().strip()
        preco = self.preco_entry.get().strip()
        
        if not nome or not preco:
            messagebox.showwarning("⚠️ Aviso", "Nome e preço são obrigatórios!")
            return
        
        try:
            preco_base = float(preco)
            taxa_iva = float(self.iva_entry.get() or 14.0)
        except ValueError:
            messagebox.showwarning("⚠️ Aviso", "Preço e IVA devem ser numéricos!")
            return
        
        self.resultado = {
            'nome': nome,
            'tipo': self.tipo_combo.get(),
            'descricao': self.descricao_entry.get().strip(),
            'preco_base': preco_base,
            'taxa_iva': taxa_iva,
        }
        self.destroy()