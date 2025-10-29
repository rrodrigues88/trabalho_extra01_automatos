# ===============================================================
# Trabalho Extra 01 – Linguagens Formais e Autômatos (UFC Crateús)
# Autores: Rodolfo Rodrigues - Hercules Bruno 494692 - João Octávio 500942
# Professor: Rafael Martins Barros
#
# Objetivo:
#   Implementar o processo completo de conversão e minimização
#   de autômatos finitos:
#
#     AFNε  →  AFN  →  AFD  →  AFD Total  →  AFD Mínimo
#
#   Cada etapa corresponde a um algoritmo clássico apresentado
#   no livro:
#     "Linguagens Formais e Autômatos", de Paulo Blauth Menezes.
#
# ===============================================================

import json
from pathlib import Path
import pprint

# ---------------------------------------------------------------
# Constante usada para representar transições vazias (ε)
# ---------------------------------------------------------------
EPS = 'EPS'


# ===============================================================
# FUNÇÕES AUXILIARES DE ENTRADA / SAÍDA
# ===============================================================

def load_json(path):
    """
    Carrega um autômato a partir de um arquivo JSON.
    Converte as transições para o formato interno (tuplas e conjuntos).
    """
    with open(path, encoding='utf-8') as f:
        data = json.load(f)

    trans = {}
    for k, v in data['transitions'].items():
        q, a = k.strip('()').split(',')
        q, a = q.strip(), a.strip()
        trans[(q, a)] = set(v) if isinstance(v, list) else {v}

    data['transitions'] = trans
    data['finals'] = set(data['finals'])
    return data


def save_json(path, data):
    """
    Salva o autômato em formato JSON legível e padronizado.
    """
    trans = {f"({q},{a})": sorted(list(v)) for (q, a), v in data['transitions'].items()}
    out = dict(data)
    out['transitions'] = trans
    out['finals'] = sorted(list(out['finals']))
    Path(path).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')


def show_stage(title, data):
    """
    Exibe no terminal as informações de cada etapa de processamento.
    """
    print(f"\n{'=' * 70}")
    print(f"{title}")
    print('-' * 70)
    pprint.pp({
        'states': data['states'],
        'alphabet': data['alphabet'],
        'start': data['start'],
        'finals': data['finals'],
        'transitions': {str(k): sorted(list(v)) for k, v in data['transitions'].items()}
    })


# ===============================================================
# ETAPA 1 — REMOVER TRANSIÇÕES ε
# ===============================================================
# Algoritmo: Fechamento-ε e construção do AFN equivalente
# Base teórica: Menezes, Cap. 3, Seção 3.4
# ("Autômatos com transições em vazio")
# ===============================================================

def epsilon_closure(states, trans):
    """
    Calcula o fechamento-ε de um conjunto de estados.

    Fechamento-ε(q) = conjunto de estados alcançáveis a partir de q
    por zero ou mais transições ε.
    """
    closure = set(states)
    stack = list(states)
    while stack:
        q = stack.pop()
        for p in trans.get((q, EPS), set()):
            if p not in closure:
                closure.add(p)
                stack.append(p)
    return closure


def remove_epsilon(nfa_eps):
    """
    Remove transições ε de um AFNε, gerando um AFN equivalente.
    Implementa o algoritmo clássico descrito no Menezes (Seção 3.4).
    """
    Q = set(nfa_eps['states'])
    Sigma = [a for a in nfa_eps['alphabet'] if a != EPS]
    trans = nfa_eps['transitions']
    q0 = nfa_eps['start']
    F = set(nfa_eps['finals'])

    # Calcula o fechamento-ε de cada estado do AFNε
    eps_closures = {q: epsilon_closure({q}, trans) for q in Q}
    new_trans = {}
    new_F = set()

    # Passo 1: redefine os estados finais
    for q in Q:
        if eps_closures[q] & F:
            new_F.add(q)

        # Passo 2: constrói transições sem ε
        for a in Sigma:
            dest = set()
            for p in eps_closures[q]:
                dest |= trans.get((p, a), set())
            new_trans[(q, a)] = set()
            for d in dest:
                new_trans[(q, a)] |= eps_closures[d]

    return {
        'states': sorted(Q),
        'alphabet': Sigma,
        'transitions': new_trans,
        'start': q0,
        'finals': new_F
    }


# ===============================================================
# ETAPA 2 — CONVERSÃO AFN → AFD
# ===============================================================
# Algoritmo: Construção do Conjunto de Estados (ou Método dos Subconjuntos)
# Base teórica: Menezes, Cap. 3, Seção 3.5
# ("Conversão de um AFN em AFD")
# ===============================================================

def afn_to_dfa(nfa):
    """
    Constrói um AFD equivalente ao AFN usando o método dos subconjuntos.

    Cada estado do AFD representa um conjunto de estados do AFN.
    """
    Sigma = list(nfa['alphabet'])
    trans_n = nfa['transitions']
    F = set(nfa['finals'])
    start = frozenset([nfa['start']])
    unmarked = [start]
    dfa_states = [start]
    seen = {start}
    dfa_trans = {}
    dfa_finals = set()

    # Loop principal do algoritmo dos subconjuntos
    while unmarked:
        T = unmarked.pop()
        if any(s in F for s in T):
            dfa_finals.add(T)
        for a in Sigma:
            U = set()
            for t in T:
                U |= trans_n.get((t, a), set())
            Uf = frozenset(sorted(U))
            dfa_trans[(T, a)] = Uf
            if Uf and Uf not in seen:
                seen.add(Uf)
                unmarked.append(Uf)
                dfa_states.append(Uf)

    # Renomeia os estados para forma legível (D0, D1, ...)
    name_map = {s: f'D{idx}' for idx, s in enumerate(dfa_states)}
    trans_named = {(name_map[s], a): name_map.get(dfa_trans[(s, a)], 'd_sink') for (s, a) in dfa_trans}

    return {
        'states': list(name_map.values()),
        'alphabet': Sigma,
        'transitions': trans_named,
        'start': name_map[start],
        'finals': [name_map[s] for s in dfa_finals]
    }


