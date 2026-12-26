"""Grava em CSV as tabelas coletadas no TabNet para o painel Sepse em Números.

Os números foram lidos na página do TabNet do DATASUS em 26/12/2026, na
definição Morbidade Hospitalar do SUS por local de internação
(sih/cnv/niuf.def), filtro Lista Morb CID-10 somente "Septicemia", períodos
de Jan/2015 a Dez/2025. O script coletar_dados.py reproduz a mesma coleta
quando o TabNet responde direto; este arquivo existe para os dados ficarem
versionados junto do painel, sem depender de nova coleta para conferir.

Observação de método: os arquivos mensais são por processamento, e a linha é
o ano de atendimento. Por isso aparece uma parcela de atendimentos de 2014
processados a partir de janeiro de 2015: 9.477 internações e 4.170 óbitos. O
painel usa 2015 a 2025, anos completos de atendimento, e exclui essa parcela
das séries anuais. Nas tabelas por faixa etária, sexo, cor/raça, caráter,
região e UF, o total inclui essa parcela, como o TabNet devolveu, e o painel
declara isso.

Uso:  python3 gravar_dados_coletados.py
"""

import csv
from pathlib import Path

PASTA = Path(__file__).parent / "dados"

ANOS = list(range(2015, 2026))

SERIES = {
    "internacoes_por_ano.csv": (
        "Internações",
        [110418, 117751, 121353, 127919, 140906, 119010, 120973, 154891,
         172976, 185791, 174784]),
    "obitos_por_ano.csv": (
        "Óbitos",
        [50036, 54330, 55188, 57607, 62988, 54024, 56165, 70580, 76951,
         82396, 76721]),
    "taxa_mortalidade_por_ano.csv": (
        "Taxa mortalidade",
        [45.32, 46.14, 45.48, 45.03, 44.70, 45.39, 46.43, 45.57, 44.49,
         44.35, 43.89]),
    "valor_total_por_ano.csv": (
        "Valor total",
        [404553639.83, 433220653.39, 452738920.72, 478723509.16,
         521231119.28, 460379066.34, 483281598.24, 711480632.85,
         808787729.89, 852822464.43, 768158330.04]),
    "valor_medio_por_ano.csv": (
        "Valor médio intern",
        [3663.84, 3679.13, 3730.76, 3742.40, 3699.14, 3868.41, 3994.95,
         4593.43, 4675.72, 4590.22, 4394.90]),
    "permanencia_media_por_ano.csv": (
        "Média permanência",
        [12.3, 12.1, 11.9, 11.8, 11.4, 11.1, 11.4, 11.9, 11.8, 11.5, 10.8]),
}

FAIXAS = ["Menor 1 ano", "1 a 4 anos", "5 a 9 anos", "10 a 14 anos",
          "15 a 19 anos", "20 a 29 anos", "30 a 39 anos", "40 a 49 anos",
          "50 a 59 anos", "60 a 69 anos", "70 a 79 anos", "80 anos e mais"]

TABELAS = {
    "internacoes_por_faixa_etaria.csv": (
        "Faixa Etária 1", "Internações", FAIXAS,
        [126554, 34107, 16610, 13997, 20305, 52121, 69257, 110637, 183986,
         282140, 317407, 329128]),
    "obitos_por_faixa_etaria.csv": (
        "Faixa Etária 1", "Óbitos", FAIXAS,
        [12751, 3695, 1744, 2034, 3464, 11665, 20661, 40644, 79334, 139542,
         176439, 209183]),
    "taxa_mortalidade_por_faixa_etaria.csv": (
        "Faixa Etária 1", "Taxa mortalidade", FAIXAS,
        [10.08, 10.83, 10.50, 14.53, 17.06, 22.37, 29.82, 36.75, 43.20,
         49.44, 55.53, 63.58]),
    "internacoes_por_sexo.csv": (
        "Sexo", "Internações", ["Masc", "Fem"], [811113, 745136]),
    "internacoes_por_cor_raca.csv": (
        "Cor/raça", "Internações",
        ["Branca", "Preta", "Parda", "Amarela", "Indígena", "Sem informação"],
        [601873, 75578, 606615, 27589, 2644, 241950]),
    "internacoes_por_carater.csv": (
        "Caráter atendimento", "Internações", ["Eletivo", "Urgência"],
        [80007, 1476242]),
    "internacoes_por_regiao.csv": (
        "Região", "Internações",
        ["1 Região Norte", "2 Região Nordeste", "3 Região Sudeste",
         "4 Região Sul", "5 Região Centro-Oeste"],
        [86917, 297859, 789197, 302678, 79598]),
    "obitos_por_regiao.csv": (
        "Região", "Óbitos",
        ["1 Região Norte", "2 Região Nordeste", "3 Região Sudeste",
         "4 Região Sul", "5 Região Centro-Oeste"],
        [35968, 127761, 365253, 132113, 40061]),
    "taxa_mortalidade_por_regiao.csv": (
        "Região", "Taxa mortalidade",
        ["1 Região Norte", "2 Região Nordeste", "3 Região Sudeste",
         "4 Região Sul", "5 Região Centro-Oeste"],
        [41.38, 42.90, 46.27, 43.65, 50.33]),
}

