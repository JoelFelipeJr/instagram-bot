# Instagram tech/geek — fluxo agendado na nuvem

Estrutura:

- `agent_prompt.md` — prompt da tarefa agendada na nuvem (o agente pesquisa, escreve, renderiza e publica).
- `config.json` — feeds RSS, limite de posts por execução e tema visual.
- `scripts/render_carousel.py` — gera os slides PNG (1080x1350) a partir de `post.json`.
- `scripts/publish_instagram.py` — publica o carrossel pela Instagram API with Instagram Login.
- `posts/` — um diretório por post, com `post.json` e os slides.

## Testes locais (já feitos)

```powershell
python scripts/render_carousel.py posts/example
python scripts/publish_instagram.py posts/example --dry-run
```

O `--dry-run` mostra as chamadas à API sem enviar nada.

## Para ir ao ar, faltam

1. **Conta do Instagram profissional** (sem Página do Facebook).
2. **App na Meta** com Instagram Login e o token de longa duração, com as permissões `instagram_business_basic` e `instagram_business_content_publish`.
3. **Repositório público no GitHub**, porque a API precisa baixar os slides por URL pública.
4. **Segredos na tarefa da nuvem**: `IG_USER_ID`, `IG_ACCESS_TOKEN` e `PUBLIC_BASE_URL`. Ainda não consegui confirmar onde e como guardar esses valores no ambiente da nuvem.
5. **Confirmar que o ambiente da nuvem alcança `graph.instagram.com`** e consegue dar push no repositório.

## Parar a publicação

Crie um arquivo vazio chamado `PAUSE` na raiz do repositório. Os scripts e o agente param ao encontrá-lo. Para retomar, apague o arquivo.

## Custos

- Instagram, Meta, GitHub e as bibliotecas usadas: gratuitos.
- O agente roda com a assinatura Pro. Ainda não confirmei se as execuções na nuvem contam no limite de uso da assinatura. Verifique na tela de uso depois dos primeiros testes.
