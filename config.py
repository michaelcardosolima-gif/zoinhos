# Configuração do site Zoinhos.
# Para publicar no domínio próprio: BASE_PATH = "" e crie o arquivo CNAME (veja LEIA-ME.md).

SITE_NOME = "Zoinhos"
SITE_URL = "https://www.zoinhos.com.br"   # endereço final (usado em canonical, Open Graph e sitemap)
BASE_PATH = ""                              # vazio = site no domínio próprio (www.zoinhos.com.br)
SLOGAN = "Visão infantil explicada para famílias e professores"

# Enquanto a revisão clínica não terminar, deixe False: as páginas saem com "noindex"
# e o Google não as coloca na busca. Depois da revisão, mude para True e gere de novo.
INDEXAR = True

AUTOR = "Equipe editorial Zoinhos"
RESPONSAVEL = "Michael Cardoso de Lima"
EMAIL = "contato@zoinhos.com.br"            # criar este e-mail quando o domínio estiver ativo

# Preencha quando a revisão acontecer. Enquanto estiver vazio, nenhum revisor aparece nas páginas.
REVISOR_NOME = ""                           # ex.: "Dra. Fulana de Tal"
REVISOR_CRM = ""                            # ex.: "CRM-PR 00000"
REVISOR_DATA = ""                           # ex.: "2027-01-15"

ADSENSE_ID = "ca-pub-1118318143393775"                             # ex.: "ca-pub-0000000000000000" (gera o ads.txt e o código)

CAPA_INICIO = {"id": "4388929", "alt": "Uma mãe sorridente conversa com o filho pequeno no colo, dentro de casa.",
               "credito": "Helena Lopes"}

CATEGORIAS = [
    {"slug": "bebes", "nome": "Bebês e desenvolvimento visual",
     "intro": "Como a visão se forma do nascimento aos 3 anos, o teste do olhinho, os cuidados com o prematuro e o calendário de consultas.",
     "publicada": True},
    {"slug": "sinais", "nome": "Sinais e urgências",
     "intro": "O que observar no dia a dia e o que não pode esperar.", "publicada": True},
    {"slug": "oculos", "nome": "Óculos e grau",
     "intro": "Miopia, hipermetropia, escolha da armação e adaptação.", "publicada": True},
    {"slug": "estrabismo", "nome": "Estrabismo e ambliopia",
     "intro": "Olho torto, olho preguiçoso e tampão.", "publicada": True},
    {"slug": "escola", "nome": "Escola e inclusão",
     "intro": "Como família e escola podem ajudar a criança a enxergar melhor na sala.", "publicada": True},
    {"slug": "olho-vermelho", "nome": "Olho vermelho, telas e sol",
     "intro": "Conjuntivite, alergia, lacrimejamento, uso de telas e proteção nas férias.", "publicada": True},
    {"slug": "exames", "nome": "Exames de vista",
     "intro": "O que é cada exame que o oftalmologista pode pedir, como é feito e como preparar a criança.", "publicada": True},
    {"slug": "condicoes", "nome": "Doenças e condições",
     "intro": "Catarata, glaucoma, nistagmo, síndrome de Down, albinismo e outras condições que afetam a visão na infância.", "publicada": True},
    {"slug": "apoio", "nome": "Baixa visão e apoio",
     "intro": "Deficiência visual, adaptação da família, direitos, serviços e onde buscar ajuda.", "publicada": True},
]

MATERIAIS = {
    "checklist-consulta": {
        "titulo": "Checklist da consulta de visão",
        "arquivo": "checklist-consulta-de-visao.pdf",
        "para": "Família que vai levar a criança ao pediatra ou ao oftalmologista.",
        "como": "Imprima ou abra no celular antes da consulta. Preencha o que observou, leve os documentos marcados e anote o que ficou combinado.",
        "conteudo": "2 páginas em A4: dados da criança, o que levar, o que observei, perguntas para o médico, o que ficou combinado e próximo retorno.",
    },
    "ficha-escola": {
        "titulo": "Ficha de observação de visão na escola",
        "arquivo": "ficha-observacao-visao-escola.pdf",
        "para": "Professoras e famílias que querem registrar o que a criança faz com a visão na sala de aula.",
        "como": "Use durante 1 ou 2 semanas. Anote a tarefa, o que aconteceu e o que mudou com cada ajuste. Leve a ficha à consulta.",
        "conteudo": "2 páginas em A4: dados da criança, quadro de observações, ajustes testados e resumo para a consulta.",
    },
}
