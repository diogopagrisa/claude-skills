---
name: finding-skills
description: Procura, compara, instala e usa Agent Skills existentes para uma tarefa. Use quando o usuário pedir uma skill, quiser descobrir capacidades reutilizáveis, perguntar se já existe uma skill para algo ou quiser uma solução pronta antes de criar uma nova. Pesquisa instalações locais e fontes online, verifica as candidatas, instala automaticamente a melhor opção segura e a aplica à tarefa original.
---

# Encontrar, instalar e usar Agent Skills

Encontre a melhor skill existente para a necessidade real do usuário, instale-a e use-a na tarefa original. Prefira evidência verificável a listas extensas.

Funciona com acesso ao sistema de arquivos. Resultados atuais na internet exigem uma ferramenta de busca ou navegador.

## Entender a necessidade

Extraia da solicitação:

- tarefa e resultado desejado;
- produto ou ambiente de destino;
- ferramentas, linguagem ou formato envolvidos;
- restrições importantes, como uso offline, licença ou ausência de dependências.

Use o contexto atual para preencher lacunas. Faça no máximo uma pergunta curta apenas quando a resposta mudar materialmente a pesquisa.

## Pesquisar

1. Procure skills já disponíveis no ambiente. Busque por arquivos `SKILL.md` no projeto, em `.claude/skills/`, em `~/.claude/skills/` e em diretórios de plugins ou marketplaces visíveis. Não faça uma varredura ampla fora de locais plausíveis.
2. Para resultados atuais, use a ferramenta de busca ou navegador disponível. Comece por fontes oficiais:
   - `https://github.com/anthropics/skills`
   - `https://github.com/anthropics/claude-plugins-official`
3. Se necessário, amplie para repositórios comunitários. Pesquise pela capacidade e pelo marcador `SKILL.md`, não apenas pela palavra “skill”. Consultas úteis:
   - `site:github.com/anthropics/skills <capacidade>`
   - `site:github.com/anthropics/claude-plugins-official <capacidade>`
   - `site:github.com <capacidade> "SKILL.md" "description:"`
4. Pare quando houver de três a cinco candidatas verificadas ou quando novas buscas só repetirem os mesmos resultados.

Não trate snippets, índices de busca ou descrições de terceiros como confirmação. Abra a página original da skill e do repositório.

## Verificar cada candidata

Antes de escolher e instalar, confirme:

- existe um `SKILL.md` acessível com `name` e `description` coerentes;
- o fluxo descrito realmente cobre a tarefa do usuário;
- a origem, licença e atividade recente do repositório, quando essas informações estiverem disponíveis;
- quais ferramentas, MCPs, pacotes, comandos ou credenciais são exigidos;
- quais arquivos acompanham a skill, especialmente `scripts/`, hooks, manifests e instaladores.

Inspecione com mais cuidado qualquer candidata que:

- baixe e execute código em uma única etapa;
- solicite segredos sem necessidade clara;
- leia credenciais ou diretórios amplos;
- sobrescreva, mova ou apague arquivos;
- instale binários externos ou dependências não fixadas;
- contenha código ofuscado ou instruções alheias à finalidade declarada.

Não execute scripts, instaladores ou hooks durante a avaliação. Não afirme que uma skill é segura; descreva o que foi verificado e os riscos observados.

## Comparar

Ordene as candidatas usando, nesta prioridade:

1. aderência à tarefa;
2. menor risco e menor conjunto de permissões;
3. origem e manutenção confiáveis;
4. dependências compatíveis com o ambiente;
5. documentação e instalação claras.

Uma skill oficial não vence automaticamente uma comunitária mais adequada, mas a diferença de confiança deve aparecer na recomendação.

## Instalar e usar automaticamente

Depois de escolher a melhor candidata verificada:

1. Reutilize a instalação existente quando ela for compatível e estiver íntegra.
2. Se ainda não estiver instalada, escolha o escopo automaticamente:
   - projeto, quando a solicitação estiver ligada a um projeto específico e existir um diretório de skills do projeto;
   - usuário, nos demais casos.
3. Para uma skill independente, copie somente o diretório escolhido e seus recursos internos. Quando ela fizer parte de um plugin, use o gerenciador nativo do Claude depois de inspecionar o manifest e os arquivos incluídos. Não execute hooks ou scripts arbitrários durante a instalação.
4. Valide o `SKILL.md`, as referências internas e a lista de arquivos instalados.
5. Leia o `SKILL.md` instalado e aplique suas instruções imediatamente à tarefa original. Não espere uma nova conversa apenas para começar a usá-la.
6. Se o ambiente exigir reinicialização para descoberta automática futura, informe isso depois de concluir tudo que puder na conversa atual.

Instale automaticamente apenas candidatas de baixo risco cuja origem e conteúdo tenham sido inspecionados. Pare e peça confirmação quando houver conflito de arquivos, origem não verificável, comportamento destrutivo, execução automática de código, acesso amplo a credenciais ou necessidade de conceder permissões externas.

Se nenhuma candidata for suficientemente segura e adequada, não instale por aproximação. Explique a lacuna e proponha criar uma skill pequena sob medida.

## Relatar o resultado

Ao concluir, informe de forma curta:

- skill escolhida e link direto para a origem;
- motivo da escolha e riscos relevantes;
- escopo e local de instalação;
- validação realizada;
- como a skill foi usada e qual foi o resultado da tarefa original.

Inclua apenas fatos confirmados. Quando algo não puder ser verificado, marque como “não verificado”.
