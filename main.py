import customtkinter as ctk
from views.main_window import MainWindow
from database import db, Usuario, criar_seeds
import sys

# Configuração do tema
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Sistema de Facturação - Empresa de AC")
        self.geometry("500x450")
        self.resizable(False, False)
        
        self.center_window()
        self.criar_widgets()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def criar_widgets(self):
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(expand=True, fill="both", padx=40, pady=40)
        
        # Logo e título
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🏢 Empresa de AC",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Sistema de Facturação v1.0",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle_label.pack(pady=(0, 40))
        
        # Frame do formulário
        form_frame = ctk.CTkFrame(main_frame)
        form_frame.pack(fill="x", pady=20)
        
        # Username
        ctk.CTkLabel(form_frame, text="👤 Usuário", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        self.username_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite seu usuário",
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.username_entry.pack(fill="x", padx=20, pady=(0, 15))
        self.username_entry.insert(0, "admin")  # Preencher automaticamente
        
        # Senha
        ctk.CTkLabel(form_frame, text="🔒 Senha", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(0, 5))
        self.senha_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite sua senha",
            show="•",
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.senha_entry.pack(fill="x", padx=20, pady=(0, 15))
        self.senha_entry.insert(0, "admin123")  # Preencher automaticamente
        
        # Botão de login
        login_button = ctk.CTkButton(
            main_frame,
            text="🚀 Entrar no Sistema",
            command=self.fazer_login,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        login_button.pack(fill="x", pady=(20, 10))
        
        # Mensagem de erro
        self.error_label = ctk.CTkLabel(
            main_frame,
            text="",
            text_color="red",
            font=ctk.CTkFont(size=12)
        )
        self.error_label.pack()
        
        # Bind Enter key
        self.bind('<Return>', lambda event: self.fazer_login())
        self.username_entry.focus()
    
    def fazer_login(self):
        username = self.username_entry.get().strip()
        senha = self.senha_entry.get().strip()
        
        if not username or not senha:
            self.error_label.configure(text="⚠️ Preencha todos os campos!")
            return
        
        usuario = Usuario.autenticar(username, senha)
        
        if usuario:
            self.destroy()
            app = MainWindow(usuario)
            app.mainloop()
        else:
            self.error_label.configure(text="❌ Usuário ou senha incorretos!")
            self.senha_entry.delete(0, 'end')
            self.senha_entry.focus()


if __name__ == "__main__":
    print("=" * 50)
    print("🏢 SISTEMA DE FACTURAÇÃO - EMPRESA DE AC")
    print("=" * 50)
    
    # Criar banco de dados
    print("📦 Inicializando banco de dados...")
    db.criar_tabelas()
    
    # Criar seeds automaticamente
    criar_seeds()
    
    print("\n🚀 Iniciando aplicação...")
    print("   Login padrão: admin / admin123")
    print("=" * 50)
    
    # Iniciar aplicação
    app = LoginWindow()
    app.mainloop()