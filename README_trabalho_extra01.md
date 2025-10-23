# Trabalho Extra 01 - Processamento Automático via JSON

Este projeto demonstra todas as etapas pedidas no Trabalho Extra 01:
1. **AFNε → AFN (remoção de EPS)**
2. **AFN → AFD (construção de subconjuntos)**
3. **AFD incompleto → AFD total (adicionar sink)**
4. **AFD total → AFD minimizado (algoritmo de tabela)**

## Estrutura dos arquivos

| Arquivo | Descrição |
|----------|------------|
| `trabalho_extra01.py` | Script principal que lê os JSONs e gera as saídas |
| `ex1_afne.json` | AFNε de exemplo |
| `ex2_afn.json` | AFN de exemplo |
| `ex3_afd_incompleto.json` | AFD incompleto |
| `ex4_afd_total.json` | AFD total |
| `saida_ex1.json` ... `saida_ex4.json` | Saídas geradas após o processamento |

## Como executar

1. Coloque todos os arquivos (.py e .json) no mesmo diretório.
2. Execute o script com:

```bash
python trabalho_extra01.py

O script irá:

Ler automaticamente os 4 arquivos de entrada JSON (ex1_afne.json até ex4_afd_total.json)

Executar a conversão correspondente a cada um

Salvar os resultados nos arquivos saida_ex1.json ... saida_ex4.json

Formato JSON esperado
Exemplo de AFNε

{
  "states": ["q0", "q1", "q2", "qf"],
  "alphabet": ["a", "b"],
  "transitions": {
    "(q0,a)": ["q0","q1"],
    "(q1,EPS)": ["q0"]
  },
  "start": "q0",
  "finals": ["qf"]
}


As chaves de transição são tuplas no formato (estado, símbolo) e o valor pode ser:

Lista de destinos → para AFN e AFNε

String única → para AFD

Observação importante

Etapas do Pipeline

- Carregamento (load_json)
Lê um arquivo JSON contendo um autômato (AFN ou AFD), converte transições para set, e prepara os dados para processamento.

- Conversão de set para list (convert_sets)
Garante que os dados possam ser salvos em JSON novamente, já que set não é serializável diretamente.

- Salvamento (save_json)
Codifica as transições de volta para o formato JSON e salva o resultado em um novo arquivo.

Funções de Processamento

- epsilon_closure
Calcula o fechamento-ε de um conjunto de estados — essencial para remover transições epsilon.

- remove_epsilon
Transforma um ε-NFA em um NFA sem transições epsilon.

- afn_to_dfa
Converte um AFN (sem epsilon) em um DFA usando o algoritmo de subconjuntos.

- make_total
Torna um DFA total, adicionando um estado "poço" (d_sink) para transições indefinidas.

- minimize_dfa
Minimiza um DFA usando particionamento de estados equivalentes.

A partir desta versão, o script converte automaticamente todos os conjuntos (set) internos para listas JSON ([]), garantindo compatibilidade total com o formato .json.