# ===============================================================
# ETAPA 3 — TORNAR O AFD TOTAL
# ===============================================================
# Algoritmo: Adição de Estado de Buraco (estado morto)
# Base teórica: Menezes, Cap. 3, Seção 3.2
# ("Definição formal de AFD completo")
# ===============================================================

def make_total(dfa):
    """
    Garante que o AFD seja total (completo), adicionando o estado de buraco d_sink.
    """
    Q = set(dfa['states'])
    Sigma = dfa['alphabet']
    trans = dict(dfa['transitions'])
    sink = 'd_sink'
    needs_sink = False

    for q in Q:
        for a in Sigma:
            if (q, a) not in trans:
                trans[(q, a)] = sink
                needs_sink = True

    if needs_sink:
        for a in Sigma:
            trans[(sink, a)] = sink
        Q.add(sink)

    return {
        'states': sorted(Q),
        'alphabet': Sigma,
        'transitions': trans,
        'start': dfa['start'],
        'finals': set(dfa['finals'])
    }


# ===============================================================
# ETAPA 4 — MINIMIZAÇÃO DE AFD
# ===============================================================
# Algoritmo: Minimização de Hopcroft
# Base teórica: Menezes, Cap. 4
# ("Minimização de Autômatos Finitos Determinísticos")
# ===============================================================

def minimize_dfa(dfa):
    """
    Minimiza o AFD usando o algoritmo de Hopcroft.

    Este é um refinamento do método de distinção de estados
    apresentado no livro de Menezes (Cap. 4).
    """
    Q = list(dfa['states'])
    Sigma = dfa['alphabet']
    trans = dfa['transitions']
    F = set(dfa['finals'])

    # Partição inicial: finais e não-finais
    P = [F, set(Q) - F]
    W = [F.copy(), (set(Q) - F).copy()]

    # Refinamento das classes de equivalência
    while W:
        A = W.pop()
        for c in Sigma:
            X = {q for q in Q if trans.get((q, c)) in A}
            for Y in P.copy():
                inter, diff = X & Y, Y - X
                if inter and diff:
                    P.remove(Y)
                    P += [inter, diff]
                    if Y in W:
                        W.remove(Y)
                        W += [inter, diff]
                    else:
                        W += [inter if len(inter) <= len(diff) else diff]

    # Mapeia estados para as novas classes (M0, M1, ...)
    rep = {}
    for i, part in enumerate(P):
        for q in part:
            rep[q] = f'M{i}'
    for q in Q:
        if q not in rep:
            rep[q] = f'M_extra_{q}'

    # Reconstrói as transições minimizadas
    new_trans = {}
    for q in Q:
        for a in Sigma:
            dest = trans.get((q, a))
            if dest in rep:
                new_trans[(rep[q], a)] = rep[dest]
            else:
                new_trans[(rep[q], a)] = rep[q]

    new_finals = sorted({rep[q] for q in F})
    return {
        'states': sorted(set(rep.values())),
        'alphabet': Sigma,
        'transitions': new_trans,
        'start': rep[dfa['start']],
        'finals': new_finals
    }


# ===============================================================
# PIPELINE PRINCIPAL
# ===============================================================

def run_pipeline(infile='entrada.json'):
    """
    Executa o processo completo:
      AFNε → AFN → AFD → AFD Total → AFD Mínimo
    """
    data = load_json(infile)
    show_stage("AUTÔMATO ORIGINAL (AFNε)", data)

    # 1. Remover transições ε
    if any(a == EPS for (_, a) in data['transitions'].keys()):
        print("\nRemovendo transições ε (Algoritmo do Fechamento-ε)...")
        data = remove_epsilon(data)
        save_json("saida_1_afn.json", data)
        show_stage("APÓS REMOVER ε (AFN)", data)

    # 2. Converter AFN → AFD
    print("\nConvertendo AFN → AFD (Método dos Subconjuntos)...")
    data = afn_to_dfa(data)
    save_json("saida_2_afd.json", data)
    show_stage("APÓS CONVERSÃO PARA AFD", data)

    # 3. Tornar o AFD total
    print("\nTornando AFD Total (Adição do Estado de Buraco)...")
    data = make_total(data)
    save_json("saida_3_total.json", data)
    show_stage("AFD TOTAL", data)

    # 4. Minimizar o AFD
    print("\nMinimizando AFD (Algoritmo de Hopcroft)...")
    data = minimize_dfa(data)
    save_json("saida_4_minimo.json", data)
    show_stage("AFD MÍNIMO (FINAL)", data)

    print("\nProcesso concluído com sucesso!")
    print("Arquivos gerados: saida_1_afn.json → saida_4_minimo.json")


# ===============================================================
# PONTO DE ENTRADA DO PROGRAMA
# ===============================================================
if __name__ == "__main__":
    run_pipeline()
