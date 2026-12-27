# Como colocar o blog no ar

1. Crie uma conta no github.com e um repositório **público** (ramo `main`).
2. Envie `gerar.py` e este arquivo. Crie o workflow em **Add file > Create new file**, com o nome
   `.github/workflows/posts.yml`, e cole o conteúdo.
3. Em **Settings > Pages > Source**, escolha **GitHub Actions**.
4. Crie uma chave de API em platform.claude.com (cobrança por uso, separada da assinatura do Claude)
   e salve em **Settings > Secrets and variables > Actions > Secrets** como `ANTHROPIC_API_KEY`.
   Defina também um limite de gastos.
5. Em **Actions > Blog > Run workflow**, gere o primeiro artigo.

**Revisão antes de publicar (recomendado):** em **Variables**, crie `REVISAR_JURIDICO` = `true`.
Os textos sobre cidadania, passaporte e AIRE vão para `rascunhos/`; para publicar, mova o arquivo para `posts/`.

Para corrigir ou apagar um artigo, edite os arquivos em `posts/`.
