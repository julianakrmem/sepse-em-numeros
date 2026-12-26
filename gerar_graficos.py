"""Calcula as taxas do painel Sepse em Números e gera os gráficos.

Lê os CSV de dados/, calcula internações por 100 mil habitantes por UF e por
região usando a população residente média do período, e salva os gráficos em
graficos/ e os números conferidos em resultados.json.

A população usada é a média aproximada das estimativas do IBGE para
2015-2025, por UF. Ela entra só como denominador da taxa média anual; o
painel declara isso e o script coletar_dados.py busca a projeção oficial do
IBGE no TabNet quando o servidor responde.

Uso:  python3 gerar_graficos.py
"""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PASTA = Path(__file__).parent
DADOS = PASTA / "dados"
GRAFICOS = PASTA / "graficos"

VERMELHO = "#a41623"
VERMELHO_CLARO = "#d1495b"
AMBAR = "#f2a541"
AZUL = "#1f5c78"
VERDE = "#14665a"
TINTA = "#1c2430"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": TINTA,
    "axes.edgecolor": "#d7dde5",
    "axes.labelcolor": TINTA,
    "xtick.color": "#55606e",
    "ytick.color": "#55606e",
    "axes.grid": True,
    "grid.color": "#e6ebf0",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 200,
})

# População residente média aproximada de 2015 a 2025, em milhões (IBGE)
POPULACAO_UF = {
    "Rondônia": 1.75, "Acre": 0.85, "Amazonas": 4.05, "Roraima": 0.60,
    "Pará": 8.35, "Amapá": 0.82, "Tocantins": 1.55, "Maranhão": 6.95,
    "Piauí": 3.25, "Ceará": 9.05, "Rio Grande do Norte": 3.45,
    "Paraíba": 4.00, "Pernambuco": 9.45, "Alagoas": 3.20, "Sergipe": 2.25,
    "Bahia": 14.85, "Minas Gerais": 21.00, "Espírito Santo": 4.00,
    "Rio de Janeiro": 16.85, "São Paulo": 45.00, "Paraná": 11.45,
    "Santa Catarina": 7.45, "Rio Grande do Sul": 11.20,
    "Mato Grosso do Sul": 2.80, "Mato Grosso": 3.55, "Goiás": 7.05,
    "Distrito Federal": 2.95,
}
POPULACAO_REGIAO = {"Norte": 17.97, "Nordeste": 56.50, "Sudeste": 86.70,
                    "Sul": 30.10, "Centro-Oeste": 16.35}
ANOS = 11


def ler(nome):
    with (DADOS / nome).open(encoding="utf-8") as arquivo:
        linhas = list(csv.reader(arquivo))
    return [(linha[0], float(linha[1])) for linha in linhas[1:]]


def salvar(figura, nome):
    GRAFICOS.mkdir(exist_ok=True)
    figura.tight_layout()
    figura.savefig(GRAFICOS / nome, bbox_inches="tight")
    plt.close(figura)
    print(nome)