UFS = ["11 Rondônia", "12 Acre", "13 Amazonas", "14 Roraima", "15 Pará",
       "16 Amapá", "17 Tocantins", "21 Maranhão", "22 Piauí", "23 Ceará",
       "24 Rio Grande do Norte", "25 Paraíba", "26 Pernambuco", "27 Alagoas",
       "28 Sergipe", "29 Bahia", "31 Minas Gerais", "32 Espírito Santo",
       "33 Rio de Janeiro", "35 São Paulo", "41 Paraná", "42 Santa Catarina",
       "43 Rio Grande do Sul", "50 Mato Grosso do Sul", "51 Mato Grosso",
       "52 Goiás", "53 Distrito Federal"]

TABELAS_UF = {
    "internacoes_por_uf.csv": (
        "Internações",
        [14704, 1885, 19712, 2606, 40987, 1550, 5473, 20087, 8838, 60364,
         22631, 21609, 85317, 14094, 9516, 55403, 234226, 29915, 137674,
         387382, 108479, 57963, 136236, 8534, 23545, 23762, 23757]),
    "obitos_por_uf.csv": (
        "Óbitos",
        [3742, 722, 7434, 1123, 16487, 649, 2811, 8330, 3952, 23936, 9977,
         10501, 40204, 6223, 4497, 21141, 86087, 14203, 67330, 197633,
         47281, 22168, 62664, 4360, 13007, 11160, 11534]),
    "taxa_mortalidade_por_uf.csv": (
        "Taxa mortalidade",
        [25.45, 38.30, 37.71, 43.09, 40.22, 41.87, 51.36, 41.47, 44.72,
         39.65, 44.08, 48.60, 47.12, 44.15, 47.26, 38.16, 36.75, 47.48,
         48.91, 51.02, 43.59, 38.24, 46.00, 51.09, 55.24, 46.97, 48.55]),
}

# Parcela de atendimentos de 2014 processados a partir de Jan/2015
PARCELA_2014 = {"internacoes": 9477, "obitos": 4170,
                "valor_total": 47967938.22}
TOTAL_TABNET = {"internacoes": 1556249, "obitos": 701156,
                "valor_total": 6423345602.39}


def gravar(nome, cabecalho, linhas):
    PASTA.mkdir(exist_ok=True)
    with (PASTA / nome).open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)
    print(nome, len(linhas), "linhas")


def main():
    for nome, (conteudo, valores) in SERIES.items():
        gravar(nome, ["Ano atendimento", conteudo],
               [[ano, valor] for ano, valor in zip(ANOS, valores)])

    for nome, (linha, conteudo, rotulos, valores) in TABELAS.items():
        gravar(nome, [linha, conteudo],
               [[rotulo, valor] for rotulo, valor in zip(rotulos, valores)])

    for nome, (conteudo, valores) in TABELAS_UF.items():
        gravar(nome, ["Unidade da Federação", conteudo],
               [[uf, valor] for uf, valor in zip(UFS, valores)])

    # Conferência: série 2015-2025 mais a parcela de 2014 fecha o total
    for chave, arquivo in [("internacoes", "internacoes_por_ano.csv"),
                           ("obitos", "obitos_por_ano.csv"),
                           ("valor_total", "valor_total_por_ano.csv")]:
        soma = sum(SERIES[arquivo][1]) + PARCELA_2014[chave]
        print(chave, "soma", round(soma, 2), "total TabNet",
              TOTAL_TABNET[chave], "fecha:",
              abs(soma - TOTAL_TABNET[chave]) < 0.01)


if __name__ == "__main__":
    main()
