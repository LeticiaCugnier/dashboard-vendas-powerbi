#!/usr/bin/env python3
"""Dashboard de Vendas — Power BI (projeto de portfólio da Letícia Cúgnier)

Gera um dataset fictício de vendas de 12 meses em modelo estrela
(fato_vendas + dim_produto, dim_cliente, dim_calendario), imprime os
KPIs para conferência e desenha a imagem do dashboard (dashboard.png)
com os mesmos números que as medidas DAX calculam no Power BI.

Dados 100% fictícios, gerados com semente fixa: rodar de novo gera
exatamente os mesmos arquivos e os mesmos números.
"""
import csv
import json
import os
import random
from collections import defaultdict
from datetime import date, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
ANO = 2025
random.seed(42)

# ---------------------------------------------------------------- dimensões
PRODUTOS = [
    # id, nome, categoria, preco
    (1, "Camiseta estampada", "Vestuário", 59.90),
    (2, "Boné bordado", "Vestuário", 49.90),
    (3, "Moletom canguru", "Vestuário", 119.90),
    (4, "Caneca personalizada", "Presentes", 34.90),
    (5, "Chaveiro acrílico", "Presentes", 12.90),
    (6, "Kit presenteável", "Presentes", 89.90),
    (7, "Ecobag de algodão", "Acessórios", 29.90),
    (8, "Garrafa térmica 500ml", "Acessórios", 89.90),
    (9, "Mochila urbana", "Acessórios", 159.90),
    (10, "Caderno pautado", "Papelaria", 24.90),
    (11, "Adesivos pack 10un", "Papelaria", 14.90),
    (12, "Planner anual", "Papelaria", 69.90),
]
# peso de venda de cada produto (uns vendem mais que outros)
PESO_PRODUTO = [10, 5, 6, 9, 8, 4, 9, 6, 3, 7, 11, 5]

NOMES = ["Maria", "João", "Fernanda", "Carlos", "Juliana", "Rafael", "Camila",
         "Thiago", "Ana", "Bruno", "Larissa", "Diego", "Patrícia", "Lucas",
         "Beatriz", "Gustavo", "Renata", "Felipe", "Mariana", "André"]
SOBRENOMES = ["Silva", "Pereira", "Oliveira", "Lima", "Almeida", "Souza",
              "Rodrigues", "Ribeiro", "Costa", "Cardoso", "Mendes", "Moreira"]
CIDADES = [("Barra Bonita", "SP"), ("Jaú", "SP"), ("Bauru", "SP"),
           ("Botucatu", "SP"), ("Araraquara", "SP"), ("São Paulo", "SP"),
           ("Pederneiras", "SP"), ("Macatuba", "SP")]

MESES_PT = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
            "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
# sazonalidade: fim de ano vende mais, começo de ano vende menos
PESO_MES = [0.75, 0.8, 0.95, 0.95, 1.0, 1.05, 0.95, 0.95, 1.0, 1.1, 1.35, 1.6]


def gerar_clientes(qtd=40):
    clientes = []
    usados = set()
    cid = 1
    while len(clientes) < qtd:
        nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)}"
        if nome in usados:
            continue
        usados.add(nome)
        cidade, uf = random.choice(CIDADES)
        clientes.append((cid, nome, cidade, uf))
        cid += 1
    return clientes


def gerar_calendario():
    linhas = []
    dia = date(ANO, 1, 1)
    while dia.year == ANO:
        linhas.append((
            int(dia.strftime("%Y%m%d")),
            dia.isoformat(),
            dia.year,
            dia.month,
            MESES_PT[dia.month - 1],
            f"{ANO}-{dia.month:02d}",
            (dia.month - 1) // 3 + 1,
            dia.day,
        ))
        dia += timedelta(days=1)
    return linhas


def gerar_vendas(clientes):
    """~430 pedidos no ano, 1 a 4 itens por pedido."""
    preco = {p[0]: p[3] for p in PRODUTOS}
    vendas = []
    venda_id = 1
    pedido_id = 1001
    for mes in range(1, 13):
        pedidos_mes = round(34 * PESO_MES[mes - 1] * random.uniform(0.9, 1.1))
        for _ in range(pedidos_mes):
            dia = random.randint(1, 28)
            data = date(ANO, mes, dia)
            cliente = random.choice(clientes)[0]
            itens = random.choices(
                [p[0] for p in PRODUTOS], weights=PESO_PRODUTO,
                k=random.choices([1, 2, 3, 4], weights=[45, 32, 16, 7])[0],
            )
            for produto_id in itens:
                qtd = random.choices([1, 2, 3], weights=[70, 22, 8])[0]
                desconto = random.choices([0, 0.05, 0.10], weights=[78, 14, 8])[0]
                total = round(qtd * preco[produto_id] * (1 - desconto), 2)
                vendas.append((
                    venda_id, pedido_id, int(data.strftime("%Y%m%d")),
                    cliente, produto_id, qtd, preco[produto_id],
                    desconto, total,
                ))
                venda_id += 1
            pedido_id += 1
    return vendas


