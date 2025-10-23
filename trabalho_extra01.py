# trabalho_extra01.py
# Leitura e processamento automático de 4 exemplos JSON do Trabalho Extra 01

import json, pprint
from pathlib import Path

EPS = 'EPS'  # Constante usada para representar transições epsilon (vazias)

# Função para carregar e interpretar um arquivo JSON de autômato
def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    trans = {}
    # Converte as chaves de transição para tuplas e os valores para conjuntos (se forem listas)
    for k, v in data['transitions'].items():
        q, a = k.strip('()').split(',')
        q, a = q.strip(), a.strip()
        if isinstance(v, list):
            trans[(q, a)] = set(v)
        else:
            trans[(q, a)] = v
    data['transitions'] = trans
    data['finals'] = set(data['finals'])  # Converte lista de estados finais para conjunto
    return data

# Função auxiliar para converter todos os conjuntos em listas (para salvar em JSON)
def convert_sets(obj):
    if isinstance(obj, set):
        return sorted(list(obj))
    elif isinstance(obj, dict):
        return {k: convert_sets(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_sets(v) for v in obj]
    else:
        return obj

# Função para salvar um autômato em formato JSON
def save_json(path, automaton):
    def encode_key(k):
        return f"({k[0]},{k[1]})"  # Formata a chave da transição como string
    trans_enc = {}
    for k, v in automaton['transitions'].items():
        if isinstance(v, set):
            trans_enc[encode_key(k)] = sorted(list(v))
        else:
            trans_enc[encode_key(k)] = v
    out = dict(automaton)
    out['transitions'] = trans_enc
    out = convert_sets(out)  # Converte todos os conjuntos para listas
    Path(path).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')

# Função para calcular o fechamento epsilon de um conjunto de estados
def epsilon_closure(states, trans):
    stack = list(states)
    closure = set(states)
    while stack:
        q = stack.pop()
        dest = trans.get((q, EPS), set())
        for p in dest:
            if p not in closure:
                closure.add(p)
                stack.append(p)
    return closure

# Função para remover transições epsilon de um AFNE
def remove_epsilon(nfa_eps):
    Q = set(nfa_eps['states'])
    Sigma = list(nfa_eps['alphabet'])
    trans = nfa_eps['transitions']
    q0 = nfa_eps['start']
    F = set(nfa_eps['finals'])
    new_trans = {}
    eps_closures = {q: epsilon_closure({q}, trans) for q in Q}
    new_F = set()
    # Atualiza estados finais com base nos fechamentos epsilon
    for q in Q:
        if eps_closures[q] & F:
            new_F.add(q)
    # Constrói novas transições sem epsilon
    for q in Q:
        for a in Sigma:
            dest = set()
            for p in eps_closures[q]:
                for t in trans.get((p, a), set()):
                    dest |= eps_closures.get(t, {t})
            if dest:
                new_trans[(q, a)] = dest
    return {
        'states': sorted(Q),
        'alphabet': Sigma,
        'transitions': new_trans,
        'start': q0,
        'finals': sorted(new_F)
    }

# Função para converter um AFN em AFD
def afn_to_dfa(nfa):
    Sigma = list(nfa['alphabet'])
    trans_n = nfa['transitions']
    q0 = nfa['start']
    F = set(nfa['finals'])
    start = frozenset([q0])  # Estado inicial como conjunto
    dfa_states = []
    dfa_trans = {}
    dfa_finals = set()
    unmarked = [start]
    seen = {start}
    dfa_states.append(start)
    # Construção do AFD por subconjuntos
    while unmarked:
        T = unmarked.pop()
        if any((s in F) for s in T):
            dfa_finals.add(T)
        for a in Sigma:
            U = set()
            for t in T:
                U |= trans_n.get((t, a), set())
            Uf = frozenset(sorted(U))
            dfa_trans[(T, a)] = Uf
            if Uf not in seen:
                seen.add(Uf)
                unmarked.append(Uf)
                dfa_states.append(Uf)
    # Renomeia os estados para nomes simples (D0, D1, ...)
    name_map = {s: f'D{idx}' for idx, s in enumerate(dfa_states)}
    dfa_named_trans = {(name_map[s], a): name_map[d] for (s, a), d in dfa_trans.items()}
    return {
        'states': list(name_map.values()),
        'alphabet': Sigma,
        'transitions': dfa_named_trans,
        'start': name_map[start],
        'finals': [name_map[s] for s in dfa_finals]
    }

# Função para tornar um AFD total, adicionando estado de buraco (d_sink)
def make_total(dfa):
    Q = set(dfa['states'])
    Sigma = dfa['alphabet']
    trans = dict(dfa['transitions'])
    sink = 'd_sink'
    needs = False
    # Verifica se há transições faltantes
    for q in list(Q):
        for a in Sigma:
            if (q, a) not in trans:
                trans[(q, a)] = sink
                needs = True
    # Se necessário, adiciona transições do estado de buraco para ele mesmo
    if needs:
        for a in Sigma:
            trans[(sink, a)] = sink
        Q.add(sink)
    return {
        'states': sorted(Q),
        'alphabet': Sigma,
        'transitions': trans,
        'start': dfa['start'],
        'finals': dfa['finals']
    }

# Função para minimizar um AFD
def minimize_dfa(dfa):
    Q = list(dfa['states'])
    Sigma = dfa['alphabet']
    trans = dfa['transitions']
    F = set(dfa['finals'])
    idx = {q: i for i, q in enumerate(Q)}
    inv = {i: q for q, i in idx.items()}
    n = len(Q)
    marked = [[False] * n for _ in range(n)]
    # Marca pares de estados distinguíveis (um final e outro não)
    for i in range(n):
        for j in range(i + 1, n):
            if (inv[i] in F) ^ (inv[j] in F):
                marked[i][j] = True
    # Algoritmo de união para encontrar classes de equivalência
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    for i in range(n):
        for j in range(i + 1, n):
            if not marked[i][j]:
                union(i, j)
    # Agrupa estados equivalentes
    classes = {}
    for i in range(n):
        classes.setdefault(find(i), []).append(inv[i])
    new_states = {r: f'M{k}' for k, r in enumerate(classes)}
    old2new = {q: new_states[find(idx[q])] for q in Q}
    # Reconstrói transições com estados minimizados
    new_trans = {}
    for (q, a), dest in trans.items():
        if isinstance(dest, set):
            for d in dest:
                new_trans[(old2new[q], a)] = old2new[d]
        else:
            new_trans[(old2new[q], a)] = old2new[dest]
    new_start = old2new[dfa['start']]
    new_finals = sorted({old2new[q] for q in dfa['finals']})
    return {
        'states': sorted(set(old2new.values())),
        'alphabet': Sigma,
        'transitions': new_trans,
        'start': new_start,
        'finals': new_finals
    }

# Função principal que executa o pipeline de processamento dos exemplos
def run_pipeline():
    examples = [
        ("ex1_afne.json", remove_epsilon, "saida_ex1.json"),         # Remove transições epsilon de um AFNE
        ("ex2_afn.json", afn_to_dfa, "saida_ex2.json"),              # Converte AFN em AFD
        ("ex3_afd_incompleto.json", make_total, "saida_ex3.json"),  # Torna AFD incompleto em total
        ("ex4_afd_total.json", minimize_dfa, "saida_ex4.json")       # Minimiza AFD total
    ]
    for infile, func, outfile in examples:
        print(f"\n=== Processando {infile} ===")
        data = load_json(infile)         # Carrega o autômato do arquivo JSON
        result = func(data)              # Aplica a função de transformação correspondente
        save_json(outfile, result)       # Salva o resultado no arquivo de saída
        print(f"Resultado salvo em {outfile}")
        pprint.pp(result)                # Exibe o resultado formatado no terminal

# Ponto de entrada do script
if __name__ == "__main__":
    run_pipeline()