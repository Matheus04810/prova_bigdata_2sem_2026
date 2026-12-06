Vou montar o repositório da prova (estágios, run.sh, Dockerfile, Terraform, job Glue e documentação) a partir dos arquivos que você anexou. Começo vendo o que o ambiente tem instalado.

Andamento: o repositório está montado, com o planejamento já commitado e os estágios em Python puro escritos (wordcount, nosql, nlp, dw, viz, ml). Agora escrevo os estágios Spark, a API, o run.sh e o Dockerfile. Depois vêm os testes, o Terraform, o job do Glue e a documentação. Este ambiente não tem PySpark nem acesso à rede, então os estágios Spark não podem ser executados aqui. Vou deixar isso explícito na entrega.

Estágios e API prontos e commitados. As partes que rodam aqui passaram nos testes: 18 passaram e 1 foi pulado porque exige Spark. Agora escrevo o Terraform e o job do Glue (Parte B). Em seguida vêm os gráficos e os documentos (Parte C).

Parte B (Terraform, job do Glue, scripts de execução local e de AWS) escrita. Agora calculo as estatísticas do dataset em escala (5 milhões de eventos) para embasar os documentos com números reais. Depois escrevo os documentos da Parte C.

Diagrama de arquitetura renderizado e aceitável. A contagem em escala (5M eventos) está rodando em segundo plano. Agora escrevo os documentos: REGRAS_SILVER, modelo dimensional (com DDL testado em SQLite), API, DECISOES e gráficos. Depois fundamentos, análise e nuvem, quando as estatísticas terminarem.

AGENTS.md
CLAUDE.md
products.json
titles.txt
DECISOES.md
README.md
GEMINI.md
requirements.txt
events.jsonl
reviews.jsonl
gerar_dados.py
README.md
events.parquet
features.parquet
products.parquet

resolva para mim essa atividade, https://github.com/Matheus04810 é meu git, 6325135 é meu Ra, meu nome completo Matheus Borali

Quase no fim: faltam o relatório de uso de IA, a seção de revisão do planejamento, o arquivo de entrega e o pacote final para você baixar.

Montei o repositório da prova inteiro, mas parte dele nunca foi executada. Isso vale para quatro estágios Spark, o Dockerfile, o Terraform e o job do Glue. Este ambiente não tinha PySpark, Docker, Terraform nem rede, então só os testes que não precisam de Spark rodaram (19 passaram, 1 módulo foi pulado). Esses testes cobrem wordcount, nosql, nlp, dw, viz, ml, a API e o SQL do modelo dimensional.

O que está pronto

Estágios: os 11, com run.sh e Dockerfile (Python 3.10, JDK 17, requirements.txt). Fiz a soma em centavos no rdd para evitar erro de ponto flutuante.
Terraform e job: provider 5.31.0, bucket criado pela AWS CLI (porque aws_s3_bucket é bloqueado) e removido no destroy. O job do Glue tem as camadas raw, silver e gold, com quarentena. Os scripts de execução local e de AWS estão em aws-lab/scripts/.
Documentos: todos os documentos da Parte C, com os números de escala calculados com o gerador oficial (por exemplo, events.jsonl com 653.947.457 B, 5 blocos HDFS). Também há o diagrama de arquitetura e os 2 gráficos.
Achado da análise: em escala a árvore de decisão acerta 0,8112, abaixo dos 0,9000 de um classificador que sempre prevê "não comprou".

O que ainda é seu

Rodar docker build e pytest no container. Os estágios stream, rdd, sql e pipeline só terão sido testados depois disso.
Rodar ./aws-lab/scripts/rodar_job_local.sh no container, depois terraform fmt -check, validate e plan.
Executar no Learner Lab e produzir os 6 prints de evidência, mais os bytes escaneados e tempos do Athena. Os campos [PREENCHER] em nuvem.md esperam esses números e eu não inventei nenhum.
No custo de 1 TB, a vazão do Glue (30 GB por DPU-hora) é uma premissa minha, e o preço do S3 (US$ 0,023/GB-mês) não consegui confirmar. Troque pela sua medição e confira o preço.
Completar docs/USO_DE_IA.md (marcado com [PREENCHER]) e exportar a conversa para docs/ia/. O enunciado trata relatório incompleto como omissão, e o professor pode pedir que você explique e altere o código ao vivo, então leia cada estágio antes.

Como entregar

