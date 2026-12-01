import re
import sqlite3
from typing import Dict, List, Optional, Tuple


def sanitizar_decimal(valor: str) -> float:
    """Converte strings numéricas com vírgula ou ponto em float válido (Falha 03 corrigida)."""
    if valor is None:
        raise ValueError("O valor numérico não pode ser vazio.")
    texto = str(valor).strip().replace(",", ".")
    if not texto:
        raise ValueError("O valor numérico não pode ser vazio.")
    numero = float(texto)
    if numero < 0:
        raise ValueError("O valor numérico não pode ser negativo.")
    return numero


def validar_cpf(cpf: str) -> str:
    """Remove máscara e valida se o CPF contém 11 dígitos numéricos."""
    digitos = re.sub(r"\D", "", cpf or "")
    if len(digitos) != 11:
        raise ValueError("CPF inválido: informe exatamente 11 dígitos numéricos.")
    return digitos


def calcular_imc(peso_kg: float, altura_m: float) -> Tuple[float, str]:
    """Calcula o IMC e retorna o valor arredondado e a classificação."""
    if peso_kg <= 0 or altura_m <= 0:
        raise ValueError("Peso e altura devem ser maiores que zero.")
    imc = round(peso_kg / (altura_m ** 2), 2)
    if imc < 18.5:
        classificacao = "Abaixo do peso"
    elif imc < 25.0:
        classificacao = "Peso normal"
    elif imc < 30.0:
        classificacao = "Sobrepeso"
    else:
        classificacao = "Obesidade"
    return imc, classificacao


def calcular_tmb(peso_kg: float, altura_m: float, idade: int, sexo: str) -> float:
    """Calcula a Taxa Metabólica Basal (equação de Mifflin-St Jeor)."""
    if idade <= 0:
        raise ValueError("A idade deve ser maior que zero.")
    altura_cm = altura_m * 100.0
    sexo_norm = (sexo or "F").strip().upper()
    if sexo_norm == "M":
        tmb = (10 * peso_kg) + (6.25 * altura_cm) - (5 * idade) + 5
    else:
        tmb = (10 * peso_kg) + (6.25 * altura_cm) - (5 * idade) - 161
    return round(tmb, 2)


