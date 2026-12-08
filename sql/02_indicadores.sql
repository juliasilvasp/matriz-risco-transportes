-- indicadores de cada segurado no período (12 meses)
--
-- sinistralidade : quanto foi pago em sinistros para cada real de prêmio
-- freq_por_mil   : sinistros a cada 1.000 viagens
-- peso_maior     : o maior sinistro do segurado, em % do prêmio do período

create or replace view indicadores as
with premio as (
    select id_segurado, sum(premio) as premio_total
    from premios_mensais
    group by id_segurado
),
viagens as (
    select id_segurado, sum(qtd_viagens) as viagens_total
    from viagens_mensais
    group by id_segurado
),
sin as (
    select
        id_segurado,
        count(*)              as qtd_sinistros,
        sum(valor_indenizado) as valor_sinistros,
        max(valor_indenizado) as maior_sinistro
    from sinistros
    group by id_segurado
)
select
    s.id_segurado,
    s.nome,
    s.segmento,
    s.uf_base,
    p.premio_total,
    v.viagens_total,
    coalesce(si.qtd_sinistros, 0)   as qtd_sinistros,
    coalesce(si.valor_sinistros, 0) as valor_sinistros,
    coalesce(si.maior_sinistro, 0)  as maior_sinistro,
    coalesce(si.valor_sinistros, 0) / p.premio_total          as sinistralidade,
    coalesce(si.qtd_sinistros, 0) * 1000.0 / v.viagens_total  as freq_por_mil,
    coalesce(si.maior_sinistro, 0) / p.premio_total           as peso_maior
from segurados s
join premio p   on p.id_segurado = s.id_segurado
join viagens v  on v.id_segurado = s.id_segurado
left join sin si on si.id_segurado = s.id_segurado;
