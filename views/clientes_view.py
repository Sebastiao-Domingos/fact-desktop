import customtkinter as ctk
from tkinter import ttk, messagebox
from models import Cliente


class ClientesView(ctk.CTkFrame):
    def __init__(self, parent, usuario):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.usuario = usuario
        
        # Cores
        self.cores = {
            'bg': "#f5f6fa",
            'card': "#ffffff",
            'primary': "#0f3460",
            'success': "#00b894",
            'danger': "#e17055",
            'info': "#0984e3",
            'text': "#2d3436",
            'text_light': "#888888",
            'border': "#e0e0e0",
        }
        
        self.pack(fill="both", expand=True)
        self.criar_interface()
        self.carregar_clientes()
    
    def criar_interface(self):
        """Cria a interface de clientes com design moderno."""
        # Container principal com padding
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Cabeçalho
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        # Título e descrição
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="Gestão de Clientes",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.cores['text']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_frame,
            text="Gerencie todos os clientes da empresa",
            font=ctk.CTkFont(size=12),
            text_color=self.cores['text_light']
        ).pack(anchor="w")
        
        # Botão Novo Cliente
        ctk.CTkButton(
            header_frame,
            text="➕ Novo Cliente",
            command=self.novo_cliente,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="right")
        
        # Barra de busca
        search_frame = ctk.CTkFrame(main_container, fg_color=self.cores['card'], corner_radius=10)
        search_frame.pack(fill="x", pady=(0, 10))
        
        search_icon = ctk.CTkLabel(
            search_frame,
            text="🔍",
            font=ctk.CTkFont(size=16)
        )
        search_icon.pack(side="left", padx=(15, 5), pady=10)
        
        self.busca_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Buscar por nome, telefone, email ou NIF...",
            height=35,
            fg_color="transparent",
            border_width=0,
            font=ctk.CTkFont(size=13)
        )
        self.busca_entry.pack(side="left", fill="x", expand=True, padx=5, pady=10)
        self.busca_entry.bind('<KeyRelease>', self.filtrar_clientes)
        
        # Frame da tabela
        table_card = ctk.CTkFrame(main_container, fg_color=self.cores['card'], corner_radius=10)
        table_card.pack(fill="both", expand=True)
        
        # Estilo da tabela
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configurar cores da tabela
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
        style.map("Treeview.Heading",
            background=[('active', '#e9ecef')]
        )
        
        # Treeview
        columns = ('ID', 'Nome', 'Telefone', 'Email', 'Morada', 'NIF')
        self.tree = ttk.Treeview(
            table_card,
            columns=columns,
            show='headings',
            height=12
        )
        
        # Configurar colunas
        colunas_config = {
            'ID': 60,
            'Nome': 200,
            'Telefone': 130,
            'Email': 200,
            'Morada': 180,
            'NIF': 100,
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=colunas_config.get(col, 100), anchor='w')
        
        # Scrollbar estilizada
        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=10)
        
        # Bind duplo clique
        self.tree.bind('<Double-1>', self.editar_cliente)
        
        # Frame de ações
        actions_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        actions_frame.pack(fill="x", pady=(10, 0))
        
        # Contador de clientes
        self.contador_label = ctk.CTkLabel(
            actions_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=self.cores['text_light']
        )
        self.contador_label.pack(side="left")
        
        # Botões de ação
        ctk.CTkButton(
            actions_frame,
            text="✏️ Editar Cliente",
            command=lambda: self.editar_cliente(None),
            fg_color=self.cores['info'],
            hover_color="#0873c7",
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            actions_frame,
            text="🗑️ Excluir Cliente",
            command=self.excluir_cliente,
            fg_color=self.cores['danger'],
            hover_color="#c0392b",
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        ).pack(side="right", padx=5)
    
    def carregar_clientes(self):
        """Carrega a lista de clientes."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        clientes = Cliente.todos()
        for i, cliente in enumerate(clientes):
            # Alternar cores das linhas
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', 'end', values=(
                cliente['id'],
                cliente['nome'],
                cliente.get('telefone', '---'),
                cliente.get('email', '---'),
                cliente.get('morada', '---'),
                cliente.get('nif', '---'),
            ), tags=(tag,))
        
        # Configurar tags para cores alternadas
        self.tree.tag_configure('even', background='#ffffff')
        self.tree.tag_configure('odd', background='#f8f9fa')
        
        # Atualizar contador
        self.contador_label.configure(text=f"Total: {len(clientes)} cliente(s)")
    
    def filtrar_clientes(self, event=None):
        """Filtra clientes por termo de busca."""
        termo = self.busca_entry.get().strip()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if termo:
            clientes = Cliente.buscar(termo)
        else:
            clientes = Cliente.todos()
        
        for i, cliente in enumerate(clientes):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', 'end', values=(
                cliente['id'],
                cliente['nome'],
                cliente.get('telefone', '---'),
                cliente.get('email', '---'),
                cliente.get('morada', '---'),
                cliente.get('nif', '---'),
            ), tags=(tag,))
        
        self.contador_label.configure(text=f"Total: {len(clientes)} cliente(s)")
    
    def novo_cliente(self):
        """Abre formulário para novo cliente."""
        dialog = ClienteFormDialog(self, titulo="Novo Cliente")
        if dialog.resultado:
            Cliente.criar(dialog.resultado)
            self.carregar_clientes()
            messagebox.showinfo("✅ Sucesso", "Cliente criado com sucesso!")
    
    def editar_cliente(self, event):
        """Abre formulário para editar cliente."""
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("⚠️ Aviso", "Selecione um cliente primeiro!")
            return
        
        item = self.tree.item(selecionado[0])
        cliente_id = item['values'][0]
        cliente = Cliente.obter(cliente_id)
        
        dialog = ClienteFormDialog(self, titulo="Editar Cliente", cliente=cliente)
        if dialog.resultado:
            Cliente.atualizar(cliente_id, dialog.resultado)
            self.carregar_clientes()
            messagebox.showinfo("✅ Sucesso", "Cliente atualizado com sucesso!")
    
    def excluir_cliente(self):
        """Exclui um cliente."""
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("⚠️ Aviso", "Selecione um cliente primeiro!")
            return
        
        item = self.tree.item(selecionado[0])
        cliente_id = item['values'][0]
        cliente_nome = item['values'][1]
        
        if messagebox.askyesno(
            "🗑️ Confirmar Exclusão",
            f"Tem certeza que deseja excluir o cliente:\n\n{cliente_nome}?\n\nEsta ação não pode ser desfeita!"
        ):
            Cliente.excluir(cliente_id)
            self.carregar_clientes()
            messagebox.showinfo("✅ Sucesso", "Cliente excluído com sucesso!")


class ClienteFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, titulo="Cliente", cliente=None):
        super().__init__(parent)
        
        self.resultado = None
        self.title(titulo)
        self.geometry("550x500")
        self.resizable(False, False)
        
        # Cores
        self.cores = {
            'primary': "#0f3460",
            'success': "#00b894",
            'bg': "#f5f6fa",
            'card': "#ffffff",
        }
        
        # Configurar janela
        self.configure(fg_color=self.cores['bg'])
        
        # Centralizar
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (550 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (500 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.grab_set()
        self.criar_formulario(cliente)
    
    def criar_formulario(self, cliente):
        """Cria o formulário estilizado."""
        # Container principal
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)
        
        # Cabeçalho
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        icon = "➕" if not cliente else "✏️"
        ctk.CTkLabel(
            header,
            text=f"{icon} {self.title()}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.cores['primary']
        ).pack()
        
        # Card do formulário
        form_card = ctk.CTkFrame(
            main_frame,
            fg_color=self.cores['card'],
            corner_radius=10
        )
        form_card.pack(fill="both", expand=True)
        
        form_content = ctk.CTkFrame(form_card, fg_color="transparent")
        form_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Campos do formulário
        campos = [
            ("👤 Nome *", "nome_entry", True),
            ("📞 Telefone", "telefone_entry", False),
            ("✉️ Email", "email_entry", False),
            ("📍 Morada", "morada_entry", False),
            ("🏷️ NIF", "nif_entry", False),
        ]
        
        entries = {}
        for label_text, attr_name, required in campos:
            ctk.CTkLabel(
                form_content,
                text=label_text,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#555"
            ).pack(anchor="w", pady=(10, 2))
            
            entry = ctk.CTkEntry(
                form_content,
                height=38,
                corner_radius=6,
                border_color="#ddd",
                font=ctk.CTkFont(size=13)
            )
            entry.pack(fill="x", pady=(0, 5))
            setattr(self, attr_name, entry)
            entries[attr_name] = entry
        
        # Preencher dados se edição
        if cliente:
            self.nome_entry.insert(0, cliente.get('nome', ''))
            self.telefone_entry.insert(0, cliente.get('telefone', ''))
            self.email_entry.insert(0, cliente.get('email', ''))
            self.morada_entry.insert(0, cliente.get('morada', ''))
            self.nif_entry.insert(0, cliente.get('nif', ''))
        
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
        if not nome:
            messagebox.showwarning("⚠️ Aviso", "O nome é obrigatório!")
            return
        
        self.resultado = {
            'nome': nome,
            'telefone': self.telefone_entry.get().strip(),
            'email': self.email_entry.get().strip(),
            'morada': self.morada_entry.get().strip(),
            'nif': self.nif_entry.get().strip(),
        }
        self.destroy()