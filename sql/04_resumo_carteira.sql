-- matriz perfil × faixa: quantos segurados e quanto prêmio em cada célula
select
    perfil,
    faixa,
    count(*)                                  as segurados,
    round(sum(premio_total), 2)               as premio,
    round(sum(valor_sinistros), 2)            as sinistros,
    round(sum(valor_sinistros) / sum(premio_total), 4) as sinistralidade
from classificacao
group by perfil, faixa
order by
    case perfil
        when 'misto' then 1
        when 'severidade' then 2
        when 'frequência' then 3
        when 'regular' then 4
        else 5
    end,
    faixa;