class ClinicaDatabase:
    """Camada de acesso a dados e regras de negócio da Clínica de Nutrição."""

    def __init__(self, db_path: str = "clinica_nutricao.db"):
        self.db_path = db_path
        self._criar_tabelas()

    def _conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _criar_tabelas(self) -> None:
        with self._conectar() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS pacientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    cpf TEXT NOT NULL UNIQUE,
                    data_nascimento TEXT NOT NULL,
                    sexo TEXT NOT NULL DEFAULT 'F',
                    peso REAL NOT NULL,
                    altura REAL NOT NULL,
                    anamnese TEXT DEFAULT '',
                    ativo INTEGER NOT NULL DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS consultas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    nutricionista TEXT NOT NULL,
                    data_hora TEXT NOT NULL,
                    observacoes TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'Agendada',
                    FOREIGN KEY (paciente_id) REFERENCES pacientes(id)
                );

                CREATE TABLE IF NOT EXISTS planos_alimentares (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    refeicao TEXT NOT NULL,
                    alimento TEXT NOT NULL,
                    quantidade_g REAL NOT NULL,
                    calorias REAL NOT NULL,
                    FOREIGN KEY (paciente_id) REFERENCES pacientes(id)
                );
                """
            )

    def cadastrar_paciente(
        self,
        nome: str,
        cpf: str,
        data_nascimento: str,
        sexo: str,
        peso: str,
        altura: str,
        anamnese: str = "",
    ) -> int:
        """Cadastra um paciente validando campos obrigatórios e duplicidade de CPF (Falha 01)."""
        nome_limpo = (nome or "").strip()
        nasc_limpo = (data_nascimento or "").strip()
        if not nome_limpo:
            raise ValueError("O campo 'Nome' é obrigatório.")
        if not nasc_limpo:
            raise ValueError("O campo 'Data de Nascimento' é obrigatório.")

        cpf_limpo = validar_cpf(cpf)
        peso_val = sanitizar_decimal(peso)
        altura_val = sanitizar_decimal(altura)
        calcular_imc(peso_val, altura_val)  # Garante valores positivos válidos

        with self._conectar() as conn:
            existente = conn.execute(
                "SELECT id FROM pacientes WHERE cpf = ?", (cpf_limpo,)
            ).fetchone()
            if existente:
                raise ValueError("Já existe um paciente cadastrado com este CPF.")

            cursor = conn.execute(
                """
                INSERT INTO pacientes (nome, cpf, data_nascimento, sexo, peso, altura, anamnese, ativo)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    nome_limpo,
                    cpf_limpo,
                    nasc_limpo,
                    (sexo or "F").strip().upper(),
                    peso_val,
                    altura_val,
                    (anamnese or "").strip(),
                ),
            )
            return cursor.lastrowid

    def listar_pacientes(self, apenas_ativos: bool = True) -> List[Dict]:
        query = "SELECT * FROM pacientes"
        if apenas_ativos:
            query += " WHERE ativo = 1"
        query += " ORDER BY nome ASC"
        with self._conectar() as conn:
            rows = conn.execute(query).fetchall()
            return [dict(r) for r in rows]

    def inativar_paciente(self, paciente_id: int) -> None:
        """Exclusão lógica para preservar o histórico de consultas vinculadas (Falha 04)."""
        with self._conectar() as conn:
            cur = conn.execute(
                "UPDATE pacientes SET ativo = 0 WHERE id = ?", (paciente_id,)
            )
            if cur.rowcount == 0:
                raise ValueError("Paciente não encontrado.")

    def agendar_consulta(
        self, paciente_id: int, nutricionista: str, data_hora: str, observacoes: str = ""
    ) -> int:
        """Agenda consulta verificando conflitos de horário para o nutricionista (Falha 02)."""
        nutri_limpo = (nutricionista or "").strip()
        dh_limpo = (data_hora or "").strip()
        if not nutri_limpo or not dh_limpo:
            raise ValueError("Nutricionista e Data/Hora são obrigatórios.")

        with self._conectar() as conn:
            pac = conn.execute(
                "SELECT id, ativo FROM pacientes WHERE id = ?", (paciente_id,)
            ).fetchone()
            if not pac or pac["ativo"] == 0:
                raise ValueError("Paciente inválido ou inativo.")

            conflito = conn.execute(
                """
                SELECT id FROM consultas
                WHERE nutricionista = ? AND data_hora = ? AND status = 'Agendada'
                """,
                (nutri_limpo, dh_limpo),
            ).fetchone()
            if conflito:
                raise ValueError(
                    f"Conflito de agenda: {nutri_limpo} já possui consulta marcada em {dh_limpo}."
                )

            cur = conn.execute(
                """
                INSERT INTO consultas (paciente_id, nutricionista, data_hora, observacoes, status)
                VALUES (?, ?, ?, ?, 'Agendada')
                """,
                (paciente_id, nutri_limpo, dh_limpo, (observacoes or "").strip()),
            )
            return cur.lastrowid

    def listar_consultas(self) -> List[Dict]:
        with self._conectar() as conn:
            rows = conn.execute(
                """
                SELECT c.id, p.nome AS paciente_nome, c.nutricionista, c.data_hora, c.status, c.observacoes
                FROM consultas c
                JOIN pacientes p ON p.id = c.paciente_id
                ORDER BY c.data_hora ASC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def adicionar_item_plano(
        self, paciente_id: int, refeicao: str, alimento: str, quantidade_g: str, calorias: str
    ) -> int:
        """Adiciona item ao plano alimentar aceitando vírgula ou ponto nos decimais (Falha 03)."""
        if not (refeicao or "").strip() or not (alimento or "").strip():
            raise ValueError("Refeição e Alimento são obrigatórios.")
        qtd_val = sanitizar_decimal(quantidade_g)
        cal_val = sanitizar_decimal(calorias)

        with self._conectar() as conn:
            cur = conn.execute(
                """
                INSERT INTO planos_alimentares (paciente_id, refeicao, alimento, quantidade_g, calorias)
                VALUES (?, ?, ?, ?, ?)
                """,
                (paciente_id, refeicao.strip(), alimento.strip(), qtd_val, cal_val),
            )
            return cur.lastrowid

    def total_calorias_paciente(self, paciente_id: int) -> float:
        with self._conectar() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(calorias), 0) AS total FROM planos_alimentares WHERE paciente_id = ?",
                (paciente_id,),
            ).fetchone()
            return round(float(row["total"]), 2)
