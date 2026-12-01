import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from database import ClinicaDatabase, calcular_imc, calcular_tmb, sanitizar_decimal


class TestClinicaNutricao(unittest.TestCase):
    """Suíte de testes automatizados validando as correções descritas no Laudo de Qualidade."""

    def setUp(self):
        self.tmp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.tmp_db.close()
        self.db = ClinicaDatabase(db_path=self.tmp_db.name)

    def tearDown(self):
        if os.path.exists(self.tmp_db.name):
            os.remove(self.tmp_db.name)

    def test_validacao_campos_e_cpf_duplicado_falha_01(self):
        # Campo obrigatório vazio deve lançar ValueError
        with self.assertRaises(ValueError):
            self.db.cadastrar_paciente("", "12345678901", "10/05/1995", "F", "65", "1.65")

        # Cadastro válido
        pac_id = self.db.cadastrar_paciente(
            "Ana Clara", "123.456.789-01", "10/05/1995", "F", "65,5", "1,65", "Sem restrições"
        )
        self.assertGreater(pac_id, 0)

        # CPF duplicado deve ser bloqueado
        with self.assertRaises(ValueError):
            self.db.cadastrar_paciente("Outra Pessoa", "12345678901", "12/08/1990", "M", "80", "1.80")

    def test_bloqueio_conflito_agenda_falha_02(self):
        pac1 = self.db.cadastrar_paciente("Paciente 1", "11122233344", "01/01/1990", "M", "78", "1.75")
        pac2 = self.db.cadastrar_paciente("Paciente 2", "55566677788", "02/02/1992", "F", "60", "1.62")

        self.db.agendar_consulta(pac1, "Dra. Ana Paula", "10/12/2026 14:00")

        # Mesmo nutricionista, data e hora deve gerar erro de conflito
        with self.assertRaises(ValueError):
            self.db.agendar_consulta(pac2, "Dra. Ana Paula", "10/12/2026 14:00")

    def test_sanitizacao_decimal_virgula_e_ponto_falha_03(self):
        self.assertEqual(sanitizar_decimal("120,5"), 120.5)
        self.assertEqual(sanitizar_decimal("120.5"), 120.5)

        pac_id = self.db.cadastrar_paciente("Carlos Silva", "99988877766", "15/03/1988", "M", "82,4", "1,78")
        self.db.adicionar_item_plano(pac_id, "Almoço", "Arroz integral", "150,5", "185,25")
        self.db.adicionar_item_plano(pac_id, "Almoço", "Peito de frango", "120.0", "198.00")

        self.assertEqual(self.db.total_calorias_paciente(pac_id), 383.25)

    def test_inativacao_logica_preserva_historico_falha_04(self):
        pac_id = self.db.cadastrar_paciente("Mariana Lima", "44433322211", "20/07/1994", "F", "58", "1.60")
        self.db.agendar_consulta(pac_id, "Dra. Ana Paula", "15/12/2026 10:00")

        # Inativar não deve quebrar integridade referencial das consultas
        self.db.inativar_paciente(pac_id)
        self.assertEqual(len(self.db.listar_pacientes(apenas_ativos=True)), 0)
        self.assertEqual(len(self.db.listar_consultas()), 1)

    def test_calculos_antropometricos(self):
        imc, classif = calcular_imc(70.0, 1.75)
        self.assertEqual(imc, 22.86)
        self.assertEqual(classif, "Peso normal")
        self.assertGreater(calcular_tmb(70.0, 1.75, 30, "M"), 1600)


if __name__ == "__main__":
    unittest.main()
