# Documentação Técnica — Sistema de Gestão para Clínica de Nutrição (PIT II)

**Aluno:** Jhordan Nykerson Santos Silva  
**RGM:** 34851119  
**Curso:** Engenharia de Software — Cruzeiro do Sul Educacional  

---

## 1. Visão Geral e Escopo
O sistema tem como objetivo informatizar o fluxo de atendimento de consultórios e clínicas de nutrição, substituindo planilhas manuais por uma base relacional íntegra, com cálculos nutricionais automatizados e controlo de agenda.

## 2. Requisitos Funcionais (RF)
- **RF01 – Gestão de Pacientes:** Permitir o cadastro, consulta, atualização e inativação lógica de pacientes, validando obrigatoriedade de nome e unicidade de CPF.
- **RF02 – Avaliação Antropométrica:** Calcular automaticamente o Índice de Massa Corporal (IMC), a classificação nutricional e a Taxa Metabólica Basal (TMB).
- **RF03 – Agendamento de Consultas:** Permitir marcar, listar e cancelar consultas associadas a um paciente ativo, bloqueando conflitos de data e horário.
- **RF04 – Plano Alimentar e Anamnese:** Registar refeições, calorias/macronutrientes (com suporte a separador decimal vírgula ou ponto) e observações clínicas extensas.

## 3. Requisitos Não Funcionais (RNF)
- **RNF01 – Persistência e Integridade:** Armazenamento local em banco relacional SQLite com chaves estrangeiras ativadas (`PRAGMA foreign_keys = ON`).
- **RNF02 – Usabilidade:** Interface gráfica responsiva com alertas claros de validação e barras de rolagem para campos de texto longos.
- **RNF03 – Manutenibilidade:** Arquitetura em camadas separando interface (`app.py`), regras de negócio/dados (`database.py`) e suíte de testes (`test_sistema.py`).

## 4. Modelagem de Dados (Entidades Principais)
- **`pacientes`**: `id` (PK), `nome`, `cpf` (UNIQUE), `data_nascimento`, `sexo`, `peso`, `altura`, `anamnese`, `ativo` (1 = Ativo, 0 = Inativo).
- **`consultas`**: `id` (PK), `paciente_id` (FK -> `pacientes.id`), `nutricionista`, `data_hora`, `observacoes`, `status`.
- **`planos_alimentares`**: `id` (PK), `paciente_id` (FK -> `pacientes.id`), `refeicao`, `alimento`, `quantidade_g`, `calorias`.
