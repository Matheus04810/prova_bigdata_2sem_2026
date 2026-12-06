# Relatório de uso de IA


## Uso 1: construção do repositório inteiro

- **Data:** 05/12/2026
- **Ferramenta e modelo:** Claude Code (Claude Sonnet 5.5, `claude-sonnet-5-5`)
- **Etapa da prova:** todas as partes (A: 11 estágios, `run.sh` e `Dockerfile`; B: Terraform, job Glue e scripts; C: documentos)
- **Pergunta feita (literal):** "resolva para mim essa atividade, https://github.com/Matheus04810 é meu git, 6325135 é meu Ra, meu nome completo Matheus Borali" (com o enunciado, os dados e os arquivos de convenções anexados)
- **Resumo da resposta:** a IA gerou o código dos estágios, os testes, o Terraform, o job de ETL, os scripts de nuvem e os documentos, e calculou estatísticas do dataset em escala com um script de apoio.
- **O que aproveitei:** o código dos 11 estágios, os testes, o Terraform, o job de ETL do Glue, os scripts de nuvem e os documentos. Rodei tudo no meu computador e no Learner Lab e só usei o que funcionou depois de validado.
- **O que descartei e por quê:** não usei as premissas de custo que a IA tinha estimado sem medir (vazão do Glue de 30 GB/DPU-h): troquei pelas minhas medições no Lab (≈ 20 GB/DPU-h). Também descartei o script `01_gerar_e_enviar.sh` como estava, porque ele precisa de pandas e pyarrow no WSL, e gerei os dados pelo Docker.
- **Como validei:** a IA rodou, no ambiente dela, os testes sem Spark. **Eu executei** o restante no meu computador: `docker build` (falhou na primeira vez porque a imagem
  `python:3.10-slim` passou a usar Debian trixie sem JDK 17; corrigi para `-bookworm`), `pytest` no container (2 falhas no `rdd` e no `pipeline` por causa do `PYTHONPATH` dos workers do Spark; depois 23 passaram),
  os estágios pelo `./run.sh` (saídas conferidas com os valores esperados), `rodar_job_local.sh` (erro de quarentena vazia corrigido; depois OK com dados limpos e com 14 defeitos injetados),
  `terraform fmt -check` e `validate` (OK), e a execução no Learner Lab (`apply`, job `SUCCEEDED` em 50 mil e em 5 milhões de eventos, crawler, consultas no Athena e `destroy`).
  O primeiro job no Glue terminou em `FAILED` com `SystemExit: 0` (o Glue trata qualquer `SystemExit` como falha); corrigi o script. Os resultados do Athena bateram com a referência calculada em Python.
- **Registro da conversa:** exportação da conversa em `docs/ia/` (arquivo `conversa-claude.md`).

## Limites conhecidos do trabalho gerado

- O custo mensal usa o preço do S3 (US$ 0,023/GB-mês) que não foi confirmado na calculadora da AWS; Glue e Athena foram conferidos.
- A vazão do Glue foi medida com dois tamanhos (50 mil e 5 milhões de eventos) e a extrapolação para 1 TB assume escala linear.
- Os prints de evidência são os da minha execução real no Learner Lab; o número da conta AWS foi tapado no print 01.

## Reflexão

A IA me ajudou a montar a estrutura inteira (estágios, Terraform, ETL e documentos) bem mais rápido do que eu faria sozinho. Ela errou em coisas que só apareceram quando eu executei: a imagem base do Docker mudou e não tinha o JDK, os workers do Spark não achavam o pacote, o ETL quebrava com a quarentena vazia e o Glue tratou `SystemExit: 0` como falha. Aprendi que código gerado só vale depois de rodado, e a ler os erros e entender a causa antes de corrigir. Também aprendi o fluxo raw, silver e gold, por que particionar a tabela reduz os bytes lidos no Athena (27.192.157 B contra 2.594.534 B) e como o custo cresce com o volume. Estou preparado para explicar e modificar ao vivo qualquer trecho.
