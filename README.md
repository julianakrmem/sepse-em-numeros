# Sepse em Números

Painel de dados do SUS sobre a sepse no Brasil, de 2015 a 2025, e a proposta de
um alerta antecipado explicável com *machine learning*.

**Acesse:** https://julianakrmem.github.io/sepse-em-numeros/

Autoria: **Juliana Carmem Costa**, estudante de Medicina na FAG e de Terapia
Ocupacional na UniFatecie, ex-programadora.

## O que o painel mostra

O painel tem duas metades separadas de propósito.

**Primeira metade, dado coletado.** Internações por septicemia como diagnóstico
principal no SUS, de 2015 a 2025, coletadas no TabNet do DATASUS:

- 1.546.772 internações e 696.986 óbitos durante a internação
- Letalidade hospitalar de 45,1% no período, sem queda consistente em onze anos
- Internações subindo 68% entre 2015 e 2024, com queda em 2020 e salto em 2022
- Letalidade por idade: 10,1% em menores de 1 ano, 63,6% em 80 anos ou mais
- 59,7% das internações e 74,9% dos óbitos em pessoas com 60 anos ou mais
- 126.554 internações de bebês menores de 1 ano
- Taxa estadual de 17,2 a 110,6 internações por 100 mil habitantes ao ano
- Letalidade estadual de 25,5% em Rondônia a 55,2% no Mato Grosso
- R$ 6,38 bilhões pagos pelo SUS no período, em valores nominais
- Permanência média de 11,6 dias e 94,9% das internações de urgência
- Série mensal: queda de 24% entre março e junho de 2020, sazonalidade
  discreta, com julho 3,4% acima da média do ano e fevereiro 2,7% abaixo,
  contando internações por dia na média de 2015 a 2024, e letalidade mensal
  oscilando entre 41,5% e 47,6% sem tendência de queda

**Segunda metade, literatura e proposta.** O desenho de um modelo de alerta
antecipado para UTI, com variáveis de sinais vitais, exames e parâmetros
clínicos agregadas de hora em hora, desfecho de sepse pelos critérios Sepsis-3
em janelas de 4 a 12 horas, comparação com SOFA e qSOFA e explicabilidade por
SHAP em cada alerta. Inclui simulação interativa de um paciente fictício
deteriorando em doze horas e o contraponto da validação externa que derrubou um
modelo proprietário amplamente adotado.

## Limite principal, declarado no painel

O recorte conta somente a sepse registrada como **diagnóstico principal** da
internação, categoria “Septicemia” da Lista Morb CID-10, código A41. Sepse
registrada como diagnóstico secundário, ou codificada na infecção de origem,
fica fora. O total é piso, não teto.

Esse piso não dá para medir na base pública agregada: a AIH aceita até oito
diagnósticos secundários desde janeiro de 2015, pela Portaria MS/SAS
nº 1.324/2014, mas as tabulações públicas de morbidade do TabNet usam apenas o
diagnóstico principal, como dizem as notas técnicas do DATASUS. Medir a sepse
escondida no diagnóstico secundário exige os microdados da AIH, internação por
internação. Fica como próximo passo declarado, em vez de número estimado sem
base.

A simulação é demonstração: paciente fictício, sinais desenhados e função de
risco ilustrativa. Nenhum modelo foi treinado, testado ou validado aqui. O
trabalho que origina a segunda metade é teórico-metodológico, com revisão
narrativa da literatura e proposta de modelo, sem validação empírica.

## Como reproduzir

```bash
pip install -r requirements.txt
python3 gravar_dados_coletados.py   # grava em dados/ as tabelas coletadas
python3 gerar_graficos.py           # calcula as taxas e gera os gráficos
python3 coletar_dados.py            # coleta de novo no TabNet, quando ele responde
```

- `dados/` — 20 tabelas em CSV, como o TabNet devolveu, incluindo a série mensal
- `graficos/` — 9 gráficos em PNG
- `resultados.json` — números conferidos do painel
- `index.html` — página única, responsiva, sem dependências

Detalhe de método: os arquivos mensais do SIH são por processamento e a linha é
o ano de atendimento, então 9.477 internações e 4.170 óbitos de atendimentos de
2014 processados a partir de janeiro de 2015 aparecem no total bruto do TabNet.
As séries anuais excluem essa parcela; as tabelas por idade, sexo, cor ou raça,
caráter, região e estado a incluem, como o TabNet devolveu. A diferença é de
0,6% do total. As taxas por 100 mil usam a população residente média do
período, IBGE, e o local de internação, não a residência do paciente. Valores
em reais são nominais.

O TabNet é um sistema antigo em latin-1: os nomes dos campos têm acento e
precisam viajar codificados em latin-1. Em UTF-8, ele responde “Tabela de
conversao nao encontrada”.

## Referências

- Rudd KE et al. Global, regional, and national sepsis incidence and mortality,
  1990–2017. *Lancet*, 2020.
- Henry KE et al. A targeted real-time early warning score (TREWScore) for
  septic shock. *Science Translational Medicine*, 2015.
- Nemati S et al. An interpretable machine learning model for accurate
  prediction of sepsis in the ICU. *Critical Care Medicine*, 2018.
- Fleuren LM et al. Machine learning for the prediction of sepsis: a systematic
  review and meta-analysis of diagnostic test accuracy. *Intensive Care
  Medicine*, 2020.
- Wong A et al. External validation of a widely implemented proprietary sepsis
  prediction model in hospitalized patients. *JAMA Internal Medicine*, 2021.
- Singer M et al. The Third International Consensus Definitions for Sepsis and
  Septic Shock (Sepsis-3). *JAMA*, 2016.
- DATASUS. Morbidade Hospitalar do SUS (SIH/SUS), por local de internação.
  TabNet, coleta em dezembro de 2026.

Conteúdo educacional. Não é recomendação clínica e não estima risco de nenhum
paciente real.

Licença MIT.
