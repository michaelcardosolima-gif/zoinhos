#!/usr/bin/env python3
"""Gera os PDFs gratuitos do Zoinhos em fonte/pdf/. Uso: python3 fonte/gerar_pdfs.py"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, "pdf")
os.makedirs(PASTA, exist_ok=True)
AZUL, SOL, CINZA, TEXTO, BORDA = HexColor("#1F3A5F"), HexColor("#E8553F"), HexColor("#566273"), HexColor("#1f2a37"), HexColor("#d9d0c2")
L, A = A4
M = 18 * mm


class Folha:
    def __init__(self, arquivo, titulo, subtitulo):
        self.c = canvas.Canvas(os.path.join(PASTA, arquivo), pagesize=A4)
        self.c.setTitle(titulo)
        self.c.setAuthor("Zoinhos")
        self.titulo, self.subtitulo, self.pag = titulo, subtitulo, 0
        self.nova_pagina()

    def nova_pagina(self):
        if self.pag:
            self.rodape()
            self.c.showPage()
        self.pag += 1
        c = self.c
        c.setFillColor(AZUL)
        c.rect(0, A - 26 * mm, L, 26 * mm, fill=1, stroke=0)
        c.setFillColor(HexColor("#ffffff"))
        c.setFont("Helvetica-Bold", 20)
        c.drawString(M, A - 14 * mm, self.titulo)
        c.setFont("Helvetica", 11)
        c.drawString(M, A - 21 * mm, self.subtitulo)
        c.setFont("Helvetica-Bold", 12)
        c.drawRightString(L - M, A - 14 * mm, "Zoinhos")
        self.y = A - 36 * mm

    def rodape(self):
        c = self.c
        c.setFont("Helvetica", 8.5)
        c.setFillColor(CINZA)
        c.drawString(M, 10 * mm, "zoinhos.com.br  ·  Material educativo. Não substitui a consulta com o oftalmologista ou o pediatra.")
        c.drawRightString(L - M, 10 * mm, f"Página {self.pag}")

    def espaco(self, h):
        if self.y - h < 18 * mm:
            self.nova_pagina()

    def secao(self, texto):
        self.espaco(16 * mm)
        c = self.c
        c.setFillColor(SOL)
        c.rect(M, self.y - 1.5 * mm, 3 * mm, 6 * mm, fill=1, stroke=0)
        c.setFillColor(AZUL)
        c.setFont("Helvetica-Bold", 13.5)
        c.drawString(M + 5 * mm, self.y, texto)
        self.y -= 8 * mm

    def texto(self, t, tam=11, cor=TEXTO):
        c = self.c
        c.setFont("Helvetica", tam)
        c.setFillColor(cor)
        palavras, linha = t.split(), ""
        for p in palavras:
            teste = (linha + " " + p).strip()
            if c.stringWidth(teste, "Helvetica", tam) > L - 2 * M:
                self.espaco(6 * mm)
                c.drawString(M, self.y, linha)
                self.y -= tam * 0.5 * mm
                linha = p
            else:
                linha = teste
        if linha:
            self.espaco(6 * mm)
            c.drawString(M, self.y, linha)
            self.y -= tam * 0.5 * mm
        self.y -= 1.5 * mm

    def campo(self, rotulo, linhas=1):
        self.espaco((linhas * 8 + 6) * mm)
        c = self.c
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(TEXTO)
        c.drawString(M, self.y, rotulo)
        self.y -= 3 * mm
        c.setStrokeColor(BORDA)
        c.setLineWidth(0.8)
        for _ in range(linhas):
            self.y -= 7.5 * mm
            c.line(M, self.y, L - M, self.y)
        self.y -= 5 * mm

    def caixas(self, itens):
        c = self.c
        for it in itens:
            self.espaco(8 * mm)
            c.setStrokeColor(AZUL)
            c.setLineWidth(1.1)
            c.rect(M, self.y - 1 * mm, 4.5 * mm, 4.5 * mm, fill=0)
            c.setFont("Helvetica", 11)
            c.setFillColor(TEXTO)
            c.drawString(M + 7.5 * mm, self.y, it)
            self.y -= 7.5 * mm
        self.y -= 2 * mm

    def tabela(self, colunas, larguras, linhas=6, altura=13):
        self.espaco((altura * (linhas + 1)) * mm / 1.6)
        c = self.c
        x0, total = M, L - 2 * M
        xs = [x0]
        for w in larguras:
            xs.append(xs[-1] + total * w)
        c.setFillColor(HexColor("#eaf2fb"))
        c.rect(x0, self.y - 3 * mm, total, 9 * mm, fill=1, stroke=0)
        c.setFillColor(AZUL)
        c.setFont("Helvetica-Bold", 10.5)
        for i, col in enumerate(colunas):
            c.drawString(xs[i] + 2 * mm, self.y, col)
        topo = self.y + 6 * mm
        self.y -= 3 * mm
        c.setStrokeColor(BORDA)
        c.setLineWidth(0.8)
        for _ in range(linhas):
            if self.y - altura * mm < 18 * mm:
                break
            self.y -= altura * mm
            c.line(x0, self.y, x0 + total, self.y)
        for x in xs:
            c.line(x, topo, x, self.y)
        c.line(x0, topo, x0 + total, topo)
        self.y -= 8 * mm

    def salvar(self):
        self.rodape()
        self.c.save()


def checklist():
    f = Folha("checklist-consulta-de-visao.pdf", "Checklist da consulta de visão", "Para levar ao pediatra ou ao oftalmologista")
    f.secao("Dados da criança")
    f.campo("Nome:")
    f.campo("Data de nascimento:                                        Nasceu prematuro? (   ) Não  (   ) Sim, com ____ semanas")
    f.campo("Motivo da consulta:", 1)
    f.secao("O que levar")
    f.caixas(["Caderneta da criança", "Resumo de alta da maternidade (resultado do teste do olhinho)",
              "Exames e laudos anteriores, em ordem de data", "Óculos e receita atuais, se tiver",
              "Fotos ou vídeos que mostram o que você observou", "Recados ou fichas da escola",
              "Brinquedo conhecido e lanche para a espera do colírio", "Boné ou óculos de sol para a volta"])
    f.secao("O que eu observei")
    f.texto("Anote o que aconteceu, quando e em que situação. Ex.: \"Nas últimas 2 semanas, o olho esquerdo virou para dentro no fim da tarde, quando ela estava cansada.\"", 10, CINZA)
    f.tabela(["Data", "O que aconteceu", "Situação (hora, luz, cansaço)"], [0.15, 0.47, 0.38], linhas=4)
    f.secao("Casos na família")
    f.caixas(["Óculos com grau alto na infância", "Olho torto (estrabismo) ou olho preguiçoso",
              "Catarata, glaucoma ou retinoblastoma na infância"])
    f.campo("Quem e o quê:", 1)
    f.secao("Perguntas para fazer ao médico")
    f.caixas(["O que foi examinado hoje?", "Encontrou alguma alteração? Qual o nome?",
              "Precisa de óculos ou de outro tratamento? Por quanto tempo?",
              "Que sinais devem me fazer voltar antes do retorno?", "Quando é o próximo exame?"])
    f.campo("Outras perguntas:", 2)
    f.secao("O que ficou combinado")
    f.campo("Resultado explicado pelo médico:", 1)
    f.campo("Tratamento (óculos, tampão, colírio, exames):", 2)
    f.campo("Orientações para a escola:", 1)
    f.secao("Próximo retorno")
    f.campo("Data:                                   Local:                                              Telefone:")
    f.campo("O que vai ser avaliado no retorno:", 1)
    f.secao("Procure atendimento sem esperar o retorno se notar")
    for t in ["• Reflexo branco na pupila, mesmo que só numa foto com flash.",
              "• Perda de visão de repente.",
              "• Pancada no olho com sangue, dor forte ou visão diferente.",
              "• Produto químico no olho: lave com água limpa por pelo menos 20 minutos e procure atendimento.",
              "• Recém-nascido com olho vermelho ou secreção."]:
        f.texto(t, 11)
    f.salvar()


def ficha_escola():
    f = Folha("ficha-observacao-visao-escola.pdf", "Ficha de observação de visão na escola", "Para professoras e famílias registrarem o que a criança faz com a visão")
    f.secao("Dados")
    f.campo("Nome da criança:                                                              Turma:")
    f.campo("Professora:                                                                       Período de observação:")
    f.caixas(["Usa óculos  (   ) estava com eles durante a observação", "Já tem diagnóstico ou orientação de um oftalmologista"])
    f.secao("Como preencher")
    f.texto("Escolha 1 ou 2 tarefas do dia a dia. Anote o que a criança fez, sem tirar conclusões sobre a visão ou o aprendizado. Ex.: \"Na aula de ciências, perdeu 2 linhas ao copiar do quadro com reflexo da janela. Com o texto impresso na carteira, encontrou o trecho e respondeu.\"", 10, CINZA)
    f.secao("Observações")
    f.tabela(["Data", "Tarefa", "O que aconteceu", "Luz, distância, posição"], [0.13, 0.22, 0.38, 0.27], linhas=7)
    f.secao("O que vale observar")
    f.caixas(["Aproxima muito o caderno ou o livro do rosto", "Aperta os olhos ou inclina a cabeça para ver o quadro",
              "Perde a linha ao ler ou copiar", "Esfrega os olhos ou reclama de dor de cabeça depois de ler",
              "Um olho parece virar para dentro ou para fora", "Tropeça ou esbarra em objetos com frequência",
              "Pede para sentar mais perto ou para ouvir em vez de ler"])
    f.secao("Ajustes testados")
    f.tabela(["Ajuste", "Por quanto tempo", "Ajudou? Em quê?"], [0.36, 0.2, 0.44], linhas=4)
    f.secao("Resumo para a consulta")
    f.campo("Os 2 exemplos mais claros:", 3)
    f.campo("O que mudou com os ajustes:", 2)
    f.campo("Contato da escola para retorno:", 1)
    f.salvar()


if __name__ == "__main__":
    checklist()
    ficha_escola()
    print("PDFs gerados em", PASTA)
