import json

import dotenv
import os
import requests
dotenv.load_dotenv('.env')

import sys
import DbLabs



from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile
from PySide6.QtWidgets import QApplication, QRadioButton, QLineEdit, QListWidget, QLabel, QCheckBox, QDialogButtonBox, \
    QMessageBox

bd = DbLabs.buscaDominio()


app = QApplication(sys.argv)
loader = QUiLoader() # Defile o responsável por carregar o objeto do arquivo

with open("UI/configs.json", "r", encoding="utf-8") as file: configs = json.load(file)

raiz = configs['raiz']

file = QFile("./UI/mainui.ui") # cria o objeto do arquivo
file.open(QFile.ReadOnly) # define o como interagir

window = loader.load(file) # carrega o arquivo em uma janela
file.close()


def requisitar(endpoint,js):


    session = requests.Session()


    resp = session.post(
        f"http://{os.getenv('SERVERSIDE')}/{endpoint}",
        json=js,
        timeout=(2, 200)
    )

    resp.raise_for_status()
    return resp.json()

def listPastasExistentes():

    existentes = []

    for tribut in ['Simples Nacional', 'Lucro Real', 'Lucro Presumido']:

        for p in os.listdir(fr'{raiz}\{tribut}\Clientes ativos'):

            try:
                 cod = p.split(' - ')[-1]
                 existentes.append(cod)

            except IndexError:
                print(f'index error in "{p}"')
                continue

    return existentes

existentes = listPastasExistentes() # Lista de pastas existentes no servidor

dfbase = bd.tabelaRegimes()
dfbase =  dfbase[dfbase['cod'] < 900]

dfbase = dfbase.astype(str)
dfbase['label'] = dfbase['razao'] + ' - ' + dfbase['cod']

dfbase =  dfbase[(~dfbase['cod'].isin(existentes))]


def  nameFormater(name: str,M1=False):


    name.upper()

    siglas = ['LTDA', 'EIRELI', 'EPP', 'FL', 'SPE']
    minusc = ['DE' , 'DA', 'DO', 'A' ,'E', 'O', '&']

    slices = name.split(' ')

    remontagem = []



    for s in slices:

        if s in siglas:
            remontagem.append(s)

        elif s in minusc:
            remontagem.append(s.lower())

        elif M1:
            remontagem.append(s)
            M1 = False

        else:
            remontagem.append(s.capitalize())

    retorno = ''

    for s in remontagem: retorno += s + ' '

    return retorno.strip()



class Form:

    def __init__(self):

        self.filter = window.findChild(QLineEdit, "filter")
        self.lista = window.findChild(QListWidget, "clientList")
        self.preview = window.findChild(QLabel, "preview")

        self.LP = window.findChild(QRadioButton, "RB_LP")
        self.LR = window.findChild(QRadioButton, "RB_LR")
        self.SN = window.findChild(QRadioButton, "RB_SN")

        self.CBM1 = window.findChild(QCheckBox, "CB_M1")
        self.CBContA = window.findChild(QCheckBox, "CB_contAnterior")
        self.CBIna = window.findChild(QCheckBox, "CB_inativas")

        self.OKCancel = window.findChild(QDialogButtonBox, "OKCancel")

        self.listaFiltrada = dfbase['label'].tolist()

        self.nomePasta = ''
        self.tributacao = None


        self.config()


    def config(self):

        self.filterChanged()
        self.filter.textChanged.connect(self.filterChanged)
        self.CBIna.clicked.connect(self.filterChanged)

        self.lista.itemClicked.connect(self.selectionChanged)
        self.CBM1.clicked.connect(self.selectionChanged)
        self.OKCancel.accepted.connect(self.enviaJson)

        self.SN.clicked.connect(self.manualChangeTribut)
        self.LP.clicked.connect(self.manualChangeTribut)
        self.LR.clicked.connect(self.manualChangeTribut)


        self.updateLista()

    def updateLista(self):

        self.lista.clear()
        self.lista.addItems(self.listaFiltrada)

    def filterChanged(self):

        texto = self.filter.text()

        digito = texto.isdigit()




        tabelaFiltrada = dfbase[dfbase['razao'].str.contains(texto.upper()) | dfbase['cod'].str.startswith(texto)]

        if not self.CBIna.isChecked(): tabelaFiltrada = tabelaFiltrada[(tabelaFiltrada['stat'] == 'A') & (tabelaFiltrada['regime'] != 'RET')]

        if digito:
            tabelaFiltrada.sort_values(by=['cod'], ascending=False, inplace=True)

        else:
            tabelaFiltrada.sort_values(by=['razao'], ascending=True, inplace=True)

        self.listaFiltrada = tabelaFiltrada['label'].tolist()

        self.updateLista()

    def selectionChanged(self):

        cliente = bd.buscaPorCod(self.lista.currentItem().text().split(' - ')[-1])

        self.nomePasta = nameFormater(str(cliente),M1=self.CBM1.isChecked())
        self.preview.setText(self.nomePasta)
        self.tributacao = cliente.regime
        self.changeTribut()

    def changeTribut(self):


        self.LP.setChecked(False)
        self.LR.setChecked(False)
        self.SN.setChecked(False)


        match self.tributacao:

            case 'Simples Nacional':
                self.SN.setChecked(True)

            case 'Lucro Real':
                self.LR.setChecked(True)

            case 'Lucro Presumido':
                self.LP.setChecked(True)

    def manualChangeTribut(self):


        if self.SN.isChecked(): self.tributacao = 'Simples Nacional'

        elif self.LP.isChecked(): self.tributacao = 'Lucro Presumido'

        elif self.LR.isChecked(): self.tributacao = 'Lucro Real'



        self.changeTribut()


    def enviaJson(self):


        if self.nomePasta and self.tributacao:




            js = {

                'nome' : self.nomePasta,
                'tributacao' : self.tributacao,
                'contabilidadeA': self.CBContA.isChecked()


            }
            print(js)


            try:
                resposta = requisitar('novaPasta', js)

                print(resposta)

            except requests.exceptions.ConnectTimeout:

                resposta = [0]



            if resposta[0] == 200:

                QMessageBox.information(None, "pasta criada", "Pasta criada com sucesso !")

                sucesso = True

            elif resposta[0] == 0:
                QMessageBox.information(None, "pasta Não criada",
                                        f"Não foi possível se conectar ao serviço do servidor! ({os.getenv('SERVERSIDE')})")
                sucesso = False


            else:
                QMessageBox.information(None, "pasta Não criada", "Ocorreu um erro ao criar a pasta, caso persista, entre em contato com o TI")
                sucesso = False


        else:
            print('Preencha todos os campos')
            sucesso = False

        if sucesso:
            window.close()

            try:
                os.startfile(fr'\\{os.getenv('SERVERSIDE').split(':')[0]}\Ethos\SERVIDOR\{self.tributacao}\Clientes ativos\{self.nomePasta}')
            except FileNotFoundError:
                print('Ocorreu um erro ao tentar abrir a pasta')

MainForm = Form()

window.setWindowTitle('Criar nova pasta cliente')
window.show()
app.exec()