# Relatório de uso de IA

> Preencha os campos **[PREENCHER]** com o que você de fato fez. Este relatório precisa refletir o seu uso real e ser coerente com o histórico do Git
> (os commits carregam o trailer `Co-Authored-By: Claude`).

## Uso 1: construção do repositório inteiro

- **Data:** 05/12/2026
- **Ferramenta e modelo:** Claude Code (Claude Sonnet 5.5, `claude-sonnet-5-5`)
- **Etapa da prova:** todas as partes (A: 11 estágios, `run.sh` e `Dockerfile`; B: Terraform, job Glue e scripts; C: documentos)
- **Pergunta feita (literal):** "resolva para mim essa atividade, https://github.com/Matheus04810 é meu git, 6325135 é meu Ra, meu nome completo Matheus Borali" (com o enunciado, os dados e os arquivos de convenções anexados)
- **Resumo da resposta:** a IA gerou o código dos estágios, os testes, o Terraform, o job de ETL, os scripts de nuvem e os documentos, e calculou estatísticas do dataset em escala com um script de apoio.
- **O que aproveitei:** **[PREENCHER]**
- **O que descartei e por quê:** **[PREENCHER]**
- **Como validei:** a IA rodou os testes que não dependem de Spark (`pytest`: 19 passaram, 1 módulo foi pulado) e conferiu os tamanhos do dataset com a amostra. Os estágios `stream`, `rdd`, `sql` e `pipeline`, o job do Glue, o `Dockerfile` e o Terraform **não foram executados pela IA** (o ambiente dela não tinha PySpark, Docker nem Terraform). **[PREENCHER]** com as suas execuções: `docker build`, `pytest`, `./run.sh ...` e `rodar_job_local.sh` no container, e `terraform fmt/validate/plan`.
- **Registro da conversa:** **[PREENCHER]** (exportação em `docs/ia/`).

## Limites conhecidos do trabalho gerado

- Números de custo usam premissas explícitas (vazão do Glue de 30 GB/DPU-h e preço do S3 não confirmado) e dependem das suas medições no Lab.
- As evidências da AWS, as medições do Athena e a execução no Learner Lab não existem ainda e não foram simuladas.
- A IA não pôde confirmar o comportamento exato dos estágios Spark com as versões fixadas.

## Reflexão

**[PREENCHER por você]:** onde a IA ajudou, onde errou (por exemplo, o ambiente sem Spark impediu testes) e o que você aprendeu. O professor pode pedir que você explique e
modifique ao vivo qualquer trecho; leia o código de cada estágio antes disso.
