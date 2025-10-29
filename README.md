# 🧩 Trabalho Extra 01 – Linguagens Formais e Autômatos

### Universidade Federal do Ceará – Campus Crateús  
**Disciplina:** Linguagens Formais e Autômatos  
**Professor:** Rafael Martins Barros  
**Autores:** Rodolfo Rodrigues 508473 - Hercules Bruno 494692 - João Octávio 500942

---

## 🎯 Objetivo

Implementar o processo **completo de conversão e minimização de autômatos finitos**, conforme o livro  
**“Linguagens Formais e Autômatos” – Paulo Blauth Menezes**.

Pipeline completo executado automaticamente:

```
AFNε  →  AFN  →  AFD  →  AFD Total  →  AFD Mínimo
```

---

## 📂 Estrutura dos Arquivos

| Arquivo | Descrição |
|----------|------------|
| `trabalho_extra01.py` | Script principal que realiza todo o processamento |
| `entrada.json` | Arquivo JSON de entrada (pode ser AFNε, AFN ou AFD) |
| `saida_1_afn.json` | Resultado após remoção de ε (AFN) |
| `saida_2_afd.json` | Resultado após conversão AFN → AFD |
| `saida_3_total.json` | Resultado após tornar o AFD total |
| `saida_4_minimo.json` | Resultado final: AFD minimizado |

---

## ▶️ Como Executar

1. Coloque o script `trabalho_extra01.py` e o arquivo `entrada.json` no mesmo diretório.  
2. Execute no terminal:

```bash
python trabalho_extra01.py
```

O script:

- Lê o arquivo `entrada.json`
- Executa **todas as 4 etapas automaticamente**
- Gera os arquivos `saida_1_afn.json` até `saida_4_minimo.json`
- Mostra no terminal os detalhes de cada etapa

---

## 🧠 Formato do Arquivo de Entrada (`entrada.json`)

Exemplo de AFNε:

```json
{
  "states": ["q0", "q1", "q2", "qf"],
  "alphabet": ["a", "b"],
  "transitions": {
    "(q0,a)": ["q0", "q1"],
    "(q1,EPS)": ["q2"],
    "(q2,b)": ["qf"]
  },
  "start": "q0",
  "finals": ["qf"]
}
```

**Observações:**

- As chaves de transição têm o formato `(estado,símbolo)`  
- O valor é:
  - **Lista de destinos** → para AFN ou AFNε  
  - **String única** → para AFD  
- `EPS` representa transições vazias (ε)

---

## ⚙️ Funções Principais

| Função | Descrição |
|--------|------------|
| `load_json()` | Lê o JSON e converte transições em formato interno (tuplas e conjuntos) |
| `epsilon_closure()` | Calcula o fechamento-ε de um conjunto de estados |
| `remove_epsilon()` | Remove transições ε e gera AFN equivalente |
| `afn_to_dfa()` | Converte AFN → AFD (método dos subconjuntos) |
| `make_total()` | Garante que o AFD seja total, adicionando o estado `d_sink` |
| `minimize_dfa()` | Minimiza o AFD (algoritmo de Hopcroft) |
| `save_json()` | Salva o autômato resultante no formato JSON |
| `run_pipeline()` | Executa todo o processo em sequência |

---

## 💾 Saídas Geradas

Após a execução, serão criados automaticamente:

| Etapa | Arquivo de Saída | Descrição |
|-------|------------------|------------|
| 1️⃣ | `saida_1_afn.json` | AFN equivalente (sem ε) |
| 2️⃣ | `saida_2_afd.json` | AFD obtido por subconjuntos |
| 3️⃣ | `saida_3_total.json` | AFD total (com `d_sink`) |
| 4️⃣ | `saida_4_minimo.json` | AFD minimizado final |

---

## 🧩 Exemplo de Execução

```bash
python trabalho_extra01.py
```

Saída no terminal (resumo):

```
======================================================================
AUTÔMATO ORIGINAL (AFNε)
----------------------------------------------------------------------
...
Removendo transições ε...
Convertendo AFN → AFD...
Tornando AFD Total...
Minimizando AFD...
Processo concluído com sucesso!
Arquivos gerados: saida_1_afn.json → saida_4_minimo.json
```

---

## ✅ Observação

- O script converte automaticamente **todos os `set` internos em listas** antes de salvar em JSON.
- Compatível com qualquer autômato representado no formato descrito acima.