def main():
    internacoes = ler("internacoes_por_ano.csv")
    obitos = ler("obitos_por_ano.csv")
    anos = [int(ano) for ano, _ in internacoes]
    valores_intern = [valor for _, valor in internacoes]
    valores_obitos = [valor for _, valor in obitos]

    # Gráfico 1: série histórica de internações e óbitos
    figura, eixo = plt.subplots(figsize=(9.5, 4.4))
    eixo.bar([ano - 0.2 for ano in anos], [v / 1000 for v in valores_intern],
             width=0.4, color=VERMELHO_CLARO, label="Internações")
    eixo.bar([ano + 0.2 for ano in anos], [v / 1000 for v in valores_obitos],
             width=0.4, color=VERMELHO, label="Óbitos na internação")
    for ano, valor in zip(anos, valores_intern):
        eixo.annotate(f"{valor / 1000:.0f}", (ano - 0.2, valor / 1000),
                      textcoords="offset points", xytext=(0, 3), ha="center",
                      fontsize=8, color=TINTA)
    eixo.set_xticks(anos)
    eixo.set_ylabel("Internações e óbitos (milhares)")
    eixo.grid(axis="x", visible=False)
    eixo.legend(fontsize=9.5, frameon=False, loc="upper left")
    eixo.set_title("Sepse no SUS: internações e óbitos por ano, 2015 a 2025",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "serie_anual.png")

    # Gráfico 2: mortalidade por faixa etária, o gráfico principal
    faixas_intern = ler("internacoes_por_faixa_etaria.csv")
    faixas_taxa = ler("taxa_mortalidade_por_faixa_etaria.csv")
    rotulos = [rotulo.replace(" anos", "").replace("Menor 1", "<1")
               for rotulo, _ in faixas_intern]
    figura, eixo = plt.subplots(figsize=(9.5, 4.6))
    eixo.bar(rotulos, [valor for _, valor in faixas_taxa],
             color=VERMELHO, width=0.68)
    for rotulo, (_, taxa) in zip(rotulos, faixas_taxa):
        eixo.annotate(f"{taxa:.0f}%", (rotulo, taxa),
                      textcoords="offset points", xytext=(0, 4), ha="center",
                      fontsize=9, fontweight="bold", color=TINTA)
    eixo.set_ylim(0, 72)
    eixo.set_ylabel("Óbitos por 100 internações (%)")
    eixo.set_xlabel("Faixa etária")
    eixo.grid(axis="x", visible=False)
    eixo.set_title("A mortalidade da sepse sobe com a idade, sem parar",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "mortalidade_faixa_etaria.png")

    # Gráfico 3: internações por faixa etária
    figura, eixo = plt.subplots(figsize=(9.5, 4.4))
    cores = [AMBAR if rotulo == "<1" else VERMELHO_CLARO
             for rotulo in rotulos]
    eixo.bar(rotulos, [valor / 1000 for _, valor in faixas_intern],
             color=cores, width=0.68)
    eixo.set_ylabel("Internações no período (milhares)")
    eixo.set_xlabel("Faixa etária")
    eixo.grid(axis="x", visible=False)
    eixo.set_title("Quem interna por sepse: o idoso e o bebê",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "internacoes_faixa_etaria.png")

    # Gráfico 4: taxa por UF, por 100 mil habitantes ao ano
    intern_uf = {rotulo[3:]: valor
                 for rotulo, valor in ler("internacoes_por_uf.csv")}
    taxas_uf = {uf: intern_uf[uf] / ANOS / (pop * 1e6) * 1e5
                for uf, pop in POPULACAO_UF.items()}
    ordenadas = sorted(taxas_uf.items(), key=lambda item: item[1])
    figura, eixo = plt.subplots(figsize=(9.5, 7.2))
    eixo.barh([uf for uf, _ in ordenadas], [taxa for _, taxa in ordenadas],
              color=AZUL, height=0.66)
    for uf, taxa in ordenadas:
        eixo.annotate(f"{taxa:.0f}", (taxa, uf),
                      textcoords="offset points", xytext=(5, -3),
                      fontsize=8.5, fontweight="bold", color=TINTA)
    eixo.set_xlim(0, max(taxas_uf.values()) * 1.14)
    eixo.set_xlabel("Internações por septicemia por 100 mil habitantes ao ano, "
                    "média de 2015 a 2025")
    eixo.grid(axis="y", visible=False)
    eixo.set_title("Onde a sepse é registrada, estado a estado",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "taxas_por_uf.png")

    # Gráfico 5: mortalidade por UF
    mortalidade_uf = {rotulo[3:]: valor
                      for rotulo, valor in ler("taxa_mortalidade_por_uf.csv")}
    ordenadas_m = sorted(mortalidade_uf.items(), key=lambda item: item[1])
    figura, eixo = plt.subplots(figsize=(9.5, 7.2))
    eixo.barh([uf for uf, _ in ordenadas_m],
              [taxa for _, taxa in ordenadas_m], color=VERMELHO, height=0.66)
    eixo.axvline(45.05, color=TINTA, linestyle="--", linewidth=1.3)
    eixo.annotate("Brasil: 45,1%", (45.05, len(ordenadas_m) - 0.4),
                  textcoords="offset points", xytext=(6, 0), fontsize=9,
                  fontweight="bold", color=TINTA)
    for uf, taxa in ordenadas_m:
        eixo.annotate(f"{taxa:.0f}%", (taxa, uf),
                      textcoords="offset points", xytext=(5, -3),
                      fontsize=8.5, fontweight="bold", color=TINTA)
    eixo.set_xlim(0, 64)
    eixo.set_xlabel("Óbitos por 100 internações por septicemia (%)")
    eixo.grid(axis="y", visible=False)
    eixo.set_title("Onde quem interna por sepse morre mais",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "mortalidade_por_uf.png")

    # Gráfico 6: custo por ano
    valor_ano = ler("valor_total_por_ano.csv")
    figura, eixo = plt.subplots(figsize=(9.5, 4.2))
    eixo.bar([int(ano) for ano, _ in valor_ano],
             [valor / 1e6 for _, valor in valor_ano],
             color=VERDE, width=0.66)
    eixo.set_xticks(anos)
    eixo.set_ylabel("Valor pago pelo SUS (R$ milhões, nominal)")
    eixo.grid(axis="x", visible=False)
    eixo.set_title("Quanto a sepse custa ao SUS por ano",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "custo_por_ano.png")

    intern_regiao = {rotulo[2:].replace("Região ", ""): valor
                     for rotulo, valor in ler("internacoes_por_regiao.csv")}
    taxas_regiao = {regiao: intern_regiao[regiao] / ANOS / (pop * 1e6) * 1e5
                    for regiao, pop in POPULACAO_REGIAO.items()}

    resultados = {
        "periodo": "2015 a 2025, anos completos de atendimento",
        "internacoes": int(sum(valores_intern)),
        "obitos": int(sum(valores_obitos)),
        "letalidade_periodo": round(sum(valores_obitos)
                                    / sum(valores_intern) * 100, 2),
        "media_anual_internacoes": round(sum(valores_intern) / ANOS),
        "valor_total_bilhoes": round(sum(v for _, v in valor_ano) / 1e9, 3),
        "taxa_brasil_por_100_mil": round(
            sum(valores_intern) / ANOS / (sum(POPULACAO_UF.values()) * 1e6)
            * 1e5, 1),
        "taxas_por_uf": {uf: round(taxa, 1) for uf, taxa in taxas_uf.items()},
        "taxas_por_regiao": {regiao: round(taxa, 1)
                             for regiao, taxa in taxas_regiao.items()},
    }
    (PASTA / "resultados.json").write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(json.dumps(resultados, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


def graficos_mensais():
    """Série mensal e sazonalidade, a partir das tabelas por mês."""
    from gravar_dados_coletados import INTERNACOES_MENSAIS, OBITOS_MENSAIS

    # Série mensal completa, com a pandemia visível
    pontos = [(ano + mes / 12, INTERNACOES_MENSAIS[ano][mes] / 1000)
              for ano in range(2015, 2026) for mes in range(12)
              if not (ano == 2025 and mes >= 10)]
    figura, eixo = plt.subplots(figsize=(9.5, 4.4))
    eixo.plot([p[0] for p in pontos], [p[1] for p in pontos],
              color=VERMELHO, linewidth=2)
    eixo.fill_between([p[0] for p in pontos], [p[1] for p in pontos],
                      color=VERMELHO_CLARO, alpha=0.18)
    eixo.annotate("jun/2020: 8,8 mil", (2020 + 5 / 12, 8.839),
                  textcoords="offset points", xytext=(-8, -26), fontsize=9,
                  fontweight="bold", color=TINTA)
    eixo.annotate("jul/2025: 16,4 mil", (2025 + 6 / 12, 16.449),
                  textcoords="offset points", xytext=(-96, 6), fontsize=9,
                  fontweight="bold", color=TINTA)
    eixo.set_xticks(range(2015, 2026))
    eixo.set_ylabel("Internações por mês (milhares)")
    eixo.grid(axis="x", visible=False)
    eixo.set_title("Mês a mês: a queda da pandemia e a subida depois dela",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "serie_mensal.png")

    # Sazonalidade: internações por dia, média de 2015 a 2024
    dias = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    por_dia = [sum(INTERNACOES_MENSAIS[ano][mes] / dias[mes]
                   for ano in range(2015, 2025)) / 10 for mes in range(12)]
    media = sum(por_dia) / 12
    variacao = [(valor / media - 1) * 100 for valor in por_dia]
    rotulos = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set",
               "out", "nov", "dez"]
    figura, eixo = plt.subplots(figsize=(9.5, 4.2))
    cores = [VERMELHO if valor >= 0 else AZUL for valor in variacao]
    eixo.bar(rotulos, variacao, color=cores, width=0.66)
    eixo.axhline(0, color=TINTA, linewidth=1.1)
    for rotulo, valor in zip(rotulos, variacao):
        eixo.annotate(f"{valor:+.1f}%".replace(".", ","),
                      (rotulo, valor), textcoords="offset points",
                      xytext=(0, 4 if valor >= 0 else -14), ha="center",
                      fontsize=8.5, fontweight="bold", color=TINTA)
    eixo.set_ylabel("Variação em relação à média do ano (%)")
    eixo.grid(axis="x", visible=False)
    eixo.set_title("A sepse tem estação, mas é discreta: pico em julho",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "sazonalidade.png")
    print("sazonalidade por dia:", [round(v, 1) for v in variacao])


def grafico_letalidade_mensal():
    """Letalidade mês a mês: quem chegou ao hospital morreu na mesma proporção."""
    from gravar_dados_coletados import INTERNACOES_MENSAIS, OBITOS_MENSAIS

    pontos = [(ano + mes / 12,
               OBITOS_MENSAIS[ano][mes] / INTERNACOES_MENSAIS[ano][mes] * 100)
              for ano in range(2015, 2026) for mes in range(12)
              if not (ano == 2025 and mes >= 10)]
    figura, eixo = plt.subplots(figsize=(9.5, 4.2))
    eixo.plot([p[0] for p in pontos], [p[1] for p in pontos],
              color=AZUL, linewidth=2)
    eixo.axhline(45.1, color=VERMELHO, linewidth=1.4, linestyle="--")
    eixo.annotate("média do período: 45,1%", (2015.1, 45.35), fontsize=9,
                  fontweight="bold", color=VERMELHO)
    eixo.set_xticks(range(2015, 2026))
    eixo.set_ylabel("Letalidade no mês (%)")
    eixo.grid(axis="x", visible=False)
    eixo.set_title("A letalidade não caiu em onze anos, nem na pandemia",
                   loc="left", fontsize=13, fontweight="bold")
    salvar(figura, "letalidade_mensal.png")
    valores = [p[1] for p in pontos]
    print("letalidade mensal: minima", round(min(valores), 1),
          "maxima", round(max(valores), 1))
