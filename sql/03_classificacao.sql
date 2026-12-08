-- classificação de risco de cada segurado
--
-- perfil (o "jeito" de dar prejuízo):
--   frequência : 1,5 ou mais sinistros a cada 1.000 viagens
--   severidade : um único sinistro de 30% ou mais do prêmio do período
--   misto      : as duas coisas
--   regular    : teve sinistro, mas nenhuma das duas
--   sem sinistro
--
-- score de 0 a 100 (quanto maior, pior):
--   até 50 pontos pela sinistralidade  (150% ou mais = nota cheia)
--   até 30 pontos pela frequência      (3 por mil viagens ou mais = nota cheia)
--   até 20 pontos pelo maior sinistro  (100% do prêmio ou mais = nota cheia)
--
-- faixa: a (abaixo de 25), b (25 a 50), c (50 a 75), d (75 ou mais)

create or replace view classificacao as
with base as (
    select
        *,
        freq_por_mil >= 1.5 as freq_alta,
        peso_maior   >= 0.30 as sev_alta,
        least(sinistralidade / 1.5, 1) * 50
          + least(freq_por_mil / 3.0, 1) * 30
          + least(peso_maior, 1) * 20 as score
    from indicadores
)
select
    *,
    case
        when qtd_sinistros = 0       then 'sem sinistro'
        when freq_alta and sev_alta  then 'misto'
        when freq_alta               then 'frequência'
        when sev_alta                then 'severidade'
        else 'regular'
    end as perfil,
    case
        when score < 25 then 'a'
        when score < 50 then 'b'
        when score < 75 then 'c'
        else 'd'
    end as faixa
from base;
