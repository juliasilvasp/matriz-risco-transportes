# Matriz de risco de segurados · seguro de transporte

Classificação de transportadoras seguradas pelo **jeito** como dão prejuízo
(muitos sinistros pequenos ou poucos sinistros grandes) e pelo **tamanho** desse
prejuízo. Feita em SQL, em Python e em Power BI, com os mesmos critérios nas três.

> Todos os dados são fictícios, gerados por `python/gerar_dados.py`.
> O projeto é inspirado no tipo de análise que faço em gerenciamento de riscos,
> mas os critérios e os números aqui são escolhas minhas para este exemplo.

![Matriz de perfis](imagens/matriz_perfis.png)

## A pergunta

Dois segurados podem ter a mesma sinistralidade e precisar de tratamentos
completamente diferentes. Um perde várias cargas pequenas ao longo do ano; o outro
passa meses sem nada e, de repente, tem um roubo de carga inteira.

Então a pergunta não é só "quem dá mais prejuízo?", mas:
**quem dá prejuízo, de que jeito, e o que fazer com cada um?**

## Os dados

40 transportadoras fictícias, 12 meses (dez/2025 a nov/2026):

| arquivo | o que tem |
|---|---|
| `segurados.csv` | nome, segmento da carga, UF |
| `premios_mensais.csv` | prêmio pago por mês |
| `viagens_mensais.csv` | quantidade de viagens por mês |
| `sinistros.csv` | cada sinistro: data, causa e valor indenizado |

## Os critérios

**Perfil**, o jeito de dar prejuízo:

| perfil | regra |
|---|---|
| frequência | 1,5 ou mais sinistros a cada 1.000 viagens |
| severidade | um único sinistro de 30% ou mais do prêmio do período |
| misto | as duas coisas |
| regular | teve sinistro, mas nenhuma das duas |
| sem sinistro | |

Medir frequência por viagem, e não por mês, evita punir quem simplesmente roda mais.

**Score de 0 a 100**, o tamanho do problema:

- até 50 pontos pela sinistralidade (sinistros ÷ prêmio; 150% ou mais = nota cheia)
- até 30 pontos pela frequência (3 por mil viagens ou mais = nota cheia)
- até 20 pontos pelo maior sinistro (100% do prêmio ou mais = nota cheia)

Faixas: **A** abaixo de 25 · **B** 25 a 50 · **C** 50 a 75 · **D** 75 ou mais.

## O que apareceu

![Sinistralidade por perfil](imagens/sinistralidade_perfil.png)

- **18 dos 40 segurados (48% do prêmio) geram 93% dos sinistros.** Os 21 de perfil
  regular, quase metade do prêmio, ficam em 5% de sinistralidade.
- **A faixa C tem 5 segurados com sinistralidade de 103%**: pagam menos de prêmio
  do que custam.
- **Perfil e score se completam.** A *Transportes Beta Ipê* tem frequência alta
  (1,95 por mil viagens), mas os sinistros são tão pequenos que a sinistralidade
  fica em 14%, e o score a mantém na faixa A. Olhando só o perfil, ela pareceria
  um problema. Olhando só a sinistralidade, a frequência passaria despercebida.

## O que eu faria com isso

Cada perfil pede uma ação diferente:

- **Frequência:** o problema está na operação. Vale olhar rota, horário,
  rastreamento e regras de gerenciamento de risco da viagem.
- **Severidade:** o problema é o tamanho da exposição. Vale revisar limite por
  embarque, acúmulo de carga num mesmo veículo e franquia.
- **Misto:** começa pelos dois, e é o primeiro da fila na renovação.
- **Regular, faixa A:** carteira saudável. Acompanhar, sem mexer.

## Como rodar

```bash
pip install pandas numpy matplotlib duckdb

python python/gerar_dados.py   # gera os csv em dados/
python python/rodar_sql.py     # classificação em sql (duckdb)
python python/analise.py       # mesma classificação em pandas + gráficos
```

O `analise.py` compara o resultado com o do SQL e para com erro se perfil, faixa
ou score de algum segurado não baterem.

## Estrutura

```
dados/        base fictícia (csv)
sql/          carga, indicadores, classificação e resumo da carteira
python/       geração dos dados, execução do sql e análise com gráficos
resultados/   classificação final de cada segurado
imagens/      gráficos deste readme
```

---

Feito por [Júlia Silva](https://www.linkedin.com/in/julia-maria-m-silva/).
