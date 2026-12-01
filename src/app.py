import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from database import ClinicaDatabase, calcular_imc, sanitizar_decimal


class ClinicaNutricaoApp:
    """Interface gráfica do Sistema de Gestão para Clínica de Nutrição (PIT II)."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistema de Gestão — Clínica de Nutrição (PIT II)")
        self.root.geometry("920x620")
        self.root.minsize(820, 540)

        self.db = ClinicaDatabase()
        self._construir_interface()
        self.atualizar_listas()

    def _construir_interface(self) -> None:
        header = tk.Frame(self.root, bg="#1B365D", height=55)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="Clínica de Nutrição — Sistema de Gestão e Acompanhamento (PIT II)",
            bg="#1B365D",
            fg="white",
            font=("Segoe UI", 13, "bold"),
            padx=15,
            pady=12,
        ).pack(side=tk.LEFT)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tab_pacientes = ttk.Frame(self.notebook)
        self.tab_agenda = ttk.Frame(self.notebook)
        self.tab_plano = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_pacientes, text="Pacientes & Anamnese")
        self.notebook.add(self.tab_agenda, text="Agendamento de Consultas")
        self.notebook.add(self.tab_plano, text="Plano Alimentar & Cálculos")

        self._montar_aba_pacientes()
        self._montar_aba_agenda()
        self._montar_aba_plano()

    def _montar_aba_pacientes(self) -> None:
        form = ttk.LabelFrame(self.tab_pacientes, text="Cadastro de Paciente", padding=10)
        form.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(form, text="Nome Completo:*").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.ent_nome = ttk.Entry(form, width=32)
        self.ent_nome.grid(row=0, column=1, padx=6, pady=3)

        ttk.Label(form, text="CPF (11 dígitos):*").grid(row=0, column=2, sticky=tk.W, pady=3)
        self.ent_cpf = ttk.Entry(form, width=18)
        self.ent_cpf.grid(row=0, column=3, padx=6, pady=3)

        ttk.Label(form, text="Nascimento (DD/MM/AAAA):*").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.ent_nasc = ttk.Entry(form, width=18)
        self.ent_nasc.grid(row=1, column=1, sticky=tk.W, padx=6, pady=3)

        ttk.Label(form, text="Sexo (F/M):").grid(row=1, column=2, sticky=tk.W, pady=3)
        self.cmb_sexo = ttk.Combobox(form, values=["F", "M"], width=6, state="readonly")
        self.cmb_sexo.set("F")
        self.cmb_sexo.grid(row=1, column=3, sticky=tk.W, padx=6, pady=3)

        ttk.Label(form, text="Peso (kg):*").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.ent_peso = ttk.Entry(form, width=12)
        self.ent_peso.grid(row=2, column=1, sticky=tk.W, padx=6, pady=3)

        ttk.Label(form, text="Altura (m):*").grid(row=2, column=2, sticky=tk.W, pady=3)
        self.ent_altura = ttk.Entry(form, width=12)
        self.ent_altura.grid(row=2, column=3, sticky=tk.W, padx=6, pady=3)

        # Falha 04 corrigida: ScrolledText com barra de rolagem vertical dinâmica para anamnese
        ttk.Label(form, text="Anamnese / Restrições:").grid(row=3, column=0, sticky=tk.NW, pady=4)
        self.txt_anamnese = scrolledtext.ScrolledText(form, width=62, height=4, wrap=tk.WORD)
        self.txt_anamnese.grid(row=3, column=1, columnspan=3, sticky=tk.W, padx=6, pady=4)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=4, column=1, columnspan=3, sticky=tk.W, pady=6)
        ttk.Button(btn_frame, text="Salvar Paciente", command=self.salvar_paciente).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="Inativar Selecionado", command=self.inativar_selecionado).pack(side=tk.LEFT, padx=4)

        cols = ("id", "nome", "cpf", "peso", "altura", "imc")
        self.tree_pacientes = ttk.Treeview(self.tab_pacientes, columns=cols, show="headings", height=9)
        for col, title, w in [
            ("id", "ID", 50),
            ("nome", "Nome", 250),
            ("cpf", "CPF", 120),
            ("peso", "Peso (kg)", 90),
            ("altura", "Altura (m)", 90),
            ("imc", "IMC / Classificação", 220),
        ]:
            self.tree_pacientes.heading(col, text=title)
            self.tree_pacientes.column(col, width=w)
        self.tree_pacientes.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    def _montar_aba_agenda(self) -> None:
        form = ttk.LabelFrame(self.tab_agenda, text="Nova Consulta", padding=10)
        form.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(form, text="ID do Paciente:*").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.ent_cons_pac_id = ttk.Entry(form, width=10)
        self.ent_cons_pac_id.grid(row=0, column=1, sticky=tk.W, padx=6)

        ttk.Label(form, text="Nutricionista:*").grid(row=0, column=2, sticky=tk.W, pady=4)
        self.ent_nutri = ttk.Entry(form, width=28)
        self.ent_nutri.insert(0, "Dra. Ana Paula Silva")
        self.ent_nutri.grid(row=0, column=3, sticky=tk.W, padx=6)

        ttk.Label(form, text="Data e Hora (DD/MM/AAAA HH:MM):*").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.ent_data_hora = ttk.Entry(form, width=22)
        self.ent_data_hora.grid(row=1, column=1, sticky=tk.W, padx=6)

        ttk.Label(form, text="Observações:").grid(row=1, column=2, sticky=tk.W, pady=4)
        self.ent_cons_obs = ttk.Entry(form, width=28)
        self.ent_cons_obs.grid(row=1, column=3, sticky=tk.W, padx=6)

        ttk.Button(form, text="Agendar Consulta", command=self.agendar_consulta).grid(
            row=2, column=1, sticky=tk.W, pady=6
        )

        cols = ("id", "paciente", "nutri", "data_hora", "status")
        self.tree_consultas = ttk.Treeview(self.tab_agenda, columns=cols, show="headings", height=12)
        for col, title, w in [
            ("id", "ID", 50),
            ("paciente", "Paciente", 230),
            ("nutri", "Nutricionista", 200),
            ("data_hora", "Data / Hora", 160),
            ("status", "Status", 120),
        ]:
            self.tree_consultas.heading(col, text=title)
            self.tree_consultas.column(col, width=w)
        self.tree_consultas.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    def _montar_aba_plano(self) -> None:
        form = ttk.LabelFrame(self.tab_plano, text="Adicionar Item ao Plano Alimentar", padding=10)
        form.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(form, text="ID Paciente:*").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.ent_plano_pac = ttk.Entry(form, width=10)
        self.ent_plano_pac.grid(row=0, column=1, sticky=tk.W, padx=6)

        ttk.Label(form, text="Refeição:*").grid(row=0, column=2, sticky=tk.W, pady=4)
        self.cmb_refeicao = ttk.Combobox(
            form, values=["Café da Manhã", "Almoço", "Lanche", "Jantar"], width=18, state="readonly"
        )
        self.cmb_refeicao.set("Almoço")
        self.cmb_refeicao.grid(row=0, column=3, sticky=tk.W, padx=6)

        ttk.Label(form, text="Alimento:*").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.ent_alimento = ttk.Entry(form, width=25)
        self.ent_alimento.grid(row=1, column=1, sticky=tk.W, padx=6)

        ttk.Label(form, text="Quantidade (g):*").grid(row=1, column=2, sticky=tk.W, pady=4)
        self.ent_qtd = ttk.Entry(form, width=14)
        self.ent_qtd.grid(row=1, column=3, sticky=tk.W, padx=6)

        ttk.Label(form, text="Calorias (kcal):*").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.ent_kcal = ttk.Entry(form, width=14)
        self.ent_kcal.grid(row=2, column=1, sticky=tk.W, padx=6)

        ttk.Button(form, text="Adicionar ao Plano", command=self.adicionar_item_plano).grid(
            row=2, column=3, sticky=tk.W, pady=6
        )

        self.lbl_total_kcal = tk.Label(
            self.tab_plano,
            text="Total Calórico do Paciente Selecionado: 0.0 kcal",
            font=("Segoe UI", 11, "bold"),
            fg="#1B365D",
        )
        self.lbl_total_kcal.pack(anchor=tk.W, padx=12, pady=10)

    def salvar_paciente(self) -> None:
        try:
            self.db.cadastrar_paciente(
                nome=self.ent_nome.get(),
                cpf=self.ent_cpf.get(),
                data_nascimento=self.ent_nasc.get(),
                sexo=self.cmb_sexo.get(),
                peso=self.ent_peso.get(),
                altura=self.ent_altura.get(),
                anamnese=self.txt_anamnese.get("1.0", tk.END),
            )
            messagebox.showinfo("Sucesso", "Paciente cadastrado com sucesso!")
            for ent in (self.ent_nome, self.ent_cpf, self.ent_nasc, self.ent_peso, self.ent_altura):
                ent.delete(0, tk.END)
            self.txt_anamnese.delete("1.0", tk.END)
            self.atualizar_listas()
        except ValueError as err:
            messagebox.showwarning("Validação", str(err))

    def inativar_selecionado(self) -> None:
        sel = self.tree_pacientes.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um paciente na tabela para inativar.")
            return
        pac_id = int(self.tree_pacientes.item(sel[0], "values")[0])
        if messagebox.askyesno("Confirmar Inativação", "Deseja inativar este paciente mantendo o histórico?"):
            self.db.inativar_paciente(pac_id)
            self.atualizar_listas()

    def agendar_consulta(self) -> None:
        try:
            pac_id = int(self.ent_cons_pac_id.get())
            self.db.agendar_consulta(
                paciente_id=pac_id,
                nutricionista=self.ent_nutri.get(),
                data_hora=self.ent_data_hora.get(),
                observacoes=self.ent_cons_obs.get(),
            )
            messagebox.showinfo("Sucesso", "Consulta agendada com sucesso!")
            self.ent_data_hora.delete(0, tk.END)
            self.ent_cons_obs.delete(0, tk.END)
            self.atualizar_listas()
        except ValueError as err:
            messagebox.showwarning("Agendamento", str(err))

    def adicionar_item_plano(self) -> None:
        try:
            pac_id = int(self.ent_plano_pac.get())
            self.db.adicionar_item_plano(
                paciente_id=pac_id,
                refeicao=self.cmb_refeicao.get(),
                alimento=self.ent_alimento.get(),
                quantidade_g=self.ent_qtd.get(),
                calorias=self.ent_kcal.get(),
            )
            total = self.db.total_calorias_paciente(pac_id)
            self.lbl_total_kcal.config(text=f"Total Calórico do Paciente #{pac_id}: {total} kcal")
            messagebox.showinfo("Sucesso", "Item adicionado ao plano alimentar!")
            self.ent_alimento.delete(0, tk.END)
            self.ent_qtd.delete(0, tk.END)
            self.ent_kcal.delete(0, tk.END)
        except ValueError as err:
            messagebox.showwarning("Plano Alimentar", str(err))

    def atualizar_listas(self) -> None:
        for item in self.tree_pacientes.get_children():
            self.tree_pacientes.delete(item)
        for p in self.db.listar_pacientes(apenas_ativos=True):
            imc, classif = calcular_imc(p["peso"], p["altura"])
            self.tree_pacientes.insert(
                "",
                tk.END,
                values=(p["id"], p["nome"], p["cpf"], p["peso"], p["altura"], f"{imc} ({classif})"),
            )

        for item in self.tree_consultas.get_children():
            self.tree_consultas.delete(item)
        for c in self.db.listar_consultas():
            self.tree_consultas.insert(
                "",
                tk.END,
                values=(c["id"], c["paciente_nome"], c["nutricionista"], c["data_hora"], c["status"]),
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = ClinicaNutricaoApp(root)
    root.mainloop()
