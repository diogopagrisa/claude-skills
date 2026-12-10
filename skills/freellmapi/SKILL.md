---
name: freellmapi
description: Delega tarefas volumosas ou simples (classificar/resumir muitos itens, rascunhos em massa, dados de teste, pré-triagem, tradução em lote) ao gateway FreeLLMAPI local, que junta as cotas gratuitas de ~34 provedores de LLM num endpoint OpenAI-compatível local (app desktop na porta 31415). Use quando o usuário disser "usar o freellm", "usar o freellmapi", "usar a api grátis", "usar os modelos gratuitos", "manda pro free", ou pedir o fluxo híbrido com modelo grátis mais capaz que o Ollama. Não use para o gateway OmniRoute (skills omni-*/cli-*) nem quando o usuário pedir explicitamente o Ollama.
---

# FreeLLMAPI — delegar trabalho braçal a modelos gratuitos

O FreeLLMAPI é um app local que expõe `/v1` em formato OpenAI (app desktop:
`127.0.0.1:31415`; Docker: `localhost:3001`) e
roteia cada chamada para o provedor grátis disponível (Groq, Gemini, Cerebras,
OpenRouter...), trocando sozinho quando um bate o limite. É o mesmo papel do Ollama
no fluxo híbrido, só que com modelos maiores e sem gastar a máquina.

## Divisão de trabalho

Igual ao fluxo híbrido do Ollama: **você orquestra, o modelo grátis faz o volume.**

- Você: planejar, escrever/revisar código, lógica crítica, correção de bug, decisão.
- FreeLLMAPI: classificar/resumir muitos itens, rascunhos em massa, dados de teste,
  pré-triagem, extração simples de texto.
- **Revise sempre a saída antes de integrar.** O roteador pode cair num modelo
  pequeno diferente a cada chamada, então a qualidade varia. Confira amostras e o
  formato (JSON quebrado, campo faltando, idioma errado).
- Tarefa pequena e crítica: faça você mesmo, delegar não compensa.

## Cuidado com o que sai da máquina

Diferente do Ollama, o prompt **sai da rede** e vai para provedores de terceiros,
e várias cotas gratuitas usam os dados para treino. Não mande senhas, chaves,
dados pessoais (CPF, salário, dados de funcionário), contratos ou código
proprietário sensível. Na dúvida, use o Ollama (local) ou pergunte ao usuário.

## Como chamar

O script fica ao lado deste arquivo: `scripts/freellm.py` (só stdlib, nada a instalar).
Pasta da skill: `~/.claude/skills/freellmapi` no Claude e `~/.codex/skills/freellmapi`
no Codex.

```powershell
$f = "$env:USERPROFILE\.claude\skills\freellmapi\scripts\freellm.py"   # Codex: .codex
python $f --models                                  # 1º: confere se está no ar e o que está pronto
python $f "Resuma em 1 frase: ..." --model auto:fast
Get-Content itens.txt -Raw | python $f - --system "Classifique cada linha em A/B/C. Responda só JSON."
```

A resposta sai no stdout; o provedor que atendeu sai no stderr (`[via groq/...]`).
Código de saída 2 = erro de configuração ou de conexão, com a mensagem explicando.

Para lote, importe a função em vez de chamar o CLI N vezes:

```python
import sys; import os; sys.path.insert(0, os.path.expanduser(r"~\.claude\skills\freellmapi\scripts"))
from freellm import ask, FreeLLMError
rotulos = [ask(f"Classifique em CORRETIVA/PREVENTIVA, só a palavra: {t}", model="auto:fast") for t in textos]
```

### Escolha do modelo

- `auto`: segue a cadeia de fallback ativa no dashboard. É o padrão.
- `auto:fast`: lote grande e simples (classificação, triagem).
- `auto:smart`: rascunho que precisa de mais raciocínio.
- `auto:reliable`: quando as chamadas estiverem falhando muito.
- Um id fixo (ex.: `gemini-2.5-flash`, veja em `--models`): quando a consistência
  importa, por exemplo rotular um lote inteiro com o mesmo modelo.
  Teste o id com uma chamada antes do lote: o `--models` às vezes lista um id que o
  provedor já removeu (HTTP 404, "catalog entry looks stale").
- HTTP 502 com "high demand": o provedor está sobrecarregado agora. Tente de novo
  com `auto`, que escolhe outro modelo a cada chamada.

## Quando der erro

- **"FREELLMAPI_API_KEY não definida"**: o usuário clica em **Copy Key** no ícone
  da bandeja e roda no terminal dele `setx FREELLMAPI_API_KEY (Get-Clipboard)`. O
  script lê o registro, então vale na hora, sem reiniciar. Não peça a chave no
  chat e não grave a chave em arquivo do projeto.
- **"Gateway fora do ar"**: peça para abrir o app FreeLLMAPI. O app desktop escuta
  na porta de `%APPDATA%\FreeLLMAPI\config.json` (aqui, 31415), e o script a
  descobre sozinho; o Docker usa a 3001. Outro endereço: `FREELLMAPI_URL`.
- **`--models` vazio, ou toda chamada falhando**: nenhuma chave de provedor foi
  cadastrada. O usuário adiciona as chaves (Groq, Google AI Studio, Cerebras,
  OpenRouter...) na página Keys do dashboard. Isso é ele quem faz, não você.
- **HTTP 429 / tudo `exhausted`**: as cotas grátis acabaram por agora. Espere,
  diminua o lote ou caia para o Ollama.

## Ao terminar

Diga ao usuário, numa linha, o que foi feito pelo FreeLLMAPI (e por quais
provedores, se variou) e o que você revisou ou corrigiu.
