# ⚓ Náutica — Sistema de Gestão de Alugueres

Aplicação desktop para gestão de alugueres de embarcações (kayaks, gaivotas, SUP).

---

## Requisitos

- Python 3.9 ou superior
- Windows 10/11 ou Linux (Ubuntu 20.04+)

---

## Instalação

### Windows

```bat
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Iniciar a aplicação
python main.py
```

### Linux

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Iniciar
python3 main.py
```

---

## Contas de acesso (padrão)

| Utilizador       | Código | Função      |
|-----------------|--------|-------------|
| Patrão          | 1234   | Staff       |
| Colaborador Demo| 0001   | Colaborador |

> ⚠️ Alterar os códigos após a primeira utilização via **⚙️ Staff → Editar Utilizador**.

---

## Funcionalidades

### 🏠 Dashboard
- Visão geral dos alugueres ativos com contagem regressiva em tempo real
- Botão **"Novo Aluguer"** com formulário completo
- Painel lateral de disponibilidade por categoria
- Estatísticas do dia (ativos, receita, disponíveis)
- Notificações automáticas 15 min antes do retorno previsto
- Devoluções com opção de aplicar multa por atraso

### 📦 Inventário
- Registo de kayaks, gaivotas, pranchas SUP e respetivo equipamento
- Filtros por categoria e estado
- Alteração de estado (disponível / alugado / manutenção / indisponível)
- Edição restrita a staff

### 💶 Preços
- Tabela de preços por categoria e duração
- Cálculo automático no momento do aluguer
- Edição restrita a staff

### 📊 Relatórios
- **Hoje** — resumo do dia com totais por categoria
- **Esta Semana** — totais acumulados desde segunda-feira
- **Este Mês** — disponível apenas para staff
- **Personalizado** — pesquisa por intervalo de datas (staff)

### ⚙️ Staff (exclusivo)
- Gestão de utilizadores (criar, editar, remover)
- Definição de códigos de acesso

---

## Base de dados

A base de dados SQLite é criada automaticamente em `data/nautica.db` na primeira execução.
Não é necessária instalação adicional de software de base de dados.

---

## Estrutura do projeto

```
nautica_app/
├── main.py                  # Ponto de entrada
├── requirements.txt
├── data/
│   └── nautica.db           # Base de dados (criada automaticamente)
└── modules/
    ├── database.py          # Todas as operações de BD
    ├── styles.py            # Tema visual completo
    ├── login_window.py      # Ecrã de login com teclado numérico
    ├── main_window.py       # Janela principal + navegação
    ├── dashboard.py         # Dashboard + cards de aluguer + disponibilidade
    ├── rental_dialog.py     # Formulário de novo aluguer
    ├── inventory_panel.py   # Gestão de inventário
    ├── prices_panel.py      # Tabela de preços
    ├── reports_panel.py     # Relatórios e histórico
    └── staff_panel.py       # Gestão de utilizadores
```
