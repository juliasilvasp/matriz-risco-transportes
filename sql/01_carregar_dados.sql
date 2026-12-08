-- carrega os csv da pasta dados/ em tabelas (duckdb)
-- rodar a partir da raiz do repositório

create or replace table segurados as
select * from read_csv_auto('dados/segurados.csv');

create or replace table premios_mensais as
select * from read_csv_auto('dados/premios_mensais.csv');

create or replace table viagens_mensais as
select * from read_csv_auto('dados/viagens_mensais.csv');

create or replace table sinistros as
select * from read_csv_auto('dados/sinistros.csv');