def escrever_csv(caminho, cabecalho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cabecalho)
        w.writerows(linhas)


def calcular_kpis(vendas):
    faturamento = round(sum(v[8] for v in vendas), 2)
    pedidos = len({v[1] for v in vendas})
    itens = sum(v[5] for v in vendas)
    por_mes = defaultdict(float)
    for v in vendas:
        por_mes[int(str(v[2])[4:6])] += v[8]
    categoria = {p[0]: p[2] for p in PRODUTOS}
    nome_produto = {p[0]: p[1] for p in PRODUTOS}
    por_categoria = defaultdict(float)
    por_produto = defaultdict(float)
    for v in vendas:
        por_categoria[categoria[v[4]]] += v[8]
        por_produto[nome_produto[v[4]]] += v[8]
    return {
        "faturamento": faturamento,
        "pedidos": pedidos,
        "ticket_medio": round(faturamento / pedidos, 2),
        "itens_vendidos": itens,
        "linhas_fato": len(vendas),
        "por_mes": {m: round(por_mes[m], 2) for m in range(1, 13)},
        "por_categoria": dict(sorted(por_categoria.items(), key=lambda x: -x[1])),
        "top_produtos": dict(sorted(por_produto.items(), key=lambda x: -x[1])[:5]),
    }


def brl(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def desenhar_dashboard(kpis):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    grafite, ardósia, medio = "#23272E", "#4B5563", "#9AA3AF"
    claro, branco, aco = "#E5E7EB", "#F7F8FA", "#3E6B8C"
    aco_claro = "#7FA3BC"

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig = plt.figure(figsize=(16, 9), dpi=120)
    fig.patch.set_facecolor(branco)

    # título
    fig.text(0.045, 0.93, "Dashboard de Vendas", fontsize=30,
             fontweight="bold", color=grafite)
    fig.text(0.045, 0.895, f"Lojinha fictícia · {ANO} · modelo estrela + medidas DAX",
             fontsize=14, color=ardósia)
    fig.text(0.955, 0.93, "Letícia Cúgnier", fontsize=14,
             color=ardósia, ha="right", style="italic")

    # cards de KPI
    cards = [
        ("FATURAMENTO", brl(kpis["faturamento"])),
        ("PEDIDOS", f"{kpis['pedidos']}"),
        ("TICKET MÉDIO", brl(kpis["ticket_medio"])),
        ("ITENS VENDIDOS", f"{kpis['itens_vendidos']}"),
    ]
    for i, (rotulo, valor) in enumerate(cards):
        x = 0.045 + i * 0.235
        caixa = FancyBboxPatch(
            (x, 0.74), 0.215, 0.115, boxstyle="round,pad=0.008,rounding_size=0.012",
            facecolor="white", edgecolor=claro, linewidth=1.2,
            transform=fig.transFigure, figure=fig)
        fig.patches.append(caixa)
        fig.text(x + 0.018, 0.825, rotulo, fontsize=11, color=medio,
                 fontweight="bold")
        fig.text(x + 0.018, 0.765, valor, fontsize=25, color=grafite,
                 fontweight="bold")

    def estilo_eixo(ax, titulo):
        ax.set_title(titulo, fontsize=15, color=grafite,
                     fontweight="bold", loc="left", pad=12)
        ax.set_facecolor("white")
        for lado in ("top", "right", "left"):
            ax.spines[lado].set_visible(False)
        ax.spines["bottom"].set_color(claro)
        ax.tick_params(colors=ardósia, labelsize=11)
        ax.grid(axis="y", color=claro, linewidth=0.7)
        ax.set_axisbelow(True)

    # faturamento por mês
    ax1 = fig.add_axes([0.055, 0.40, 0.55, 0.27])
    meses = [m[:3] for m in MESES_PT]
    valores = [kpis["por_mes"][m] for m in range(1, 13)]
    cores = [aco if v == max(valores) else aco_claro for v in valores]
    ax1.bar(meses, valores, color=cores, width=0.62)
    estilo_eixo(ax1, "Faturamento por mês")
    ax1.yaxis.set_major_formatter(
        lambda v, _: f"R$ {v/1000:.0f} mil" if v else "0")

    # faturamento por categoria
    ax2 = fig.add_axes([0.665, 0.40, 0.29, 0.27])
    from matplotlib.ticker import MaxNLocator
    ax2.xaxis.set_major_locator(MaxNLocator(4))
    cats = list(kpis["por_categoria"].items())[::-1]
    ax2.barh([c[0] for c in cats], [c[1] for c in cats],
             color=aco, height=0.55)
    estilo_eixo(ax2, "Faturamento por categoria")
    ax2.grid(axis="x", color=claro, linewidth=0.7)
    ax2.grid(axis="y", visible=False)
    ax2.xaxis.set_major_formatter(
        lambda v, _: f"R$ {v/1000:.0f} mil" if v else "0")

    # top 5 produtos
    ax3 = fig.add_axes([0.185, 0.085, 0.42, 0.23])
    tops = list(kpis["top_produtos"].items())[::-1]
    ax3.barh([t[0] for t in tops], [t[1] for t in tops],
             color=grafite, height=0.55)
    estilo_eixo(ax3, "Top 5 produtos por faturamento")
    ax3.grid(axis="x", color=claro, linewidth=0.7)
    ax3.grid(axis="y", visible=False)
    ax3.xaxis.set_major_formatter(
        lambda v, _: f"R$ {v/1000:.0f} mil" if v else "0")
    for i, (_, v) in enumerate(tops):
        ax3.text(v + max(t[1] for t in tops) * 0.015, i, brl(v),
                 va="center", fontsize=11, color=ardósia)

    # leitura rápida
    melhor_mes = max(kpis["por_mes"], key=kpis["por_mes"].get)
    melhor_cat = next(iter(kpis["por_categoria"]))
    pct_cat = kpis["por_categoria"][melhor_cat] / kpis["faturamento"] * 100
    fig.text(0.665, 0.30, "Leitura rápida", fontsize=15, color=grafite,
             fontweight="bold")
    fig.text(0.665, 0.265,
             f"• Melhor mês: {MESES_PT[melhor_mes - 1]} "
             f"({brl(kpis['por_mes'][melhor_mes])})\n"
             f"• Categoria líder: {melhor_cat} ({pct_cat:.1f}% do total)\n"
             f"• {kpis['linhas_fato']} linhas de venda em 12 meses\n"
             "• Dados fictícios, gerados para demonstração",
             fontsize=12.5, color=ardósia, va="top", linespacing=1.7)

    fig.savefig(f"{BASE}/dashboard.png", facecolor=branco)
    plt.close(fig)


def main():
    clientes = gerar_clientes()
    calendario = gerar_calendario()
    vendas = gerar_vendas(clientes)

    escrever_csv(f"{BASE}/dados/dim_produto.csv",
                 ["produto_id", "produto", "categoria", "preco"], PRODUTOS)
    escrever_csv(f"{BASE}/dados/dim_cliente.csv",
                 ["cliente_id", "cliente", "cidade", "uf"], clientes)
    escrever_csv(f"{BASE}/dados/dim_calendario.csv",
                 ["data_id", "data", "ano", "mes", "mes_nome", "ano_mes",
                  "trimestre", "dia"], calendario)
    escrever_csv(f"{BASE}/dados/fato_vendas.csv",
                 ["venda_id", "pedido_id", "data_id", "cliente_id",
                  "produto_id", "quantidade", "preco_unitario",
                  "desconto_pct", "valor_total"], vendas)

    kpis = calcular_kpis(vendas)
    with open(f"{BASE}/dados/resumo_kpis.json", "w", encoding="utf-8") as fh:
        json.dump(kpis, fh, ensure_ascii=False, indent=2)

    desenhar_dashboard(kpis)

    print(f"Linhas na fato: {kpis['linhas_fato']}")
    print(f"Faturamento: {brl(kpis['faturamento'])}")
    print(f"Pedidos: {kpis['pedidos']}  Ticket médio: {brl(kpis['ticket_medio'])}"
          f"  Itens: {kpis['itens_vendidos']}")
    print("Por mês:", {MESES_PT[m - 1][:3]: brl(v)
                        for m, v in kpis["por_mes"].items()})
    print("Por categoria:", {c: brl(v) for c, v in kpis["por_categoria"].items()})
    print("Top 5 produtos:", {p: brl(v) for p, v in kpis["top_produtos"].items()})


if __name__ == "__main__":
    main()
