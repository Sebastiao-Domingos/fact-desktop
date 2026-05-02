import customtkinter as ctk
from views.clientes_view import ClientesView
from views.servicos_view import ServicosView
from views.faturas_view import FaturasView
from models import Fatura


class MainWindow(ctk.CTk):
    def __init__(self, usuario):
        super().__init__()
        
        self.usuario = usuario
        
        # Configurar tema
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Cores personalizadas
        self.cores = {
            'sidebar_bg': "#1a1a2e",      # Azul escuro profundo
            'sidebar_hover': "#16213e",    # Azul escuro hover
            'sidebar_text': "#e0e0e0",     # Cinza claro
            'sidebar_active': "#0f3460",   # Azul médio para ativo
            'header_bg': "#ffffff",        # Branco
            'header_text': "#1a1a2e",      # Azul escuro
            'content_bg': "#f5f6fa",       # Cinza muito claro
            'card_bg': "#ffffff",          # Branco
            'accent': "#e94560",           # Vermelho/rosa para destaques
            'primary': "#0f3460",          # Azul principal
            'success': "#00b894",          # Verde
            'warning': "#fdcb6e",          # Amarelo
            'danger': "#e17055",           # Laranja avermelhado
            'info': "#0984e3",             # Azul claro
        }
        
        self.title("Sistema de Facturação - Empresa de AC")
        self.geometry("1200x700")
        
        # Configurar fundo
        self.configure(fg_color=self.cores['content_bg'])
        
        # Centralizar
        self.center_window()
        
        # Configurar grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Criar interface
        self.criar_sidebar()
        self.criar_header()
        self.criar_area_principal()
        
        # Mostrar dashboard inicial
        self.mostrar_dashboard()
        
        # Bind para redimensionamento
        self.bind('<Configure>', self.on_resize)
    
    def center_window(self):
        """Centraliza a janela."""
        self.update_idletasks()
        width = 1200
        height = 700
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def on_resize(self, event):
        """Mantém o sidebar com tamanho fixo ao redimensionar."""
        if event.widget == self:
            self.sidebar_frame.configure(width=260)
    
    def criar_sidebar(self):
        """Cria a barra lateral de navegação com design moderno."""
        # Frame do sidebar com cor de fundo escura
        self.sidebar_frame = ctk.CTkFrame(
            self,
            width=260,
            fg_color=self.cores['sidebar_bg'],
            corner_radius=0
        )
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_propagate(False)
        
        # Container para logo
        logo_frame = ctk.CTkFrame(
            self.sidebar_frame,
            fg_color="transparent",
            height=100
        )
        logo_frame.pack(fill="x", pady=(30, 20))
        logo_frame.pack_propagate(False)
        
        # Logo/ícone
        ctk.CTkLabel(
            logo_frame,
            text="❄️",
            font=ctk.CTkFont(size=36)
        ).pack(pady=(10, 5))
        
        # Nome da empresa
        ctk.CTkLabel(
            logo_frame,
            text="Empresa de AC",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.cores['sidebar_text']
        ).pack()
        
        # Subtítulo
        ctk.CTkLabel(
            logo_frame,
            text="Sistema de Facturação",
            font=ctk.CTkFont(size=11),
            text_color="#888888"
        ).pack()
        
        # Separador
        ctk.CTkFrame(
            self.sidebar_frame,
            height=1,
            fg_color="#2a2a4a"
        ).pack(fill="x", padx=20, pady=(0, 20))
        
        # Container de navegação
        nav_frame = ctk.CTkFrame(
            self.sidebar_frame,
            fg_color="transparent"
        )
        nav_frame.pack(fill="both", expand=True, padx=10)
        
        # Botões de navegação com ícones
        self.criar_botao_nav(nav_frame, "📊  Dashboard", self.mostrar_dashboard)
        self.criar_botao_nav(nav_frame, "📄  Faturas", self.mostrar_faturas)
        self.criar_botao_nav(nav_frame, "👥  Clientes", self.mostrar_clientes)
        self.criar_botao_nav(nav_frame, "🔧  Serviços", self.mostrar_servicos)
        
        # Separador inferior
        ctk.CTkFrame(
            self.sidebar_frame,
            height=1,
            fg_color="#2a2a4a"
        ).pack(fill="x", padx=20, pady=(10, 10), side="bottom")
        
        # Informações do usuário no bottom
        user_frame = ctk.CTkFrame(
            self.sidebar_frame,
            fg_color="transparent",
            height=70
        )
        user_frame.pack(fill="x", side="bottom", pady=(0, 10))
        user_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            user_frame,
            text=f"👤 {self.usuario['nome_completo']}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.cores['sidebar_text']
        ).pack(pady=(10, 2))
        
        ctk.CTkLabel(
            user_frame,
            text=f"@{self.usuario['username']}",
            font=ctk.CTkFont(size=10),
            text_color="#888888"
        ).pack()
        
        # Botão sair
        sair_btn = ctk.CTkButton(
            self.sidebar_frame,
            text="🚪  Sair",
            command=self.sair,
            fg_color="transparent",
            border_width=1,
            border_color=self.cores['danger'],
            text_color=self.cores['danger'],
            hover_color=self.cores['danger'],
            height=35,
            corner_radius=8,
            font=ctk.CTkFont(size=12)
        )
        sair_btn.pack(fill="x", padx=15, pady=10, side="bottom")
    
    def criar_botao_nav(self, parent, texto, comando):
        """Cria um botão de navegação estilizado."""
        btn = ctk.CTkButton(
            parent,
            text=texto,
            command=comando,
            fg_color="transparent",
            hover_color=self.cores['sidebar_hover'],
            text_color=self.cores['sidebar_text'],
            anchor="w",
            height=42,
            corner_radius=8,
            font=ctk.CTkFont(size=13)
        )
        btn.pack(fill="x", pady=3)
        
        # Efeito hover personalizado
        def on_enter(event, b=btn):
            b.configure(fg_color=self.cores['sidebar_hover'])
        
        def on_leave(event, b=btn):
            b.configure(fg_color="transparent")
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
    
    def criar_header(self):
        """Cria o header superior."""
        self.header_frame = ctk.CTkFrame(
            self,
            height=60,
            fg_color=self.cores['header_bg'],
            corner_radius=0
        )
        self.header_frame.grid(row=0, column=1, sticky="ew")
        self.header_frame.grid_propagate(False)
        
        # Título do header
        self.header_title = ctk.CTkLabel(
            self.header_frame,
            text="📊 Dashboard",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.cores['header_text']
        )
        self.header_title.pack(side="left", padx=25, pady=15)
        
        # Data e hora à direita (opcional)
        from datetime import datetime
        data_atual = datetime.now().strftime("%d/%m/%Y %H:%M")
        ctk.CTkLabel(
            self.header_frame,
            text=f"🕐 {data_atual}",
            font=ctk.CTkFont(size=12),
            text_color="#888888"
        ).pack(side="right", padx=25, pady=15)
        
        # Linha de separação
        ctk.CTkFrame(
            self,
            height=2,
            fg_color="#e0e0e0"
        ).grid(row=0, column=1, sticky="ew", pady=(60, 0))
    
    def criar_area_principal(self):
        """Cria a área principal de conteúdo."""
        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color=self.cores['content_bg']
        )
        self.content.grid(row=0, column=1, sticky="nsew", padx=0, pady=(62, 0))
    
    def mostrar_dashboard(self):
        """Mostra a tela de dashboard com cards coloridos."""
        self.limpar_conteudo()
        self.header_title.configure(text="📊 Dashboard")
        
        stats = Fatura.estatisticas()
        
        # Frame para cards
        cards_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        # Card Clientes
        self.criar_card(
            cards_frame,
            "👥",
            "Clientes",
            str(stats['total_clientes']),
            "Ativos",
            self.cores['info'],
            0
        )
        
        # Card Serviços
        self.criar_card(
            cards_frame,
            "🔧",
            "Serviços",
            str(stats['total_servicos']),
            "Cadastrados",
            self.cores['success'],
            1
        )
        
        # Card Faturas
        self.criar_card(
            cards_frame,
            "📄",
            "Faturas (Mês)",
            str(stats['faturas_mes']),
            "Emitidas",
            self.cores['primary'],
            2
        )
        
        # Card Total Faturado
        self.criar_card(
            cards_frame,
            "💰",
            "Faturado (Mês)",
            "0,00 AOA",
            "Este mês",
            self.cores['accent'],
            3
        )
        
        # Mensagem de boas-vindas
        welcome_frame = ctk.CTkFrame(
            self.content,
            fg_color=self.cores['card_bg'],
            corner_radius=10
        )
        welcome_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            welcome_frame,
            text=f"👋 Bem-vindo(a), {self.usuario['nome_completo']}!",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.cores['header_text']
        ).pack(pady=(30, 10))
        
        ctk.CTkLabel(
            welcome_frame,
            text="Selecione uma opção no menu lateral para começar a usar o sistema.",
            font=ctk.CTkFont(size=14),
            text_color="#888888"
        ).pack(pady=(0, 10))
        
        # Atalhos rápidos
        atalhos_frame = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        atalhos_frame.pack(pady=20)
        
        ctk.CTkButton(
            atalhos_frame,
            text="📄 Nova Fatura",
            command=self.mostrar_faturas,
            fg_color=self.cores['primary'],
            hover_color="#0a2647",
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            atalhos_frame,
            text="👥 Novo Cliente",
            command=self.mostrar_clientes,
            fg_color=self.cores['success'],
            hover_color="#00a381",
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="left", padx=10)
        
        # Espaço extra
        ctk.CTkLabel(welcome_frame, text="").pack(pady=10)
    
    def criar_card(self, parent, emoji, titulo, valor, subtitulo, cor, coluna):
        """Cria um card de estatística colorido."""
        # Frame externo com sombra simulada
        card_outer = ctk.CTkFrame(
            parent,
            fg_color="#e0e0e0",
            corner_radius=12
        )
        card_outer.grid(row=0, column=coluna, padx=10, pady=10, sticky="nsew")
        
        # Card interno
        card = ctk.CTkFrame(
            card_outer,
            fg_color=self.cores['card_bg'],
            corner_radius=10
        )
        card.pack(fill="both", expand=True, padx=2, pady=2)
        
        parent.grid_columnconfigure(coluna, weight=1)
        
        # Barra colorida no topo
        barra = ctk.CTkFrame(
            card,
            height=4,
            fg_color=cor,
            corner_radius=0
        )
        barra.pack(fill="x")
        
        # Conteúdo do card
        ctk.CTkLabel(
            card,
            text=emoji,
            font=ctk.CTkFont(size=28)
        ).pack(pady=(15, 5))
        
        ctk.CTkLabel(
            card,
            text=titulo,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#888888"
        ).pack()
        
        ctk.CTkLabel(
            card,
            text=valor,
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=cor
        ).pack(pady=5)
        
        ctk.CTkLabel(
            card,
            text=subtitulo,
            font=ctk.CTkFont(size=11),
            text_color="#aaaaaa"
        ).pack(pady=(0, 15))
    
    def mostrar_clientes(self):
        """Mostra a tela de clientes."""
        self.limpar_conteudo()
        self.header_title.configure(text="👥 Clientes")
        ClientesView(self.content, self.usuario)
    
    def mostrar_servicos(self):
        """Mostra a tela de serviços."""
        self.limpar_conteudo()
        self.header_title.configure(text="🔧 Serviços")
        ServicosView(self.content, self.usuario)
    
    def mostrar_faturas(self):
        """Mostra a tela de faturas."""
        self.limpar_conteudo()
        self.header_title.configure(text="📄 Faturas")
        FaturasView(self.content, self.usuario)
    
    def limpar_conteudo(self):
        """Limpa a área de conteúdo."""
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def sair(self):
        """Sai do sistema."""
        self.destroy()
        from main import LoginWindow
        app = LoginWindow()
        app.mainloop()