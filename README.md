# Sistema de Gestão para Clínica de Nutrição — PIT II

Projeto desenvolvido como entrega do **Projeto Integrador Transdisciplinar II (PIT II)** do curso de Graduação EAD em **Engenharia de Software** (Cruzeiro do Sul Educacional).

- **Autor:** Jhordan Nykerson Santos Silva
- **RGM:** 34851119
- **Repositório:** https://github.com/JhordanNYK/clinica-nutricao-pit2

---

## Objetivo do Sistema

Aplicação desktop/web desenvolvida em **Python 3.9** com persistência em **SQLite** para gestão integrada de clínicas de nutrição, abrangendo:

1. **Cadastro e Gestão de Pacientes** (com validação de CPF, dados antropométricos e inativação lógica para preservar histórico).
2. **Cálculo Antropométrico e Nutricional** (IMC, Taxa Metabólica Basal pela equação de Mifflin-St Jeor e sanitização automática de entradas decimais com vírgula ou ponto).
3. **Agendamento de Consultas** (com verificação automática de conflitos de horário).
4. **Plano Alimentar e Anamnese Clínica** (registo de restrições alimentares e refeições personalizadas).

---

## Estrutura do Repositório

```text
clinica-nutricao-pit2/
├── docs/
│   └── DOCUMENTACAO_PIT_II.md      # Documentação técnica atualizada (Requisitos, Arquitetura, DER)
├── src/
│   ├── __init__.py
│   ├── database.py                 # Camada de persistência SQLite e regras de negócio
│   └── app.py                      # Interface gráfica (Tkinter) com validações e scroll
├── tests/
│   └── test_sistema.py             # Testes automatizados unitários e de integração (unittest)
├── requirements.txt                # Dependências do projeto
└── README.md                       # Guia de execução e visão geral
```

---

## Como Executar Localmente

### Pré-requisitos
- Python 3.9 ou superior instalado (com suporte padrão a `tkinter` e `sqlite3`).

### Execução da Aplicação
```bash
git clone https://github.com/JhordanNYK/clinica-nutricao-pit2.git
cd clinica-nutricao-pit2
python src/app.py
```

### Execução dos Testes Automatizados
```bash
python -m unittest discover -s tests -v
```

---

## Histórico de Melhorias (Laudo de Qualidade)

Após os testes de aceitação realizados com 5 utilizadores, foram aplicadas as seguintes correções no código:
- **Falha 01:** Validação de campos obrigatórios e verificação de CPF duplicado antes da inserção no banco.
- **Falha 02:** Bloqueio de conflitos de agenda para o mesmo nutricionista na mesma data e hora.
- **Falha 03:** Função `sanitizar_decimal()` para aceitar tanto vírgula (`120,5`) quanto ponto (`120.5`) nos cálculos nutricionais.
- **Falha 04:** Barra de rolagem vertical dinâmica no campo de anamnese e exclusão lógica (`ativo = 0`) para manter a integridade referencial do histórico de consultas.
