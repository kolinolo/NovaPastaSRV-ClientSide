""" lista todos os certificados com o formato certo na pasta do servidor """

import os
from datetime import date
import pyautogui as pya
from .printTool import colorizar
from time import sleep
import tkinter.messagebox as msg






def isFormatado(arquivo):
    if len(arquivo.split(' - ')) == 4:
        return True


def isCertificado(arquivo):
    if "pfx" in arquivo or "p12" in arquivo:
        return True
    else:
        return False


def descarta(arquivo):
    os.rename(fr"\\servidor\Ethos\SERVIDOR\Certificados digitais\E-CNPJ\{arquivo}",
              fr"\\servidor\Ethos\SERVIDOR\Certificados digitais\E-CNPJ\Inválidos\{arquivo}")
    print(colorizar(f"\"{arquivo}\" Descartado", "vermelho"))


class listaCert:

    def __init__(self):

        self.listaCertificados = []

        naoCertificados = []

        arquivos = os.listdir(r"\\servidor\Ethos\SERVIDOR\Certificados digitais\E-CNPJ")
        for arquivo in arquivos:

            if isFormatado(arquivo) and isCertificado(arquivo):
                try:
                    cert = Certificado(arquivo)

                    if cert.valido:
                        self.listaCertificados.append(cert)

                    else:
                        descarta(arquivo)

                except IndexError:
                    print(arquivo)

            else:
                naoCertificados.append(arquivo)

    def ordenaListaPCod(self):
        for posicao in range(len(self.listaCertificados)):
            for comparativo in range(posicao + 1, len(self.listaCertificados)):

                if self.listaCertificados[posicao].cod > self.listaCertificados[comparativo].cod:
                    temp = self.listaCertificados[posicao]
                    self.listaCertificados[posicao] = self.listaCertificados[comparativo]
                    self.listaCertificados[comparativo] = temp

    def getCertByCod(self, cod):

        for cert in self.listaCertificados:
            if cert.cod == cod:
                return cert

    def getCertByRazao(self, razao):

        for cert in self.listaCertificados:
            if cert.razao == razao:
                return cert

    @staticmethod
    def instalarCertificado(cert):


        os.startfile(fr"\\servidor\Ethos\SERVIDOR\Certificados digitais\E-CNPJ\{cert.arquivo}")
        sleep(0.2)
        janela = pya.getWindowsWithTitle("Assistente para Importação de Certificados")[0]
        janela.maximize()
        pya.keyDown(key="enter")
        pya.keyDown(key="enter")
        pya.typewrite(cert.senha)
        pya.keyDown(key="enter")
        pya.keyDown(key="enter")
        pya.keyDown(key="enter")


        msg.showinfo("certificado digital", f"Certificado de {cert.razao} instalado com sucesso!")

        pya.keyDown(key="enter")

        print(f"certificado de {cert.razao} instalado com sucesso!")


class Certificado:
    def __init__(self, arquivo):
        infos = arquivo.split(' - ')

        self.razao = infos[0]
        self.senha = infos[1]
        self.cod = int(infos[3].split('.')[0])
        self.arquivo = arquivo

        self.valido = False

        dataAtual = date.today()

        validade = infos[2]
        validade = validade.split('.')
        self.validade = date(int(validade[2]), int(validade[1]), int(validade[0]))

        if self.validade.year > dataAtual.year:
            self.valido = True
        elif self.validade.year == dataAtual.year:
            if self.validade.month > dataAtual.month:
                self.valido = True
            elif self.validade.month == dataAtual.month:
                if self.validade.day >= dataAtual.day:
                    self.valido = True

    def renomear(self, novoNome):

        nomeAntigo = self.razao
        arquivoAntigo = self.arquivo

        self.razao = novoNome

        self.arquivo = self.arquivo.replace(nomeAntigo, novoNome)
        os.rename(f"\\\\servidor\\Ethos\\SERVIDOR\\Certificados digitais\\E-CNPJ\\{arquivoAntigo}",
                  f"\\\\servidor\\Ethos\\SERVIDOR\\Certificados digitais\\E-CNPJ\\{self.arquivo}")
