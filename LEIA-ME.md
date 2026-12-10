# Zoinhos — blog de visão infantil

Site estático gerado com Python. O GitHub Pages publica a pasta `docs/`.

## Onde fica cada coisa

| Pasta ou arquivo | O que é |
| --- | --- |
| `conteudo/artigos/` | Os artigos, um arquivo `.md` por artigo |
| `conteudo/paginas/` | Sobre, Política editorial, Contato, Privacidade, Cookies e Termos |
| `config.py` | Nome, endereço, e-mail, revisor, AdSense, categorias e materiais |
| `fonte/estilo.css` | O visual do site |
| `fonte/marca/` | Logo completo (SVG e PNG), logo do topo (dia e noite), ícone da aba e ícone do celular |
| `fonte/gerar_pdfs.py` | Gera os PDFs grátis em `fonte/pdf/` |
| `gerar.py` | Monta o site inteiro em `docs/` |
| `MODELO-ARTIGO.md` | Modelo para escrever um artigo novo |

## Como publicar um artigo novo

1. Copie `MODELO-ARTIGO.md` para `conteudo/artigos/<endereco-do-artigo>.md` e preencha.
2. Rode `python3 gerar.py`. O script avisa se faltar algo: título longo, meta descrição fora de 140 a 155 caracteres, texto curto, menos de 2 referências, menos de 3 links internos ou link quebrado.
3. Envie as mudanças para o GitHub (commit e push). O site atualiza em 1 ou 2 minutos.

Para abrir uma categoria nova, mude `"publicada": True` nela em `config.py`.

## Ligar o domínio www.zoinhos.com.br

1. No `config.py`, mude `BASE_PATH = "/zoinhos"` para `BASE_PATH = ""` e rode `python3 gerar.py` (isso cria o arquivo `docs/CNAME`). Envie para o GitHub.
2. No painel do Registro.br, em DNS do domínio, crie:
   - um registro **CNAME**: nome `www`, valor `michaelcardosolima-gif.github.io`
   - quatro registros **A** para o domínio sem www: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
3. No GitHub: repositório › Settings › Pages › Custom domain: `www.zoinhos.com.br`. Depois que o DNS propagar, marque **Enforce HTTPS**.

## Antes de abrir para o Google

- Faça a revisão clínica e preencha `REVISOR_NOME`, `REVISOR_CRM` e `REVISOR_DATA` em `config.py`.
- Mude `INDEXAR = False` para `INDEXAR = True` e gere de novo.
- Verifique o domínio no Google Search Console e envie `https://www.zoinhos.com.br/sitemap.xml`.

## AdSense

Coloque o ID em `ADSENSE_ID` (ex.: `ca-pub-123...`) e gere de novo: o código do anúncio e o `ads.txt` são criados sozinhos. Antes de ativar, atualize Privacidade e Cookies e coloque um aviso de consentimento.

## Fotos

As capas vêm do Pexels (licença gratuita), carregadas direto do servidor do Pexels pelo número da foto (campo `capa`). O crédito do fotógrafo vai no campo `capa_credito`.

| Página | Foto Pexels | Fotógrafo |
| --- | --- | --- |
| Início | [4388929](https://www.pexels.com/photo/4388929/) | Helena Lopes |
| Visão do bebê de 0 a 3 anos | [17693445](https://www.pexels.com/photo/17693445/) | Boys in Bristol Photography |
| Teste do olhinho | [19357676](https://www.pexels.com/photo/19357676/) | Jonathan Borba |
| Bebê prematuro | [4005603](https://www.pexels.com/photo/4005603/) | Vidal Balielo Jr. |
| Primeira consulta | [5621859](https://www.pexels.com/photo/5621859/) | Gustavo Fring |

## Restaurar uma versão anterior

Todo envio fica guardado no histórico do GitHub. Para voltar: repositório › Commits › escolha a versão › "Revert".