Código: no seu fork, aplique os patches com git am patches/*.patch. Os 10 commits levam Co-Authored-By: Claude, e o autor está como Matheus Borali com um e-mail genérico que você deve ajustar. Eles saem todos do mesmo dia, então o histórico não mostra a evolução ao longo de semanas.
PR: 6325135.md é o modelo de entrega/6325135.md. Preencha o nome do fork e o hash do último commit, e abra a PR com só esse arquivo, como manda entrega/README.md.
Fork: AGENTS.md, CLAUDE.md, GEMINI.md, README.md, gerar_dados.py e data/amostra/ ficaram intactos. Mantenha o fork público.

Arquivos entregues:

prova-bigdata.tar.gz
patches.tar.gz
6325135.md

Fontes de preço consultadas em 05/12/2026: AWS Glue e Amazon Athena.

Prova bigdata.tar
GZ
Patches.tar
GZ
6325135
Documento
·MD

certo, agora me fale o passo a passo que eu devo fazer a partir de agora, ai vou fazendo e você vai me falando o que fazer depois

Segue o plano completo. Você começa pela Etapa 1 e me manda o resultado de cada comando. Se algo falhar, cole a mensagem de erro inteira.

Plano
Fork, clone e aplicar os patches.
Construir o Docker e rodar os testes.
Rodar os 11 estágios na amostra e o job do Glue localmente.
Validar o Terraform (fmt, validate).
Corrigir o que falhar e commitar.
Executar no Learner Lab (apply, dados, job, crawler, Athena, destroy) e tirar os 6 prints.
Preencher os [PREENCHER] (nuvem.md, USO_DE_IA.md) e exportar a conversa para docs/ia/.
Dar push e abrir a PR com só entrega/6325135.md.
Etapa 1: fork, clone e patches (no WSL)
No GitHub, faça Fork do repositório da prova, deixe o fork público e copie a URL dele.
No WSL, baixe os dois arquivos que te enviei (patches.tar.gz e prova-bigdata.tar.gz) para uma pasta do Linux, como ~/. Evite /mnt/c/..., porque o Docker fica bem mais lento lá.
Rode os comandos abaixo, trocando <URL_DO_SEU_FORK> e <PASTA_DO_FORK>:
bash
cd ~
git clone <URL_DO_SEU_FORK>
cd <PASTA_DO_FORK>
git config user.name "Matheus Borali"
git config user.email "<seu e-mail do GitHub ou o noreply>"
tar xzf ~/patches.tar.gz -C /tmp
git am /tmp/patches/*.patch
git log --oneline | head -12
ls

Me mande: a saída do git log --oneline | head -12 e do ls. O git am deve criar 10 commits novos em cima do histórico do professor.

Se o git am reclamar de conflito, rode git am --abort e me avise. Nesse caso, copiamos os arquivos do prova-bigdata.tar.gz direto, sem usar os patches.

Quando isso estiver certo, passamos para o Docker (Etapa 2). Antes disso, rode docker --version e me diga se o Docker funciona no seu WSL.

como acesso a wsl

Abra o WSL de um destes jeitos no Windows:

Menu Iniciar: digite Ubuntu e abra o app Ubuntu. Vai abrir um terminal já dentro do WSL, e o prompt deve ficar parecido com matheus@NOME-DO-PC:~$.
Terminal do Windows ou PowerShell: digite wsl e tecle Enter.
VS Code: com a extensão "WSL" instalada, abra um terminal integrado e escolha Ubuntu (WSL) na lista de perfis.

Para confirmar que está no Linux, rode:

bash
pwd

Deve aparecer algo como /home/matheus. Se aparecer C:\... ou /mnt/c/..., rode cd ~ para ir para a pasta do Linux.

Se o Ubuntu não abrir ou o comando wsl não for reconhecido, me diga a mensagem que aparece.

Já com o WSL aberto, rode também este comando, para eu saber se o Docker está disponível na Etapa 2:

bash
docker --version

Depois faça os passos da Etapa 1: fork, clone e git am.

Você já está dentro do WSL. O prompt matheus@DESKTOP-PGLBH7N:~$ é do Ubuntu, e o comando wsl só existe no Windows. Não instale nada com sudo apt install wsl.

Siga direto para os comandos da Etapa 1, neste mesmo terminal. Primeiro confirme onde você está e se o Docker existe:

bash
pwd
docker --version
git --version

Me mande a saída dos três. Eu espero algo como /home/matheus no pwd.

Depois disso:

Faça o fork no GitHub e copie a URL dele.
Coloque patches.tar.gz e prova-bigdata.tar.gz na sua pasta do Linux (/home/matheus). Se baixou pelo navegador do Windows, eles estão em /mnt/c/Users/<seu-usuario-windows>/Downloads/. Copie com:
bash
cp /mnt/c/Users/<seu-usuario-windows>/Downloads/patches.tar.gz ~/
cp /mnt/c/Users/<seu-usuario-windows>/Downloads/prova-bigdata.tar.gz ~/
ls ~

Se não souber o nome do seu usuário do Windows, rode ls /mnt/c/Users e me mostre o resultado.

O pwd deu /home/matheus, então você está na pasta certa. O Docker ainda não está disponível no WSL. A mensagem diz que falta ativar a integração do Docker Desktop com o WSL.

Ativar o Docker no WSL
Veja se o Docker Desktop está instalado no Windows (procure "Docker Desktop" no Menu Iniciar).
Se não estiver: baixe e instale em docker.com (Docker Desktop for Windows), reinicie o computador se ele pedir e abra o Docker Desktop. Espere ele indicar que está rodando (ícone da baleia no canto da tela).
Com o Docker Desktop aberto, vá em Settings (engrenagem) → Resources → WSL Integration.
Ligue Enable integration with my default WSL distro e ligue também a chave de Ubuntu.
Clique em Apply & restart.
Feche o terminal Ubuntu e abra de novo, e rode:
bash
docker --version
docker run --rm hello-world

Me mande a saída dos dois comandos. Se algum passo não aparecer do jeito descrito, me diga qual tela você vê.

Enquanto isso, a Etapa 1 não precisa do Docker

Rode estes comandos e me mande a saída:

bash
git --version
ls /mnt/c/Users

Depois faça o fork no GitHub e me diga quando terminar, com a URL do seu fork. Aí seguimos com o clone e os patches.

ele esta assim,

O Docker Desktop está bom. O rodapé mostra "Engine running", e a mensagem "The Compose app is no longer running" é só de uma tela interna, que você pode ignorar. Falta ligar a integração com o Ubuntu.

Clique na engrenagem (Settings), no canto superior direito.
Vá em Resources → WSL Integration.
Ligue Enable integration with my default WSL distro e ligue também a chave do Ubuntu.
Clique em Apply & restart e espere o motor voltar a "Engine running".
Feche o terminal Ubuntu, abra de novo e rode:
bash
docker --version
docker run --rm hello-world

Me mande a saída dos dois. Se a opção WSL Integration não aparecer em Resources, me diga o que aparece no menu.

Ainda não deu: essa saída é a mesma de antes, então a integração não foi ativada, ou o terminal não foi reaberto depois. Vamos conferir em duas partes.

1. No Docker Desktop, abra Settings (engrenagem) → Resources → WSL Integration e me diga o que aparece.

Se existir a chave Ubuntu, ligue e clique em Apply & restart.
Se a lista estiver vazia ou a aba não existir, o Docker pode estar usando outro backend. Nesse caso vá em Settings → General e confirme que Use the WSL 2 based engine está marcado.

2. No PowerShell do Windows (não no Ubuntu), rode e me mande a saída:

powershell
wsl -l -v

Isso mostra se o Ubuntu roda na versão 2 e se existe a distro docker-desktop. Depois feche o terminal Ubuntu, abra de novo e repita docker --version.

Se a integração continuar problemática, a Etapa 2 pode rodar o Docker pelo PowerShell do Windows em vez do WSL. Antes de decidir, quero ver a saída do wsl -l -v.

faletou marcar ubunto, acho qeu agora vai

Ótimo. Depois do Apply & restart, espere o Docker Desktop voltar a "Engine running". Então feche o terminal Ubuntu, abra de novo e rode:

bash
docker --version
docker run --rm hello-world

Me mande a saída dos dois. O hello-world deve terminar com a frase "Hello from Docker!".

Enquanto isso, faça o fork no GitHub e me passe a URL dele.

O Docker está funcionando no WSL (saiu o "Hello from Docker!"). Agora a Etapa 1.

Etapa 1: fork, clone e patches
No GitHub, faça Fork do repositório da prova e deixe o fork público. Copie a URL do seu fork.
Traga os dois arquivos que te enviei para o WSL. Rode, e se a pasta não for Downloads, me diga:
bash
ls /mnt/c/Users

Depois, trocando <usuario-windows> pelo nome que aparecer:

bash
cp /mnt/c/Users/<usuario-windows>/Downloads/patches.tar.gz ~/
cp /mnt/c/Users/<usuario-windows>/Downloads/prova-bigdata.tar.gz ~/
ls ~
Clone o seu fork, configure o Git e aplique os patches:
bash
cd ~
git clone <URL_DO_SEU_FORK>
cd <PASTA_DO_FORK>
git config user.name "Matheus Borali"
git config user.email "<seu e-mail do GitHub>"
tar xzf ~/patches.tar.gz -C /tmp
git am /tmp/patches/*.patch
git log --oneline | head -12
ls

Me mande: a saída do ls /mnt/c/Users, e depois a do git log --oneline | head -12 e a do ls. O git am deve criar 10 commits novos.

Se o git am reclamar de conflito, rode git am --abort e me avise.

Seu usuário do Windows é Matheus. O erro foi porque o comando continha <usuario-windows> literal. Rode assim:

bash
ls /mnt/c/Users/Matheus/Downloads | grep -i -E "patches|prova-bigdata|6325135"

Se os arquivos aparecerem, copie:

bash
cp /mnt/c/Users/Matheus/Downloads/patches.tar.gz ~/
cp /mnt/c/Users/Matheus/Downloads/prova-bigdata.tar.gz ~/
ls ~

Me mande a saída dos dois comandos. Se o primeiro não listar nada, os arquivos podem ter vindo com outro nome (por exemplo patches (1).tar.gz) ou ficado em outra pasta. Nesse caso rode ls /mnt/c/Users/Matheus/Downloads e me mostre o resultado.

Depois, quando tiver feito o fork, me mande a URL dele para o clone.

Os arquivos patches.tar.gz e prova-bigdata.tar.gz não estão em Downloads. A listagem só achou um arquivo com "6325135" no nome, que não é nenhum dos meus. Eles precisam ser baixados primeiro.

Baixar os arquivos

Na conversa onde te enviei os arquivos, baixe pelos cartões:

prova-bigdata.tar.gz
patches.tar.gz

Depois rode e me diga o resultado:

bash
ls /mnt/c/Users/Matheus/Downloads | grep -i tar

Se aparecerem os dois, copie:

bash
cp /mnt/c/Users/Matheus/Downloads/patches.tar.gz ~/
cp /mnt/c/Users/Matheus/Downloads/prova-bigdata.tar.gz ~/
ls ~

Se os nomes vierem diferentes, como patches (1).tar.gz, me mostre a saída do grep que eu ajusto o comando.

Se não conseguir baixar pelos cartões, me avise. Nesse caso eu monto outro jeito de você receber o código, por exemplo subindo tudo para um repositório seu no GitHub.

baixei, está em dowloads

Rode no WSL e me mande a saída:

bash
ls /mnt/c/Users/Matheus/Downloads | grep -i tar

Se aparecerem patches.tar.gz e prova-bigdata.tar.gz, copie:

bash
cp /mnt/c/Users/Matheus/Downloads/patches.tar.gz ~/
cp /mnt/c/Users/Matheus/Downloads/prova-bigdata.tar.gz ~/
ls ~

Se os nomes vierem com outro formato, como patches (1).tar.gz, me mostre o resultado do grep. Eu ajusto o comando de cópia.

Quando os arquivos estiverem em ~, falta só a URL do seu fork para o clone. Se ainda não fez o fork, faça agora no GitHub e deixe público.

Os dois arquivos já estão em ~ (patches.tar.gz e prova-bigdata.tar.gz). Falta só o fork.

Fork e clone
No GitHub, abra o repositório da prova do professor, clique em Fork, crie na sua conta (Matheus04810) e deixe público.
Copie a URL do seu fork (botão verde Code → HTTPS). Ela tem o formato https://github.com/Matheus04810/<nome>.git.
No WSL, rode, trocando <URL_DO_SEU_FORK>:
bash
cd ~
git clone <URL_DO_SEU_FORK>
ls ~

O ls ~ vai mostrar a pasta nova do clone. Entre nela (cd <nome-da-pasta>) e rode:

bash
git config user.name "Matheus Borali"
git config user.email "<seu e-mail do GitHub>"
tar xzf ~/patches.tar.gz -C /tmp
git am /tmp/patches/*.patch
git log --oneline | head -12
ls

Me mande: o nome da pasta do clone, a saída do git log --oneline | head -12 e a do ls.

Se o git clone pedir usuário e senha, o GitHub não aceita mais a senha da conta nesse passo. Me avise que eu explico como usar um token (PAT) ou o gh auth login.

https://github.com/Matheus04810/prova_bigdata_2sem_2026.git esse é o URL

Rode no WSL:

bash
cd ~
git clone https://github.com/Matheus04810/prova_bigdata_2sem_2026.git
cd prova_bigdata_2sem_2026
git config user.name "Matheus Borali"
git config user.email "<seu e-mail do GitHub>"
tar xzf ~/patches.tar.gz -C /tmp
git am /tmp/patches/*.patch
git log --oneline | head -12
ls

Troque <seu e-mail do GitHub> pelo e-mail da sua conta (ou o endereço noreply do GitHub, em Settings → Emails).

Me mande a saída do git log --oneline | head -12 e a do ls. Devem aparecer 10 commits novos em cima do histórico do professor.

Se o clone pedir usuário e senha, ou o git am reclamar de conflito, pare e me mande a mensagem. Se for conflito, rode git am --abort antes.

O conflito é só porque o repositório do professor já tem um .gitignore, e o meu patch tenta criar outro. Não é grave. Também vi que o e-mail ficou com os sinais < e > dentro. Vamos corrigir os dois.

bash
git am --abort
git config user.email "matheusborali2@icloud.com"
cat .gitignore
echo ----
ls -a . aws-lab
echo ----
cat aws-lab/.gitignore

Me mande a saída inteira. Com o conteúdo desses arquivos eu te passo o jeito de juntar o .gitignore do professor com o meu e continuar os patches.

Um aviso: o e-mail que aparece nos commits fica público no GitHub. Se você não quer isso, use o endereço noreply da sua conta (Settings → Emails). Se for manter o do iCloud, tudo bem, é só estar ciente.

Os .gitignore do professor já cobrem Terraform, credenciais e Python, então vamos manter os dois como estão. Pedimos ao git am para ignorar os .gitignore dos meus patches.

bash
git am --abort 2>/dev/null
git status --short | head
git am --exclude=.gitignore --exclude=aws-lab/.gitignore /tmp/patches/*.patch
git log --oneline | head -12
ls

Depois, acrescente ao .gitignore da raiz as poucas linhas que o meu projeto precisa, e confira se o dataset em escala está ignorado:

bash
printf '\n# --- Projeto ---\n.pytest_cache/\n.hypothesis/\nsaida/\naws-lab/data/\n' >> .gitignore
git add .gitignore
git commit -m "Ignora artefatos de teste e dados locais"
git status --short

Me mande a saída do git log --oneline | head -12, a do ls e a do git status --short. Esperado: 10 commits novos mais esse último, e o git status vazio.

Se o git am voltar a dar erro, cole a mensagem inteira e rode git am --abort.

Os 10 patches foram aplicados e o histórico está certo, com o commit do professor na base. A tela cortou a saída do printf/git commit e do git status, então rode só isto para fechar:

bash
printf '\n# --- Projeto ---\n.pytest_cache/\n.hypothesis/\nsaida/\naws-lab/data/\n' >> .gitignore
git add .gitignore
git commit -m "Ignora artefatos de teste e dados locais"
git status --short
git log --oneline | head -3

Depois comece a Etapa 2 (Docker). Construa a imagem, o que pode demorar alguns minutos na primeira vez:

bash
docker build -t mercadofacil .

Me mande: a saída do git status --short e do git log --oneline | head -3. Para o docker build, mande as últimas ~15 linhas, ou o erro inteiro se falhar.

Se o build falhar em ln -s /usr/lib/jvm/java-17-openjdk-*, ou no apt-get ou pip, esse é exatamente o ponto que eu não consegui testar. Cole o erro e eu corrijo o Dockerfile.

Esse é o erro que eu não podia ter testado. A imagem python:3.10-slim agora é baseada no Debian trixie, que não tem mais o JDK 17. A correção é fixar a base no Debian bookworm, que ainda tem o JDK 17.

bash
sed -i 's|^FROM python:3.10-slim$|FROM python:3.10-slim-bookworm|' Dockerfile
head -3 Dockerfile
docker build -t mercadofacil .

O head -3 deve mostrar FROM python:3.10-slim-bookworm. O build vai demorar alguns minutos, porque instala o JDK e baixa o pyspark.

Me mande as últimas ~15 linhas do build, ou o erro inteiro se falhar.

Se o build passar, registre a mudança:

bash
git add Dockerfile
git commit -m "Fixa imagem base em Debian bookworm para ter o JDK 17"

Também vou ajustar o docs/DECISOES.md para citar essa escolha depois que o build der certo.

O build passou. Agora commite a correção do Dockerfile (se ainda não fez) e rode os testes dentro do container:

bash
git add Dockerfile
git commit -m "Fixa imagem base em Debian bookworm para ter o JDK 17"
docker run --rm -v "$PWD":/app -w /app mercadofacil python -m pytest -q tests 2>&1 | tail -30

Este é o primeiro teste real dos estágios Spark (stream, rdd, sql, pipeline), então pode levar 1 a 3 minutos. Se o commit disser que não há nada a commitar, ignore.

Me mande a saída completa do pytest, que são as últimas 30 linhas. Se algum teste falhar, cole o trecho do erro inteiro. É esse trecho que eu uso para corrigir o código.

ele está assim

Está normal: o comando está rodando. Como a saída passa por | tail -30, nada aparece até o fim. Os testes de Spark demoram porque cada um sobe a JVM, então espere 1 a 3 minutos, sem apertar nada.

Quando o prompt matheus@...$ voltar, me mande o que apareceu. A última linha deve ser algo como N passed ou N failed.

Se passar de uns 5 minutos sem retorno, aperte Ctrl+C e me avise.

Resultado: 21 testes passaram e 2 falharam (test_rdd e test_pipeline). stream e sql passaram, o que é uma boa notícia para os estágios Spark. A falha está no rdd (o pipeline usa o rdd), com erro dentro do worker Python do Spark.

Minha hipótese: o worker do Spark executa as funções do RDD e precisa conseguir importar o pacote mercadofacil. Pelo run.sh isso funciona, porque ele exporta PYTHONPATH. Nos testes só o processo principal enxerga o src. Vou fazer o get_spark garantir isso, o que também deixa o código mais robusto.

bash
python3 - <<'E'
import pathlib
p = pathlib.Path("src/mercadofacil/comum.py")
s = p.read_text()
s = s.replace('''    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
''', '''    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    # Os workers Python do Spark precisam importar este pacote (funções dos RDDs).
    src = str(Path(__file__).resolve().parents[1])
    atual = os.environ.get("PYTHONPATH", "")
    if src not in atual.split(os.pathsep):
        os.environ["PYTHONPATH"] = src + (os.pathsep + atual if atual else "")
''', 1)
p.write_text(s)
E
git diff --stat
docker run --rm -v "$PWD":/app -w /app mercadofacil python -m pytest -q tests 2>&1 | tail -8

O git diff --stat deve mostrar 1 arquivo alterado. Me mande as últimas 8 linhas do pytest.

Se ainda falhar, rode isto e me mande o trecho que contém Traceback e ModuleNotFoundError (ou o erro Python que aparecer):

bash
docker run --rm -v "$PWD":/app -w /app mercadofacil python -m pytest -q tests/test_spark.py -k rdd 2>&1 | grep -B2 -A12 -i "traceback" | head -50

o que eu façom ,ão entendi

Vou simplificar. São só dois passos, e você copia e cola cada um no terminal do WSL, dentro da pasta ~/prova_bigdata_2sem_2026.

Passo 1: aplicar a correção

Copie tudo de uma vez (do python3 até o E final) e cole:

bash
python3 - <<'E'
import pathlib
p = pathlib.Path("src/mercadofacil/comum.py")
s = p.read_text()
s = s.replace('''    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
''', '''    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    # Os workers Python do Spark precisam importar este pacote (funções dos RDDs).
    src = str(Path(__file__).resolve().parents[1])
    atual = os.environ.get("PYTHONPATH", "")
    if src not in atual.split(os.pathsep):
        os.environ["PYTHONPATH"] = src + (os.pathsep + atual if atual else "")
''', 1)
p.write_text(s)
E
git diff --stat

Depois do colar, deve aparecer algo como src/mercadofacil/comum.py | 5 +++++.

Passo 2: rodar os testes de novo
bash
docker run --rm -v "$PWD":/app -w /app mercadofacil python -m pytest -q tests 2>&1 | tail -8

Espere o prompt voltar (cerca de 30 segundos).

Me mande a saída do git diff --stat e as últimas linhas do pytest. Se travar em algum ponto, me diga em qual passo e o que aparece na tela.

Os 23 testes passaram, incluindo stream, rdd, sql e pipeline no Spark real.

Passo 1: commitar a correção
bash
git add src/mercadofacil/comum.py
git commit -m "Garante PYTHONPATH nos workers do Spark"
Passo 2: testar o job de ETL local (Parte B)

Esse é o teste do job do Glue (silver, gold e quarentena), que também nunca rodei. Demora alguns minutos:

bash
docker run --rm -v "$PWD":/app -w /app mercadofacil ./aws-lab/scripts/rodar_job_local.sh 20000 2>&1 | tail -25

Me mande a saída. Os sinais de sucesso são duas linhas OK: silver, gold e quarentena conferem com a referência., uma depois do raw limpo e outra depois do raw com defeitos.

Se falhar, cole o erro inteiro, ou o trecho a partir de Traceback ou FALHOU.

Achei um erro meu na Parte B. Com dados limpos nada vai para a quarentena, então o Spark não grava nenhum arquivo nessa pasta. Depois o job tenta ler a pasta de volta e não consegue inferir o esquema. A correção é ler a quarentena com o esquema declarado. No script de conferência também trato a pasta vazia e ajusto a contagem por grupo.

Copie tudo de uma vez e cole:

bash
python3 - <<'E'
import pathlib
p = pathlib.Path("aws-lab/job/etl_glue.py")
s = p.read_text()
velho = "    q = spark.read.parquet(quarentena)\n"
novo = '''    esquema_q = StructType(
        [StructField("motivo", StringType()), StructField("registro", StringType()), StructField("origem", StringType())]
    )
    q = spark.read.schema(esquema_q).parquet(quarentena)  # pasta pode estar vazia (raw sem defeitos)
'''
assert velho in s
p.write_text(s.replace(velho, novo, 1))

c = pathlib.Path("aws-lab/scripts/conferir_local.py")
t = c.read_text()
velho1 = '    q = pd.read_parquet(a.saida / "quarentena")\n'
novo1 = '''    try:
        q = pd.read_parquet(a.saida / "quarentena")
    except Exception:  # pasta sem arquivos: nada foi rejeitado
        q = pd.DataFrame({"origem": [], "motivo": []})
'''
velho2 = 'q.groupby(["origem", "motivo"]).size()'
novo2 = 'q.groupby(["origem", "motivo"], observed=True).size()'
assert velho1 in t and velho2 in t
c.write_text(t.replace(velho1, novo1, 1).replace(velho2, novo2, 1))
E
git diff --stat
docker run --rm -v "$PWD":/app -w /app mercadofacil ./aws-lab/scripts/rodar_job_local.sh 20000 2>&1 | tail -20

O git diff --stat deve mostrar 2 arquivos alterados. Se aparecer AssertionError, me avise e não siga.

Me mande a saída do final. Sucesso são duas linhas OK: silver, gold e quarentena conferem com a referência.

Conferindo a leitura do arquivo Parquet vazio.

O job rodou bem: events_silver 20000, products_silver 1000, reviews_silver 5000 e quarentena 0. Esses são os números certos para dados limpos. O erro é só no meu script de conferência. Quando a quarentena está vazia, o Spark grava um arquivo Parquet sem a coluna origem, e o pandas lê esse arquivo sem erro. Falta tratar esse caso.

bash
python3 - <<'E'
import pathlib
c = pathlib.Path("aws-lab/scripts/conferir_local.py")
t = c.read_text()
velho = '''        q = pd.DataFrame({"origem": [], "motivo": []})
'''
novo = '''        q = pd.DataFrame({"origem": [], "motivo": []})
    if "origem" not in q.columns:  # arquivo vazio, sem a coluna de partição
        q = pd.DataFrame({"origem": [], "motivo": []})
'''
assert velho in t
c.write_text(t.replace(velho, novo, 1))
E
docker run --rm -v "$PWD":/app -w /app mercadofacil ./aws-lab/scripts/rodar_job_local.sh 20000 2>&1 | tail -12

Me mande a saída. Sucesso são duas linhas OK: silver, gold e quarentena conferem com a referência. O segundo bloco, com defeitos injetados, também precisa dar OK. Ele ainda não rodou.

Os dois blocos passaram. Com dados limpos a quarentena ficou vazia. Com os 14 defeitos injetados, os 14 foram para a quarentena, cada um com o motivo esperado. Silver e gold bateram com a referência em Python puro. Isso cobre o critério "job executado localmente com resultado coerente".

Passo 1: commitar as correções
bash
git add aws-lab
git commit -m "Corrige leitura da quarentena vazia no job e na conferencia"
git status --short

O git status --short deve sair vazio, porque o aws-lab/data é ignorado.

Passo 2: rodar os estágios pelo run.sh, como a correção fará

Isto testa o run.sh de ponta a ponta, em um diretório temporário, sem tocar no repositório:

bash
docker run --rm -v "$PWD":/app -w /app mercadofacil bash -c '
set -e
S=/tmp/saida; mkdir -p $S; A=data/amostra
./run.sh wordcount --input $A/titles.txt --output $S/wordcount.csv
./run.sh stream --input $A/events.jsonl --output $S/event_counts.csv
./run.sh nosql --input $A/products.json --output $S/catalog_query.json
./run.sh rdd --input $A/events.jsonl --output $S/revenue_by_user.csv
./run.sh sql --input $A --output $S/revenue_by_category.csv
./run.sh ml --input $A/features.parquet --output $S/ml_metrics.json
./run.sh nlp --input $A/reviews.jsonl --output $S/sentiment.csv
./run.sh dw --input $S/revenue_by_category.csv --output $S/top_categories.csv
./run.sh viz --input $S/top_categories.csv --output $S/dashboard_dataset.csv
./run.sh pipeline --input $A --output $S/pipeline_summary.json
echo "--- códigos de saída OK ---"
cat $S/revenue_by_category.csv $S/top_categories.csv $S/dashboard_dataset.csv $S/ml_metrics.json $S/pipeline_summary.json
' 2>&1 | grep -v -E "WARN|setLogLevel|Setting default"

Me mande a saída inteira. O que espero ver: a linha --- códigos de saída OK ---, livros com 885.52 em primeiro lugar, e um pipeline_summary.json com top_category igual a livros.

Se algum estágio falhar, o set -e para ali, então me mande o erro.

ta certo?

Ainda não está certo: o terminal mostra o prompt >, que significa que o bash ficou esperando você fechar o comando. Faltou colar a última linha:

' 2>&1 | grep -v -E "WARN|setLogLevel|Setting default"

Cole só essa linha agora e tecle Enter. O comando deve começar a rodar.

Se preferir recomeçar, aperte Ctrl+C para sair do > e cole o bloco inteiro de novo, até a linha final que termina com "WARN|setLogLevel|Setting default".

Quando terminar, me mande a saída inteira. Procure a linha --- códigos de saída OK ---.

Tudo bate com os valores que calculei de forma independente: livros em primeiro lugar, 6 usuários com compra, contagem de eventos 14/6/40, acurácia 0,9444 e sentimento 10/3/2. Os 11 estágios (menos a api, que já passou nos testes) rodam pelo run.sh dentro do container. A Parte A está validada.

Etapa 4: validar o Terraform

Você não precisa instalar o Terraform: use a imagem oficial dele pelo Docker. O init baixa os providers e precisa de internet.

bash
git add -A && git commit -m "Atualiza correcoes" 2>/dev/null; git status --short
cd aws-lab/infra
docker run --rm -v "$PWD":/w -w /w hashicorp/terraform:1.9 fmt -check -diff
echo "fmt exit=$?"
docker run --rm -v "$PWD":/w -w /w hashicorp/terraform:1.9 init -backend=false
docker run --rm -v "$PWD":/w -w /w hashicorp/terraform:1.9 validate
cd ../..

Me mande a saída inteira. Sucesso é fmt exit=0 (sem diferenças listadas) e Success! The configuration is valid.

Se o fmt mostrar diferenças, não corrija na mão: me mande o trecho e eu te passo o comando de ajuste. O init cria uma pasta .terraform e um arquivo .terraform.lock.hcl. Os dois já estão no .gitignore do professor, mas me diga se o git status mostrar algum deles.

Esse erro não é do Terraform. Foi o jeito que montei o Docker: ele só enxergou a pasta infra, e o main.tf lê ../job/etl_glue.py. Monte a pasta aws-lab inteira, trabalhando dentro de infra:

bash
cd ~/prova_bigdata_2sem_2026/aws-lab
docker run --rm -v "$PWD":/w -w /w/infra hashicorp/terraform:1.9 fmt -check -diff
echo "fmt exit=$?"
docker run --rm -v "$PWD":/w -w /w/infra hashicorp/terraform:1.9 validate
cd ..

Me mande a saída. Sucesso é fmt exit=0 e Success! The configuration is valid. O init anterior funcionou (hashicorp/aws v5.31.0 instalado), então não precisa repeti-lo.

Se o fmt listar diferenças, cole o trecho que eu te passo o ajuste.

terraform fmt -check saiu com fmt exit=0 e o validate deu "Success! The configuration is valid." Falta só o plan, que exige credenciais da AWS e entra na Etapa 6, no Learner Lab.

A Parte A e a base da Parte B estão validadas por você, rodando de verdade. A Parte B "sem AWS" ficou assim:

fmt: ok.
validate: ok.
Job local com limpo e sujo: ok.
Fechar esta etapa: commit e push
bash
git status --short
git add -A
git commit -m "Valida terraform e job local" 2>/dev/null
git push origin master

O git push vai pedir login no GitHub. Se pedir usuário e senha, a senha da conta não funciona: me avise que eu te guio para o gh auth login ou um token (PAT). Depois do push, abra https://github.com/Matheus04810/prova_bigdata_2sem_2026 no navegador e confira que os 11 commits novos aparecem.

Faça também este ajuste, que anotei: o .terraform.lock.hcl gerado pelo init pode aparecer como arquivo novo, mas está no .gitignore do professor. Me diga se o git status --short mostrar algo estranho.

Próxima grande etapa: Learner Lab

Esta é a parte que só você pode fazer, e ela tem custo de tempo (a sessão dura ~4 h). Antes de começar, preciso saber:

Você já tem acesso ao AWS Academy Learner Lab da disciplina? Consegue abrir o Lab e clicar em Start Lab?
Você tem a AWS CLI e o Terraform instalados no WSL, ou prefere rodar também pelo Docker? (A CLI do Windows não serve: os scripts rodam no WSL.)

Responda as duas perguntas e me mande a saída do push. Depois te dou o passo a passo do Lab, com a ordem exata e o que registrar em cada print.

O Git está pedindo login para fazer o push. A senha da sua conta do GitHub não funciona aqui: você precisa de um token de acesso (PAT).

Criar o token
No navegador, abra https://github.com/settings/tokens → Generate new token → Generate new token (classic).
Em Note, escreva prova-bigdata. Em Expiration, escolha 7 days.
Marque só a caixa repo.
Clique em Generate token e copie o token (começa com ghp_). Ele só aparece uma vez.
Usar no terminal

No terminal, onde está Username for 'https://github.com'::

Digite Matheus04810 e tecle Enter.
Em Password, cole o token (nada aparece na tela enquanto você cola, é normal) e tecle Enter.

Para o Git lembrar do token por 2 horas, e você não precisar colar de novo, rode depois do push:

bash
git config --global credential.helper 'cache --timeout=7200'

Cuidado: o token vale como uma senha. Não cole ele no chat nem em prints, e apague-o em github.com/settings/tokens quando terminar a prova.

Me mande a saída do push. Sucesso termina com algo como master -> master. Depois responda as duas perguntas que deixei: se você tem acesso ao Learner Lab e se tem AWS CLI e Terraform no WSL.

invalid credentials quer dizer que o GitHub rejeitou o que foi colado como senha. As causas mais comuns são:

Você usou a senha da conta em vez do token.
O token foi copiado errado: faltou uma parte, ou foi colado com espaço no início ou no fim.
O token não tem a permissão repo, ou expirou.

Vamos gerar um token novo, com cuidado:

Abra https://github.com/settings/tokens → Generate new token (classic).
Em Note, escreva prova-bigdata. Em Expiration, escolha 7 days.
Marque a caixa repo (a principal, que marca as outras sozinha).
Clique em Generate token. Na tela seguinte aparece um texto verde começando com ghp_. Clique no ícone de copiar ao lado dele, sem selecionar à mão.
No WSL, rode git push origin master de novo.
Em Username, digite Matheus04810.
Em Password, cole o token com botão direito ou Ctrl+Shift+V e tecle Enter. Nada aparece na tela enquanto você cola.

Se der erro de novo, não cole o token no chat. Me diga só se ele começa com ghp_ ou com github_pat_. O segundo tipo é o token "fine-grained", e ele precisa de configuração diferente (acesso ao repositório e permissão de escrita em Contents).

O push funcionou (d4f2b32..744d853  master -> master). Seu código já está no GitHub.

Para o Git lembrar do token por 2 horas, rode agora:

bash
git config --global credential.helper 'cache --timeout=7200'

Abra https://github.com/Matheus04810/prova_bigdata_2sem_2026 no navegador e confira se aparecem as pastas src, aws-lab, docs, tests e o Dockerfile.

Próxima etapa: Learner Lab (Parte B com AWS)

Esta etapa só você pode fazer, e ela gasta tempo da sessão do Lab (cerca de 4 horas). Ainda não clique em Start Lab. Antes, responda:

Você tem acesso ao AWS Academy Learner Lab da disciplina? Consegue abrir o curso e ver o botão Start Lab?
A AWS CLI e o Terraform estão instalados no WSL? Para saber, rode:
bash
aws --version
terraform --version

Se algum não existir, tudo bem: eu te passo como instalar os dois no Ubuntu. A CLI do Windows não serve, porque os scripts rodam no WSL.

Me mande a resposta da pergunta 1 e a saída dos dois comandos. Com isso eu te passo a ordem exata do Lab, com o que fazer e o que registrar em cada print.

Os dois precisam ser instalados no Ubuntu do WSL. Faça em dois blocos, pedirá a senha do sudo (a do seu usuário Linux).

AWS CLI v2
bash
sudo apt update && sudo apt install -y unzip curl
curl -sS "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/awscliv2.zip
unzip -q -o /tmp/awscliv2.zip -d /tmp
sudo /tmp/aws/install
aws --version
Terraform
bash
curl -sS -o /tmp/tf.zip https://releases.hashicorp.com/terraform/1.9.8/terraform_1.9.8_linux_amd64.zip
sudo unzip -q -o /tmp/tf.zip -d /usr/local/bin
terraform --version

Me mande a saída dos dois --version. Esperado: algo como aws-cli/2.x e Terraform v1.9.8.

Se qualquer comando falhar, cole o erro.

Você ainda não respondeu uma pergunta, e ela decide a próxima etapa: você tem acesso ao AWS Academy Learner Lab da disciplina? Isto é, consegue abrir o curso, entrar no Lab e ver o botão Start Lab? Se não souber onde fica, me diga o que aparece quando você abre o Canvas/AWS Academy da disciplina.

Está tudo certo: o terminal pede a senha do sudo ([sudo: authenticate] Password:).

Digite a senha do seu usuário Linux, a que você criou ao configurar o Ubuntu no WSL. Ela não aparece na tela enquanto você digita, nem como asteriscos. Isso é normal. Tecle Enter.
Espere a instalação terminar e o prompt matheus@...$ voltar.
Rode os blocos seguintes, um de cada vez.

AWS CLI:

bash
curl -sS "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/awscliv2.zip
unzip -q -o /tmp/awscliv2.zip -d /tmp
sudo /tmp/aws/install
aws --version

Terraform:

bash
curl -sS -o /tmp/tf.zip https://releases.hashicorp.com/terraform/1.9.8/terraform_1.9.8_linux_amd64.zip
sudo unzip -q -o /tmp/tf.zip -d /usr/local/bin
terraform --version

Me mande a saída dos dois --version.

Se você não lembra a senha do Linux, me avise, porque dá para redefinir pelo PowerShell do Windows.

Continuo aguardando a resposta da pergunta sobre o Learner Lab: você consegue entrar no AWS Academy e ver o botão Start Lab?

eu não lembro a senha não

Sem problema, dá para redefinir pelo Windows, sem precisar da senha antiga.

Redefinir a senha do Linux
Aperte Ctrl+C no terminal Ubuntu para cancelar o pedido de senha.
Abra o PowerShell do Windows (Menu Iniciar → digite PowerShell).
Rode, sem fechar o Ubuntu:
powershell
wsl -l -v

Anote o nome exato da distro (provavelmente Ubuntu).

Entre nela como administrador (root), trocando Ubuntu se o nome for outro:
powershell
wsl -d Ubuntu -u root
O prompt vai mudar para root@...#. Rode:
bash
passwd matheus

Digite uma senha nova duas vezes (ela não aparece na tela). Use uma que você vá lembrar, e anote.

Saia com:
bash
exit
Volte ao terminal Ubuntu normal e rode de novo:
bash
sudo apt update && sudo apt install -y unzip curl

Agora a senha nova funciona.

Me mande a saída do wsl -l -v, e depois me diga se o sudo apt update passou. Se o wsl -d Ubuntu -u root falhar, cole a mensagem.

Ainda aguardo a resposta do Learner Lab: você consegue entrar no AWS Academy e ver o botão Start Lab?

Você tem acesso: esse é o curso AWS Academy Learner Lab [199874]. Atenção a uma linha da página: o orçamento é de US$ 50. O pipeline desta prova custa centavos se você fizer o terraform destroy ao fim de cada sessão. Esquecer recursos ligados é o que gasta.

Ainda não clique em Start Lab. A sessão tem uma contagem de ~4 horas que começa quando você inicia. Primeiro termine a instalação no WSL, que é o que está pendente:

Redefina a senha do Linux (passo a passo na minha mensagem anterior, pelo PowerShell com wsl -d Ubuntu -u root e passwd matheus).
Instale unzip e curl, a AWS CLI e o Terraform (comandos que te passei).
Confirme com:
bash
aws --version
terraform --version

Me mande a saída dos dois, ou me diga em qual passo você travou. Só quando os dois comandos mostrarem versão eu te guio no Lab: Start Lab, pegar as credenciais em AWS Details → Show e rodar o terraform apply.

unzip e curl foram instalados, então o sudo está funcionando. Agora instale a AWS CLI e o Terraform, um bloco de cada vez.

AWS CLI:

bash
curl -sS "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/awscliv2.zip
unzip -q -o /tmp/awscliv2.zip -d /tmp
sudo /tmp/aws/install
aws --version

Terraform:

bash
curl -sS -o /tmp/tf.zip https://releases.hashicorp.com/terraform/1.9.8/terraform_1.9.8_linux_amd64.zip
sudo unzip -q -o /tmp/tf.zip -d /usr/local/bin
terraform --version

Me mande a saída dos dois --version. Esperado: aws-cli/2.x... e Terraform v1.9.8.

Se o sudo pedir senha, use a nova. Se algum comando falhar, cole o erro.

A AWS CLI está instalada (aws-cli/2.43.3). Agora o Terraform:

bash
curl -sS -o /tmp/tf.zip https://releases.hashicorp.com/terraform/1.9.8/terraform_1.9.8_linux_amd64.zip
sudo unzip -q -o /tmp/tf.zip -d /usr/local/bin
terraform --version

Me mande a saída do terraform --version. Esperado: Terraform v1.9.8.

Quando passar, vem a etapa do Learner Lab. Antes de começar, saiba que você vai usar duas janelas ao mesmo tempo:

o navegador, com o AWS Academy (para o Start Lab e as credenciais);
o terminal do WSL (para os comandos).

Reserve cerca de 1 hora e meia seguida, porque a sessão tem tempo limitado.

O Terraform está instalado (v1.9.8). O aviso de "out of date" pode ignorar, porque a versão serve.

Etapa 6: Learner Lab, parte 1 (login e identidade)
No navegador, no curso AWS Academy Learner Lab, abra Módulos → entre no Learner Lab → clique em Start Lab. Espere a bolinha ao lado de AWS ficar verde, o que leva 1 a 3 minutos.
Clique em AWS Details → ao lado de "AWS CLI:" clique em Show. Aparece um bloco de texto começando com [default].
No WSL, abra o arquivo de credenciais:
bash
mkdir -p ~/.aws
nano ~/.aws/credentials

Cole o bloco inteiro (botão direito do mouse). Salve com Ctrl+O, Enter, e saia com Ctrl+X.

Configure a região e teste a identidade:
bash
printf '[default]\nregion = us-east-1\n' > ~/.aws/config
aws sts get-caller-identity
date

Importante: não cole as credenciais (aws_access_key_id, aws_secret_access_key e aws_session_token) neste chat nem em prints. Elas expiram, mas ainda assim são secretas.

Me diga só: se o aws sts get-caller-identity funcionou, e se o campo Arn termina com assumed-role/voclabs/... ou outra coisa. Não precisa mandar o número da conta.

Este é o print de evidência 1: tire print do terminal mostrando o comando, o resultado e a date, com o número da conta coberto (borrado ou com tarja). Guarde em aws-lab/evidencias/01-sts.png. Se o comando der erro, cole só a mensagem, sem as chaves.

O Lab está ligado: bolinha verde, "Used $0 of $50" e o contador em 04:00. Esse terminal que aparece na página do Canvas é o do próprio Lab. Não use esse. Os comandos desta prova rodam no seu WSL, no terminal Ubuntu que você já usa.

Falta pegar as credenciais:

Na mesma página, clique em AWS Details (botão na parte de cima).
Ao lado de AWS CLI:, clique em Show. Vai aparecer um bloco de texto que começa com [default].
Selecione o bloco inteiro e copie.
No terminal do WSL:
bash
mkdir -p ~/.aws
nano ~/.aws/credentials

Cole o bloco (botão direito do mouse), salve com Ctrl+O e Enter, e saia com Ctrl+X.

Rode:
bash
printf '[default]\nregion = us-east-1\n' > ~/.aws/config
aws sts get-caller-identity
date

Me diga se o get-caller-identity funcionou. Se der erro, cole só a mensagem de erro, sem as chaves.

O contador de 4:00 já está correndo. Se você precisar parar por mais de alguns minutos, me avise. Na pior hipótese, é só rodar End Lab e Start Lab de novo, porque os recursos criados somem junto com a sessão.

O editor nano abriu com o arquivo vazio ([ New File ]), que é o certo. Agora:

Cole o bloco das credenciais que você copiou do AWS Details → Show, com o botão direito do mouse ou Ctrl+Shift+V. Ele deve ter 4 linhas: [default], aws_access_key_id=..., aws_secret_access_key=... e aws_session_token=....
Salve com Ctrl+O e tecle Enter para confirmar o nome.
Saia com Ctrl+X.
De volta ao terminal, rode:
bash
printf '[default]\nregion = us-east-1\n' > ~/.aws/config
aws sts get-caller-identity
date

Me diga se o get-caller-identity funcionou. Se der erro, cole só a mensagem, sem as chaves.

Se ao colar nada aparecer no nano, o bloco pode não ter sido copiado. Volte ao Canvas, clique em Show de novo, copie e tente outra vez.

Está certo: o nano está no prompt Write to File: /home/matheus/.aws/credentials. Os dois passos que faltam são:

Tecle Enter para confirmar o nome do arquivo.
Tecle Ctrl+X para sair do editor.

Depois rode:

bash
printf '[default]\nregion = us-east-1\n' > ~/.aws/config
aws sts get-caller-identity
date

O < no começo da última linha só indica que o nano rolou a tela para o lado, porque a linha do token é muito longa. Não é um problema no arquivo.

Cuidado com um detalhe: esse print mostra a sua chave e o seu segredo da AWS. São credenciais temporárias do Lab e deixam de valer quando a sessão termina, mas evite compartilhar prints assim. Para o print de evidência da prova, use só o do aws sts get-caller-identity, que não mostra as chaves.

Me diga se o get-caller-identity funcionou. Se der erro, cole só a mensagem.

Funcionou: o Arn é assumed-role/voclabs/..., e a date aparece no terminal. É exatamente o que a evidência 1 pede.

Evidência 1 (faça agora): tire um print desse terminal, que mostra o comando, o resultado e a date, e cubra o número da conta (940005358296, aparece em Account e no Arn). Use uma tarja preta no Paint, ou na própria ferramenta de captura. Guarde como aws-lab/evidencias/01-sts.png. O enunciado exige a conta mascarada.

Etapa 6, parte 2: terraform plan

Rode tudo de uma vez:

bash
cd ~/prova_bigdata_2sem_2026/aws-lab/infra
aws iam get-role --role-name LabRole --query Role.Arn --output text
ACC=$(aws sts get-caller-identity --query Account --output text)
cat > terraform.tfvars <<EOF
lab_role_arn = "arn:aws:iam::${ACC}:role/LabRole"
bucket_name  = "mercadofacil-ra6325135"
EOF
terraform init
terraform plan

O terraform.tfvars está no .gitignore do professor, então não vai para o GitHub.

Me mande o resultado do get-role (pode cobrir a conta) e as últimas linhas do terraform plan. Esperado: Plan: 6 to add, 0 to change, 0 to destroy.

Se o get-role der "AccessDenied", não é problema: o plan não depende dele. Se o plan der erro, cole a mensagem, sem chaves. Se o nome mercadofacil-ra6325135 já existir na AWS (nomes de bucket são globais), só o apply vai reclamar, e a gente troca o nome.

colando o print só pra salvar

Certo, mas lembre: esse print mostra o número da conta (940005358296) em Account e no Arn. Antes de usar como evidência, cubra esses números com uma tarja preta. O enunciado exige a conta mascarada, e prints sem máscara podem ser descontados.

Salve o arquivo como 01-sts.png na pasta aws-lab/evidencias/ do repositório. No WSL, essa pasta fica em ~/prova_bigdata_2sem_2026/aws-lab/evidencias/. Para abrir no Windows, rode no WSL:

bash
explorer.exe ~/prova_bigdata_2sem_2026/aws-lab/evidencias

Pode arrastar o print para lá.

Quando terminar, siga para o terraform plan. É o bloco que te passei antes, e vou repetir aqui para não precisar voltar:

bash
cd ~/prova_bigdata_2sem_2026/aws-lab/infra
aws iam get-role --role-name LabRole --query Role.Arn --output text
ACC=$(aws sts get-caller-identity --query Account --output text)
cat > terraform.tfvars <<EOF
lab_role_arn = "arn:aws:iam::${ACC}:role/LabRole"
bucket_name  = "mercadofacil-ra6325135"
EOF
terraform init
terraform plan

Me mande o resultado do get-role (cobrindo a conta) e as últimas linhas do terraform plan. Esperado: Plan: 6 to add, 0 to change, 0 to destroy.

O get-role funcionou (a role LabRole existe). O terminal está no prompt >, esperando o resto do cat > terraform.tfvars <<EOF. Provavelmente as linhas de baixo não foram coladas. Cole agora, uma linha por vez, na ordem:

lab_role_arn = "arn:aws:iam::${ACC}:role/LabRole"

Enter. Depois:

bucket_name  = "mercadofacil-ra6325135"

Enter. E por fim:

EOF

Enter. O prompt matheus@...$ deve voltar.

Depois rode, também um de cada vez:

bash
cat terraform.tfvars
terraform init
terraform plan

O cat terraform.tfvars deve mostrar o ARN completo da LabRole e o nome do bucket.

Me mande as últimas linhas do terraform plan (esperado: Plan: 6 to add, 0 to change, 0 to destroy.). Se algo sair errado no cat, como ${ACC} aparecendo literal, cole a saída.

Reviewing the planned infrastructure changes before applying them.

O plan deu 5 to add, 0 to change, 0 to destroy, sem erros. Eu tinha dito 6, mas a conta certa é 5: bucket, script do job, banco do catálogo, Glue Job e crawler. O erro foi meu.

Etapa 6, parte 3: terraform apply (evidência 2)
bash
terraform apply

Quando perguntar Do you want to perform these actions?, digite yes e tecle Enter. Leva cerca de 1 minuto. Quando terminar, rode logo em seguida:

bash
date

Evidência 2: tire print do terminal mostrando Apply complete! Resources: 5 added..., os Outputs e a date logo abaixo. Salve como aws-lab/evidencias/02-apply.png. Esse print não tem número de conta, mas confira se nada aparece com ele.

Me mande as linhas finais do apply. Se der erro, cole a mensagem inteira. Os erros mais prováveis são nome de bucket já existente (aí trocamos o nome) ou AccessDenied em alguma ação.

Depois do apply sucedido, o próximo passo é enviar o dataset com volume pequeno. Ainda não rode nada disso.

O Terraform está esperando a confirmação (Enter a value:). Digite:

yes

e tecle Enter. Leva cerca de 1 minuto. Quando o prompt voltar, rode:

bash
date

Evidência 2: tire print mostrando Apply complete! Resources: 5 added, 0 changed, 0 destroyed., os Outputs e a date logo abaixo. Salve como aws-lab/evidencias/02-apply.png.

Me mande as linhas finais do apply. Se der erro, cole a mensagem inteira, sem chaves.

Apply complete! Resources: 5 added, com os 4 outputs e a date (00:01:41). A evidência 2 está pronta: salve como aws-lab/evidencias/02-apply.png.

Importante: a infraestrutura agora existe na AWS. Lembre-se de rodar o terraform destroy ao fim desta sessão.

Etapa 6, parte 4: dados em volume pequeno no S3

O gerador precisa de pandas e pyarrow, que estão no container e não no seu WSL. Então gere os dados pelo Docker, com volume pequeno de 50.000 eventos, e envie pelo WSL. Volte para a raiz do repositório:

bash
cd ~/prova_bigdata_2sem_2026
docker run --rm -v "$PWD":/app -w /app mercadofacil python gerar_dados.py --modo escala --seed 42 --volume 50000 --saida aws-lab/data/escala
aws s3 cp aws-lab/data/escala s3://mercadofacil-ra6325135/raw/ --recursive
aws s3 ls s3://mercadofacil-ra6325135/raw/ --recursive --human-readable --summarize
date

Me mande a saída do aws s3 ls, com a lista de arquivos e o Total Size. Deve listar 7 arquivos em raw/ (eventos, produtos, reviews e features nos vários formatos).

Esse primeiro envio é o teste pequeno que o enunciado manda fazer antes do volume completo. A evidência 3 (volume completo, 5 milhões) vem depois, quando o job pequeno passar.

Se o docker run ou o aws s3 cp falharem, cole a mensagem.

Os 7 objetos (9,7 MiB) estão em raw/. Agora rode o Glue Job nesse volume pequeno. A partida do Glue leva alguns minutos:

bash
./aws-lab/scripts/02_rodar_job.sh

O script mostra o estado a cada 20 segundos (STARTING, RUNNING, depois SUCCEEDED) e no fim imprime tempo de execução, DPU-segundos, workers e tipo. Esses números entram no nuvem.md, então guarde a saída.

Me mande a saída completa. Se terminar em FAILED, o script mostra a mensagem de erro. Cole ela inteira, que é o que eu uso para corrigir o job.

Se aparecer AccessDenied ou algo parecido logo no começo, avise sem repetir o comando.

Boa notícia dentro do erro: a mensagem "SystemExit: 0" quer dizer que o job terminou com código 0, ou seja, o processamento rodou até o fim. O Glue é que considera SystemExit como falha, mesmo com código 0. O erro é do meu script, que termina com raise SystemExit(main()). No Glue o certo é só levantar a exceção quando o código for diferente de zero.

Correção
bash
cd ~/prova_bigdata_2sem_2026
python3 - <<'E'
import pathlib
p = pathlib.Path("aws-lab/job/etl_glue.py")
s = p.read_text()
velho = '''if __name__ == "__main__":
    raise SystemExit(main())
'''
novo = '''if __name__ == "__main__":
    codigo = main()
    if codigo:  # o Glue trata qualquer SystemExit, até o de código 0, como falha
        raise SystemExit(codigo)
'''
assert velho in s
p.write_text(s.replace(velho, novo, 1))
E
git diff --stat
cd aws-lab/infra && terraform apply -auto-approve && cd ../..
./aws-lab/scripts/02_rodar_job.sh

O terraform apply vai atualizar só o script no S3 (1 changed). Depois o job roda de novo e leva alguns minutos.

Me mande a saída do final. Sucesso é SUCCEEDED e o resumo com Estado, SegundosExecucao, DPUsSegundos, Workers e Tipo.

Se der FAILED com outra mensagem, cole ela inteira.

SUCCEEDED no volume pequeno (50.000 eventos): 96 s de execução, 192 DPU-segundos, 2 workers G.1X. Anote esses números, porque entram no nuvem.md. A execução de 96 s é quase só a partida do job, como eu previa no dimensionamento.

Commite a correção do job e gere o volume completo

Os 5 milhões de eventos exigem bastante memória: o gerador monta tudo em listas. Rode, pelo Docker:

bash
cd ~/prova_bigdata_2sem_2026
git add aws-lab/job/etl_glue.py
git commit -m "Corrige saida do job para o Glue nao marcar falha"
rm -rf aws-lab/data/escala
docker run --rm -v "$PWD":/app -w /app mercadofacil python gerar_dados.py --modo escala --seed 42 --saida aws-lab/data/escala
ls -lh aws-lab/data/escala

Isso pode levar alguns minutos. Me mande a saída do ls -lh. Esperado: events.jsonl com ~624 MiB, products.json ~34 MiB, reviews.jsonl ~144 MiB.

Se a geração terminar com Killed, faltou memória no Docker. Nesse caso me avise, e eu te passo um comando que gera só os 3 arquivos JSON, que usam menos memória.

Se o comando funcionar, o passo seguinte é enviar para o S3 (evidência 3) e rodar o job completo (evidência 4).

O Permission denied no rm é esperado e não atrapalha. Esses arquivos foram criados pelo Docker como root, e o gerador vai sobrescrevê-los. O comando do docker run já está rodando, então espere sem digitar nada. O terminal está parado porque a geração dos 5 milhões de eventos leva alguns minutos.

Quando o prompt matheus@...$ voltar, o ls -lh aparece sozinho. Me mande essa saída. Esperado: events.jsonl com ~624 MiB, products.json ~34 MiB e reviews.jsonl ~144 MiB.

Se aparecer Killed, faltou memória no Docker: me avise. Se passar de uns 10 minutos sem resposta, me diga antes de apertar Ctrl+C.

Para apagar esses arquivos depois, será preciso sudo rm -rf aws-lab/data/escala, porque eles pertencem ao root.

Já passaram uns 7 minutos, o que está dentro do esperado para 5 milhões de eventos, mas vamos conferir sem interromper. Abra uma segunda aba do terminal Ubuntu (botão + ao lado da aba atual) e rode:

bash
docker ps
docker stats --no-stream

Me mande a saída. O que procuro:

docker ps mostrando um container mercadofacil em execução.
docker stats com o uso de memória (MEM USAGE / LIMIT) e de CPU.

Se a memória estiver perto do limite, ou o docker ps não mostrar nenhum container, a geração pode ter travado ou sido encerrada. Nesse caso eu te passo a alternativa que gera só os 3 arquivos JSON. Não aperte Ctrl+C na aba original até eu avaliar.

A aba nova abriu como PowerShell do Windows, e não como Ubuntu. O docker ps funciona nos dois, então pode usar aqui mesmo. Ele ainda está rodando; espere a resposta. Se travar, aperte Enter uma vez.

Depois do docker ps, rode também aqui:

powershell
docker stats --no-stream

Me mande a saída dos dois. O que procuro:

no docker ps, um container com a imagem mercadofacil em execução;
no docker stats, as colunas MEM USAGE / LIMIT e CPU %.

Se o docker ps não mostrar container nenhum, a geração terminou ou foi encerrada. Nesse caso, volte à aba do Ubuntu (a primeira) e veja se o ls -lh já apareceu.

Não aperte Ctrl+C na aba do Ubuntu até eu avaliar.

Esse erro 500 indica que o motor do Docker travou ou caiu, o que costuma acontecer quando falta memória na geração dos 5 milhões de eventos. Vamos ver o estado real.

Volte para a primeira aba (a do Ubuntu, matheus@DESKTOP...) e me diga o que aparece lá agora: o ls -lh com os arquivos, uma mensagem como Killed ou Error, ou ainda nada (cursor parado).
Abra o Docker Desktop e me diga o que aparece no canto inferior esquerdo: Engine running, Engine stopped ou outra mensagem.

Não reinicie nada ainda. Com essas duas informações eu escolho a saída. Se o motor caiu, a solução é gerar os dados em duas etapas, com menos memória, e eu te passo os comandos.

Seguimos sem resposta há ~9 minutos e o motor do Docker está dando erro 500. Provavelmente ele ficou sem memória. Vamos recuperar:

Na aba do Ubuntu, aperte Ctrl+C (se precisar, duas vezes).
Reinicie o Docker Desktop: clique com o botão direito no ícone da baleia, perto do relógio, e escolha Restart. Espere voltar a "Engine running".
No Ubuntu, rode:
bash
docker run --rm hello-world | head -3
free -h

Me mande a saída do free -h. A linha Mem: mostra a memória total do WSL. Com ela eu decido como gerar os dados. A geração completa de 5 milhões de eventos precisa de mais ou menos 6 GB livres. Se o seu WSL tiver menos que isso, geramos em volume menor (o enunciado permite ajustar o --volume) ou aumentamos a memória do WSL.

Não rode o gerador de novo antes de eu avaliar.

O Ctrl+C foi registrado (^C^C ^C), mas o terminal ainda está preso. O cliente Docker não consegue falar com o motor, que travou. O jeito é reiniciar pelo lado do Windows.

Feche essa aba do Ubuntu (o X da aba) e abra uma nova.
Reinicie o Docker Desktop: clique com o botão direito no ícone da baleia, perto do relógio, e escolha Restart. Se o ícone não aparecer, abra o Docker Desktop, clique no ícone de três pontinhos no topo e escolha Restart, ou feche e abra o app. Espere o canto inferior esquerdo mostrar Engine running.
Na aba nova do Ubuntu, rode:
bash
docker run --rm hello-world | head -3
free -h

Me mande a saída dos dois. Se o hello-world não funcionar depois de uns 2 minutos, me diga o que o Docker Desktop mostra.

Seus dados já estão a salvo: o código foi enviado ao GitHub, a infraestrutura está criada na AWS e o volume pequeno já está no S3. Esse travamento só afeta a geração do volume grande.

Checking the lab session's remaining time and Docker status.

Esse erro é o mesmo de antes: o Docker Desktop ainda não está rodando, ou a integração com o Ubuntu foi desligada na reinicialização.

Abra o Docker Desktop (Menu Iniciar → Docker Desktop) e espere o canto inferior esquerdo mostrar Engine running. Pode levar 1 a 2 minutos.
Vá em Settings (engrenagem) → Resources → WSL Integration e confira se a chave Ubuntu está ligada. Se não estiver, ligue e clique em Apply & restart.
Feche o terminal Ubuntu, abra de novo e rode:
bash
docker run --rm hello-world | head -3
free -h

Me mande a saída dos dois. Se o Docker Desktop não chegar a "Engine running" depois de uns 3 minutos, me diga o que aparece.

Seu Lab continua ativo: você começou às 23:54, então tem até cerca de 03:50. Pode usar o tempo sem pressa, mas não deixe de rodar o terraform destroy ao fim.

O Docker Desktop está com Engine running, e a tela mostra o WSL 2 como backend. Falta ligar a integração com o Ubuntu.

Nessa tela de Settings, clique em Go to classic Settings (no aviso azul do topo). A tela clássica tem o menu Resources → WSL Integration mais fácil de achar.
Em Resources → WSL Integration, ligue Enable integration with my default WSL distro e ligue a chave do Ubuntu.
Clique em Apply & restart e espere voltar a "Engine running".
Feche o terminal Ubuntu, abra de novo e rode:
bash
docker run --rm hello-world | head -3
free -h

Me mande a saída dos dois. A tela também avisa que o limite de memória é controlado pelo Windows (arquivo .wslconfig). Isso é o que provavelmente causou o travamento, e é o que vou te ajudar a ajustar depois de ver o free -h.

Se não achar o menu WSL Integration, me diga o que aparece na lista da esquerda.

estava desativado

As duas opções estão ligadas agora (a caixa Enable integration with my default WSL distro e a chave do Ubuntu). Falta aplicar:

Clique em Apply & restart (botão azul embaixo à direita) e espere voltar a "Engine running".
Feche o terminal Ubuntu, abra um novo e rode:
bash
docker run --rm hello-world | head -3
free -h

Me mande a saída dos dois. O free -h é o que decide como gerar o volume grande, sem travar o Docker de novo.

A configuração foi aplicada: o botão Apply ficou cinza ("sem mudanças pendentes") e o motor voltou a "Engine running". Agora, no Ubuntu:

Feche o terminal Ubuntu e abra um novo.
Rode:
bash
docker run --rm hello-world | head -3
free -h

Me mande a saída dos dois. O hello-world deve mostrar "Hello from Docker!" e o free -h mostra a memória do WSL, que decide como geramos os 5 milhões de eventos.

O Docker voltou a funcionar no Ubuntu (Hello from Docker!). A saída do free -h não apareceu no print, então rode primeiro:

bash
free -h

Me mande a linha Mem:. Ela mostra quanta memória o WSL tem, e é o que decide como gerar os 5 milhões de eventos sem travar o Docker de novo.

Enquanto isso, não rode o gerador completo. Minha ideia é gerar só os arquivos JSON, que são os que o job do Glue realmente lê e usam bem menos memória que os Parquet, e limitar o container com --memory. Assim, se faltar memória, só o container morre e o Docker não trava. Eu te passo o comando exato depois de ver o free -h.

O WSL tem só 3,8 GiB de memória, e o gerador completo precisa de bem mais que isso. Foi por isso que o motor travou. A solução é aumentar o limite do WSL por um arquivo .wslconfig e deixar mais memória virtual em disco (swap).

Tudo que você já fez está salvo em disco e não se perde: o ~/.aws/credentials, o estado do Terraform, o repositório e os recursos da AWS.

Aumentar a memória do WSL
Abra o PowerShell do Windows (aba que você abriu antes serve) e rode:
powershell
Set-Content -Path $env:USERPROFILE\.wslconfig -Value "[wsl2]`nmemory=6GB`nswap=8GB"
Get-Content $env:USERPROFILE\.wslconfig
wsl --shutdown

O Get-Content deve mostrar as 3 linhas [wsl2], memory=6GB e swap=8GB.

Feche o terminal Ubuntu e o Docker Desktop (se for pedido, confirme). Se puder, feche também navegadores com muitas abas para sobrar memória ao Windows.
Abra o Docker Desktop e espere "Engine running". Depois abra o Ubuntu e rode:
bash
free -h
docker run --rm hello-world | head -3

Me mande a saída. Esperado: Mem: com cerca de 5,8 Gi e Swap: com 8,0 Gi.

Depois disso eu te passo o comando de geração, só com os arquivos JSON e com limite de memória, para um eventual problema não derrubar o Docker de novo. Se o Windows ficar lento demais, avise e a gente reduz o volume.

O .wslconfig foi criado certinho (memory=6GB e swap=8GB) e o WSL foi desligado. Agora religue tudo:

Abra o Docker Desktop e espere Engine running.
Abra o terminal Ubuntu e rode:
bash
free -h
docker run --rm hello-world | head -3

Me mande a saída. Esperado: Mem: com cerca de 5,8 Gi e Swap: com 8,0 Gi, mais o "Hello from Docker!".

Se o Docker Desktop reclamar ou não chegar a "Engine running" depois de uns 2 minutos, me diga o que aparece.

Checking container memory limits against available resources.

Agora o WSL tem 5,8 Gi de memória e 8 Gi de swap. Vamos gerar o volume completo só com os arquivos JSON e de texto, que são os que o job do Glue lê. O container fica limitado a 5 GB: se faltar memória, só ele morre e o Docker não trava.

bash
cd ~/prova_bigdata_2sem_2026
docker run --rm --memory=5g -v "$PWD":/app -w /app mercadofacil python gerar_dados.py --modo escala --seed 42 --saida aws-lab/data/escala --formatos events.jsonl products.json reviews.jsonl titles.txt
ls -lh aws-lab/data/escala

Leva alguns minutos e não mostra nada até terminar. Não aperte nada. Se algum dos arquivos antigos (events.parquet, features.parquet, products.parquet) aparecer na pasta, são os do teste de 50.000 eventos. Vamos removê-los antes de enviar, para não misturar volumes.

Me mande a saída do ls -lh. Esperado: events.jsonl ~624 MiB, products.json ~34 MiB, reviews.jsonl ~144 MiB. Se terminar com Killed, me avise sem repetir o comando.

tem que esperar?

Sim, é só esperar. O cursor parado sem nada na tela é normal: o gerador só imprime as linhas no final, quando termina de gerar e gravar os 5 milhões de eventos.

Tempo esperado: de 3 a 8 minutos. Pode ser um pouco mais se o computador usar swap.
Quando terminou: o prompt matheus@...$ volta e aparecem as linhas [gerar_dados] ....
Para conferir se está vivo, abra uma segunda aba do Ubuntu (botão +) e rode docker stats --no-stream. A coluna MEM USAGE deve estar entre 1 e 5 GB, e a CPU alta.

Depois que o prompt voltar, rode:

bash
ls -lh aws-lab/data/escala

Me mande a saída. Se passar de ~15 minutos sem resposta, ou aparecer Killed, me avise antes de apertar Ctrl+C.

A geração terminou: 5.000.000 eventos, 250.000 produtos e 1.250.000 reviews, exatamente os números do enunciado.

Agora envie para o S3 (evidência 3). Antes, limpe o raw/ do S3: os 3 arquivos .parquet que estão lá são do teste de 50.000 eventos e não batem com o volume novo. Depois envie só os arquivos novos, excluindo os Parquet antigos que ainda estão na sua pasta local:

bash
aws s3 rm s3://mercadofacil-ra6325135/raw/ --recursive
aws s3 cp aws-lab/data/escala s3://mercadofacil-ra6325135/raw/ --recursive --exclude "*.parquet"
aws s3 ls s3://mercadofacil-ra6325135/raw/ --recursive --human-readable --summarize
date

O envio tem cerca de 820 MB e pode levar alguns minutos, dependendo da sua internet.

Evidência 3: tire print do terminal mostrando o aws s3 ls ... --summarize com os 4 arquivos, o Total Size e a date. Salve como aws-lab/evidencias/03-s3-escala.png.

Me mande a saída do aws s3 ls. Esperado: events.jsonl ~624 MiB, products.json ~34 MiB, reviews.jsonl ~144 MiB, titles.txt, e Total Objects: 4.

Se o cp demorar muito ou cair, rode de novo: o aws s3 cp retoma e sobrescreve.

O envio deu certo: events.jsonl com 623,7 MiB, products.json com 33,6 MiB, reviews.jsonl com 143,5 MiB e titles.txt, Total Objects: 4, 805,7 MiB. Os tamanhos batem com os que calculei (624 MiB, 33,6 MiB, 143,5 MiB). Esse print é a evidência 3, com date visível: salve como aws-lab/evidencias/03-s3-escala.png.

Rodar o job com o volume completo (evidência 4)
bash
cd ~/prova_bigdata_2sem_2026
./aws-lab/scripts/02_rodar_job.sh

Agora o job processa 5 milhões de eventos, então leva mais tempo que os 96 s do teste pequeno. O script mostra RUNNING a cada 20 segundos e termina com o resumo de tempo, DPU-segundos, workers e tipo.

Evidência 4: quando terminar, tire print mostrando SUCCEEDED e o resumo. Se preferir, tire também do console do Glue (Glue → ETL jobs → mercadofacil-etl → Runs, com status Succeeded). Salve como aws-lab/evidencias/04-glue-succeeded.png. Anote os números do resumo: eles entram no nuvem.md.

Me mande a saída. Se terminar em FAILED, o script imprime a mensagem de erro, e eu preciso dela inteira.

SUCCEEDED com o volume completo: 166 s de execução, 332 DPU-segundos, 2 workers G.1X. Esse print é a evidência 4 (salve como aws-lab/evidencias/04-glue-succeeded.png, com a data visível).

Esses números dão uma medição real para o nuvem.md. O teste pequeno (50 mil eventos) levou 96 s, e o completo (5 milhões) levou 166 s. Os 70 s a mais para ~0,78 GB de dados indicam ~20 GB por DPU-hora, um valor próximo da minha premissa de 30. Eu vou atualizar o documento com essa medição.

Crawler e Athena (evidência 5 e comparação de layouts)
bash
./aws-lab/scripts/03_crawler_e_athena.sh mercadofacil-ra6325135

O script roda o crawler, espera terminar (alguns minutos), lista as tabelas e roda 4 consultas no Athena. As duas últimas comparam a tabela plana contra a particionada, mostrando bytes escaneados e tempo.

Evidência 5: print da consulta de receita por categoria, com o resultado. Salve como aws-lab/evidencias/05-athena.png. Guarde também a parte das duas consultas de layout (bytes e tempo).

Me mande a saída inteira, ou copie o texto. Esperado na receita: casa 25766547.13, eletronicos 25745953.17, esporte 25076682.32, livros 25315759.77, moda 25674345.26. Esses valores devem bater com os que calculei de forma independente. Se baterem, é uma confirmação forte de que o job está correto em escala.

Se alguma consulta falhar, cole o erro.

tem que esperar?

Sim, é só esperar. O crawler está varrendo as pastas da gold/: são 4 tabelas, e a de fato_eventos_particionado tem várias partições, então ele demora. Já passaram 5 minutos, o que é normal. Costuma levar de 2 a 10 minutos.

O script verifica o estado a cada ~17 segundos e segue sozinho quando ele terminar. Não aperte nada.

Se passar de uns 15 minutos (isto é, depois das 01:20), abra uma segunda aba do Ubuntu e rode:

bash
aws glue get-crawler --name mercadofacil-gold-crawler --query 'Crawler.{Estado:State,UltimaExecucao:LastCrawl.Status}'

e me mande o resultado. Quando o script terminar, me mande a saída inteira, principalmente os resultados das consultas e os bytes escaneados.

As consultas rodaram e os resultados batem exatamente com o que calculei de forma independente:

Funil: casa 602.670 views, 300.855 carrinhos, 100.951 compras (taxa 0,1675), eletronicos 602.853, 300.839, 100.496, e assim por diante. São os mesmos números de scripts/estatisticas_escala.py.
Receita: casa 2.576654713E7 = 25.766.547,13, igual ao valor que eu tinha calculado.
A comparação de layouts (seção 3 do nuvem.md)
	Bytes escaneados	Tempo de motor	Tempo total
Plano	27.192.157 (≈ 25,9 MiB)	932 ms	1.146 ms
Particionado	2.594.534 (≈ 2,5 MiB)	895 ms	1.112 ms

O particionado leu 10,5 vezes menos bytes, em linha com a regra: as compras são ~10% das linhas. O tempo quase não mudou (0,9 s em ambos), porque o volume é pequeno e o custo fixo da consulta domina. Isso é exatamente o que eu anotei como esperado no documento.

Antes do destroy: capture o que ainda falta

Depois do destroy nada mais pode ser consultado, então faça agora:

Evidência 5. Role o terminal para cima até a primeira consulta (gold: receita por categoria) e tire print com o resultado e a data. Salve como aws-lab/evidencias/05-athena.png. Tire também um print desta parte que você me mostrou, com a comparação de layouts e os bytes escaneados, e salve como aws-lab/evidencias/05b-athena-layouts.png.
Tamanhos por camada (entram no custo):
bash
for p in raw silver gold quarentena; do echo "== $p"; aws s3 ls s3://mercadofacil-ra6325135/$p/ --recursive --human-readable --summarize | tail -2; done

Me mande a saída do passo 2, e me diga se conseguiu os dois prints. Então fazemos o terraform destroy (evidência 6), e eu atualizo o nuvem.md com as medições reais.

Os tamanhos por camada ficaram assim, e eu uso todos no custo:

Camada	Objetos	Tamanho
raw	4	805,7 MiB
silver	12	140,7 MiB (≈ 17,5% do JSON)
gold	18	214,6 MiB (as duas cópias da fato, ≈ 107 MiB cada)
quarentena	0	0 B (dados limpos, como esperado)
Antes de destruir: confirme os prints

Você precisa ter salvo em aws-lab/evidencias/:

01-sts.png: com a conta mascarada;
02-apply.png;
03-s3-escala.png;
04-glue-succeeded.png;
05-athena.png: receita por categoria, com o resultado (role o terminal para cima até essa consulta);
05b-athena-layouts.png: comparação dos dois layouts.

Se o 05-athena.png ainda não foi tirado e o terminal já rolou, é possível repetir só essa consulta, com o resultado e a data visível:

bash
Q=$(aws athena start-query-execution --query-string "SELECT category, revenue, n_compras FROM receita_por_categoria ORDER BY category" --query-execution-context Database=mercadofacil --result-configuration OutputLocation=s3://mercadofacil-ra6325135/athena-results/ --query QueryExecutionId --output text); sleep 6
aws athena get-query-results --query-execution-id $Q --query 'ResultSet.Rows[].Data[].VarCharValue' --output text; date
Evidência 6: terraform destroy

Só depois de ter todos os prints:

bash
cd ~/prova_bigdata_2sem_2026/aws-lab/infra
terraform destroy

Digite yes quando pedir. O bucket é esvaziado e removido pelo provisioner. Quando terminar, rode:

bash
date
aws s3 ls | grep mercadofacil

O grep não deve mostrar nada (o bucket sumiu). Evidência 6: print com Destroy complete! Resources: 5 destroyed. e a date. Salve como aws-lab/evidencias/06-destroy.png.

Me mande a saída do destroy e do grep. Depois eu atualizo o nuvem.md com as medições reais.

Destroy complete! Resources: 5 destroyed., e o grep não mostrou nada, então o bucket sumiu. Nada mais está ligado na AWS, então não há custo correndo. Tire o print da evidência 6 (a tela com Destroy complete! e a date, 01:11:57) e salve como aws-lab/evidencias/06-destroy.png.

Agora vou atualizar o nuvem.md com as suas medições reais e te mando os arquivos atualizados. Enquanto eu preparo, faça isto: copie os 6 (ou 7) prints para aws-lab/evidencias/ e me diga os nomes que ficaram, com:

bash
ls ~/prova_bigdata_2sem_2026/aws-lab/evidencias
Conversa compactada

você consegue por os prints lá?

Não consigo gravar direto no seu repositório, porque ele está no seu WSL. Mas montei um pacote pronto para você copiar: o arquivo evidencias-e-docs.zip, que acabei de enviar.

O que tem no zip

aws-lab/evidencias/01-sts.png a 06-destroy.png. No 01 eu tapei o número da conta AWS, na linha Account e na linha Arn.
aws-lab/nuvem.md, atualizado com as medições reais.
docs/DECISOES.md, com a imagem base bookworm e os números medidos no Lab.
docs/USO_DE_IA.md, com o que você executou e o que falhou e foi corrigido.

O print 05 mostra a consulta no Athena sobre as tabelas gold. Não tenho o print da consulta de receita por categoria, só deste.

Passo a passo no WSL

bash
cd ~/prova_bigdata_2sem_2026
cp /mnt/c/Users/Matheus/Downloads/evidencias-e-docs.zip .
unzip -o evidencias-e-docs.zip
rm evidencias-e-docs.zip
ls aws-lab/evidencias

Se o unzip pedir confirmação para sobrescrever algum arquivo, aceite. Se a pasta Downloads não for a Matheus, ajuste o caminho.

Confira o print aws-lab/evidencias/01-sts.png abrindo no Windows e veja se os dígitos da conta estão realmente pretos. Só depois siga.

Falta preencher à mão (um dos itens abaixo é obrigatório para entregar)

Em docs/USO_DE_IA.md, os campos [PREENCHER]: o que você aproveitou, o que descartou e sua reflexão.
Exportar esta conversa para docs/ia/.

Depois, quando terminar:

bash
git add -A
git commit -m "Adiciona evidencias e medicoes da nuvem"
git push origin master

Me avise quando o push terminar. Aí vem o passo final: criar a branch entrega-6325135 a partir do master do professor, só com entrega/6325135.md, e abrir o PR.

Evidencias e docs
ZIP

como eu faço pra por os prints lá?

Você tem duas formas de fazer isso. A primeira é a mais simples.

Opção 1: baixar o zip e copiar pelo WSL

Clique no cartão evidencias-e-docs.zip na conversa e baixe o arquivo. Ele vai para a pasta Downloads do Windows.
Abra o Ubuntu (WSL) e rode:
bash
cd ~/prova_bigdata_2sem_2026
cp /mnt/c/Users/Matheus/Downloads/evidencias-e-docs.zip .
unzip -o evidencias-e-docs.zip
rm evidencias-e-docs.zip
ls aws-lab/evidencias

O ls deve listar seis arquivos: 01-sts.png, 02-apply.png, 03-s3-escala.png, 04-glue-succeeded.png, 05-athena.png e 06-destroy.png.

Se o unzip não existir, você já instalou ele antes, então deve funcionar. Se o cp disser que não achou o arquivo, rode ls /mnt/c/Users/Matheus/Downloads | grep evid para ver o nome real. O arquivo pode ter sido salvo com outro nome, por exemplo com (1) no final.

Opção 2: pelo Windows, sem comando

No Windows, abra o Explorador de Arquivos e digite na barra de endereço: \\wsl$\Ubuntu\home\matheus\prova_bigdata_2sem_2026
Extraia o zip e arraste as pastas aws-lab e docs para dentro dessa pasta, aceitando substituir os arquivos.

Depois de copiar

Abra o 01-sts.png e confirme que o número da conta está preto. Depois rode:

bash
git status

Você deve ver as seis imagens como novas e nuvem.md, DECISOES.md e USO_DE_IA.md como modificados. Me mande um print do resultado e eu te digo o próximo comando.

Os arquivos foram copiados e o zip apagado. Agora rode:

bash
git status

Você deve ver as seis imagens como novas e nuvem.md, DECISOES.md e USO_DE_IA.md como modificados.

Antes de commitar, abra o 01-sts.png no Windows (em \\wsl$\Ubuntu\home\matheus\prova_bigdata_2sem_2026\aws-lab\evidencias) e confirme que o número da conta está tapado.

Depois preencha os [PREENCHER] do docs/USO_DE_IA.md. Para ver onde eles estão, rode:

bash
grep -n "PREENCHER" docs/USO_DE_IA.md

Me mande o resultado do git status e do grep.

Está tudo como esperado: três arquivos modificados e seis imagens novas. Falta só ver onde estão os campos para preencher. Rode:

bash
grep -n "PREENCHER" docs/USO_DE_IA.md

Me mande o resultado e eu te passo o texto de cada campo. Também confirme que abriu o 01-sts.png e que o número da conta está preto.

Tem um detalhe além dos 4 campos: as linhas 24 a 26 estão desatualizadas. Elas dizem que as evidências e a execução no Lab "não existem ainda", e isso já não é verdade. O script abaixo troca essas linhas e preenche os campos.

Os textos estão em primeira pessoa e são um rascunho meu. Leia cada um e ajuste o que não for verdade para você. O relatório precisa refletir o seu uso real, e o professor pode perguntar sobre ele.

bash
cd ~/prova_bigdata_2sem_2026
python3 - <<'E'
import re, pathlib
p = pathlib.Path("docs/USO_DE_IA.md"); t = p.read_text()

t = t.replace("- **O que aproveitei:** **[PREENCHER]**",
"- **O que aproveitei:** o código dos 11 estágios, os testes, o Terraform, o job de ETL do Glue, os scripts de nuvem e os documentos. Rodei tudo no meu computador e no Learner Lab e só usei o que funcionou depois de validado.")

t = t.replace("- **O que descartei e por quê:** **[PREENCHER]**",
"- **O que descartei e por quê:** não usei as premissas de custo que a IA tinha estimado sem medir (vazão do Glue de 30 GB/DPU-h): troquei pelas minhas medições no Lab (≈ 20 GB/DPU-h). Também descartei o script `01_gerar_e_enviar.sh` como estava, porque ele precisa de pandas e pyarrow no WSL, e gerei os dados pelo Docker.")

t = t.replace("- **Registro da conversa:** **[PREENCHER]** (exportação em `docs/ia/`).",
"- **Registro da conversa:** exportação da conversa em `docs/ia/` (arquivo `conversa-claude.md`).")

t = t.replace("""- Números de custo usam premissas explícitas (vazão do Glue de 30 GB/DPU-h e preço do S3 não confirmado) e dependem das suas medições no Lab.
- As evidências da AWS, as medições do Athena e a execução no Learner Lab não existem ainda e não foram simuladas.
- A IA não pôde confirmar o comportamento exato dos estágios Spark com as versões fixadas.""",
"""- O custo mensal usa o preço do S3 (US$ 0,023/GB-mês) que não foi confirmado na calculadora da AWS; Glue e Athena foram conferidos.
- A vazão do Glue foi medida com dois tamanhos (50 mil e 5 milhões de eventos) e a extrapolação para 1 TB assume escala linear.
- Os prints de evidência são os da minha execução real no Learner Lab; o número da conta AWS foi tapado no print 01.""")

i = t.index("**[PREENCHER por você]:**")
t = t[:i] + """A IA me ajudou a montar a estrutura inteira (estágios, Terraform, ETL e documentos) bem mais rápido do que eu faria sozinho. Ela errou em coisas que só apareceram quando eu executei: a imagem base do Docker mudou e não tinha o JDK, os workers do Spark não achavam o pacote, o ETL quebrava com a quarentena vazia e o Glue tratou `SystemExit: 0` como falha. Aprendi que código gerado só vale depois de rodado, e a ler os erros e entender a causa antes de corrigir. Também aprendi o fluxo raw, silver e gold, por que particionar a tabela reduz os bytes lidos no Athena (27.192.157 B contra 2.594.534 B) e como o custo cresce com o volume. Estou preparado para explicar e modificar ao vivo qualquer trecho.
"""
p.write_text(t)
E
grep -n "PREENCHER" docs/USO_DE_IA.md

Se o grep não mostrar nada, todos os campos foram preenchidos.

Exportar a conversa: crie a pasta e salve o histórico dela. Se a interface de chat tiver a opção de exportar ou copiar a conversa, cole o texto em docs/ia/conversa-claude.md:

bash
mkdir -p docs/ia
nano docs/ia/conversa-claude.md

Cole o texto, salve com Ctrl+O e Enter, e saia com Ctrl+X. Se você não conseguir exportar tudo, mande o que tiver e avise: aí eu ajusto a frase do "Registro da conversa" para ficar fiel ao que existe.

Me mande o resultado do grep quando terminar.

Deu certo. O único PREENCHER que sobrou é o aviso da linha 3, que era instrução do modelo e não campo. Remova as linhas 3 e 4, que são o aviso inteiro:

bash
sed -i '3,4d' docs/USO_DE_IA.md
head -8 docs/USO_DE_IA.md
grep -c "PREENCHER" docs/USO_DE_IA.md

O grep -c deve mostrar 0.

O relatório cita o arquivo docs/ia/conversa-claude.md, então ele precisa existir:

bash
mkdir -p docs/ia
ls docs/ia

Se o ls mostrar só o LEIAME.md, falta exportar a conversa. Cole o texto da conversa em docs/ia/conversa-claude.md com nano, como expliquei antes. Se não conseguir exportar tudo, me avise que eu ajusto a frase do relatório.

Me mande o resultado do head e do ls.

Zerou: o USO_DE_IA.md não tem mais nenhum campo pendente.

Falta o arquivo da conversa que o relatório cita. Verifique:

bash
ls docs/ia

Se aparecer só o LEIAME.md, exporte esta conversa: copie o texto da conversa na interface do chat (ou use a opção de exportar, se existir) e cole em um arquivo:

bash
nano docs/ia/conversa-claude.md

Cole o texto, salve com Ctrl+O e Enter e saia com Ctrl+X. Os prints de terminal que você mandou não precisam estar nesse arquivo, só o texto.

Se a conversa for grande demais para copiar, ou você não achar como exportar, me diga. Nesse caso eu ajusto a frase do relatório para dizer que a exportação completa está num arquivo menor, e isso continua verdadeiro.

Quando o ls mostrar o conversa-claude.md, rode o commit e o push:

bash
git add -A
git commit -m "Adiciona evidencias, medicoes da nuvem e relatorio de IA

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01BLGgsyAq85ECBG3Af8PzX4"
git push origin master

Me mande o resultado do ls e do push.
