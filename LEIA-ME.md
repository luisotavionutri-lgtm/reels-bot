# Robô de Reels diários — @luisotavioprime

Todo dia às 19h ele pega o próximo tema de `temas.json`, busca um vídeo vertical no Pixabay, monta o Reel de 15s (fundo escurecido, nome do suplemento em branco, dose em amarelo) e publica no Instagram.

## Instalação (uma vez, ~20 min)

1. **Pixabay:** crie conta em pixabay.com, entre e abra pixabay.com/api/docs — a chave aparece na página.
2. **GitHub:** crie conta e um repositório **público** chamado `reels-bot`. Público é necessário porque o Instagram baixa o vídeo por um link aberto. Suba todos os arquivos desta pasta.
3. **Segredos:** no repositório, vá em Settings → Secrets and variables → Actions → New repository secret e crie:
   - `PIXABAY_API_KEY`: a chave do Pixabay
   - `IG_USER_ID`: o ID da conta Instagram Business
   - `IG_ACCESS_TOKEN`: token de longa duração da Graph API, com as permissões `instagram_basic` e `instagram_content_publish`
4. **Teste sem publicar:** vá em Actions → Reel diário → Run workflow. O Reel aparece em Releases para você conferir.
5. **Ligar a publicação:** em Settings → Secrets and variables → Actions → aba Variables, crie `PUBLICAR` com o valor `sim`.

## Uso no dia a dia

- **Novos temas:** adicione itens em `temas.json` no mesmo formato. `busca_video` é o termo de busca no Pixabay, sempre em inglês.
- **Mudar o horário:** edite o `cron` em `.github/workflows/reel-diario.yml`. Ele usa UTC: 19h de Brasília é `0 22 * * *`.
- **Música:** crie a pasta `musicas/` com MP3s livres de direitos. O robô sorteia um por Reel. Sem a pasta, o vídeo sai sem som e você pode adicionar uma música em alta no app.
- **Rodapé da legenda:** fica em `config.json`.
