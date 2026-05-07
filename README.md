<div align="center">

```
  ██████╗  ██████╗██╗       ██████╗  █████╗ ██████╗ 
  ██╔══██╗██╔════╝██║      ██╔════╝ ██╔══██╗██╔══██╗
  ██████╔╝██║     ██║      ██║  ███╗███████║██████╔╝
  ██╔═══╝ ██║     ██║      ██║   ██║██╔══██║██╔═══╝ 
  ██║     ╚██████╗██║      ╚██████╔╝██║  ██║██║     
  ╚═╝      ╚═════╝╚═╝       ╚═════╝ ╚═╝  ╚═╝╚═╝     
```

**PCI DSS v4.0.1 — Gap Analysis Report Generator**

Lê políticas de segurança e gera relatórios executivos de gap analysis em PDF estilo Big4

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python)](https://python.org)
[![PCI DSS](https://img.shields.io/badge/PCI%20DSS-4.0.1-1a3a4f)](https://www.pcisecuritystandards.org/)
[![ReportLab](https://img.shields.io/badge/ReportLab-4.5%2B-orange)](https://www.reportlab.com/)
[![Author](https://img.shields.io/badge/Author-trickMeister1337-red)](https://github.com/trickMeister1337)

</div>

---

## O que é o PCI-GAP?

O **PCI-GAP** é um gerador de relatórios executivos de gap analysis voltado à conformidade com o **PCI DSS v4.0.1**. A partir da análise de políticas de segurança, produz documentos PDF com formatação Big4 — incluindo mapa consolidado de gaps, detalhamento por requisito, badges de criticidade (Crítico / Alto / Médio), quadro de priorização e próximos passos.

Desenvolvido como parte do ecossistema SWARM de assessment de segurança, o PCI-GAP padroniza a entrega de análise documental em auditorias e projetos de adequação PCI.

> ⚠️ **Uso autorizado apenas.** Execute somente em projetos para os quais você possui autorização e escopo definido.

---

## Índice

1. [Pré-requisitos](#1-pré-requisitos)
2. [Instalação](#2-instalação)
3. [Estrutura do relatório gerado](#3-estrutura-do-relatório-gerado)
4. [Como usar](#4-como-usar)
5. [Personalização](#5-personalização)
6. [Saída gerada](#6-saída-gerada)
7. [Integração com o ecossistema SWARM](#7-integração-com-o-ecossistema-swarm)
8. [Solução de problemas](#8-solução-de-problemas)

---

## 1. Pré-requisitos

| Requisito | Versão mínima | Para quê |
|---|---|---|
| Python 3 | 3.8+ | Runtime do script |
| reportlab | 4.5+ | Geração do PDF |
| pillow | 12+ | Dependência do reportlab (imagens) |

### Verificar ambiente

```bash
python3 --version      # precisa ser 3.8 ou superior
pip3 show reportlab    # verificar se já instalado
```

---

## 2. Instalação

```bash
# Clonar o repositório
git clone https://github.com/trickMeister1337/PCI-GAP.git
cd PCI-GAP

# Instalar dependência
pip3 install reportlab --break-system-packages
```

> **Nota WSL2 / Debian:** o flag `--break-system-packages` é necessário em sistemas com PEP 668 ativo (Python gerenciado pelo SO). Não há risco real — reportlab e pillow não conflitam com pacotes do sistema.

---

## 3. Estrutura do relatório gerado

Cada PDF gerado segue a estrutura executiva abaixo:

```
analise_<Nome da Política>.pdf
│
├── Capa
│   ├── Título do relatório
│   ├── Subtítulo (padrão aplicado)
│   ├── Nome da política analisada
│   └── Metadados (cliente, data, padrão, classificação)
│
├── 1. Sumário Executivo
│   ├── Narrativa do contexto de análise
│   └── Painel de totais por criticidade (Crítico / Alto / Médio / Total)
│
├── 2. Contexto e Base de Análise
│   └── Tabela com padrão, metodologia, escopo e requisitos mapeados
│
├── 3. Mapa Consolidado de Gaps
│   └── Tabela com todos os gaps: ID, descrição, seção, requisito PCI, criticidade
│
├── 4. Detalhamento dos Gaps (por gap)
│   ├── Cabeçalho colorido por criticidade (Vermelho / Laranja / Amarelo)
│   ├── O que diz a política atual
│   ├── O que o PCI DSS v4.0.1 exige
│   ├── Impacto do gap
│   └── Ações recomendadas numeradas
│
├── 5. Quadro Resumo de Priorização
│   └── Tabela: Imediato / Curto Prazo / Médio Prazo — com gaps e prazos
│
├── 6. Próximos Passos Recomendados
│   └── Ações de alto nível para remediação
│
└── Rodapé em todas as páginas
    └── Nome do relatório | Página X de Y | Classificação
```

---

## 4. Como usar

O script `gerar_analise_pdf.py` contém a análise de gap embutida. Para analisar uma nova política:

### Fluxo de uso atual

```bash
# 1. Editar o script com os gaps identificados na política
#    Seções a customizar:
#    - gaps_detail[]  → lista de gaps com id, título, criticidade,
#                       seção, requisito, o que diz, exige, impacto, ações
#    - gaps_raw[]     → dados resumidos para a tabela do mapa consolidado
#    - passos[]       → próximos passos recomendados
#    - Parágrafos do sumário executivo
#    - Contadores de criticidade no painel de totais

# 2. Ajustar o nome de saída
#    Na função main(), alterar:
output_path = "/caminho/saida/analise_Nome da Política.pdf"

# 3. Executar
python3 gerar_analise_pdf.py
```

### Exemplo de gap customizado

```python
gaps_detail = [
    {
        "id":       "G-01",
        "titulo":   "Referência ao PCI DSS v3.2.1 (Aposentado)",
        "crit":     "CRÍTICO",          # CRÍTICO | ALTO | MÉDIO
        "secao":    "§3.2",
        "req":      "12.1.1 / 12.8.4",
        "politica": "Texto exato extraído da política que evidencia o gap.",
        "exige":    "O que o PCI DSS v4.0.1 exige neste ponto.",
        "impacto":  "Consequência para a organização e para a auditoria QSA.",
        "acao": [
            "Ação 1 específica e acionável.",
            "Ação 2 com responsável e prazo sugerido.",
        ],
    },
    # ... demais gaps
]
```

### Executar para múltiplas políticas

```bash
# Gerar um relatório por política (um script por análise)
python3 analise_politica_acessos.py
python3 analise_politica_incidentes.py
python3 analise_politica_criptografia.py
```

---

## 5. Personalização

### Paleta de cores

As cores são definidas no início do script como constantes `HexColor`:

```python
AZUL_ESCURO  = HexColor("#0D2340")   # cabeçalho, títulos H1
AZUL_MEDIO   = HexColor("#1A4A7A")   # seções
VERMELHO     = HexColor("#C0392B")   # criticidade: CRÍTICO
LARANJA      = HexColor("#E67E22")   # criticidade: ALTO
AMARELO_ESC  = HexColor("#B7950B")   # criticidade: MÉDIO
```

### Metadados do relatório

Na função `main()`:

```python
doc = SimpleDocTemplate(
    output_path,
    title="Gap Analysis PCI DSS v4.0.1 — PSI&C — Empresa",
    author="Análise de Conformidade PCI DSS v4.0.1",
    subject="Nome da Política Analisada",
)
```

### Margens e tamanho de página

```python
PAGE_W, PAGE_H = A4     # trocar por LETTER se necessário
MARGIN_L = 2.2 * cm
MARGIN_R = 2.2 * cm
MARGIN_T = 2.5 * cm
MARGIN_B = 2.5 * cm
```

---

## 6. Saída gerada

```
analise_<Nome da Política>.pdf
```

| Característica | Detalhe |
|---|---|
| Formato | PDF/A — A4, margens 2.2cm |
| Páginas típicas | 10–15 páginas por política |
| Numeração | Página X de Y em todas as páginas |
| Cabeçalho | Barra azul com nome do cliente e padrão |
| Rodapé | Linha separadora + numeração + classificação |
| Classificação padrão | Confidencial — Uso Restrito |

---

## 7. Integração com o ecossistema SWARM

O PCI-GAP faz parte do conjunto de ferramentas de assessment de segurança:

| Ferramenta | Função |
|---|---|
| [`SWARM`](https://github.com/trickMeister1337/SWARM) | Pipeline de recon e vuln scan — 11 fases |
| [`swarm-pci`](https://github.com/trickMeister1337/swarm-pci) | Scanner técnico de compliance PCI DSS 4.0.1 |
| **PCI-GAP** | Gap analysis documental de políticas de segurança |

**Fluxo recomendado de assessment PCI:**

```
swarm-pci (scan técnico)
       │
       ▼
  findings técnicos
       │
       ├──► SWARM RED (exploração controlada)
       │
       └──► PCI-GAP (gap analysis das políticas)
                  │
                  ▼
         Relatório executivo PDF
         por política analisada
```

---

## 8. Solução de problemas

**`ModuleNotFoundError: No module named 'reportlab'`**

```bash
pip3 install reportlab --break-system-packages
```

**`ValueError` ou erro ao gerar o PDF**

Verifique se todos os `ParagraphStyle` têm nomes únicos. O ReportLab cacheia estilos por nome — nomes duplicados causam conflito de cores e layout.

```python
# Correto — nomes únicos por instância
ParagraphStyle("num_crit", ...)
ParagraphStyle("num_alto", ...)
ParagraphStyle("num_med",  ...)

# Errado — sobrescreve o cache
ParagraphStyle("n", ...)
ParagraphStyle("n", ...)  # ← conflito
```

**Texto transbordando para fora de células de tabela**

Use `Paragraph` em vez de strings puras. Strings puras em células de tabela não fazem word-wrap:

```python
# Correto
Paragraph("texto longo que vai quebrar corretamente", estilo)

# Errado — transborda para fora da célula
"texto longo que vai quebrar corretamente"
```

**PDF gerado com 0 bytes ou truncado**

Verifique se o diretório de saída existe e tem permissão de escrita:

```bash
ls -la /caminho/para/saida/
```

---

## Licença e aviso legal

MIT License — uso interno e em projetos com autorização explícita.

Este software é fornecido para uso em avaliações de conformidade autorizadas. O autor não se responsabiliza pelo uso em contextos não autorizados.

---

<div align="center">
Desenvolvido por <a href="https://github.com/trickMeister1337">trickMeister1337</a>
</div>
