"""Coleta de dados do painel Sepse em Números.

Consulta o TabNet do DATASUS e salva as tabelas em CSV, para a análise ser
reproduzível: rodar este arquivo de novo atualiza os dados.

Recorte: 2015 a 2025, anos completos de atendimento. 2026 fica de fora por
estar incompleto.

Fonte: SIH/SUS, Morbidade Hospitalar do SUS por local de internação, a partir
de 2008, definição sih/cnv/niuf.def. O diagnóstico principal é a categoria
"Septicemia" da Lista Morb CID-10, que corresponde ao código A41 da CID-10
(outras septicemias). É o registro hospitalar disponível no SUS para sepse
como diagnóstico principal; sepse registrada como diagnóstico secundário, ou
codificada na infecção de origem, fica fora deste recorte, e o painel diz
isso com todas as letras.

Uso:  python3 coletar_dados.py
"""

import csv
import html as html_lib
import io
import re
import time
from pathlib import Path

import requests

URL = "https://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/niuf.def"
URL_POPULACAO = "https://tabnet.datasus.gov.br/cgi/tabcgi.exe?ibge/cnv/projpopuf.def"
PASTA = Path(__file__).parent / "dados"

ANOS = list(range(2015, 2026))

# Categoria "Septicemia" da Lista Morb CID-10 (A41). O código é confirmado
# na primeira execução, que lista as opções do filtro.
SEPTICEMIA = {"SLista_Morb_CID-10": ["0102"]}


def consultar(sessao: requests.Session, url: str, arquivos: list[str],
              linha: str, coluna: str, conteudo: str,
              filtros: dict[str, list[str]]) -> list[list[str]]:
    """Faz uma tabulação no TabNet e devolve a tabela como lista de linhas.

    O TabNet é um sistema antigo em latin-1: os nomes dos campos têm acento
    e precisam viajar codificados em latin-1, como o navegador envia. Em
    UTF-8, ele responde "Tabela de conversao nao encontrada".
    """
    dados = [
        ("Linha", linha),
        ("Coluna", coluna),
        ("Incremento", conteudo),
        ("formato", "prn"),
        ("mostre", "Mostra"),
    ]
    dados += [("Arquivos", arquivo) for arquivo in arquivos]
    for campo, valores in filtros.items():
        dados += [(campo, valor) for valor in valores]

    corpo = "&".join(
        f"{requests.utils.quote(chave, encoding='latin-1')}="
        f"{requests.utils.quote(valor, encoding='latin-1')}"
        for chave, valor in dados
    )
    for tentativa in range(4):
        try:
            resposta = sessao.post(
                url, data=corpo.encode("latin-1"),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=600)
            break
        except requests.RequestException:
            if tentativa == 3:
                raise
            time.sleep(15)
    resposta.raise_for_status()
    texto = resposta.content.decode("latin-1")

    bloco = re.search(r"<pre>(.*?)</pre>", texto, re.S | re.I)
    if not bloco:
        raise RuntimeError(f"TabNet não devolveu tabela para {linha} x {coluna}")
    return [
        [html_lib.unescape(celula).strip().strip('"') for celula in linha_csv]
        for linha_csv in csv.reader(io.StringIO(bloco.group(1).strip()),
                                    delimiter=";")
        if any(celula.strip() and celula.strip() != "&" for celula in linha_csv)
    ]


def salvar(nome: str, linhas: list[list[str]]) -> None:
    PASTA.mkdir(exist_ok=True)
    with (PASTA / nome).open("w", newline="", encoding="utf-8") as arquivo:
        csv.writer(arquivo).writerows(linhas)
    print(f"{nome}: {len(linhas)} linhas")


def main() -> None:
    sessao = requests.Session()
    sessao.headers["User-Agent"] = "Sepse em Numeros (projeto educacional)"

    # Arquivos mensais do SIH por local de internação e UF
    arquivos = [f"niuf{ano % 100:02d}{mes:02d}.dbf"
                for ano in ANOS for mes in range(1, 13)]

    consultas = [
        # Série histórica
        ("internacoes_por_ano.csv", "Ano_atendimento", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        ("obitos_por_ano.csv", "Ano_atendimento", "--Não-Ativa--",
         "Óbitos", SEPTICEMIA),
        ("taxa_mortalidade_por_ano.csv", "Ano_atendimento", "--Não-Ativa--",
         "Taxa_mortalidade", SEPTICEMIA),
        ("valor_total_por_ano.csv", "Ano_atendimento", "--Não-Ativa--",
         "Valor_total", SEPTICEMIA),
        ("valor_medio_por_ano.csv", "Ano_atendimento", "--Não-Ativa--",
         "Valor_médio_intern", SEPTICEMIA),
        ("permanencia_media_por_ano.csv", "Ano_atendimento", "--Não-Ativa--",
         "Média_permanência", SEPTICEMIA),
        # Quem é o paciente
        ("internacoes_por_faixa_etaria.csv", "Faixa_Etária_1", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        ("obitos_por_faixa_etaria.csv", "Faixa_Etária_1", "--Não-Ativa--",
         "Óbitos", SEPTICEMIA),
        ("taxa_mortalidade_por_faixa_etaria.csv", "Faixa_Etária_1",
         "--Não-Ativa--", "Taxa_mortalidade", SEPTICEMIA),
        ("internacoes_por_sexo.csv", "Sexo", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        ("internacoes_por_cor_raca.csv", "Cor/raça", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        ("internacoes_por_carater.csv", "Caráter_atendimento", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        # Geografia
        ("internacoes_por_regiao.csv", "Região", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        ("obitos_por_regiao.csv", "Região", "--Não-Ativa--",
         "Óbitos", SEPTICEMIA),
        ("taxa_mortalidade_por_regiao.csv", "Região", "--Não-Ativa--",
         "Taxa_mortalidade", SEPTICEMIA),
        ("internacoes_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "Internações", SEPTICEMIA),
        ("obitos_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "Óbitos", SEPTICEMIA),
        ("taxa_mortalidade_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--",
         "Taxa_mortalidade", SEPTICEMIA),
        ("internacoes_por_uf_por_ano.csv", "Unidade_da_Federação",
         "Ano_atendimento", "Internações", SEPTICEMIA),
    ]
    for nome, linha, coluna, conteudo, filtros in consultas:
        salvar(nome, consultar(sessao, URL, arquivos, linha, coluna,
                               conteudo, filtros))
        time.sleep(2)  # gentileza com o servidor público

    # População residente projetada pelo IBGE, para as taxas por 100 mil
    arquivos_populacao = [f"projpopuf{ano % 100:02d}.dbf" for ano in ANOS]
    for nome, linha in [("populacao_por_uf_ano.csv", "Unidade_da_Federação"),
                        ("populacao_por_regiao_ano.csv", "Região")]:
        try:
            salvar(nome, consultar(sessao, URL_POPULACAO, arquivos_populacao,
                                   linha, "Ano", "População_residente", {}))
        except Exception as erro:  # a taxa é complementar, não trava a coleta
            print(f"{nome}: não coletado ({erro})")
        time.sleep(2)


if __name__ == "__main__":
    main()
